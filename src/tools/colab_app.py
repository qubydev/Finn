"""
Gradio render app. Started by colab.py (repo root); also runs locally: python src/tools/colab_app.py --local
Upload a render pack (src/tools/make_render_pack.py: render.json + the project's audio), pick a quality and optionally a
time range (Start / End, e.g. 4:30 - 6:00), then Start: renders the shots of that range with the repo's library, cuts
that part with voice-over + subtitles, shows it for download. The full log is shown live and saved
(renders/render_log.txt, downloadable).
Env: BLENDER (default /content/blender/blender), FINN_BLENDER_ARGS (default from /content/blender_args.txt).
"""
import glob, json, os, re, shlex, shutil, subprocess, sys, threading, time, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLENDER = os.environ.get('BLENDER', '/content/blender/blender')
_argsf = '/content/blender_args.txt'
BARGS = shlex.split(os.environ.get('FINN_BLENDER_ARGS') or (open(_argsf).read() if os.path.exists(_argsf) else ''))
FPS = 24
# label -> (shot.py / edit.py flags, render-folder suffix, name). 'low' = ultra-low 240p preview: draft settings
# (6 samples, every other frame) at 426x240, about half the pixels of Draft, for a quick check of a whole video.
QUALITY = {
    '720p, 12 fps (default: whole video in a few sessions)': (['--half-fps', '--res', '1280x720'], '_1280x720', '720p12'),
    'Ultra-low 240p (quick check, 12 fps look)': (['--draft', '--res', '426x240'], '_draft_426x240', 'low'),
    'Draft 360p (fast, 12 fps look)': (['--draft'], '_draft', 'draft'),
    'Preview 540p': (['--preview'], '_preview', 'preview'),
    'Final 1080p (24 fps)': ([], '', 'final'),
}
DEFAULT_QUALITY = '720p12'          # final-quality look at 1280x720, every other frame (about 0.4x the 1080p / 24 fps time)
def quality_label(name):
    """pack quality name (720p12 / low / draft / preview / final) -> the radio label"""
    return next((k for k, v in QUALITY.items() if v[2] == name), next(k for k, v in QUALITY.items() if v[2] == DEFAULT_QUALITY))
STATE = {'stop': False, 'procs': [], 'running': False}
STARTED = {}
LOGFILE = {'path': None}
LOCK = threading.Lock()


def parts():
    """parts loaded from render packs"""
    return sorted(os.path.relpath(os.path.dirname(f), os.path.join(REPO, 'projects')).replace(os.sep, '/')
                  for f in glob.glob(os.path.join(REPO, 'projects', '*', 'part*', 'render.json')))


def take_pack(path):
    """unpack a render pack into projects/<project>/ -> (ep, quality label)"""
    with zipfile.ZipFile(path) as z:
        job = json.loads(z.read('render.json'))
        for k in ('project', 'part', 'shots'):
            if k not in job:
                raise ValueError('render.json has no "%s"' % k)
        if 'audio/timeline.json' not in z.namelist() or 'audio/vo.wav' not in z.namelist():
            raise ValueError('the pack has no audio/vo.wav + audio/timeline.json')
        pd = os.path.join(REPO, 'projects', job['project'])
        z.extractall(pd, [n for n in z.namelist() if n.startswith('audio/')])      # overwrite only; never delete
    ep = '%s/%s' % (job['project'], job['part'])
    partd = os.path.join(REPO, 'projects', ep); os.makedirs(partd, exist_ok=True)
    json.dump(job, open(os.path.join(partd, 'render.json'), 'w', encoding='utf-8'))
    return ep, quality_label(job.get('quality', DEFAULT_QUALITY))


def parse_time(txt):
    """'4:30' / '270' / '1:02:03' / '4:30.5' -> seconds; '' -> None"""
    txt = (txt or '').strip()
    if not txt:
        return None
    sec = 0.0
    for part in txt.split(':'):
        sec = sec * 60 + float(part)
    return sec


def select_shots(shots, t_start=None, t_end=None, first='', last=''):
    """the shots to cut: a time range (shots overlapping it) wins over From / To shot names; default all"""
    names = [s['name'] for s in shots]
    if t_start is not None or t_end is not None:
        lo = shots[0]['t0'] if t_start is None else t_start
        hi = shots[-1]['t1'] if t_end is None else t_end
        sel = [s for s in shots if s['t1'] > lo + 1e-6 and s['t0'] < hi - 1e-6]
        if not sel:
            raise ValueError('no shots between %s and %s (the video is %s long)' % (hms(lo), hms(hi), hms(shots[-1]['t1'])))
        return sel
    a = names.index(first) if first in names else 0
    b = names.index(last) if last in names else len(names) - 1
    return shots[a:b + 1]


