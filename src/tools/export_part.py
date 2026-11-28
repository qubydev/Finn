"""
Hand-off: turn a finished part into render-ready 1080p .blend files + one script the user runs to render and cut it.
  python src/tools/export_part.py <project>/<partN>
Writes  projects/<project>/<partN>/blend/<shot>.blend   (one per shot, 1080p final settings, output -> ../renders/<shot>/)
        projects/<project>/<partN>/render_final.py      (renders every shot one at a time, then cuts final.mp4 with subtitles)
"""
import json, os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scriptparse import project_dir
from sysutil import blender_cmd, low_priority_kwargs
name = sys.argv[1]
pd = project_dir(ROOT, name)
shots = [s['name'] for s in json.load(open(os.path.join(pd, 'shots.json'), encoding='utf-8'))]
prog = os.path.join(pd, 'renders', 'progress.txt'); os.makedirs(os.path.dirname(prog), exist_ok=True)
t0 = time.time()
for i, s in enumerate(shots, 1):
    open(prog, 'w', encoding='utf-8').write('EXPORT %s: saving %s (%d/%d, %.0f%%)\n' % (name, s, i, len(shots), 100.0 * (i - 1) / len(shots)))
    r = subprocess.run(blender_cmd('-P', os.path.join(ROOT, 'src/tools/shot.py'), '--', name, s, '--save'),
                       capture_output=True, text=True, encoding='utf-8', errors='replace', **low_priority_kwargs())
    if 'SAVED' not in r.stdout:
        print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit('export failed at ' + s)
    print('saved', s)
rel = os.path.relpath(pd, ROOT).replace(os.sep, '/')
sh = os.path.join(pd, 'render_final.py')
open(sh, 'w', encoding='utf-8').write('''"""
Final 1080p render of %(rel)s, then the final cut with voice-over + subtitles.
Run from anywhere:  python %(rel)s/render_final.py        Progress: python src/tools/watch.py %(part)s
"""
import os, subprocess, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), %(up)r))
sys.path.insert(0, os.path.join(ROOT, 'src', 'tools'))
from sysutil import blender, run_low
os.chdir(ROOT)
REL = %(rel)r
shots = %(shots)r
for i, s in enumerate(shots, 1):
    msg = 'rendering %%s (%%d / %%d)' %% (s, i, len(shots))
    print(msg, flush=True)
    open(os.path.join(REL, 'renders', 'progress.txt'), 'w', encoding='utf-8').write(msg + '\\n')
    run_low([blender(), '-b', os.path.join(REL, 'blend', s + '.blend'), '-a'], log=os.path.join(REL, 'renders', s + '.final.log'))
subprocess.run([sys.executable, 'src/tools/edit.py', REL, '--out', 'final'], check=True)
print('done: ' + REL + '/edit/final.mp4')
''' % {'rel': rel, 'part': os.path.relpath(pd, os.path.join(ROOT, 'projects')).replace(os.sep, '/'),
        'up': os.path.relpath(ROOT, pd).replace(os.sep, '/'), 'shots': shots})
open(prog, 'w', encoding='utf-8').write('EXPORT %s: done, %d .blend files in %s/blend (%.0f s)\n' % (name, len(shots), rel, time.time() - t0))
print('wrote', sh)
