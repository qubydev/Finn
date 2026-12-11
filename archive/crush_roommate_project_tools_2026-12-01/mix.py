"""
Mix the generated music, room sound and effects (cues.py) under the voice of the Desktop cut and write a NEW video
next to it. The original file is only read; the picture is copied bit-for-bit (ProRes stream copy).
  python3 mix.py ["~/Desktop/finn with crush.mov"] [out.mov]
Music never pauses for dialogue; it ducks ~6 dB under any speech. Room sound ducks ~3 dB. Effects sit where placed.
"""
import json, os, subprocess, sys, tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import cues

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
DRY = '--dry' in sys.argv                                                          # --dry: build stems only, no video
PIC = sys.argv[sys.argv.index('--picture') + 1] if '--picture' in sys.argv else None  # --picture: a patched picture (video only) to use
ARGS = [a for i, a in enumerate(sys.argv[1:], 1) if a != '--dry' and a != '--picture' and sys.argv[i - 1] != '--picture']
SRC = os.path.expanduser(ARGS[0] if len(ARGS) > 0 else '~/Desktop/finn with crush.mov')
OUT = os.path.expanduser(ARGS[1] if len(ARGS) > 1 else os.path.splitext(SRC)[0] + ' - sound.mov')
assert os.path.abspath(OUT) != os.path.abspath(SRC), 'never overwrite the original'
WORK = os.environ.get('MIX_WORK', tempfile.gettempdir())

# ---- the video's clock: video = script + k*script + c (per 4-min chunk), fitted from the audio
FITS = json.load(open(os.path.join(HERE, 'desktop_clock.json')))
def F(t):
    k, c = FITS[0][1], FITS[0][2]
    for a0, kk, cc in FITS:
        if t >= a0: k, c = kk, cc
    return t + k * t + c

# ---- voice (one channel: the two channels are identical; summing them would add 6 dB)
vo_path = os.path.join(WORK, 'mix_voice_f32.wav')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', SRC, '-map', '0:a:0', '-af', 'pan=mono|c0=c0',
                '-ar', str(SR), '-c:a', 'pcm_f32le', vo_path], check=True)
_, vo = wavfile.read(vo_path); vo = vo.astype(np.float32); N = len(vo)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=-1)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=-1)
def mavg(x, n):
    c = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)]); h = n // 2
    i = np.clip(np.arange(len(x)) + h, 0, len(x)); j = np.clip(np.arange(len(x)) - h, 0, len(x))
    return ((c[i] - c[j]) / n).astype(np.float32)
env = np.sqrt(np.maximum(mavg(vo ** 2, int(0.05 * SR)), 0))
speech = (env > 0.006).astype(np.float32)
VO_RMS = float(np.sqrt(np.mean(vo[speech > 0] ** 2)))
duck = np.clip(mavg(speech, int(0.30 * SR)) * 1.8, 0, 1)        # 0 = gap, 1 = someone is speaking

def load(path):
    sr, x = wavfile.read(path)
    x = x.astype(np.float32) / (32768.0 if x.dtype == np.int16 else 2147483648.0 if x.dtype == np.int32 else 1.0)
    if x.ndim == 1: x = np.stack([x, x])
    else: x = x.T
    if sr != SR: raise SystemExit('expected 48 kHz: ' + path)
    return x
