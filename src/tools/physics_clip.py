"""
Short hair-physics showcase for girl_lead.blend.
blender -b girl_lead/girl_lead.blend -P src/tools/physics_clip.py -- <out.mp4> <physics 0|1>
Tuning mode (no render, prints how far the hair trails):
SB="goal1,goal2,goal3,goal4,spring,friction,mass" blender -b girl_lead/girl_lead.blend -P src/tools/physics_clip.py -- x 1
"""
import bpy, math, sys
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]
PHYS_ON = float(argv[1]) if len(argv) > 1 else 1.0

sc = bpy.context.scene
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.endswith('_Rig')][0]
pb = rig.pose.bones
rig['hair_physics'] = PHYS_ON
for nm in ('upper_arm_parent.L', 'upper_arm_parent.R'):
    pb[nm]['IK_FK'] = 1.0

def key(f, name, x=0, y=0, z=0):
    b = pb[name]; b.rotation_mode = 'XYZ'
    b.rotation_euler = Euler((math.radians(x), math.radians(y), math.radians(z)))
    b.keyframe_insert('rotation_euler', frame=f)

def lift(f, dz):
    b = pb['torso']
    b.location = b.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, dz))
    b.keyframe_insert('location', frame=f)

sc.frame_start, sc.frame_end = 1, 112
sc.render.fps = 24

# arms relaxed by the sides the whole time
for f in (1, 112):
    key(f, 'upper_arm_fk.L', 0, 0, -30); key(f, 'upper_arm_fk.R', 0, 0, 30)
    key(f, 'forearm_fk.L', 10, 0, 0); key(f, 'forearm_fk.R', 10, 0, 0)

# body: quick turn -> settle -> hop -> settle -> quick turn back -> settle
for f, z in {1: 0, 18: 0, 28: 32, 44: 32, 84: 32, 94: -24, 112: -24}.items():
    key(f, 'torso', 0, 0, z)
for f, z in {1: 0, 20: 0, 30: 22, 44: 22, 86: 22, 96: -18, 112: -18}.items():
    key(f, 'head', 0, 0, z)
for f, dz in {1: 0, 48: 0, 52: -0.03, 57: 0.075, 62: 0.0, 65: -0.02, 69: 0.0, 112: 0}.items():
    lift(f, dz)

# make every key smooth but snappy
act = rig.animation_data.action
fcs = getattr(act, 'fcurves', None)
if fcs is None:
    fcs = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for fc in fcs:
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'
        kp.easing = 'AUTO'

# blinks + smile for life
rig['mouth_smile'] = 0.6
for f in (36, 100):
    for s in ('L', 'R'):
        rig['blink_' + s] = 0.0; rig.keyframe_insert('["blink_%s"]' % s, frame=f - 2)
        rig['blink_' + s] = 1.0; rig.keyframe_insert('["blink_%s"]' % s, frame=f)
        rig['blink_' + s] = 0.0; rig.keyframe_insert('["blink_%s"]' % s, frame=f + 3)

# medium close-up, 3/4 front
cam_d = bpy.data.cameras.new("ClipCam"); cam_d.lens = 50
cam = bpy.data.objects.new("ClipCam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
tgt = Vector((0, 0, 1.0))
a = math.radians(-28)
cam.location = tgt + Vector((math.sin(a) * 2.5, -math.cos(a) * 2.5, 0.18))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()

sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.57, 0.62, 1)
sc.render.resolution_x, sc.render.resolution_y = 900, 1000
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
for ob in bpy.data.objects:
    if ob.name.startswith('PHYS_'):
        pc = ob.modifiers['Softbody'].point_cache
        pc.frame_start, pc.frame_end = sc.frame_start, sc.frame_end
if hasattr(sc.render.image_settings, 'media_type'):
    sc.render.image_settings.media_type = 'VIDEO'
sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
sc.render.ffmpeg.constant_rate_factor = 'HIGH'
import os
if os.environ.get('SB'):          # tuning mode: override soft-body settings, measure lag, no render
    gl = [float(x) for x in os.environ['SB'].split(',')]   # goals x4, spring, friction, mass
    for ob in bpy.data.objects:
        if ob.name.startswith('PHYS_'):
            g = ob.vertex_groups['goal']
            for i, w in enumerate(gl[:4]):
                g.add([i], w, 'REPLACE')
            sb = ob.soft_body
            sb.goal_spring, sb.goal_friction, sb.mass = gl[4], gl[5], gl[6]
    peak, end = 0.0, 0.0
    trace = []
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        r = rig.evaluated_get(dg)
        lag = max((r.pose.bones['DEF-%s.002' % c].tail - r.pose.bones['PHYS-%s.002' % c].tail).length
                  for c in ('hair_front.L', 'hair_front.R', 'hair_back'))
        peak = max(peak, lag)
        trace.append(lag)
    print('TUNE', os.environ['SB'], 'peak=%.3f' % peak,
          'settle(f40-46)=%.3f' % max(trace[39:46]), 'f75-82=%.3f' % max(trace[74:82]),
          'trace', ' '.join('%.2f' % trace[i] for i in range(20, 112, 4)))
else:
    sc.render.filepath = OUT
    bpy.ops.render.render(animation=True)
