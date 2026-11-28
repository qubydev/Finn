"""
Gradio render app for Google Colab, run from a clone of this repo (also runs locally with --local for testing).
  git clone https://github.com/qubydev/Finn.git && python Finn/src/tools/colab_setup.py && python Finn/src/tools/colab_app.py
Pick a part and a quality, press Start: regenerates shots.json, renders every shot, cuts the video with voice-over +
subtitles, shows it for download. "Pull latest" runs git pull, so edits pushed from the PC show up without a restart.
Env: BLENDER (default /content/blender/blender), FINN_BLENDER_ARGS (extra Blender args; default from
     /content/blender_args.txt written by colab_setup.py), FINN_DRIVE (default /content/drive/MyDrive/finn_renders).
"""
import glob, json, os, shlex, shutil, subprocess, sys, threading, time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLENDER = os.environ.get('BLENDER', '/content/blender/blender')
_argsf = '/content/blender_args.txt'
BARGS = shlex.split(os.environ.get('FINN_BLENDER_ARGS') or (open(_argsf).read() if os.path.exists(_argsf) else ''))
DRIVE = os.environ.get('FINN_DRIVE', '/content/drive/MyDrive/finn_renders')
FPS = 24
QUALITY = {                      # label -> (shot.py / edit.py flag, render folder suffix, video name)
    'Draft 360p (fastest, 12 fps look)': ('--draft', '_draft', 'draft'),
    'Preview 540p': ('--preview', '_preview', 'preview'),
    'Final 1080p (24 fps)': ('', '', 'final'),
}
STATE = {'stop': False, 'procs': [], 'running': False}
LOCK = threading.Lock()


# ---------------------------------------------------------------- backend (no gradio) ------------------------
def drive_ok():
    return os.path.isdir(os.path.dirname(DRIVE))


def git_pull():
    r = subprocess.run(['git', '-C', REPO, 'pull', '--ff-only'], capture_output=True, text=True)
    return (r.stdout + r.stderr).strip() or 'ok'


def parts():
    out = []
    for f in sorted(glob.glob(os.path.join(REPO, 'projects', '*', 'part*', 'shots.py'))):
        rel = os.path.relpath(os.path.dirname(f), os.path.join(REPO, 'projects')).replace(os.sep, '/')
        if not rel.startswith('_'):
            out.append(rel)
    return out


def make_shots(ep):
    """shots.json is generated (not in git): run the part's shots.py"""
    r = subprocess.run([sys.executable, os.path.join(REPO, 'projects', ep, 'shots.py')], capture_output=True, text=True, cwd=REPO)
    if r.returncode:
        raise RuntimeError('shots.py failed:\n' + (r.stdout + r.stderr)[-1500:])
    return json.load(open(os.path.join(REPO, 'projects', ep, 'shots.json'), encoding='utf-8'))


def nframes(s):
    return max(1, int(round((s['t1'] - s['t0']) * FPS)))


def expected(s, draft):
    nf = nframes(s)
    return (nf + 1) // 2 if draft else nf


def render_dir(ep):
    return os.path.join(REPO, 'projects', ep, 'renders')


def use_drive_renders(ep, on):
    """on: projects/<ep>/renders becomes a link to Drive, so frames survive a disconnect / new session"""
    rd = render_dir(ep)
    if on and drive_ok():
        target = os.path.join(DRIVE, ep, 'renders'); os.makedirs(target, exist_ok=True)
        if os.path.islink(rd) and os.readlink(rd) == target:
            return 'renders → Google Drive'
        if os.path.isdir(rd) and not os.path.islink(rd):
            for x in os.listdir(rd):                           # keep anything rendered locally this session
                if not os.path.exists(os.path.join(target, x)):
                    shutil.move(os.path.join(rd, x), target)
            shutil.rmtree(rd, ignore_errors=True)
        elif os.path.islink(rd):
            os.unlink(rd)
        os.symlink(target, rd)
        return 'renders → Google Drive'
    if os.path.islink(rd):
        os.unlink(rd)
    os.makedirs(rd, exist_ok=True)
    return 'renders on this machine only' + ('' if on is False else ' (Drive not mounted)')


def rendered(ep, s, suf):
    d = os.path.join(render_dir(ep), s['name'] + suf)
    return len(glob.glob(os.path.join(d, '*.png'))) if os.path.isdir(d) else 0


