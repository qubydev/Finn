"""
Check every generated sound a project uses before mixing (ElevenLabs sometimes returns near-silence or rumble).
  python3 src/tools/sound_check.py <project>
Per file: length, peak, level, share of time active, spectral centroid, noisiness, and "loudest vs quiet part"
(events stand out when > ~15 dB). Flags: VERY QUIET, CLIPPED, mostly silent, noise-like, wrong length.
Noise-like is normal for rain / sizzle / paper / crunch. A VERY QUIET file with a low "loudest vs quiet" is a bad take:
move it to assets/sound_library/_rejected/, write a clearer prompt ('close and clear: ...') and run sound_gen.py with
--influence 0.65. If it still fails, drop that effect rather than use a bad one.
"""
import os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import welch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cuekit

if len(sys.argv) < 2:
    raise SystemExit(__doc__)
d, cues = cuekit.load_project(sys.argv[1])
idx = cuekit.library_index()
files = [('sfx', s, cuekit.sound_path(s)) for s in dict.fromkeys([b[0] for b in cues.BEDS] + [h[0] for h in cues.HITS])]
files += [('music', m[0], cuekit.music_path(d, m[0])) for m in cues.MUSIC]
nflag = 0
for kind, name, p in files:
    if not os.path.exists(p):
        print('%-5s %-18s MISSING (run sound_gen.py)' % (kind, name)); nflag += 1; continue
    sr, x = wavfile.read(p); x = x.astype(np.float32) / (32768.0 if x.dtype == np.int16 else 1.0)
    m = x.mean(1) if x.ndim > 1 else x
    dur = len(m) / sr; pk = np.abs(m).max() + 1e-9; rms = np.sqrt(np.mean(m ** 2)) + 1e-9
    n = int(0.05 * sr); k = max(1, len(m) // n); w = np.sqrt((m[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9
    active = np.mean(w > w.max() * 0.05); contrast = 20 * np.log10(w.max() / np.percentile(w, 20))
    f, P = welch(m, sr, nperseg=4096); P = P + 1e-20; band = (f > 100) & (f < 12000)
    cen = float(np.sum(f * P) / np.sum(P)); flat = float(np.exp(np.mean(np.log(P[band]))) / np.mean(P[band]))
    want = (cues.SOUNDS.get(name) or (idx.get(name, {}).get('prompt'), idx.get(name, {}).get('seconds'), None))[1] if kind == 'sfx' else None
    flags = []
    loop = cues.SOUNDS.get(name, (None, None, idx.get(name, {}).get('loop')))[2] if kind == 'sfx' else False
    if pk < 0.02:
        if loop: flags.append('quiet room tone (ok)')              # steady beds are quiet by nature; the mix levels them
        elif contrast > 20: flags.append('quiet but clean (ok)')   # clear events over a clean floor: the mix lifts it fine
        else: flags.append('VERY QUIET')
    if (np.abs(m) > 0.995).sum() > 50: flags.append('CLIPPED')
    if kind == 'sfx' and active < 0.15 and (want or 0) > 3: flags.append('mostly silent')
    if flat > 0.5: flags.append('noise-like')
    if want and abs(dur - want) > max(0.6, want * 0.35): flags.append('length %.1f vs %.1f' % (dur, want))
    nflag += bool([f_ for f_ in flags if f_ != 'noise-like' and '(ok)' not in f_])
    print('%-5s %-18s %6.1fs  peak %6.1f  rms %6.1f  active %3.0f%%  loud/quiet %4.1f dB  centroid %5.0f Hz  flat %.2f  %s' % (
        kind, name, dur, 20 * np.log10(pk), 20 * np.log10(rms), 100 * active, contrast, cen, flat, ' '.join(flags)))
print('files: %d, needing a look: %d' % (len(files), nflag))
