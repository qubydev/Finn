"""
Split a project's voice-over into parts of about 4 minutes, cut at natural places, and create a folder per part.
  python src/tools/parts.py <project> [--target 240] [--min 180] [--max 300]
Cut quality: scene break ('***' in the script) > paragraph end > sentence end, plus a longer pause scores higher.
Never cuts inside a line, and prefers not to cut in the middle of a dialogue exchange.
Output: projects/<project>/parts.json  [{part, t0, t1, first_line, last_line}]
        projects/<project>/partN/ (shots.py stub from projects/_template, renders/, edit/) if missing
"""
import json, os, re, shutil, sys
TRANSITIONS = (r"^(that night|the next (morning|day|night)|later|later that|meanwhile|the following|"
               r"a (few|couple of) (minutes|hours|days|weeks) later|\w+ (minutes|hours|days) later|last night|"
               r"that (morning|evening|afternoon)|on (monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
               r"okay, let's go back|one (week|month) later)")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/tools')
from scriptparse import project_dir

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pd = project_dir(ROOT, sys.argv[1])
arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
TARGET, MIN, MAX = arg('--target', 240), arg('--min', 180), arg('--max', 300)
tl = json.load(open(os.path.join(pd, 'audio', 'timeline.json'), encoding='utf-8'))
total = tl[-1]['end']

def score(i):
    """quality of cutting after line i"""
    a, b = tl[i], tl[i + 1]
    s = min(2.0, b['start'] - a['end']) * 2
    if b.get('scene', 0) != a.get('scene', 0):
        s += 10
    elif b.get('para', 0) != a.get('para', 0):
        s += 3
    if a['spk'] != 'N' and b['spk'] != 'N':      # inside a dialogue exchange
        s -= 4
    if b['spk'] != 'N':                           # next line is a reply: the moment isn't over
        s -= 3
    if b['spk'] == 'N' and re.match(TRANSITIONS, b['text'], re.I):   # time / place jump = natural scene change
        s += 6
    return s

parts, start_line, t0 = [], 0, 0.0
while True:
    if total - t0 <= MAX:
        parts.append((start_line, len(tl) - 1)); break
    cands = [i for i in range(start_line, len(tl) - 1) if MIN <= tl[i]['end'] - t0 <= MAX]
    best = max(cands, key=lambda i: score(i) - abs(tl[i]['end'] - t0 - TARGET) / 30.0)
    parts.append((start_line, best))
    start_line = best + 1
    t0 = (tl[best]['end'] + tl[best + 1]['start']) / 2
out = []
for n, (a, b) in enumerate(parts, 1):
    ta = 0.0 if a == 0 else round((tl[a - 1]['end'] + tl[a]['start']) / 2, 3)
    tb = round(total + 0.6, 3) if b == len(tl) - 1 else round((tl[b]['end'] + tl[b + 1]['start']) / 2, 3)
    out.append({'part': n, 't0': ta, 't1': tb, 'first_line': a, 'last_line': b})
    d = os.path.join(pd, 'part%d' % n)
    if not os.path.isdir(d):
        os.makedirs(os.path.join(d, 'renders')); os.makedirs(os.path.join(d, 'edit'))
        shutil.copy(os.path.join(ROOT, 'projects', '_template', 'part1', 'shots.py'), os.path.join(d, 'shots.py'))
    print('part%d  %6.1f - %6.1f s (%.1f min)  lines %d-%d  ends: "%s"' % (n, ta, tb, (tb - ta) / 60, a, b, tl[b]['text'][-60:]))
json.dump(out, open(os.path.join(pd, 'parts.json'), 'w', encoding='utf-8'), indent=1)
