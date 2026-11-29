"""
Build the shared sound effects in assets/sfx/ (generated, so every video gets the same sounds).
  python3 src/tools/make_sfx.py
In a script: a paragraph '[SFX: alarm_beep]' plays assets/sfx/alarm_beep.wav there (voice.py stitches it into vo.wav).
  alarm_beep : one digital alarm-clock beep (0.24 s, ~2 kHz)
  rewind     : VHS rewind: button clunk, tape whirr speeding up with squeaky chirps, stop clunk (1.3 s; the user wanted it short); edit.py plays the footage backwards over it (shot fx 'rewind')
To add one: write a function below that returns samples (floats -1..1 at 48 kHz) and add it to SFX.
"""
import math, os, struct, wave
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = 48000

def alarm_beep(dur=0.24, f=1980.0, peak=0.30):
    n = int(SR * dur); out = []
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.006, (dur - t) / 0.012)               # quick attack / release, no clicks
        s = math.sin(2 * math.pi * f * t) + 0.35 * math.sin(2 * math.pi * 3 * f * t) + 0.15 * math.sin(2 * math.pi * 5 * f * t)
        out.append(peak * env * s / 1.5)
    return out

def rewind(dur=1.3, peak=0.42):
    import random
    rnd = random.Random(7)
    n = int(SR * dur); out = [0.0] * n
    def clunk(at, gain):
        for i in range(int(SR * 0.06)):
            t = i / SR; k = int(SR * at) + i
            if 0 <= k < n:
                out[k] += gain * math.exp(-t / 0.012) * (0.6 * rnd.uniform(-1, 1) + math.sin(2 * math.pi * 95 * t))
    clunk(0.0, 0.9)
    lp = 0.0; ph = 0.0; ph2 = 0.0
    a, b = 0.05, dur - 0.08
    for i in range(int(SR * a), int(SR * b)):
        t = i / SR; u = (t - a) / (b - a)
        env = min(1.0, (t - a) / 0.15, (b - t) / 0.05)
        f = 180 * (14 ** (u ** 0.8))                          # whirr pitch: 180 Hz -> ~2.5 kHz as the tape speeds up
        ph += 2 * math.pi * f / SR; ph2 += 2 * math.pi * f * 1.51 / SR
        flutter = 0.65 + 0.35 * math.sin(2 * math.pi * (9 + 30 * u) * t)
        lp += 0.18 * (rnd.uniform(-1, 1) - lp)                # hiss
        chirp = 0.0
        if math.sin(2 * math.pi * (3 + 9 * u) * t) > 0.93:     # little squeaky voices zipping past
            chirp = 0.5 * math.sin(ph2 * 1.8)
        saw = (ph / math.pi) % 2 - 1
        out[i] += env * flutter * (0.32 * saw + 0.28 * math.sin(ph2) + 0.45 * lp + chirp)
    clunk(b + 0.01, 1.0)
    m = max(abs(v) for v in out)
    return [peak * v / m for v in out]

SFX = {'alarm_beep': alarm_beep, 'rewind': rewind}
d = os.path.join(ROOT, 'assets', 'sfx'); os.makedirs(d, exist_ok=True)
for name, fn in SFX.items():
    x = fn()
    w = wave.open(os.path.join(d, name + '.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v)) * 32767)) for v in x)); w.close()
    print('wrote assets/sfx/%s.wav (%.2f s)' % (name, len(x) / SR))
