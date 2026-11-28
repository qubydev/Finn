"""
Render a review sheet of a character: 4 full-body views + 4 head close-ups.
  python src/tools/review.py characters/girl_lead/girl_lead.blend <outdir>
-> <outdir>/body.jpg and <outdir>/head.jpg
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sysutil import blender, run_low

B, O = sys.argv[1], os.path.abspath(sys.argv[2])
os.makedirs(O, exist_ok=True)
T = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run([blender(), '-b', B, '-P', os.path.join(T, 'render_previews.py'), '--', O, 'idle', '0',
                    'front,q34,side,back,face,face34,faceR,back34H'], capture_output=True, text=True, encoding='utf-8', errors='replace')
for line in (r.stdout + r.stderr).splitlines():
    if 'Error' in line or 'Traceback' in line:
        print(line)
f = lambda *n: sum((['-i', os.path.join(O, x + '.png')] for x in n), [])
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + f('front', 'q34', 'side', 'back') +
               ['-filter_complex', 'hstack=inputs=4,scale=2000:-1', os.path.join(O, 'body.jpg')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + f('face', 'face34', 'faceR', 'back34H') +
               ['-filter_complex', '[0]crop=900:1000:0:0[a];[1]crop=900:1000:0:0[b];[2]crop=900:1000:0:0[c];[3]crop=900:1000:0:0[d];'
                '[a][b][c][d]hstack=inputs=4,scale=2000:-1', os.path.join(O, 'head.jpg')], check=True)
print('wrote', os.path.join(O, 'body.jpg'), os.path.join(O, 'head.jpg'))
