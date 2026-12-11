"""
Fit the clock of a FINISHED cut (e.g. the user's iMovie export) against the script clock, so sound cues and patched
shots land on the right frame.
  python3 src/tools/fit_clock.py <project> "<finished.mov>"
Why: the user renders 4-minute chunks on Colab and joins them in iMovie. The export runs at 23.976 fps (0.1% slower
than our 24 fps clock) and each join trims or adds a few frames. So video_time = t + k*t + c, with its own c per chunk.
Method: the finished cut's voice is cross-correlated with audio/vo.wav in 3 s windows every 4 s; windows that match
poorly are dropped, the offsets are split where they jump, and a line is fitted per piece.
Writes projects/<p>/final_clock.json = [[from_script_t, k, c], ...] and prints the residuals (should be < ~10 ms).
"""
import json, os, subprocess, sys, tempfile
import numpy as np
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cuekit

if len(sys.argv) < 3:
    raise SystemExit(__doc__)
d = cuekit.project_dir(sys.argv[1]); SRC = os.path.expanduser(sys.argv[2])
tmp = tempfile.mkdtemp(prefix='clock_')
def mono(src, out):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-map', '0:a:0', '-af', 'pan=mono|c0=c0', '-ar', '48000',
                    '-c:a', 'pcm_f32le', out], check=True)
    return wavfile.read(out)[1].astype(np.float32)
a = mono(SRC, os.path.join(tmp, 'final.wav')); b = mono(os.path.join(d, 'audio', 'vo.wav'), os.path.join(tmp, 'vo.wav'))
def env(x): x = np.abs(x); n = len(x) // 480; return x[:n * 480].reshape(n, 480).mean(1)     # 100 Hz envelope
ea, eb = env(a), env(b)
res = []
for t in np.arange(2, len(eb) / 100 - 6, 4.0):
    i = int(t * 100); w = eb[i:i + 300]
    if w.std() < w.mean() * 0.3 + 1e-6: continue                  # silence: nothing to match
    lo = max(0, i - 400); seg = ea[lo:i + 700]
    if len(seg) < len(w) + 10: continue
    w0 = w - w.mean(); s0 = seg - seg.mean()
    c = np.correlate(s0, w0, 'valid'); j = int(c.argmax())
    nc = c[j] / (np.linalg.norm(w0) * np.sqrt(np.sum(s0[j:j + len(w)] ** 2)) + 1e-9)
    if nc > 0.85: res.append((t, (j + lo - i) / 100.0))
res = np.array(res)
if len(res) < 6:
    raise SystemExit('too few matching windows: is this the right video for this project?')
# split where the offset jumps (a join between chunks), fit a line per piece
pieces = [[res[0]]]
for r in res[1:]:
    if abs(r[1] - pieces[-1][-1][1]) > 0.04: pieces.append([r])
    else: pieces[-1].append(r)
pieces = [np.array(p) for p in pieces if len(p) >= 3]
lines = [np.polyfit(p[:, 0], p[:, 1], 1) for p in pieces]
def join_at(n_):
    """the exact join between piece n_-1 and n_: every 0.1 s, does a short window of the voice match the finished cut
    better at the old piece's offset or the new one's? The join is the split with the fewest disagreements."""
    t0, t1 = pieces[n_ - 1][-1, 0], pieces[n_][0, 0] + 3.0
    k0, c0 = lines[n_ - 1]; k1, c1 = lines[n_]
    ts, votes = [], []
    for t in np.arange(t0, t1, 0.1):
        i = int(t * 100); w = eb[i:i + 40]                    # 0.4 s of voice
        if len(w) < 40 or w.max() < 1e-4: continue
        sims = []
        for k, c in ((k0, c0), (k1, c1)):
            j = i + int(round((k * t + c) * 100)); s = ea[j:j + 40]
            sims.append(-np.mean(np.abs(s / (s.mean() + 1e-9) - w / (w.mean() + 1e-9))) if len(s) == 40 else -9)
        if abs(sims[0] - sims[1]) > 0.05:
            ts.append(t + 0.2); votes.append(1 if sims[1] > sims[0] else 0)
    if not ts:
        return (t0 + pieces[n_][0, 0]) / 2
    ts, votes = np.array(ts), np.array(votes)
    errs = [np.sum(votes[:s] == 1) + np.sum(votes[s:] == 0) for s in range(len(ts) + 1)]
    s = int(np.argmin(errs))
    if s == 0: return round(float(ts[0]), 2)
    if s == len(ts): return round(float(ts[-1]), 2)
    return round(float((ts[s - 1] + ts[s]) / 2), 2)
fits = []
for n_, p in enumerate(pieces):
    k, c = lines[n_]
    start = 0.0 if n_ == 0 else join_at(n_)
    resid = np.abs(p[:, 1] - (k * p[:, 0] + c)).max()
    fits.append([round(float(start), 3), float(k), float(c)])
    print('from script %7.1f s: video = t %+.5f*t %+.4f   (%d windows, max residual %.3f s)' % (start, k, c, len(p), resid))
json.dump(fits, open(os.path.join(d, 'final_clock.json'), 'w'), indent=1)
print('wrote', os.path.join(d, 'final_clock.json'))
