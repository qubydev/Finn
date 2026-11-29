"""
Max: background student / extra (olive bomber jacket, cream sleeves, khaki pants, ginger hair). Built from jace.py.
Build:  blender -b --factory-startup -P src/characters/student_max.py
Output: characters/student_max/student_max.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # .../video1/src
ROOT = os.path.dirname(SRC)                                             # .../video1

def use(rel):
    """run a shared module in this script's namespace"""
    exec(open(os.path.join(SRC, rel)).read(), globals())

NAME, COL_NAME, RIG_NAME = 'student_max', 'StudentMax', 'StudentMax_Rig'
OUT = os.path.join(ROOT, 'characters', NAME, NAME + '.blend')
CHAR_SCALE = 0.99

HEAD_C = Vector((0.0, 0.0, 1.335))
HEAD_R = Vector((0.192, 0.186, 0.208))
NECK_BOT, NECK_TOP = 1.04, 1.25
SHOULDER = Vector((0.180, 0.010, 1.026))
ARM_DIR_DEG = 54.0
UPPER_LEN, FORE_LEN, HAND_LEN = 0.215, 0.200, 0.10
HIP_Z, KNEE_Z, ANKLE_Z = 0.70, 0.37, 0.075
LEG_X = 0.080
OUTLINE_W = 0.0065
EYE_SIZE = (0.0128, 0.0185, 0.006)

PAL = {
    'skin':   ('#F6DCC8', '#D2B2A0'),
    'jacket': ('#6E7A43', '#4A532A'),
    'sleeve': ('#EFE3C8', '#C4B597'),
    'rib':    ('#3A3326', '#221E15'),
    'snap':   ('#F4F1EA', '#C6C6D1'),
    'pants':  ('#B8A27A', '#8C7752'),
    'shoe':   ('#5B3B2A', '#3B2418'),
    'sole':   ('#EFE3C8', '#C4B597'),
    'hair':   ('#C8642E', '#97441B'),
    'eye':    ('#2A1E40', '#2A1E40'),
    'white':  ('#FFFFFF', '#FFFFFF'),
    'mouth':  ('#3E0C18', '#3E0C18'),
    'tongue': ('#E0646B', '#C04B55'),
    'brow':   ('#8A3E18', '#8A3E18'),
}
OUTLINE_COL = '#151A45'

T_LEVELS = [  # average build
    (0.640, 0.156, 0.104, 0.005, 3.0),
    (0.665, 0.160, 0.108, 0.005, 3.0),
    (0.700, 0.156, 0.104, 0.005, 3.0),
    (0.800, 0.160, 0.106, 0.005, 3.0),
    (0.900, 0.166, 0.110, 0.006, 3.0),
    (0.980, 0.170, 0.112, 0.010, 3.0),
    (1.030, 0.176, 0.110, 0.012, 2.8),
    (1.060, 0.154, 0.100, 0.012, 2.5),
    (1.085, 0.116, 0.084, 0.012, 2.2),
    (1.100, 0.062, 0.056, 0.010, 2.0),
]

use('lib/core.py')
use('lib/body.py')
use('lib/outfit.py')

build_head_neck()
build_torso([(0.640, 0.160, 0.108), (0.660, 0.164, 0.111)], 'jacket')
# ribbed hem band + collar (navy)
b = MeshBuf()
b.add_grid([superellipse_ring(z, a, d, 0.005, 3.0) for (z, a, d) in
            ((0.618, 0.158, 0.106), (0.624, 0.165, 0.112), (0.672, 0.167, 0.114), (0.678, 0.160, 0.108))])
objs['Hem'] = build_obj("Hem", b.v, b.f, ['rib'], b.fm)
build_ring_collar('rib', rx=0.072, ry=0.068, r0=0.017, r1=0.004, tall=1.7)
build_buttons('snap', 'Snaps', [1.02, 0.94, 0.86, 0.78, 0.70], off=0.004, r=0.0080)
# placket line
b = MeshBuf()
zp = [torso_surface(0.0, z, 0.002) for z in [1.06 - 0.38 * i / 19 for i in range(20)]]
add_tube(b, zp, [0.0022] * len(zp), nu=8, cap0='flat', cap1='flat')
objs['Placket'] = build_obj("Placket", b.v, b.f, ['rib'], b.fm)
# chest letter patch: a white disc with a red ring (left chest)
b = MeshBuf()
pc = torso_surface(0.082, 0.955, 0.004)
add_ellipsoid(b, pc, Vector((0.030, 0.006, 0.034)), nu=24, nv=10, mat=0)
add_ellipsoid(b, pc + Vector((0, -0.004, 0)), Vector((0.020, 0.004, 0.024)), nu=20, nv=8, mat=1)
objs['Patch'] = build_obj("Patch", b.v, b.f, ['sleeve', 'rib'], b.fm)

build_sleeves(0.066, 0.012, 0.004, 'sleeve')
# navy cuffs at the wrists
b = MeshBuf()
for side in (1, -1):
    S, E, W, H, d = arm_points(side)
    add_tube(b, [W - d * 0.030, W - d * 0.004], [0.057, 0.055], nu=24, cap0='flat', cap1='flat')
