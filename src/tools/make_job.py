"""
Export a render job: one JSON file with everything the render app needs besides the repo itself.
  python src/tools/make_job.py <project>/<partN>      -> projects/<project>/<partN>/job.json
Format: {"project": "crush_roommate", "part": "part1", "quality": "draft", "shots": [<shot specs, as in shots.json>]}
"quality" is optional: draft | preview | final. The voice track (projects/<project>/audio) and the library come from the repo.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sysutil import ROOT, PY

ep = sys.argv[1].replace('\\', '/').strip('/')
project, part = ep.split('/')
pd = os.path.join(ROOT, 'projects', project, part)
subprocess.run([PY, os.path.join(pd, 'shots.py')], check=True)
shots = json.load(open(os.path.join(pd, 'shots.json'), encoding='utf-8'))
out = os.path.join(pd, 'job.json')
json.dump({'project': project, 'part': part, 'quality': 'draft', 'shots': shots}, open(out, 'w', encoding='utf-8'), indent=1)
print('wrote', out, '(%d shots)' % len(shots))
