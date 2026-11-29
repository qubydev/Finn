"""
Hand-off: turn a finished part into render-ready 1080p .blend files + one script the user runs to render and cut it.
  python3 src/tools/export_part.py <project>/<partN>
Writes  projects/<project>/<partN>/blend/<shot>.blend   (one per shot, 1080p final settings, output -> ../renders/<shot>/)
        projects/<project>/<partN>/render_final.sh      (renders every shot one at a time, then cuts final.mp4 with subtitles)
"""
import json, os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scriptparse import project_dir
name = sys.argv[1]
pd = project_dir(ROOT, name)
shots = [s['name'] for s in json.load(open(os.path.join(pd, 'shots.json')))]
prog = os.path.join(pd, 'renders', 'progress.txt'); os.makedirs(os.path.dirname(prog), exist_ok=True)
t0 = time.time()
for i, s in enumerate(shots, 1):
    open(prog, 'w').write('EXPORT %s: saving %s (%d/%d, %.0f%%)\n' % (name, s, i, len(shots), 100.0 * (i - 1) / len(shots)))
    r = subprocess.run(['nice', '-n', '10', 'blender', '-b', '--factory-startup', '-P', os.path.join(ROOT, 'src/tools/shot.py'),
                        '--', name, s, '--save'], capture_output=True, text=True)
    if 'SAVED' not in r.stdout:
        print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit('export failed at ' + s)
    print('saved', s)
rel = os.path.relpath(pd, ROOT)
sh = os.path.join(pd, 'render_final.sh')
open(sh, 'w').write('''#!/bin/zsh
# Final 1080p render of %(rel)s, then the final cut with voice-over + subtitles.
# Run from anywhere:  zsh %(rel)s/render_final.sh        Progress: watch -n 2 cat %(rel)s/renders/progress.txt
cd "$(dirname "$0")/%(up)s"
shots=(%(shots)s)
for s in $shots; do
  echo "rendering $s ($((${shots[(i)$s]})) / ${#shots})" | tee %(rel)s/renders/progress.txt
  blender -b %(rel)s/blend/$s.blend -a > %(rel)s/renders/$s.final.log 2>&1
done
python3 src/tools/edit.py %(rel)s --out final
echo "done: %(rel)s/edit/final.mp4"
''' % {'rel': rel, 'up': os.path.relpath(ROOT, pd), 'shots': ' '.join(shots)})
os.chmod(sh, 0o755)
open(prog, 'w').write('EXPORT %s: done, %d .blend files in %s/blend (%.0f s)\n' % (name, len(shots), rel, time.time() - t0))
print('wrote', sh)
