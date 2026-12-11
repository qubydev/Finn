"""
Swap re-rendered shots into a FINISHED cut (the user's iMovie ProRes export), frame-exact, without touching any other frame.
  python3 src/tools/patch_final.py <project>/<partN> "<finished.mov>" <out_video_only.mov> s029-s036 s169-s170 s175 ... [--res 1280x720]
Before: fix shots.py, re-render ONLY the changed shots at the finished cut's quality
  (blender -b --factory-startup -P src/tools/shot.py -- <project>/<partN> <shot> --half-fps --res 1280x720, one at a time),
  and run fit_clock.py once for the project (projects/<p>/final_clock.json predicts where each block is).
After: python3 src/tools/sound_mix.py <project> --final "<finished.mov>" --picture <out_video_only.mov> (adds the sound).
For each block (first-last shot, contiguous in shots.json):
  1. edit.py builds the block at 1280x720 (12 fps renders held 2 frames, subtitles burned in) like the original chunks
  2. the block is located in final.mov by matching against the frames it replaces (min difference over offsets)
  3. its frames are encoded to ProRes 422 (BT.709, tv range, 23.976) and spliced in by stream copy
Every frame outside the blocks stays bit-identical (checked with framemd5 at the end).
"""
import json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = sys.argv[sys.argv.index('--res') + 1] if '--res' in sys.argv else '1280x720'
args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] != '--res']
if len(args) < 4:
    raise SystemExit(__doc__)
EP = args[0]; PROJ, PART = EP.split('/')
PD = os.path.join(ROOT, 'projects', PROJ)
SRC, OUT = os.path.expanduser(args[1]), os.path.expanduser(args[2]); BLOCKS = args[3:]
assert os.path.abspath(SRC) != os.path.abspath(OUT), 'never overwrite the finished cut'
WORK = os.environ.get('PATCH_WORK') or tempfile.mkdtemp(prefix='patch_')
RATE = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate',
                                '-of', 'csv=p=0', SRC]).decode().strip()            # e.g. 24000/1001 (iMovie export)
FPS = float(RATE.split('/')[0]) / float(RATE.split('/')[1])
W, H = (int(v) for v in RES.split('x'))
shots = json.load(open(os.path.join(PD, PART, 'shots.json'))); names = [s['name'] for s in shots]
nf = [max(1, int(round((s['t1'] - s['t0']) * 24))) for s in shots]
start = np.concatenate([[0], np.cumsum(nf)])                      # 24 fps timeline frame of each shot's first frame
NV = int(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', SRC]).strip())
cp = os.path.join(PD, 'final_clock.json')
clock = json.load(open(cp)) if os.path.exists(cp) else [[0, 0.0, 0.0]]

def run(cmd): subprocess.run(cmd, check=True)
def grab(n0, count, size=(320, 180)):
    """frames n0..n0+count-1 of SRC as small grey arrays"""
    raw = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-ss', '%.6f' % (n0 / FPS), '-i', SRC, '-frames:v', str(count),
                                   '-vf', 'scale=%d:%d,format=gray' % size, '-f', 'rawvideo', '-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0]).astype(np.float32)

plan = []
for blk in BLOCKS:
    a, b = (blk.split('-') + [blk])[:2]
    ia, ib = names.index(a), names.index(b)
    tag = 'patch_%s_%s' % (a, b); mp4 = os.path.join(PD, PART, 'edit', tag + '.mp4')
    run([sys.executable, os.path.join(ROOT, 'src', 'tools', 'edit.py'), EP, '--from', a, '--to', b,
         '--half-fps', '--res', '%dx%d' % (W, H), '--out', tag])
    fdir = os.path.join(WORK, tag); os.makedirs(fdir, exist_ok=True)
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mp4, os.path.join(fdir, '%05d.png')])
    want = int(start[ib + 1] - start[ia]); got = len([f for f in os.listdir(fdir) if f.endswith('.png')])
    for k in range(got + 1, want + 1):                            # edit.py's mp4 can come out a frame short: hold the last
        Image.open(os.path.join(fdir, '%05d.png' % (k - 1))).save(os.path.join(fdir, '%05d.png' % k))
    for k in range(want + 1, got + 1): os.remove(os.path.join(fdir, '%05d.png' % k))
    # predicted position: video = script * (1 + k) + c of the chunk the block is in
    t_s = shots[ia]['t0']; kk, cc = clock[0][1], clock[0][2]
    for a0, k_, c_ in clock:
        if t_s >= a0: kk, cc = k_, c_
    guess = int(round((start[ia] / 24 * (1 + kk) + cc) * FPS))
    new = np.stack([np.asarray(Image.open(os.path.join(fdir, '%05d.png' % (i + 1))).convert('L').resize((320, 180)), np.float32) for i in range(want)])
    old = grab(max(0, guess - 12), want + 24)
    sc = [np.mean(np.abs(old[o:o + want] - new)) for o in range(0, 25)]
    best = int(np.argmin(sc)); n0 = max(0, guess - 12) + best
    print('%s: %d frames, predicted video frame %d, matched %d (diff %.1f, next best %.1f)' % (tag, want, guess, n0, sc[best], sorted(sc)[1]))
    plan.append((n0, want, fdir, tag))

plan.sort()
for (n0, want, _, _), (n1, _, _, _) in zip(plan, plan[1:]):
    assert n0 + want <= n1, 'blocks overlap'
segs = []; cur = 0
for (n0, want, fdir, tag) in plan:
    if n0 > cur:
        p = os.path.join(WORK, 'orig_%06d.mov' % cur)
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', '%.6f' % (cur / FPS), '-i', SRC, '-map', '0:v:0', '-frames:v', str(n0 - cur), '-c', 'copy', p]); segs.append(p)
    p = os.path.join(WORK, tag + '.mov')
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', RATE, '-i', os.path.join(fdir, '%05d.png'),
         '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le', '-c:v', 'prores_ks', '-profile:v', '2', '-vendor', 'apl0',
         '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', p]); segs.append(p)
    cur = n0 + want
if cur < NV:
    p = os.path.join(WORK, 'orig_%06d.mov' % cur)
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', '%.6f' % (cur / FPS), '-i', SRC, '-map', '0:v:0', '-frames:v', str(NV - cur), '-c', 'copy', p]); segs.append(p)
lst = os.path.join(WORK, 'list.txt'); open(lst, 'w').write(''.join("file '%s'\n" % s for s in segs))
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', OUT])

# ---- checks: same frame count, and every frame outside the blocks bit-identical to the original
def md5s(p):
    out = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-map', '0:v:0', '-c', 'copy', '-f', 'framemd5', '-']).decode()
    return [l.split(',')[-1].strip() for l in out.splitlines() if l and not l.startswith('#')]
A, B = md5s(SRC), md5s(OUT)
inside = set()
for (n0, want, _, _) in plan: inside |= set(range(n0, n0 + want))
diff = [i for i in range(min(len(A), len(B))) if A[i] != B[i]]
print('frames: original %d, patched %d' % (len(A), len(B)))
print('changed frames: %d (all inside the blocks: %s); unchanged outside: %d' % (len(diff), all(i in inside for i in diff), len(A) - len(inside)))
json.dump([[n0, want, tag] for (n0, want, _, tag) in plan], open(os.path.join(WORK, 'plan.json'), 'w'))
print('plan', [(tag, n0, n0 + want) for (n0, want, _, tag) in plan])
