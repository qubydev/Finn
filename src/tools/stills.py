"""
Framing check: one draft still (middle frame) per shot, then a labelled contact sheet.
  python src/tools/stills.py <project>/<partN> [shots...]      (no shot names = every shot)
Output: <part>/renders/stills/<shot>.png + <part>/renders/stills_sheet.jpg
Progress: python src/tools/watch.py <project>/<partN>
"""
import json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sysutil import ROOT, PY, blender_cmd, run_low

os.chdir(ROOT)
EP = sys.argv[1]
P = os.path.join('projects', EP)
shots = sys.argv[2:] or [s['name'] for s in json.load(open(os.path.join(P, 'shots.json'), encoding='utf-8'))]
R = os.path.join(P, 'renders')
os.makedirs(os.path.join(R, 'stills'), exist_ok=True)
PROG = os.path.join(R, 'progress.txt')
def prog(txt):
    open(PROG, 'w', encoding='utf-8').write(txt + '\n')

n = len(shots)
for i, s in enumerate(shots, 1):
    prog('stills %d/%d (%d%%) | %s' % (i, n, i * 100 // n, s))
    log = os.path.join(R, s + '.still.log')
    run_low(blender_cmd('-P', 'src/tools/shot.py', '--', EP, s, '--still', '--draft'), log=log)
    png = os.path.join(R, s + '_still.png')
    if os.path.exists(png):
        shutil.move(png, os.path.join(R, 'stills', s + '.png')); os.remove(log)
        print('still', s, flush=True)
    else:
        msg = '  FAILED %s (see %s)' % (s, log)
        print(msg, flush=True)
        open(os.path.join(R, 'progress_log.txt'), 'a', encoding='utf-8').write(msg + '\n')
subprocess.run([PY, 'src/tools/contact_sheet.py', os.path.join(R, 'stills'), os.path.join(R, 'stills_sheet.jpg'), '6', '320'])
prog('stills done %d/%d (100%%)' % (n, n))
