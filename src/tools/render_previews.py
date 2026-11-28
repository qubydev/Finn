"""
Preview renders of any character .blend.
blender -b <character.blend> -P render_previews.py -- <outdir> [pose] [hood] [views]
pose: rest | idle | think | wave | walk      hood: 0/1 (only characters with a hood)
views: comma list, e.g. front,q34,side,back,face,face34,faceR,sideH,backH,back34H,topH,upper,legs,high
"""
import bpy, math, sys, os
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/bb'
POSE = argv[1] if len(argv) > 1 else 'idle'
HOOD = int(argv[2]) if len(argv) > 2 else 0
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.endswith('_Rig')][0]
pb = rig.pose.bones
rig['hood_up'] = HOOD
if 'beanie' in rig.keys(): rig['beanie'] = 0 if HOOD else 1

def fk(side):
    for nm in ('upper_arm_parent', 'thigh_parent'):
        b = pb.get(nm + side)
        if b is not None and 'IK_FK' in b.keys():
            b['IK_FK'] = 1.0

def rot(name, x=0, y=0, z=0):
    b = pb[name]
    b.rotation_mode = 'XYZ'
    b.rotation_euler = Euler((math.radians(x), math.radians(y), math.radians(z)))

for s in ('.L', '.R'):
    fk(s)

if POSE in ('idle', 'think', 'wave', 'walk', 'sit'):
    # arms down by the sides
    rot('upper_arm_fk.L', 0, 0, -30); rot('upper_arm_fk.R', 0, 0, 30)
    rot('forearm_fk.L', 8, 0, 0); rot('forearm_fk.R', 8, 0, 0)
if POSE == 'think':
    # hand to chin like in the video
    rot('upper_arm_fk.R', 55, 0, 25)
    rot('forearm_fk.R', 120, 0, 0)
    rot('hand_fk.R', -20, 0, 0)
    rot('upper_arm_fk.L', 35, 0, -10); rot('forearm_fk.L', 95, 0, 25)
    rot('head', 10, 0, -6)
    rig['mouth_small'] = 1.0
if POSE == 'wave':
    rot('upper_arm_fk.L', 0, 0, 55)
    rot('forearm_fk.L', 0, 0, 80)
    rot('hand_fk.L', 0, 0, 8)
    rot('head', 0, 0, 8)
    rig['mouth_open'] = 0.8; rig['mouth_smile'] = 0.4
if POSE == 'walk':
    rot('thigh_fk.L', -35, 0, 0); rot('shin_fk.L', 25, 0, 0)
    rot('thigh_fk.R', 25, 0, 0); rot('shin_fk.R', 40, 0, 0)
    rot('upper_arm_fk.L', 25, 0, -28); rot('upper_arm_fk.R', -25, 0, 28)
    rot('forearm_fk.L', 25, 0, 0); rot('forearm_fk.R', 15, 0, 0)
    rig['blink_L'] = 1.0; rig['blink_R'] = 1.0; rig['mouth_smile'] = 1.0
bpy.context.view_layer.update()

scene.render.resolution_x = 900
scene.render.resolution_y = 1100
scene.render.film_transparent = False
try:
    scene.eevee.taa_render_samples = 16
except Exception:
    pass
# background plane colour via world
world = scene.world
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.57, 0.62, 1)

cam_d = bpy.data.cameras.new("PrevCam"); cam_d.lens = 70
cam = bpy.data.objects.new("PrevCam", cam_d); scene.collection.objects.link(cam)
scene.camera = cam

S = rig.scale.z        # taller characters (adults) are the same rig scaled up

def shoot(name, az, el, dist, target, lens=70):
    cam_d.lens = lens
    dist *= S; target = target * S
    a = math.radians(az); e = math.radians(el)
    pos = target + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.location = pos
    d = (target - pos)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)

body = Vector((0, 0, 0.86))
headt = Vector((0, 0, 1.36))
views = argv[3].split(',') if len(argv) > 3 else ['front', 'q34', 'side', 'back', 'face', 'face34']
for v in views:
    if v == 'front': shoot('front', 0, 5, 4.6, body)
    if v == 'q34': shoot('q34', 35, 10, 4.6, body)
    if v == 'side': shoot('side', 90, 5, 4.6, body)
    if v == 'back': shoot('back', 160, 15, 4.6, body)
    if v == 'face': shoot('face', 0, 5, 1.6, headt + Vector((0, 0, -0.06)))
    if v == 'face34': shoot('face34', -30, 12, 1.6, headt + Vector((0, 0, -0.06)))
    if v == 'upper': shoot('upper', 40, 10, 2.4, Vector((0, 0, 1.05)))
    if v == 'legs': shoot('legs', 60, 5, 2.6, Vector((0, 0, 0.45)))
    if v == 'faceR': shoot('faceR', 35, 10, 1.7, headt + Vector((0, 0, -0.03)))
    if v == 'sideH': shoot('sideH', 90, 5, 1.8, headt)
    if v == 'sideHR': shoot('sideHR', -90, 5, 1.8, headt)
    if v == 'backH': shoot('backH', 180, 12, 1.8, headt)
    if v == 'back34H': shoot('back34H', 135, 15, 1.8, headt)
    if v == 'topH': shoot('topH', 20, 55, 1.8, headt)
    if v == 'high': shoot('high', 25, 35, 4.2, body)
