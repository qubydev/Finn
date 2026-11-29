"""
Shot list for ONE PART -> shots.json.   Run:  python3 projects/<project>/partN/shots.py
Each shot = one camera setup between two times (seconds) of the project's audio/timeline.json (times are
for the whole voice-over; this part covers parts.json t0..t1). Name shots s001, s002, ... within the part.
Field reference: top of src/tools/shot.py.  Examples: projects/crush_roommate/part1/shots.py
"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))

# ---- timing helpers: shots are tied to SCRIPT LINES / WORDS, not seconds, so they follow any new voice-over
TL = json.load(open(os.path.join(os.path.dirname(D), 'audio', 'timeline.json')))
def C(i):
    """cut point just before line i (middle of the pause before it); C(len) = end of audio"""
    if i <= 0: return 0.0
    if i >= len(TL): return TL[-1]['end'] + 0.6
    return round((TL[i - 1]['end'] + TL[i]['start']) / 2, 3)
def W(i, k):
    """just before word k of line i"""
    return round(TL[i]['words'][k][1] - 0.04, 3)
def END(i):
    return TL[i]['end']

# recurring characters: model = folder name in characters/. props = outfit sliders (see GUIDE.md)
FINN = dict(id='finn', model='blonde_boy', pos=[0, 0, 0], rz=0, props={})
ROSIE = dict(id='rosie', model='girl_lead', pos=[1, 0, 0], rz=0, props={})

def ch(base, **kw):
    d = dict(base); d.update(kw); return d

S = []
TRACE = []          # [source line, empty?] per shot() call (src/tools/retime_shots.py uses it)
def shot(name, t0, t1, cam, chars=(), set='apartment', light='day', **kw):
    import inspect
    line = next((f.lineno for f in inspect.stack() if f.function == '<module>' and f.filename.endswith('shots.py')), 0)
    empty = t1 - t0 < 0.05            # all its lines were cut from the script
    TRACE.append([line, empty])
    if empty:
        return
    s = dict(name=name, set=set, light=light, t0=t0, t1=t1, cam=cam, chars=list(chars)); s.update(kw); S.append(s)

# Times: C(i) = cut before script line i, W(i, k) = before word k of line i (see audio/timeline.json ids)
# shot('s001', C(0), W(0, 7), dict(on='rosie', frame='MCU', az=15, lens=40, fstop=2.0, focus='rosie'),
#      [ch(ROSIE, pose='idle', expr='smile', look='cam', speaks='R')])

S.sort(key=lambda s: s['t0'])
for k, s in enumerate(S, 1):          # names follow time order: s001, s002, ...
    s['name'] = 's%03d' % k
if os.environ.get('SHOTS_TRACE'):
    json.dump(TRACE, open(os.path.join(D, 'shots_trace.json'), 'w'))
json.dump(S, open(os.path.join(D, 'shots.json'), 'w'), indent=1)
print(len(S), 'shots')
