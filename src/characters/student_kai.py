"""
Kai: background student / extra (sage-green hoodie, black joggers, white sneakers, short tight black curls).
Usually seen with PROP_Acc_Headphones (`wear` in shot.py). Built from leo.py.
Build:  blender -b --factory-startup -P src/characters/student_kai.py
Output: characters/student_kai/student_kai.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # .../video1/src
ROOT = os.path.dirname(SRC)                                             # .../video1

def use(rel):
    """run a shared module in this script's namespace"""
    exec(open(os.path.join(SRC, rel)).read(), globals())

NAME, COL_NAME, RIG_NAME = 'student_kai', 'StudentKai', 'StudentKai_Rig'
OUT = os.path.join(ROOT, 'characters', NAME, NAME + '.blend')
CHAR_SCALE = 1.03

HEAD_C = Vector((0.0, 0.0, 1.335))
HEAD_R = Vector((0.205, 0.192, 0.200))
NECK_BOT, NECK_TOP = 1.04, 1.25
SHOULDER = Vector((0.182, 0.010, 1.025))
ARM_DIR_DEG = 52.0
UPPER_LEN, FORE_LEN, HAND_LEN = 0.215, 0.200, 0.10
HIP_Z, KNEE_Z, ANKLE_Z = 0.70, 0.37, 0.075
LEG_X = 0.088
OUTLINE_W = 0.0065
EYE_SIZE = (0.0130, 0.0190, 0.006)

PAL = {
    'skin':   ('#B98560', '#8E5F40'),
    'hoodie': ('#8DB596', '#5E8A6A'),
    'pants':  ('#33363F', '#1E2027'),
    'shoe':   ('#F4F4F4', '#BFC4D0'),
    'sole':   ('#F4F4F4', '#BFC4D0'),
    'string': ('#F5F3EE', '#C8C8D2'),
    'hair':   ('#2A211E', '#16100D'),
    'eye':    ('#2A1E40', '#2A1E40'),
    'white':  ('#FFFFFF', '#FFFFFF'),
    'mouth':  ('#3E0C18', '#3E0C18'),
    'tongue': ('#E0646B', '#C04B55'),
    'brow':   ('#1A1210', '#1A1210'),
}
OUTLINE_COL = '#151A45'

T_LEVELS = [  # same build as Leo, slimmer belly
    (0.640, 0.168, 0.114, 0.002, 3.0),
    (0.665, 0.176, 0.122, 0.000, 3.0),
    (0.700, 0.168, 0.114, 0.002, 2.9),
    (0.800, 0.166, 0.112, 0.002, 2.9),
    (0.900, 0.170, 0.114, 0.004, 2.9),
    (0.980, 0.172, 0.116, 0.008, 3.0),
    (1.030, 0.166, 0.110, 0.012, 2.8),
    (1.060, 0.146, 0.099, 0.012, 2.5),
    (1.085, 0.112, 0.083, 0.012, 2.2),
    (1.100, 0.060, 0.055, 0.010, 2.0),
]

use('lib/core.py')
use('lib/body.py')
use('lib/outfit.py')

build_head_neck()
build_torso([(0.632, 0.172, 0.118), (0.640, 0.180, 0.124), (0.672, 0.183, 0.128), (0.680, 0.178, 0.124)], 'hoodie')
build_pocket(0.130, 0.122, 0.030, 'hoodie')
build_hood_collar('hoodie')
b = MeshBuf()
for sx in (-1, 1):
    top = torso_surface(0.036 * sx, 1.050, 0.030)
    mid = torso_surface(0.044 * sx, 0.96, 0.018)
    bot = torso_surface(0.050 * sx, 0.880, 0.018)
    p = bezier_pts(top, mid, bot, 10)
    add_tube(b, p, [0.0075] * len(p), nu=10, cap0='flat', cap1='flat')
    add_ellipsoid(b, bot + Vector((0, -0.002, -0.006)), Vector((0.0095, 0.0085, 0.013)), nu=14, nv=8)
objs['Drawstrings'] = build_obj("Drawstrings", b.v, b.f, ['string'], b.fm)
build_sleeves(0.070, 0.010, 0.004, 'hoodie')
build_hands(0.040, (0.034, 0.047, 0.049), 0.087, (0.028, 0.043, 0.037))
build_pants('pants', 0.074, 0.079, hip=(0.160, 0.106, 0.078))
build_shoes(-0.032, 0.042, (0.058, 0.102, 0.045), (0.062, 0.107, 0.014))

# ---- hair: short, tight black curls (close to the head) --------------------------------------------------------------
HAIR_COL = {'base': '#2E2420', 'shade': '#1E1714', 'deep': '#100B09', 'hi': '#5A4A42'}
CAP = (0.012, 0.040, 0.030, 0.022)
HAIRLINE = [(0, 44), (40, 40), (70, 20), (100, 2), (150, -10), (180, -14)]
use('lib/hair.py')

b = MeshBuf()
rng = [0.0]
def rnd():
    rng[0] += 1
    return (math.sin(rng[0] * 12.9898 + 4.1) * 43758.5453) % 1.0

def curl(az, el, size, sink=0.006, squash=0.62):
    d = hdir(az, el)
    p, n = surf(az, el, cap_off(d) - sink)
    rot = frame_from_normal(n) @ Matrix.Rotation(rnd() * math.pi, 3, 'Z')
    s = size * (0.85 + 0.3 * rnd())
    add_ellipsoid(b, p, Vector((s, s * (0.9 + 0.2 * rnd()), s * squash)), rot, nu=20, nv=12)

N_ = 210                                   # fibonacci-sphere spread over the hair region
for k in range(N_):
    z = 1 - 2 * (k + 0.5) / N_
    el = math.degrees(math.asin(z))
    az = (k * 137.508) % 360 - 180
    if el < hairline(az) + 6:
        continue
    curl(az, el, 0.028 if el < 60 else 0.032, sink=0.008, squash=0.55)
for az in range(-70, 71, 10):              # fringe row: curls tumbling over the forehead / temples
    curl(az + 4 * (rnd() - 0.5), hairline(az) + 4, 0.024, sink=0.004, squash=0.6)
for az in range(80, 181, 16):              # lower ring at the back + sides
    for sg in (1, -1):
        curl(az * sg, hairline(az) + 5, 0.028, sink=0.006)
objs['Hair_Curls'] = build_obj("Hair_Curls", b.v, b.f, ['hair'], b.fm)
finish_hair(('Hair_Base', 'Hair_Curls'))

use('lib/face.py')

# ---- rig ------------------------------------------------------------------------------
EXTRA_EDIT_BONES, EXTRA_POSE = [], []
use('lib/rig.py')
skin_face(('Hair_Base', 'Hair_Curls'))
skin(objs['Torso'], C=spine_low + neck[:1], power=4)
skin(objs['Pocket'], C=spine_low, power=4)
skin(objs['Hood_Down'], C=spine_low[2:] + neck, power=4)
skin(objs['Drawstrings'], C=spine_low[1:], power=4)
skin_limbs()

use('lib/finish.py')
finish_character({'Hair_Curls': 0.0042, 'Hair_Base': 0.0050, 'Drawstrings': 0.0025, 'Hands': 0.0035,
                  'Pocket': 0.0030, 'Neck': 0.0035, 'Shoes': 0.0040, 'Hood_Down': 0.0045},
                 thickness={'Hair_Base': (0.020, -1.0)})
