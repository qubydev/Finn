"""
YouTube chapter times for a project: every scene (a *** break in script.md) and, with --lines, every paragraph,
on the FINISHED cut's clock (final_clock.json from fit_clock.py, if present), with its first words.
  python3 src/tools/chapters.py <project> [--lines] [--min-gap 20]
Write a short, curiosity-driven title for each kept chapter (see docs/youtube_packaging.md); YouTube needs the first
chapter at 0:00, at least 3 chapters, each at least 10 s long.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cuekit

if len(sys.argv) < 2:
    raise SystemExit(__doc__)
d = cuekit.project_dir(sys.argv[1]); F = cuekit.clock(d)
gap = float(sys.argv[sys.argv.index('--min-gap') + 1]) if '--min-gap' in sys.argv else 20.0
key = 'para' if '--lines' in sys.argv else 'scene'
lines = json.load(open(os.path.join(d, 'audio', 'timeline.json')))
last, seen = -1e9, set()
for l in lines:
    if l[key] in seen or l['spk'] == 'SFX':
        continue
    seen.add(l[key])
    t = 0.0 if not seen - {l[key]} else F(l['start'])
    if t - last < gap and t > 0:
        continue
    last = t
    print('%d:%02d  %s' % (int(t // 60), int(t % 60), ' '.join(w[0] for w in l['words'][:12])))
