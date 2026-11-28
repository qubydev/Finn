"""
Short motion test: idle sway, wave, head turn, blink, talk, then hood up.
blender -b <character.blend> -P demo_animation.py -- <out.mp4>
"""
import bpy, math, sys
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '//demo.mp4'
sc = bpy.context.scene
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.endswith('_Rig')][0]
pb = rig.pose.bones
for nm in ('upper_arm_parent.L', 'upper_arm_parent.R'):
    pb[nm]['IK_FK'] = 1.0
sc.frame_start, sc.frame_end = 1, 168
sc.render.fps = 24

def key(f, name, x=0, y=0, z=0):
    b = pb[name]; b.rotation_mode = 'XYZ'
    b.rotation_euler = Euler((math.radians(x), math.radians(y), math.radians(z)))
    b.keyframe_insert('rotation_euler', frame=f)

def prop(f, k, v):
    rig[k] = v; rig.keyframe_insert('["%s"]' % k, frame=f)

# arms relaxed baseline
for f in (1, 168):
    key(f, 'upper_arm_fk.R', 0, 0, 30); key(f, 'forearm_fk.R', 8, 0, 0)
# left arm: down -> raise -> wave side to side -> down
# (elbow out at shoulder height, forearm upright, hand facing forward)
WAVE = {1: ((0, 0, -30), (8, 0, 0), (0, 0, 0)),
        30: ((0, 0, -30), (8, 0, 0), (0, 0, 0)),
        44: ((0, 0, 55), (0, 0, 78), (0, 0, 0)),
        50: ((0, 0, 55), (0, 0, 66), (0, 0, -10)),
        56: ((0, 0, 55), (0, 0, 90), (0, 0, 14)),
        62: ((0, 0, 55), (0, 0, 66), (0, 0, -10)),
        68: ((0, 0, 55), (0, 0, 90), (0, 0, 14)),
        74: ((0, 0, 55), (0, 0, 66), (0, 0, -10)),
        80: ((0, 0, 55), (0, 0, 78), (0, 0, 0)),
        98: ((0, 0, -30), (8, 0, 0), (0, 0, 0)),
        168: ((0, 0, -30), (8, 0, 0), (0, 0, 0))}
for f, (ua, fa, hd) in WAVE.items():
    key(f, 'upper_arm_fk.L', *ua); key(f, 'forearm_fk.L', *fa); key(f, 'hand_fk.L', *hd)
# head + torso
for f, (h, t) in {1: ((0, 0, 0), (0, 0, 0)), 40: ((0, 0, 12), (0, 0, 4)), 90: ((6, 0, 12), (0, 0, 4)),
                  120: ((-8, 0, -15), (0, 0, -5)), 168: ((0, 0, 0), (0, 0, 0))}.items():
    key(f, 'head', *h); key(f, 'torso', *t)
# beanie / antenna-curl jiggle
jig = 'beanie' if 'beanie' in pb else ('ahoge' if 'ahoge' in pb else None)
if jig:
    amp = 1.0 if jig == 'beanie' else 3.0
    for f, v in {1: 0, 44: 0, 50: -6, 58: 3, 66: -1, 74: 0, 120: 0, 126: 5, 132: -3, 138: 1, 144: 0}.items():
        key(f, jig, v * amp, 0, v * amp * 0.5)
# face
for f, v in {1: 0, 44: 0, 52: 1, 90: 1, 100: 0}.items(): prop(f, 'mouth_smile', v)
for f, v in {1: 0, 50: 0, 54: 0.7, 58: 0.2, 62: 0.8, 66: 0.1, 70: 0.6, 76: 0}.items(): prop(f, 'mouth_open', v)
for f in (20, 110, 150):
    for side in ('L', 'R'):
        prop(f - 2, 'blink_' + side, 0); prop(f, 'blink_' + side, 1); prop(f + 3, 'blink_' + side, 0)
# hood up for the last part (characters that have a hood)
if 'hood_up' in rig.keys():
    rig['hood_up'] = 0; rig.keyframe_insert('["hood_up"]', frame=1); rig.keyframe_insert('["hood_up"]', frame=129)
    rig['hood_up'] = 1; rig.keyframe_insert('["hood_up"]', frame=130)
# characters with hair physics: a small hop + sway so the hair bounces and settles
if 'hair_physics' in rig.keys():
    tb = pb['torso']
    for f, z in {128: 0.0, 134: -0.03, 140: 0.06, 146: 0.0, 150: -0.02, 156: 0.0}.items():
        tb.location = (0, 0, z) if abs(tb.matrix.col[1].z) < 0.5 else (0, z, 0)
        tb.keyframe_insert('location', frame=f)
    for f, z in {120: -15, 128: 10, 136: -6, 144: 0}.items():
        key(f, 'torso', 0, 0, z)
if 'beanie' in rig.keys():
    rig['beanie'] = 1; rig.keyframe_insert('["beanie"]', frame=1); rig.keyframe_insert('["beanie"]', frame=129)
    rig['beanie'] = 0; rig.keyframe_insert('["beanie"]', frame=130)
if rig.animation_data and rig.animation_data.action:
    act = rig.animation_data.action
    fcs = getattr(act, 'fcurves', None)
    if fcs is None:
        fcs = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        if fc.data_path in ('["hood_up"]', '["beanie"]'):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

cam_d = bpy.data.cameras.new("DemoCam"); cam_d.lens = 50
cam = bpy.data.objects.new("DemoCam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
tgt = Vector((0, 0, 0.86))
for f in range(1, 169, 12):
    a = math.radians(-25 + 50 * (f - 1) / 167)
    cam.location = tgt + Vector((math.sin(a) * 4.8, -math.cos(a) * 4.8, 0.25))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.57, 0.62, 1)
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
try: sc.eevee.taa_render_samples = 16
except Exception: pass
sc.render.image_settings.media_type = 'VIDEO' if hasattr(sc.render.image_settings, 'media_type') else None
sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
sc.render.ffmpeg.constant_rate_factor = 'HIGH'
sc.render.filepath = OUT
bpy.ops.render.render(animation=True)
