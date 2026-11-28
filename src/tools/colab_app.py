"""
Gradio render app. Started by colab.py (repo root); also runs locally: python src/tools/colab_app.py --local
Upload a part's shots.py (replaces that part's shot list) or a zip of a project folder (projects/<name>/...),
pick part + quality, Start: renders every shot, cuts the video with voice-over + subtitles, shows it for download.
Env: BLENDER (default /content/blender/blender), FINN_BLENDER_ARGS (default from /content/blender_args.txt).
"""
import glob, json, os, shlex, shutil, subprocess, sys, threading, time, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLENDER = os.environ.get('BLENDER', '/content/blender/blender')
_argsf = '/content/blender_args.txt'
BARGS = shlex.split(os.environ.get('FINN_BLENDER_ARGS') or (open(_argsf).read() if os.path.exists(_argsf) else ''))
FPS = 24
QUALITY = {
    'Draft 360p (fastest, 12 fps look)': ('--draft', '_draft', 'draft'),
    'Preview 540p': ('--preview', '_preview', 'preview'),
    'Final 1080p (24 fps)': ('', '', 'final'),
}
STATE = {'stop': False, 'procs': [], 'running': False}
LOCK = threading.Lock()


def parts():
    out = []
    for f in sorted(glob.glob(os.path.join(REPO, 'projects', '*', 'part*', 'shots.py'))):
        rel = os.path.relpath(os.path.dirname(f), os.path.join(REPO, 'projects')).replace(os.sep, '/')
        if not rel.startswith('_'):
            out.append(rel)
    return out


def take_upload(path, ep):
    """.py -> becomes <ep>/shots.py ; .zip -> a project folder, extracted into projects/. Returns a message."""
    if path.endswith('.py'):
        if not ep:
            raise ValueError('pick the part this shots.py belongs to first')
        shutil.copy(path, os.path.join(REPO, 'projects', ep, 'shots.py'))
        return 'shots.py → projects/%s/shots.py' % ep
    if path.endswith('.zip'):
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if not n.endswith('/')]
            tops = {n.split('/')[0] for n in names}
            if len(tops) == 1 and any('/' in n for n in names):
                dest = os.path.join(REPO, 'projects')                       # zip holds <name>/...
                if tops == {'projects'}:
                    dest = REPO                                             # zip holds projects/<name>/...
            else:
                dest = os.path.join(REPO, 'projects', os.path.splitext(os.path.basename(path))[0])   # zip holds the folder's contents
            z.extractall(dest)
        return 'project unpacked into %s' % os.path.relpath(dest, REPO)
    raise ValueError('upload a shots.py or a .zip of a project folder')


def make_shots(ep):
    r = subprocess.run([sys.executable, os.path.join(REPO, 'projects', ep, 'shots.py')], capture_output=True, text=True, cwd=REPO)
    if r.returncode:
        raise RuntimeError('shots.py failed:\n' + (r.stdout + r.stderr)[-1500:])
    return json.load(open(os.path.join(REPO, 'projects', ep, 'shots.json'), encoding='utf-8'))


def expected(s, draft):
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


