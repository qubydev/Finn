"""
Build the shared sound effects in assets/sfx/ (generated, so every video gets the same sounds).
  python3 src/tools/make_sfx.py
In a script: a paragraph '[SFX: alarm_beep]' plays assets/sfx/alarm_beep.wav there (voice.py stitches it into vo.wav).
  alarm_beep : one digital alarm-clock beep (0.24 s, ~2 kHz)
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

SFX = {'alarm_beep': alarm_beep}
d = os.path.join(ROOT, 'assets', 'sfx'); os.makedirs(d, exist_ok=True)
for name, fn in SFX.items():
    x = fn()
    w = wave.open(os.path.join(d, name + '.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v)) * 32767)) for v in x)); w.close()
    print('wrote assets/sfx/%s.wav (%.2f s)' % (name, len(x) / SR))