def helpers_for(shots, sel):
    """shots an edit effect inside the selection reads frames from (a rewind replays earlier footage): render them too"""
    need = []
    for s in sel:
        if s.get('fx') == 'rewind':
            ta, tb = s['rewind']
            need += [x for x in shots if not x.get('fx') and x['t1'] > ta and x['t0'] < tb and x not in sel and x not in need]
    return need


def make_shots(ep):
    """the pack's shot list -> shots.json (what shot.py / edit.py read)"""
    shots = json.load(open(os.path.join(REPO, 'projects', ep, 'render.json'), encoding='utf-8'))['shots']
    json.dump(shots, open(os.path.join(REPO, 'projects', ep, 'shots.json'), 'w', encoding='utf-8'))
    return shots


def expected(s, draft):
    if s.get('fx'):                 # edit-only effect shot (rewind): no frames to render
        return 0
    nf = max(1, int(round((s['t1'] - s['t0']) * FPS)))
    return (nf + 1) // 2 if draft else nf


def render_dir(ep):
    return os.path.join(REPO, 'projects', ep, 'renders')


def rendered(ep, s, suf):
    d = os.path.join(render_dir(ep), s['name'] + suf)
    return len(glob.glob(os.path.join(d, '*.png'))) if os.path.isdir(d) else 0


def bar(p, w=30):
    n = int(round(p * w))
    return '`' + '█' * n + '░' * (w - n) + '`  **%.1f%%**' % (100 * p)