def run(ep, quality, jobs=2, skip_done=True, first='', last=''):
    """generator -> (status markdown, log text, video path or None)"""
    log = []
    def L(msg):
        log.append(time.strftime('%H:%M:%S ') + msg)
        return '\n'.join(log[-400:])
    flag, suf, vname = QUALITY[quality]
    draft = flag == '--draft'
    try:
        shots = make_shots(ep)
    except Exception as e:
        yield '❌ %s' % e, L(str(e)), None; return
    if not shots:
        yield '`%s` has no shots yet.' % ep, '', None; return
    names = [s['name'] for s in shots]
    a = names.index(first) if first in names else 0
    b = names.index(last) if last in names else len(names) - 1
    shots = shots[a:b + 1]
    total = sum(expected(s, draft) for s in shots)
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
                                           '--', ep, s['name']] + ([flag] if flag else [])
                p = subprocess.Popen(cmd, cwd=REPO, stdout=open(lf, 'w', encoding='utf-8'), stderr=subprocess.STDOUT)
                running[s['name']] = (p, s, lf)
                STATE['procs'] = [x[0] for x in running.values()]
                L('started %s' % s['name'])
            for n, (p, s, lf) in list(running.items()):
                if p.poll() is not None:
                    del running[n]
                    got = rendered(ep, s, suf)
                    if p.returncode == 0 and got >= expected(s, draft):
                        L('%s done' % n)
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

    out_name = '%s_%s' % (ep.replace('/', '_'), vname) + ('' if (a == 0 and b == len(names) - 1) else '_%s-%s' % (shots[0]['name'], shots[-1]['name']))
    cmd = [sys.executable, os.path.join(REPO, 'src', 'tools', 'edit.py'), ep, '--out', out_name,
           '--from', shots[0]['name'], '--to', shots[-1]['name']] + ([flag] if flag else [])
    L('cutting the video')
    prog = os.path.join(rd, 'progress.txt')
    if os.path.exists(prog):
        os.remove(prog)
    lf = os.path.join(rd, 'edit.log')
    p = subprocess.Popen(cmd, cwd=REPO, stdout=open(lf, 'w', encoding='utf-8'), stderr=subprocess.STDOUT)
    STATE['procs'] = [p]
    while p.poll() is None:
        if STATE['stop']:
            p.kill(); yield '⏹ Stopped during the cut.', L('stopped'), None; return
        msg = open(prog, encoding='utf-8', errors='replace').read().strip() if os.path.exists(prog) else 'starting'
        yield '### Cutting the video\n' + msg, '\n'.join(log[-400:]), None
        time.sleep(2)
    out = os.path.join(REPO, 'projects', ep, 'edit', out_name + '.mp4')
    if p.returncode != 0 or not os.path.exists(out):
        yield '❌ The cut failed (see log).', L(open(lf, encoding='utf-8', errors='replace').read()[-2000:]), None; return
    L('video ready: %s' % out)
    yield ('### ✅ Done in %s\n%s%s' % (hms(time.time() - t0), os.path.basename(out),
                                       ('\n\n⚠️ failed shots (black): ' + ', '.join(failed)) if failed else '')), '\n'.join(log[-400:]), out


def stop():
    STATE['stop'] = True
    for p in STATE['procs']:
        try:
            p.kill()
        except Exception:
            pass


def ui():
    import gradio as gr

    def info(ep):
        if not ep:
            return ''
        try:
            sh = make_shots(ep)
        except Exception as e:
            return '❌ %s' % e
        return '`%s`: %d shots, %s of video.' % (ep, len(sh), hms(sh[-1]['t1'] - sh[0]['t0'])) if sh else '`%s` has no shots yet.' % ep

    def upload(path, ep):
        try:
            msg = take_upload(path, ep)
        except Exception as e:
            return gr.update(), '❌ %s' % e
        ps = parts()
        pick = ep if ep in ps else (ps[0] if ps else None)
        return gr.update(choices=ps, value=pick), '✅ %s\n\n%s' % (msg, info(pick))

    with gr.Blocks(title='Finn render') as demo:
        gr.Markdown('# 🎬 Finn render')
        with gr.Row():
            part = gr.Dropdown(label='Part', choices=parts(), value=(parts() or [None])[0], interactive=True)
            q = gr.Radio(list(QUALITY), value=list(QUALITY)[0], label='Quality')
        up = gr.File(label='Upload a shots.py (for the part above) or a project folder .zip (optional)',
                     file_types=['.py', '.zip'], type='filepath')
        msg = gr.Markdown()
        with gr.Accordion('Options', open=False):
            jobs = gr.Slider(1, 3, value=2, step=1, label='Blender jobs at once')
            skip = gr.Checkbox(value=True, label='Skip shots already rendered')
            with gr.Row():
                first = gr.Textbox(label='From shot', placeholder='s001')
                last = gr.Textbox(label='To shot', placeholder='s110')
        with gr.Row():
            start_b = gr.Button('Start render', variant='primary')
            stop_b = gr.Button('Stop', variant='stop')
        status = gr.Markdown()
        video = gr.Video(label='Result')
        dl = gr.File(label='Download')
        with gr.Accordion('Log', open=False):
            logbox = gr.Textbox(lines=18, max_lines=18, show_label=False, autoscroll=True)

        def go(ep, quality, j, sk, f, l):
            if STATE['running']:
                yield 'Already running.', gr.update(), None, None; return
            if not ep:
                yield 'Pick a part first.', '', None, None; return
            for st, lg, vid in run(ep, quality, int(j), sk, (f or '').strip(), (l or '').strip()):
                yield st, lg, vid, vid

        up.upload(upload, [up, part], [part, msg])
        part.change(info, part, msg)
        start_b.click(go, [part, q, jobs, skip, first, last], [status, logbox, video, dl])
        stop_b.click(lambda: stop() or '⏹ Stopping…', None, status)
    return demo


if __name__ == '__main__':
    ui().queue().launch(share='--local' not in sys.argv, allowed_paths=[REPO])