def missing_textures(shots):
    """ask Blender which images the part's sets / characters can't find (catches missing Poly Haven downloads)"""
    sets = sorted({s.get('set', 'apartment') for s in shots})
    models = sorted({c['model'] for s in shots for c in s.get('chars', [])})
    blends = [os.path.join(REPO, 'sets', x, x + '.blend') for x in sets] + \
             [os.path.join(REPO, 'characters', m, m + '.blend') for m in models]
    expr = ("import bpy,os\n"
            "for i in bpy.data.images:\n"
            "    if i.filepath and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath)): print('MISSING', i.filepath)\n")
    miss = []
    for b in blends:
        if os.path.exists(b):
            o = subprocess.run([BLENDER] + BARGS + ['-b', b, '--python-expr', expr], capture_output=True, text=True,
                               encoding='utf-8', errors='replace').stdout
            miss += ['%s: %s' % (os.path.basename(b), l[8:]) for l in o.splitlines() if l.startswith('MISSING ')]
        else:
            miss.append('%s (file not in repo)' % os.path.relpath(b, REPO))
    return miss


def bar(p, w=30):
    n = int(round(p * w))
    return '`' + '█' * n + '░' * (w - n) + '`  **%.1f%%**' % (100 * p)


def hms(sec):
    sec = int(max(0, sec)); return '%dh%02dm%02ds' % (sec // 3600, sec % 3600 // 60, sec % 60) if sec >= 3600 else '%dm%02ds' % (sec // 60, sec % 60)


def run(ep, quality, jobs=1, skip_done=True, first='', last='', drive_renders=True):
    """generator -> (status markdown, log text, video path or None). Renders the shots, then cuts the video."""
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
    L(use_drive_renders(ep, drive_renders))
    names = [s['name'] for s in shots]
    a = names.index(first) if first in names else 0
    b = names.index(last) if last in names else len(names) - 1
    shots = shots[a:b + 1]
    total = sum(expected(s, draft) for s in shots)
    rd = render_dir(ep)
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
    running = {}                                   # shot name -> (proc, spec, logfile)
    L('rendering %d shots of %s at %s, %d at a time (%d frames to render)' % (len(pending), ep, quality, jobs, total - base))
    try:
        while pending or running:
            if STATE['stop']:
                for p, _, _ in running.values():
                    p.kill()
                yield '⏹ Stopped. Finished shots are kept: press Start again to continue.', L('stopped by user'), None
                return
            while pending and len(running) < jobs:
                s = pending.pop(0)
                lf = os.path.join(rd, s['name'] + suf + '.log')
                cmd = [BLENDER] + BARGS + ['-b', '--factory-startup', '-P', os.path.join(REPO, 'src', 'tools', 'shot.py'),
                                           '--', ep, s['name']] + ([flag] if flag else [])
                p = subprocess.Popen(cmd, cwd=REPO, stdout=open(lf, 'w', encoding='utf-8'), stderr=subprocess.STDOUT)
                running[s['name']] = (p, s, lf)
                STATE['procs'] = [x[0] for x in running.values()]
                L('started %s (%d frames)' % (s['name'], expected(s, draft)))
            for n, (p, s, lf) in list(running.items()):
                if p.poll() is not None:
                    del running[n]
                    got = rendered(ep, s, suf)
                    if p.returncode == 0 and got >= expected(s, draft):
                        L('%s done (%d frames)' % (n, got))
                    else:
                        failed.append(n)
                        tail = open(lf, encoding='utf-8', errors='replace').read().splitlines()[-12:]
                        L('%s FAILED (exit %s, %d/%d frames). Log tail:\n    %s' % (n, p.returncode, got, expected(s, draft), '\n    '.join(tail)))
            done = sum(rendered(ep, s, suf) for s in shots)
            el = time.time() - t0
            new = done - base
            eta = (total - done) * el / new if new > 0 else 0
            status = ('### Rendering %s, %s\n%s\n\n%d / %d frames · %d shots left · running: %s · elapsed %s · ETA %s%s'
                      % (ep, quality, bar(done / max(1, total)), done, total, len(pending) + len(running),
                         ', '.join(running) or '-', hms(el), hms(eta) if new else 'measuring…',
                         ('\n\n⚠️ failed: ' + ', '.join(failed)) if failed else ''))
            yield status, '\n'.join(log[-400:]), None
            time.sleep(2)
    finally:
        for p, _, _ in running.values():
            if p.poll() is None:
                p.kill()
        STATE['running'] = False
    if failed:
        L('%d shot(s) failed: %s. They are black in the video; fix and press Start again (finished shots are skipped).' % (len(failed), ', '.join(failed)))

    # ---- cut: frames + voice-over + subtitles -> mp4
    out_name = '%s_%s' % (ep.replace('/', '_'), vname) + ('' if (a == 0 and b == len(names) - 1) else '_%s-%s' % (shots[0]['name'], shots[-1]['name']))
    cmd = [sys.executable, os.path.join(REPO, 'src', 'tools', 'edit.py'), ep, '--out', out_name,
           '--from', shots[0]['name'], '--to', shots[-1]['name']] + ([flag] if flag else [])
    L('cutting the video: ' + out_name + '.mp4')
    prog = os.path.join(rd, 'progress.txt')
    if os.path.exists(prog):
        os.remove(prog)                            # drop the renderer's last line so the cut's progress starts clean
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
        tail = open(lf, encoding='utf-8', errors='replace').read()[-2000:]
        yield '❌ The cut failed (see log).', L('edit.py failed:\n' + tail), None; return
    L('video ready: %s (%.1f MB)' % (out, os.path.getsize(out) / 1e6))
    if drive_ok():
        dd = os.path.join(DRIVE, ep); os.makedirs(dd, exist_ok=True)
        shutil.copy2(out, dd)
        L('copied to Google Drive: ' + os.path.join(dd, os.path.basename(out)))
    yield ('### ✅ Done in %s\n%s%s' % (hms(time.time() - t0), os.path.basename(out),
                                       ('\n\n⚠️ failed shots (black in the video): ' + ', '.join(failed)) if failed else '')), '\n'.join(log[-400:]), out


def stop():
    STATE['stop'] = True
    for p in STATE['procs']:
        try:
            p.kill()
        except Exception:
            pass


# ---------------------------------------------------------------- UI -----------------------------------------
def ui():
    import gradio as gr

    def info(ep):
        if not ep:
            return 'No parts with a shots.py found.'
        try:
            sh = make_shots(ep)
        except Exception as e:
            return '❌ %s' % e
        if not sh:
            return '`%s` has no shots yet (its shots.py is empty).' % ep
        miss = missing_textures(sh)
        return '\n\n'.join(['`%s`: %d shots, %s of video.' % (ep, len(sh), hms(sh[-1]['t1'] - sh[0]['t0'])),
                            '✅ all textures and models found.' if not miss else
                            '⚠️ %d missing (re-run colab_setup.py):\n```\n%s\n```' % (len(miss), '\n'.join(miss[:20])),
                            '💾 Google Drive mounted: renders and videos are kept there.' if drive_ok() else
                            'Google Drive not mounted: renders are lost when the session ends (download the video).'])

    def refresh(pull, cur):
        msg = ('**git pull:** `%s`\n\n' % git_pull().splitlines()[-1]) if pull else ''
        ps = parts()
        pick = cur if cur in ps else (ps[0] if ps else None)
        return gr.update(choices=ps, value=pick), msg + info(pick)

    with gr.Blocks(title='Finn render') as demo:
        gr.Markdown('# 🎬 Finn render\nRenders straight from the repo. Push your changes from the PC, press **Pull latest**, then **Start**.')
        with gr.Row():
            part = gr.Dropdown(label='Part', choices=parts(), interactive=True)
            q = gr.Radio(list(QUALITY), value=list(QUALITY)[0], label='Quality')
        with gr.Row():
            pull_b = gr.Button('Pull latest from GitHub')
        msg = gr.Markdown()
        with gr.Accordion('Options', open=False):
            jobs = gr.Slider(1, 3, value=2, step=1, label='Blender jobs at once (2 overlaps loading with rendering)')
            skip = gr.Checkbox(value=True, label='Skip shots that are already rendered (resume)')
            drv = gr.Checkbox(value=True, label='Keep renders on Google Drive (resume in a new session; needs Drive mounted)')
            with gr.Row():
                first = gr.Textbox(label='From shot (optional)', placeholder='s001')
                last = gr.Textbox(label='To shot (optional)', placeholder='s110')
        with gr.Row():
            start_b = gr.Button('Start render', variant='primary')
            stop_b = gr.Button('Stop', variant='stop')
        status = gr.Markdown()
        video = gr.Video(label='Result')
        dl = gr.File(label='Download')
        with gr.Accordion('Log', open=False):
            logbox = gr.Textbox(lines=18, max_lines=18, show_label=False, autoscroll=True)

        def go(ep, quality, j, sk, dr, f, l):
            if STATE['running']:
                yield 'Already running.', gr.update(), None, None; return
            if not ep:
                yield 'Pick a part first.', '', None, None; return
            for st, lg, vid in run(ep, quality, int(j), sk, (f or '').strip(), (l or '').strip(), dr):
                yield st, lg, vid, vid

        demo.load(lambda cur: refresh(False, cur), part, [part, msg])
        pull_b.click(lambda cur: refresh(True, cur), part, [part, msg])
        part.change(info, part, msg)
        start_b.click(go, [part, q, jobs, skip, drv, first, last], [status, logbox, video, dl])
        stop_b.click(lambda: stop() or '⏹ Stopping…', None, status)
    return demo


if __name__ == '__main__':
    ui().queue().launch(share='--local' not in sys.argv, allowed_paths=[REPO, os.path.dirname(DRIVE)])
