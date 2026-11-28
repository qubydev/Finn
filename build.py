"""
Rebuild the shared library (.blend files) from the scripts in src/. New items are picked up automatically:
  src/characters/<name>.py  -> characters/<name>/<name>.blend     (hair_*.py files are helpers, not characters)
  src/sets/<name>.py        -> sets/<name>/<name>.blend
  src/props/props.py        -> props/props.blend
Usage:  python build.py                      everything
        python build.py characters | sets | props
        python build.py girl_lead apartment  specific items
"""
import glob, os, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'src', 'tools'))
from sysutil import blender_cmd, low_priority_kwargs

os.chdir(ROOT)
def names(d):
    return sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join('src', d, '*.py'))
                  if not os.path.basename(p).startswith(('hair_', '_')))
CHARS, SETS = names('characters'), names('sets')

args = sys.argv[1:]
targets = CHARS + ['props'] + SETS if not args else []
for a in args:
    targets += CHARS if a == 'characters' else SETS if a == 'sets' else [a]

failed = []
for t in targets:
    if t in CHARS:
        src, out = 'src/characters/%s.py' % t, 'characters/%s/%s.blend' % (t, t)
    elif t == 'props':
        src, out = 'src/props/props.py', 'props/props.blend'
    elif t in SETS:
        src, out = 'src/sets/%s.py' % t, 'sets/%s/%s.blend' % (t, t)
    else:
        print('unknown item: %s (not in src/characters, src/sets, or "props")' % t); continue
    print('== building', t, flush=True)
    r = subprocess.run(blender_cmd('-P', src), capture_output=True, text=True, encoding='utf-8', errors='replace',
                       **low_priority_kwargs())
    for line in (r.stdout + r.stderr).splitlines():
        if any(k in line for k in ('SAVED', 'Error', 'Traceback')):
            print('  ' + line)
    if 'SAVED' not in r.stdout:
        failed.append(t)
    if os.path.exists(out + '1'):
        os.remove(out + '1')                 # Blender's backup copy
if failed:
    raise SystemExit('FAILED: ' + ', '.join(failed))
