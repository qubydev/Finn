"""
Render shots one after another at low priority (keeps the machine usable).
  python src/tools/render_queue.py <project>/<partN> [--draft] [--res WxH] [--seconds N] [s001 s002 ...]
  (no shot names = every shot in shots.json)
  --draft = 640x360 fast review render, every other frame (12 fps look; edit.py holds each frame twice)
            (frames in projects/<project>/<partN>/renders/<shot>_draft)
  --res WxH   = any output size, e.g. 256x144 (own folders <shot>[_draft]_WxH, so other renders are kept)
  --seconds N = only the shots that start within the first N seconds of the part
At the end it prints the edit.py command that cuts exactly these frames into a video.
Progress:  python src/tools/watch.py <project>/<partN>
"""
import json, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sysutil import ROOT, blender_cmd, run_low, shot_frames

os.chdir(ROOT)
args = sys.argv[1:]
EP = args.pop(0)
def opt(name):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
DRAFT = '--draft' in args
if DRAFT:
    args.remove('--draft')
RES, SECONDS = opt('--res'), opt('--seconds')
SUF = ('_draft' if DRAFT else '') + ('_' + RES if RES else '')
P = os.path.join('projects', EP)
R = os.path.join(P, 'renders'); os.makedirs(R, exist_ok=True)
spec = {s['name']: s for s in json.load(open(os.path.join(P, 'shots.json'), encoding='utf-8'))}
shots = args or list(spec)
if SECONDS:
    lim = spec[shots[0]]['t0'] + float(SECONDS)
    shots = [s for s in shots if spec[s]['t0'] < lim]
for s in shots:
    if s not in spec:
        raise SystemExit('no shot %s in %s/shots.json' % (s, P))
total = sum(shot_frames(spec[s]) for s in shots)
PROG, LOG = os.path.join(R, 'progress.txt'), os.path.join(R, 'progress_log.txt')
def prog(txt, log=False):
    open(PROG, 'w', encoding='utf-8').write(txt + '\n')
    if log:
        open(LOG, 'a', encoding='utf-8').write(txt + '\n')
    print(txt, flush=True)

env = dict(os.environ, PROG_TOTAL=str(total), PROG_START=str(int(time.time())), PROG_LABEL=EP + SUF)
done_f = 0
for s in shots:
    shutil.rmtree(os.path.join(R, s + SUF), ignore_errors=True)
    prog('loading %s (frames done so far: %d / %d) ...' % (s, done_f, total))
    env['PROG_DONE'] = str(done_f)
    cmd = blender_cmd('-P', 'src/tools/shot.py', '--', EP, s) + (['--draft'] if DRAFT else []) + (['--res', RES] if RES else [])
    code = run_low(cmd, log=os.path.join(R, s + SUF + '.log'), env=env)
    done_f += shot_frames(spec[s])
    status = 'done' if code == 0 else 'FAILED (exit %d, see %s%s.log)' % (code, s, SUF)
    prog('%s %s | %d / %d frames (%d%%)' % (s, status, done_f, total, done_f * 100 // total), log=True)
prog('ALL DONE %d / %d frames' % (done_f, total), log=True)
print('\nCut it into a video:\n  python src/tools/edit.py %s%s%s --from %s --to %s --out %s' % (
    EP, ' --draft' if DRAFT else '', ' --res ' + RES if RES else '', shots[0], shots[-1],
    'test' + ('_' + RES if RES else '') + ('_%ss' % SECONDS if SECONDS else '')))
