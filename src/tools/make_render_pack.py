"""
Make a render pack: one zip with everything project-specific a render needs (the repo supplies the library).
  python src/tools/make_render_pack.py <project>/<partN> [--quality 720p12|low|draft|preview|final]
     low = ultra-low 240p preview (426x240, draft settings) for a quick check of a whole video
-> projects/<project>/<partN>/render_pack.zip
Contents: render.json {"project", "part", "quality", "shots": [shot specs]}, audio/vo.wav, audio/timeline.json, audio/lines/*.wav
"""
import glob, json, os, subprocess, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sysutil import ROOT, PY

ep = sys.argv[1].replace('\\', '/').strip('/')
quality = sys.argv[sys.argv.index('--quality') + 1] if '--quality' in sys.argv else '720p12'
if quality not in ('720p12', 'low', 'draft', 'preview', 'final'):
    raise SystemExit('--quality must be 720p12, low, draft, preview or final')
project, part = ep.split('/')
pd = os.path.join(ROOT, 'projects', project)
subprocess.run([PY, os.path.join(pd, part, 'shots.py')], check=True)
shots = json.load(open(os.path.join(pd, part, 'shots.json'), encoding='utf-8'))
audio = [os.path.join(pd, 'audio', 'vo.wav'), os.path.join(pd, 'audio', 'timeline.json')] + \
        sorted(glob.glob(os.path.join(pd, 'audio', 'lines', '*.wav')))
out = os.path.join(pd, part, 'render_pack.zip')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('render.json', json.dumps({'project': project, 'part': part, 'quality': quality, 'shots': shots}, indent=1))
    for f in audio:
        z.write(f, os.path.relpath(f, pd).replace(os.sep, '/'))
print('wrote %s (%d shots, %.0f MB)' % (out, len(shots), os.path.getsize(out) / 1e6))
