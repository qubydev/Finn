"""
Quick look-dev shot: characters dropped onto set markers, rendered through a set camera.
  blender -b sets/street/street.blend -P src/tools/shot_test.py -- <out.png> <CAM_name> <char:MARK[:rz_extra[:pose]]> ...
  e.g.  ... -- /tmp/a.png CAM_Drive_TwoShot blonde_boy:Drive_Finn girl_lead:Drive_Ivy
pose: idle (default) | wave | think | walk   (same poses as render_previews.py)
"""
import bpy, sys, os, math
from mathutils import Euler, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
OUT, CAM = argv[0], argv[1]
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SRC)
exec(open(os.path.join(SRC, 'lib/look.py'), encoding='utf-8').read())
def char_collection(path, model):
    """a character file's main collection: CamelCase of its file name (convention), else the last non-helper one"""
    camel = ''.join(w.capitalize() for w in model.split('_'))
    with bpy.data.libraries.load(path) as (src, dst):
        names = list(src.collections)
    if camel in names:
        return camel
    return [n for n in names if not n.startswith(('WGTS', 'Hair'))][-1]
sc = bpy.context.scene

def pose(rig, kind):
    pb = rig.pose.bones
    def rot(n, x=0, y=0, z=0):
        b = pb.get(n)
        if b: b.rotation_mode = 'XYZ'; b.rotation_euler = Euler((math.radians(x), math.radians(y), math.radians(z)))
    for s in ('.L', '.R'):
        for nm in ('upper_arm_parent', 'thigh_parent'):
            b = pb.get(nm + s)
            if b is not None and 'IK_FK' in b.keys(): b['IK_FK'] = 1.0
    rot('upper_arm_fk.L', 0, 0, -30); rot('upper_arm_fk.R', 0, 0, 30)
    rot('forearm_fk.L', 8, 0, 0); rot('forearm_fk.R', 8, 0, 0)
    if kind == 'wave':
        rot('upper_arm_fk.L', 0, 0, 55); rot('forearm_fk.L', 0, 0, 80); rot('hand_fk.L', 0, 0, 8)
        rig['mouth_open'] = 0.6; rig['mouth_smile'] = 0.5
    if kind == 'smile':
        rig['mouth_smile'] = 0.8
    if kind == 'shy':
        rot('head', 12, 0, 8); rig['mouth_small'] = 0.8; rig['squint_L'] = 0.3; rig['squint_R'] = 0.3

new_mats = []
for spec in argv[2:]:
    parts = spec.split(':')
    ch, mk = parts[0], parts[1]
    rz = float(parts[2]) if len(parts) > 2 and parts[2] else 0.0
    kind = parts[3] if len(parts) > 3 else 'idle'
    path = os.path.join(ROOT, 'characters', ch, ch + '.blend')
    before = set(bpy.data.materials)
    CNAME = char_collection(path, ch)
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [CNAME]
    col = dst.collections[0]
    sc.collection.children.link(col)
    new_mats += [m for m in bpy.data.materials if m not in before]
    rig = [o for o in col.all_objects if o.type == 'ARMATURE' and o.name.endswith('_Rig')][0]
    for o in col.all_objects:
        if o.name.startswith('Key') and o.type == 'LIGHT':
            bpy.data.objects.remove(o)
    m = bpy.data.objects['MARK_' + mk].matrix_world
    s = rig.scale.copy()
    rig.matrix_world = m @ Matrix.Rotation(math.radians(rz), 4, 'Z')
    rig.scale = s
    pose(rig, kind)
print('relit', relight_toon(new_mats))
if os.environ.get('LOOKP'):
    apply_look(os.environ['LOOKP'])
sc.camera = bpy.data.objects[CAM]
bpy.context.view_layer.update()
if os.environ.get('DUST', '1') == '1':
    dust(sc.camera)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = int(os.environ.get('PCT', '50'))
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('WROTE', OUT)
