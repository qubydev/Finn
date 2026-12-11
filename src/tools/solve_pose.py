"""
Solve an FK arm pose on a character rig so the wrist reaches a target point and the hand points a given way.
Use it instead of guessing Euler angles when a hand must touch something (an ear, a gamepad, a cup, a shoulder).
  blender -b --factory-startup -P src/tools/solve_pose.py -- <model> <R|L> wx wy wz dx dy dz [elbow_out]
    model        characters/<model>/<model>.blend (blonde_boy, girl_lead, leo, ...)
    wx wy wz     wrist target (ORG-hand head) in metres, rig space: rig at the origin, facing -Y, Z up, unscaled
    dx dy dz     direction the hand should point (wrist -> fingers)
    elbow_out    optional: keep the elbow at least this far out to the side (|x|), e.g. 0.24 so it doesn't sink into the body
Prints the result and a POSES line to paste into src/tools/shot.py as POSES['<pose>@<model>'] (per-model variant).
Reference numbers (both leads): shoulder joint (+-0.18, 0.01, 1.025); upper arm 0.216 m, forearm 0.20 m, hand 0.055 m;
head sphere centre (0, 0, 1.335), radius 0.2. Solved so far: gamepad@blonde_boy (wrists +-0.125, -0.235, 0.93) and
phone_ear@leo (wrist -0.27, -0.02, 1.20, fingers up). Then check with a still, and place the held prop in attach().
"""
import bpy, sys, os, random
import numpy as np
from mathutils import Euler

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
a = sys.argv[sys.argv.index('--') + 1:]
if len(a) < 8:
    raise SystemExit(__doc__)
model, side = a[0], a[1].upper()
tgt = np.array([float(v) for v in a[2:5]]); dirt = np.array([float(v) for v in a[5:8]]); dirt /= np.linalg.norm(dirt)
ex_min = float(a[8]) if len(a) > 8 else None
path = os.path.join(ROOT, 'characters', model, model + '.blend')
with bpy.data.libraries.load(path, link=False) as (src, dst):
    dst.collections = [c for c in src.collections]
cols = [c for c in dst.collections if any(o.type == 'ARMATURE' for o in c.all_objects)]
bpy.context.scene.collection.children.link(max(cols, key=lambda c: len(c.all_objects)))    # the character's main collection
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.split('.')[0].endswith('_Rig')][0]
rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
for s in ('.L', '.R'):
    b = rig.pose.bones.get('upper_arm_parent' + s)
    if b is not None and 'IK_FK' in b.keys():
        b['IK_FK'] = 1.0                                      # FK, as shot.py uses it
pb = rig.pose.bones; S = '.' + side
ua, fa, hd = pb['upper_arm_fk' + S], pb['forearm_fk' + S], pb['hand_fk' + S]
for b in (ua, fa, hd):
    b.rotation_mode = 'XYZ'
org = pb['ORG-hand' + S]; elb = pb['forearm_fk' + S]

def ev(p):
    ua.rotation_euler = Euler(np.radians(p[0:3])); fa.rotation_euler = Euler(np.radians([p[3], 0, p[4]]))
    hd.rotation_euler = Euler(np.radians(p[5:8]))
    bpy.context.view_layer.update()
    w = np.array(rig.matrix_world @ org.head); t = np.array(rig.matrix_world @ org.tail); e = np.array(rig.matrix_world @ elb.head)
    d = (t - w) / np.linalg.norm(t - w)
    cost = 40 * np.linalg.norm(w - tgt) + 0.6 * (1 - d @ dirt)
    if ex_min is not None:
        out = -e[0] if side == 'R' else e[0]
        if out < ex_min: cost += 5 * (ex_min - out)            # elbow out to the side
    if e[2] > w[2] + 0.02: cost += 3 * (e[2] - w[2])           # elbow not above the wrist
    cost += 0.0004 * (abs(p[1]) + abs(p[6]))                    # little twist
    return cost, w, d, e

def nelder_mead(p0, step, it=400):
    n = len(p0); pts = [np.array(p0, float)] + [np.array(p0, float) + np.eye(n)[i] * step for i in range(n)]
    f = [ev(p)[0] for p in pts]
    for _ in range(it):
        o = np.argsort(f); pts = [pts[i] for i in o]; f = [f[i] for i in o]
        c = np.mean(pts[:-1], 0); r = c + (c - pts[-1]); fr = ev(r)[0]
        if fr < f[0]:
            e = c + 2 * (c - pts[-1]); fe = ev(e)[0]
            pts[-1], f[-1] = (e, fe) if fe < fr else (r, fr)
        elif fr < f[-2]:
            pts[-1], f[-1] = r, fr
        else:
            k = c + 0.5 * (pts[-1] - c); fk = ev(k)[0]
            if fk < f[-1]:
                pts[-1], f[-1] = k, fk
            else:
                pts = [pts[0]] + [pts[0] + 0.5 * (p - pts[0]) for p in pts[1:]]; f = [ev(p)[0] for p in pts]
    i = int(np.argmin(f)); return pts[i], f[i]

random.seed(3); best = None
for _ in range(14):                                             # random restarts, then refine
    p0 = [random.uniform(-30, 160), random.uniform(-40, 40), random.uniform(-60, 60), random.uniform(0, 140), random.uniform(-60, 60),
          random.uniform(-60, 60), random.uniform(-60, 60), random.uniform(-60, 60)]
    p, f = nelder_mead(p0, 25.0); p, f = nelder_mead(p, 6.0)
    if best is None or f < best[1]:
        best = (p, f)
p, f = best; c, w, d, e = ev(p)
print('RESULT', model, side, 'cost %.4f' % c, 'wrist', np.round(w, 3), 'target', tgt, 'dir', np.round(d, 2), 'elbow', np.round(e, 3))
print("POSE {'upper_arm_fk%s': (%d, %d, %d), 'forearm_fk%s': (%d, 0, %d), 'hand_fk%s': (%d, %d, %d)}" % (
    S, *np.round(p[0:3]), S, round(p[3]), round(p[4]), S, *np.round(p[5:8])))