def hms(sec):
    sec = int(max(0, sec))
    return '%dh%02dm%02ds' % (sec // 3600, sec % 3600 // 60, sec % 60) if sec >= 3600 else '%dm%02ds' % (sec // 60, sec % 60)


OFFSET, LAST_OUT = {}, {}
_NOISE = ('Blender quit', 'Read blend:', 'Read prefs:', 'Warning: setting', 'Color management:')


def tail_new(shot, logfile):
    """new lines Blender wrote to a shot's log since the last call, shortened for reading"""
    try:
        with open(logfile, encoding='utf-8', errors='replace') as f:
            f.seek(OFFSET.get(shot, 0))
            data = f.read()
            OFFSET[shot] = f.tell()
    except OSError:
        return []
    out = []
    for line in data.splitlines():
        line = line.strip()
        if not line or any(k in line for k in _NOISE):
            continue
        m = re.search(r"Saved: '.*[\\/](\d+)\.png'", line)
        line = ('frame %s saved' % m.group(1)) if m else re.sub(r"'?[A-Za-z]?:?[/\\][^ ']*[/\\]([^/\\ ']+)'?", r'\1', line)[:200]
        out.append(line)
    if data:
        LAST_OUT[shot] = time.time()
    return out


def run(ep, quality, jobs=2, skip_done=True, first='', last='', t_start='', t_end=''):
    """generator -> (status markdown, log text, video path or None)"""
    log = []
    logf = os.path.join(render_dir(ep), 'render_log.txt'); os.makedirs(os.path.dirname(logf), exist_ok=True)
    LOGFILE['path'] = logf
    with open(logf, 'a', encoding='utf-8') as fh:
        fh.write('\n' + '=' * 70 + '\n' + time.strftime('%Y-%m-%d %H:%M:%S ') + 'new run\n')
    def L(msg):
        log.append(time.strftime('%H:%M:%S ') + msg)
        print(log[-1], flush=True)                 # also in the Colab cell
        with open(logf, 'a', encoding='utf-8') as fh:   # and in renders/render_log.txt (downloadable)
            fh.write(log[-1] + '\n')
        return '\n'.join(log[-600:])
    flags, suf, vname = QUALITY[quality]
    draft = '--draft' in flags or '--half-fps' in flags      # every other frame is rendered
    if not os.path.isdir(os.path.join(REPO, 'assets', 'polyhaven', 'textures')):
        msg = 'Poly Haven textures are missing (assets/polyhaven). Re-run colab.py, it downloads them.'
        yield '❌ ' + msg, L(msg), None; return
    try:
        shots = make_shots(ep)
    except Exception as e:
        yield '❌ %s' % e, L(str(e)), None; return
    if not shots:
        yield '`%s` has no shots yet.' % ep, '', None; return
    all_shots = shots; names = [s['name'] for s in shots]
    try:
        ts, te = parse_time(t_start), parse_time(t_end)
        shots = select_shots(all_shots, ts, te, first, last)
    except ValueError as e:
        yield '❌ %s' % e, L(str(e)), None; return
    whole = shots[0] is all_shots[0] and shots[-1] is all_shots[-1]
    L('part %s: %d shots, %s of video' % (ep, len(all_shots), hms(all_shots[-1]['t1'])))
    L('range: %s - %s  ->  shots %s..%s (%d shots, %s - %s)' % (t_start or 'start', t_end or 'end', shots[0]['name'], shots[-1]['name'],
                                                                 len(shots), hms(shots[0]['t0']), hms(shots[-1]['t1'])))
    L('quality: %s  (blender flags %s)' % (quality, ' '.join(flags) or 'none'))
    extra = helpers_for(all_shots, shots)
    if extra:
        L('the rewind effect replays earlier footage: also rendering %s (not in the cut)' % ', '.join(x['name'] for x in extra))
    cut = shots
    shots = extra + shots
    total = sum(expected(s, draft) for s in shots)
    L('shots to render: %s' % ', '.join(s['name'] for s in shots))
    rd = render_dir(ep); os.makedirs(rd, exist_ok=True)
    pending, failed = [], []
    for s in shots:
        if skip_done and rendered(ep, s, suf) >= expected(s, draft):
            L('%s already rendered, skipped' % s['name'])
        else:
            shutil.rmtree(os.path.join(rd, s['name'] + suf), ignore_errors=True)
            pending.append(s)
    with LOCK:
        STATE.update(stop=False, procs=[], running=True)
    t0 = time.time()
    base = sum(rendered(ep, s, suf) for s in shots)
    running = {}
    L('rendering %d shots of %s at %s, %d at a time' % (len(pending), ep, quality, jobs))
    try:
        while pending or running:
            if STATE['stop']:
                for p, _, _ in running.values():
                    p.kill()
                yield '⏹ Stopped. Finished shots are kept: press Start to continue.', L('stopped'), None
                return
            while pending and len(running) < jobs:
                s = pending.pop(0)
                lf = os.path.join(rd, s['name'] + suf + '.log')
                cmd = [BLENDER] + BARGS + ['-b', '--factory-startup', '-P', os.path.join(REPO, 'src', 'tools', 'shot.py'),
                                           '--', ep, s['name']] + flags
                if shutil.which('stdbuf'):
                    cmd = ['stdbuf', '-oL', '-eL'] + cmd          # Linux: write each log line at once, not in chunks
                p = subprocess.Popen(cmd, cwd=REPO, stdout=open(lf, 'w', encoding='utf-8'), stderr=subprocess.STDOUT,
                                     env=dict(os.environ, PYTHONUNBUFFERED='1'))
                running[s['name']] = (p, s, lf)
                OFFSET[s['name']], LAST_OUT[s['name']] = 0, time.time()
                STARTED[s['name']] = time.time()
                STATE['procs'] = [x[0] for x in running.values()]
                L('started %s  (%s - %s, %d frames, %d chars, set %s)' % (s['name'], hms(s['t0']), hms(s['t1']), expected(s, draft),
                                                                        len(s.get('chars', [])), s.get('set', '?')))
            for n, (p, s, lf) in list(running.items()):
                for line in tail_new(n, lf):                   # Blender's own output, live
                    L('%s | %s' % (n, line))
                if time.time() - LAST_OUT.get(n, time.time()) >= 15:
                    L('%s | still working, no new output for %ds' % (n, time.time() - LAST_OUT[n]))
                    LAST_OUT[n] = time.time()
                if p.poll() is not None:
                    for line in tail_new(n, lf):
                        L('%s | %s' % (n, line))
                    del running[n]
                    got = rendered(ep, s, suf)
                    took = time.time() - STARTED.get(n, time.time())
                    if p.returncode == 0 and got >= expected(s, draft):
                        L('%s done in %s (%d frames, %.1fs/frame)' % (n, hms(took), got, took / max(1, got)))
                    else:
                        failed.append(n)
                        tail = open(lf, encoding='utf-8', errors='replace').read().splitlines()[-12:]
                        L('%s FAILED (exit %s):\n    %s' % (n, p.returncode, '\n    '.join(tail)))
            done = sum(rendered(ep, s, suf) for s in shots)
            el = time.time() - t0
            new = done - base
            eta = (total - done) * el / new if new > 0 else 0
            yield ('### Rendering %s, %s\n%s\n\n%d / %d frames · %d shots left · elapsed %s · ETA %s%s'
                   % (ep, quality, bar(done / max(1, total)), done, total, len(pending) + len(running), hms(el),
                      hms(eta) if new else '…', ('\n\n⚠️ failed: ' + ', '.join(failed)) if failed else '')), '\n'.join(log[-400:]), None
            time.sleep(2)
    finally:
        for p, _, _ in running.values():
            if p.poll() is None:
                p.kill()
        STATE['running'] = False

    L('render finished: %d shots ok, %d failed%s, %s' % (len(shots) - len(failed), len(failed), (' (' + ', '.join(failed) + ')') if failed else '', hms(time.time() - t0)))
    tag = '' if whole else '_%s-%s' % (hms(cut[0]['t0']).replace(':', '.'), hms(cut[-1]['t1']).replace(':', '.'))
    out_name = '%s_%s%s' % (ep.replace('/', '_'), vname, tag)
    cmd = [sys.executable, os.path.join(REPO, 'src', 'tools', 'edit.py'), ep, '--out', out_name,
           '--from', cut[0]['name'], '--to', cut[-1]['name']] + flags
    L('cutting the video: %s..%s -> %s.mp4' % (cut[0]['name'], cut[-1]['name'], out_name))
    prog = os.path.join(rd, 'progress.txt')
    if os.path.exists(prog):
        os.remove(prog)
    lf = os.path.join(rd, 'edit.log')
    p = subprocess.Popen(cmd, cwd=REPO, stdout=open(lf, 'w', encoding='utf-8'), stderr=subprocess.STDOUT,
                         env=dict(os.environ, PYTHONUNBUFFERED='1'))
    STATE['procs'] = [p]
    OFFSET['edit'], LAST_OUT['edit'] = 0, time.time()
    last_msg = ''
    while p.poll() is None:
        if STATE['stop']:
            p.kill(); yield '⏹ Stopped during the cut.', L('stopped'), None; return
        for line in tail_new('edit', lf):
            L('edit | %s' % line)
        msg = open(prog, encoding='utf-8', errors='replace').read().strip() if os.path.exists(prog) else 'starting'
        if msg != last_msg and ('%' in msg) and msg[-6:] != last_msg[-6:]:
            last_msg = msg
        yield '### Cutting the video\n' + msg, '\n'.join(log[-600:]), None
        time.sleep(2)
    for line in tail_new('edit', lf):
        L('edit | %s' % line)
    out = os.path.join(REPO, 'projects', ep, 'edit', out_name + '.mp4')
    if p.returncode != 0 or not os.path.exists(out):
        yield '❌ The cut failed (see log).', L(open(lf, encoding='utf-8', errors='replace').read()[-2000:]), None; return
    L('video ready: %s (%.1f MB)' % (out, os.path.getsize(out) / 1e6))
    L('log saved: %s' % logf)
    yield ('### ✅ Done in %s\n%s%s' % (hms(time.time() - t0), os.path.basename(out),
                                       ('\n\n⚠️ failed shots (black): ' + ', '.join(failed)) if failed else '')), '\n'.join(log[-400:]), out


def stop():
    STATE['stop'] = True
    for p in STATE['procs']:
        try:
            p.kill()
        except Exception:
            pass


VIEW = {'status': '', 'log': '', 'video': None, 'busy': False}


def start_bg(ep, quality, jobs, skip_done, first, last, t_start='', t_end=''):
    """run the render in a background thread; the page polls VIEW (tunnels like trycloudflare buffer streamed updates)"""
    if VIEW['busy']:
        return 'Already running.'
    if not ep:
        return 'Upload a render pack (or pick a part) first.'
    VIEW.update(busy=True, status='### Starting…', log='', video=None)

    def work():
        try:
            for st, lg, vid in run(ep, quality, jobs, skip_done, first, last, t_start, t_end):
                VIEW.update(status=st, log=lg, video=vid or VIEW['video'])
        except Exception as e:
            VIEW['status'] = '❌ %s' % e
            print('render failed:', e, flush=True)
        finally:
            VIEW['busy'] = False
    threading.Thread(target=work, daemon=True).start()
    return VIEW['status']


def ui():
    import gradio as gr

    def info(ep):
        if not ep:
            return ''
        try:
            sh = make_shots(ep)
        except Exception as e:
            return '❌ %s' % e
        return ('`%s`: %d shots, %s of video. Leave Start / End empty for all of it.' % (ep, len(sh), hms(sh[-1]['t1'] - sh[0]['t0']))) if sh else '`%s` has no shots yet.' % ep

    def upload(path):
        try:
            ep, ql = take_pack(path)
        except Exception as e:
            return gr.update(), gr.update(), '❌ %s' % e
        return gr.update(choices=parts(), value=ep), ql, '✅ pack loaded\n\n' + info(ep)

    with gr.Blocks(title='Finn render') as demo:
        gr.Markdown('# 🎬 Finn render')
        with gr.Row():
            part = gr.Dropdown(label='Part', choices=parts(), value=(parts() or [None])[0], interactive=True)
            q = gr.Radio(list(QUALITY), value=quality_label(DEFAULT_QUALITY), label='Quality')
        up = gr.File(label='Upload a render pack (.zip from make_render_pack.py)', file_types=['.zip'], type='filepath')
        msg = gr.Markdown()
        with gr.Row():
            t_start = gr.Textbox(label='Start time (mm:ss, empty = beginning)', placeholder='e.g. 4:30')
            t_end = gr.Textbox(label='End time (mm:ss, empty = end)', placeholder='e.g. 6:00')
        rng = gr.Markdown()
        with gr.Accordion('Options', open=False):
            jobs = gr.Slider(1, 3, value=2, step=1, label='Blender jobs at once')
            skip = gr.Checkbox(value=True, label='Skip shots already rendered')
            with gr.Row():
                first = gr.Textbox(label='From shot (used only when no time range is set)', placeholder='s001')
                last = gr.Textbox(label='To shot', placeholder='s110')
        with gr.Row():
            start_b = gr.Button('Start render', variant='primary')
            stop_b = gr.Button('Stop', variant='stop')
        status = gr.Markdown()
        video = gr.Video(label='Result')
        dl = gr.File(label='Download')
        with gr.Accordion('Log (live; also saved as renders/render_log.txt)', open=True):
            logbox = gr.Textbox(lines=22, max_lines=22, show_label=False, autoscroll=True)
            logdl = gr.File(label='Download the full log')

        shown = gr.State(None)                     # video path this page already shows
        timer = gr.Timer(2)

        def go(ep, quality, j, sk, f, l, ts, te):
            return start_bg(ep, quality, int(j), sk, (f or '').strip(), (l or '').strip(), (ts or '').strip(), (te or '').strip())

        def preview_range(ep, ts, te):
            """what a time range selects, before starting"""
            if not ep:
                return ''
            try:
                sh = make_shots(ep); sel = select_shots(sh, parse_time(ts), parse_time(te))
            except Exception as e:
                return '⚠️ %s' % e
            ex = helpers_for(sh, sel)
            return ('Will render **%s..%s** (%d shots, %s - %s, ~%s of video)%s' %
                    (sel[0]['name'], sel[-1]['name'], len(sel), hms(sel[0]['t0']), hms(sel[-1]['t1']), hms(sel[-1]['t1'] - sel[0]['t0']),
                     ('; plus %d earlier shots the rewind effect replays' % len(ex)) if ex else ''))

        def poll(cur):
            v = VIEW['video']; lp = LOGFILE['path'] if LOGFILE['path'] and os.path.exists(LOGFILE['path']) else None
            if v == cur:
                return VIEW['status'], VIEW['log'], gr.update(), gr.update(), cur, lp
            return VIEW['status'], VIEW['log'], v, v, v, lp

        def refresh(cur):
            ps = parts()
            return gr.update(choices=ps, value=cur if cur in ps else (ps[0] if ps else None))

        # every event is a short plain request (queue=False): nothing relies on a long-lived stream
        demo.load(refresh, part, part, queue=False)
        up.upload(upload, up, [part, q, msg], queue=False)
        part.change(info, part, msg, queue=False)
        start_b.click(go, [part, q, jobs, skip, first, last, t_start, t_end], status, queue=False)
        t_start.change(preview_range, [part, t_start, t_end], rng, queue=False)
        t_end.change(preview_range, [part, t_start, t_end], rng, queue=False)
        stop_b.click(lambda: stop() or '⏹ Stopping…', None, status, queue=False)
        timer.tick(poll, shown, [status, logbox, video, dl, shown, logdl], queue=False)
    return demo


if __name__ == '__main__':
    ui().queue().launch(share='--local' not in sys.argv, allowed_paths=[REPO])