def loudness(x):                                              # level of the part that is actually playing (above 150 Hz)
    m = hp(x.mean(0), 150); n = int(0.4 * SR); k = max(1, len(m) // n)
    w = np.sqrt((m[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9 if len(m) >= n else np.array([np.sqrt(np.mean(m ** 2)) + 1e-9])
    w = w[w > w.max() * 0.1]
    return float(np.sqrt(np.mean(w ** 2)))
def music_level(x):                                          # the typical level of a music cue (median), not its loudest swell
    m = hp(x.mean(0), 150); n = int(0.4 * SR); k = max(1, len(m) // n)
    w = np.sqrt((m[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9
    return float(np.median(w[w > w.max() * 0.05]))
MUSIC_TRIM = 3.0                                              # dB, all music
def to_db(x, db, music=False):
    want = 10 ** ((db + (MUSIC_TRIM if music else 0)) / 20) * VO_RMS
    g = want / (music_level(x) if music else loudness(x))                                   # level judged above 150 Hz (what small speakers play)...
    full = float(np.sqrt(np.mean(x ** 2))) + 1e-9
    return x * min(g, 2.0 * want / full)                     # ...but never let low hum end up more than 6 dB over target
def fade(x, fin, fout):
    n = x.shape[1]; a = min(n, int(fin * SR)); b = min(n, int(fout * SR))
    if a > 1: x[:, :a] *= np.linspace(0, 1, a)
    if b > 1: x[:, n - b:] *= np.linspace(1, 0, b)
    return x
def pan(x, p):
    return np.stack([x[0] * np.sqrt(0.5 * (1 - p)) * np.sqrt(2), x[1] * np.sqrt(0.5 * (1 + p)) * np.sqrt(2)])
def add(buf, t_video, x):
    i = int(round(t_video * SR))
    if i >= N or i + x.shape[1] <= 0: return
    a, b = max(0, i), min(N, i + x.shape[1]); buf[:, a:b] += x[:, a - i:b - i]
def looped(x, n, xf=0.8):
    """repeat x to n samples with crossfades"""
    k = int(xf * SR); out = x.copy()
    while out.shape[1] < n:
        r = np.linspace(0, 1, k); out[:, -k:] = out[:, -k:] * (1 - r) + x[:, :k] * r
        out = np.concatenate([out, x[:, k:]], 1)
    return out[:, :n]

MUS = np.zeros((2, N), np.float32); BED = np.zeros((2, N), np.float32); FX = np.zeros((2, N), np.float32)

# ---- music: one cue per scene, trimmed to the scene on the video clock
DIPS = {   # extra dips inside a cue: (script t0, t1, dB)
    'm02_flashback': [(35.55, 37.1, -8), (40.0, 51.8, 'ease-6')],
    'm09_morning': [(L, R, -8) for L, R in [(cues.L("Rosie's head is resting") - 0.3, cues.LE("Rosie's head is resting") + 0.2)]],
    'm26_party': [(cues.L('Then she turns toward you, wraps') - 0.5, cues.Wd('Jace walks away', 'Jace') + 0.8, -10)],
}
for (mid, t0, t1, prompt, db, fin, fout, hard) in cues.MUSIC:
    p = os.path.join(HERE, 'music', mid + '.wav')
    if not os.path.exists(p): print('missing music', mid); continue
    x = load(p); a, b = F(t0), F(t1)
    n = int((b - a + (0 if hard else fout)) * SR); x = x[:, :n] if x.shape[1] >= n else looped(x, n)
    x = hp(x, 40)
    if mid == 'm26_party':                                   # heard in the room: a little duller and roomier
        x = lp(x, 5000) * 0.85 + 0.15 * lp(x, 1200)
    x = to_db(x, db, music=True)
    x = fade(x, fin, 0.03 if hard else fout)
    tl = a + np.arange(x.shape[1]) / SR; g = np.ones(x.shape[1], np.float32)
    for (s0, s1, d) in DIPS.get(mid, []):
        if d == 'ease-6':
            g *= np.interp(tl, [F(s0), F(s1)], [1.0, 10 ** (-6 / 20)])
        else:
            lo = 10 ** (d / 20); g *= np.interp(tl, [F(s0) - 0.3, F(s0), F(s1), F(s1) + 0.4], [1, lo, lo, 1])
    add(MUS, a, x * g)

# ---- room sound
for bed in cues.BEDS:
    sid, t0, t1, db = bed[:4]; fd = bed[4] if len(bed) > 4 else None      # fd: short fades for cut-synced room sound
    p = os.path.join(HERE, 'sfx', sid + '.wav')
    if not os.path.exists(p): print('missing bed', sid); continue
    x = load(p); a, b = F(t0), F(t1); n = int((b - a + (0 if fd else 0.6)) * SR)
    x = looped(x, n); x = fade(to_db(x, db), fd or 0.6, fd or 0.8); add(BED, a, x)

# ---- effects
SOFTEN = {'cereal_eat': 5000, 'spoon_clink': 7000}     # low-pass (Hz): take the harsh top off
for hit in cues.HITS:
    sid, t, db, pn = hit[:4]; mx = hit[4] if len(hit) > 4 else None       # mx: cut the sound after this many seconds
    p = os.path.join(HERE, 'sfx', sid + '.wav')
    if not os.path.exists(p): print('missing fx', sid); continue
    x = load(p)
    if sid in SOFTEN: x = lp(x, SOFTEN[sid])
    x = to_db(x, db)
    if mx: x = x[:, :int(mx * SR)]
    x = fade(x, 0.004, 0.15 if mx else 0.03); add(FX, F(t), pan(x, pn))

# ---- gentle compressor on the music: swells top out around -9 dB under the voice level
_e = np.sqrt(np.maximum(mavg(hp(MUS.mean(0), 150) ** 2, int(0.2 * SR)), 0)) + 1e-9
_thr = 10 ** (-9 / 20) * VO_RMS
_g = np.where(_e > _thr, (_e / _thr) ** (-2 / 3), 1.0).astype(np.float32)        # 3:1 above the threshold
MUS *= mavg(_g, int(0.1 * SR))

# ---- mix
MUS *= 1 - 0.50 * duck            # ~ -6 dB under speech, back up in the gaps
BED *= 1 - 0.30 * duck            # ~ -3 dB
mix = np.stack([vo, vo]) + MUS + BED + FX
pk = float(np.abs(mix).max()); lim = 0.94
if pk > lim:                     # soft-limit only the rare peaks above -0.5 dBFS
    over = np.abs(mix) > lim * 0.9
    mix[over] = np.sign(mix[over]) * (lim * 0.9 + (lim * 0.1) * np.tanh((np.abs(mix[over]) - lim * 0.9) / (lim * 0.1)))
mix_path = os.path.join(WORK, 'mix_full_f32.wav')
wavfile.write(mix_path, SR, mix.T.astype(np.float32))
for nm, s in (('music', MUS), ('room', BED), ('fx', FX)):
    wavfile.write(os.path.join(WORK, 'stem_%s.wav' % nm), SR, s.T.astype(np.float32))
print('voice rms %.4f | peak before limit %.3f | stems in %s' % (VO_RMS, pk, WORK))

# ---- new video: picture copied bit-for-bit, new 24-bit PCM audio
if DRY: raise SystemExit('dry run: no video written')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.expanduser(PIC) if PIC else SRC, '-i', mix_path, '-i', SRC,
                '-map', '0:v:0', '-map', '1:a', '-c:v', 'copy', '-c:a', 'pcm_s24le', '-map_metadata', '2', OUT], check=True)
print('wrote', OUT)