objs['Cuffs'] = build_obj("Cuffs", b.v, b.f, ['rib'], b.fm)
build_hands(0.040, (0.033, 0.046, 0.048), 0.086, (0.027, 0.042, 0.036))
build_pants('pants', 0.066, 0.058, hip=(0.146, 0.096, 0.075))
build_shoes(-0.032, 0.040, (0.056, 0.104, 0.042), (0.060, 0.109, 0.014))

# ---- hair: short sporty cut, side part, fringe swept up and across to his right ----------------
HAIR_COL = {'base': '#C9662F', 'shade': '#9C461C', 'deep': '#6A2C10', 'hi': '#F09A5E'}
CAP = (0.010, 0.046, 0.020, 0.018)
CAP_EDGE = (0.97, 0.0)
HAIRLINE = [(0, 40), (40, 36), (70, 16), (100, -2), (150, -12), (180, -16)]
use('lib/hair.py')

b = MeshBuf()
# back: two short layers, tips just past the nape line
for az_c in (142, 158, 174, -170, -154, -138):
    sg = 1 if az_c > 0 else -1
    petal(b, [(az_c * 0.93, 84), (az_c, 50), (az_c, 16), (az_c + 2 * sg, -8)], w=0.150, th=0.036,
          lift=0.006, flick=0.012, wpeak=0.40, tp=0.90, fl_start=0.45, inner=0.22, bulge=0.60, cup=0.03)
for az_c in (150, 166, -178, -162, -146):
    sg = 1 if az_c > 0 else -1
    petal(b, [(az_c * 0.95, 86), (az_c, 54), (az_c + 2 * sg, 26), (az_c + 4 * sg, 6)], w=0.135, th=0.036,
          lift=0.016, flick=0.014, wpeak=0.40, tp=0.90, fl_start=0.45, inner=0.22, bulge=0.60, cup=0.03)
# sides: short, close to the head
for sg in (1, -1):
    m = lambda c: [(a_ * sg, e_) for (a_, e_) in c]
    for ctrl, w in (([(66, 84), (80, 54), (88, 28), (92, 8)], 0.150),
                    ([(96, 84), (110, 52), (118, 26), (124, 2)], 0.160),
                    ([(120, 82), (132, 48), (138, 20), (143, -4)], 0.150)):
        petal(b, m(ctrl), w=w, th=0.034, lift=0.008, flick=0.010, wpeak=0.40, tp=0.90, fl_start=0.45,
              inner=0.22, bulge=0.60, cup=0.03)
objs['Hair_Back'] = build_obj("Hair_Back", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Back')

b = MeshBuf()
# part at az +30: short locks fall to his left temple, the rest sweep across to his right
for ctrl, w, lf in (
        ([(40, 80), (52, 62), (60, 42), (64, 24)], 0.120, 0.014),
        ([(34, 82), (44, 64), (50, 44), (52, 30)], 0.110, 0.016),
        ([(14, 88), (-34, 80), (-80, 64), (-104, 42)], 0.150, 0.016),          # crown cover
        ([(28, 84), (-6, 74), (-46, 60), (-76, 40), (-90, 20)], 0.140, 0.020),
        ([(30, 80), (6, 66), (-24, 52), (-52, 36), (-68, 18)], 0.140, 0.024),
        ([(28, 76), (12, 60), (-12, 48), (-36, 36), (-50, 26)], 0.130, 0.026),
        ([(32, 72), (22, 58), (4, 48), (-16, 40)], 0.120, 0.028)):            # front: lifted off the forehead
    petal(b, ctrl, w=w, th=0.040, lift=lf, cup=0.03, inner=0.14, wpeak=0.32, tp=0.9)
objs['Hair_Bangs'] = build_obj("Hair_Bangs", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Bangs')
finish_hair(('Hair_Base', 'Hair_Back', 'Hair_Bangs'))

use('lib/face.py')

# ---- rig ----------------------------------------------------------------------------------
EXTRA_EDIT_BONES, EXTRA_POSE = [], []
use('lib/rig.py')
skin_face(('Hair_Base', 'Hair_Back', 'Hair_Bangs'))
skin(objs['Torso'], C=spine_low + neck[:1], power=4)
for nm in ('Hem', 'Snaps', 'Placket', 'Patch'):
    skin(objs[nm], C=spine_low, power=4)
skin(objs['Collar'], C=spine_low[2:] + neck, power=4)
skin(objs['Cuffs'], L=ARM_L, R=ARM_R, power=5)
skin_limbs()

use('lib/finish.py')
finish_character({'Hair_Bangs': 0.0046, 'Hair_Back': 0.0046, 'Hair_Base': 0.0050, 'Hands': 0.0035, 'Neck': 0.0035,
                  'Shoes': 0.0040, 'Collar': 0.0040, 'Hem': 0.0040, 'Snaps': 0.0020, 'Placket': 0.0015,
                  'Patch': 0.0025, 'Cuffs': 0.0035},
                 thickness={'Hair_Base': (0.020, -1.0)})
