"""
Mia: background student / extra (lilac sweater over a white collar, dark-wash jeans, black bob with a fringe). Built from mom.py.
Build:  blender -b --factory-startup -P src/characters/student_mia.py
Output: characters/student_mia/student_mia.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # .../video1/src
ROOT = os.path.dirname(SRC)                                             # .../video1

def use(rel):
    """run a shared module in this script's namespace"""
    exec(open(os.path.join(SRC, rel)).read(), globals())

NAME, COL_NAME, RIG_NAME = 'student_mia', 'StudentMia', 'StudentMia_Rig'
OUT = os.path.join(ROOT, 'characters', NAME, NAME + '.blend')
CHAR_SCALE = 0.97

HEAD_C = Vector((0.0, 0.0, 1.335))
HEAD_R = Vector((0.192, 0.184, 0.206))
NECK_BOT, NECK_TOP = 1.04, 1.25
SHOULDER = Vector((0.164, 0.010, 1.025))
ARM_DIR_DEG = 52.0
UPPER_LEN, FORE_LEN, HAND_LEN = 0.215, 0.200, 0.10
HIP_Z, KNEE_Z, ANKLE_Z = 0.70, 0.37, 0.075
LEG_X = 0.072
OUTLINE_W = 0.0065
EYE_SIZE = (0.0128, 0.0195, 0.006)

PAL = {
    'skin':     ('#F5E1CC', '#D3BBA6'),
    'cardigan': ('#B49BDB', '#8670B3'),
    'top':      ('#FFFFFF', '#D8DCE6'),
    'button':   ('#FFFFFF', '#D8DCE6'),
    'pants':    ('#3B4F7A', '#25334F'),
    'shoe':     ('#F4F4F4', '#BFC4D0'),
    'sole':     ('#E36A7A', '#B04656'),
    'hair':     ('#262130', '#15111C'),
    'eye':      ('#2A1E40', '#2A1E40'),
    'white':    ('#FFFFFF', '#FFFFFF'),
    'mouth':    ('#3E0C18', '#3E0C18'),
    'tongue':   ('#E0646B', '#C04B55'),
    'brow':     ('#1E1A26', '#1E1A26'),
}
OUTLINE_COL = '#151A45'

T_LEVELS = [  # slim, young
    (0.640, 0.156, 0.104, 0.005, 3.0),
    (0.665, 0.158, 0.106, 0.005, 3.0),
    (0.700, 0.154, 0.103, 0.005, 3.0),
    (0.800, 0.142, 0.097, 0.005, 3.0),
    (0.900, 0.154, 0.106, 0.006, 3.0),
    (0.980, 0.156, 0.108, 0.010, 3.0),
    (1.030, 0.150, 0.102, 0.012, 2.8),
    (1.060, 0.133, 0.093, 0.012, 2.5),
    (1.085, 0.102, 0.078, 0.012, 2.2),
    (1.100, 0.058, 0.052, 0.010, 2.0),
]

use('lib/core.py')
use('lib/body.py')
use('lib/outfit.py')

build_head_neck()
# sweater: hem just below the hips
build_torso([(0.632, 0.170, 0.114), (0.600, 0.178, 0.120), (0.596, 0.174, 0.116)], 'cardigan')
# cream top showing in the V of the cardigan
build_front_panel('top', 'Top', 0, 0, 0.880, 1.085, off=0.004,
                  shape=lambda t: (-(0.004 + 0.058 * t ** 1.2), 0.004 + 0.058 * t ** 1.2))
build_buttons('button', 'Buttons', [0.850, 0.790, 0.730, 0.670], off=0.006, r=0.0080)
# cardigan front opening line
b = MeshBuf()
zp = [torso_surface(0.0, z, 0.002) for z in [0.885 - 0.285 * i / 15 for i in range(16)]]
add_tube(b, zp, [0.0020] * len(zp), nu=8, cap0='flat', cap1='flat')
objs['Seam'] = build_obj("Seam", b.v, b.f, ['sole'], b.fm)

build_sleeves(0.060, 0.010, 0.003, 'cardigan')
build_hands(0.038, (0.030, 0.042, 0.044), 0.080, (0.025, 0.038, 0.033))
build_pants('pants', 0.060, 0.056, hip=(0.152, 0.100, 0.075))
build_shoes(-0.024, 0.030, (0.044, 0.086, 0.028), (0.047, 0.090, 0.010))

# ---- hair: chin-length black bob, side-swept fringe ----------------------------------------
HAIR_COL = {'base': '#2C2638', 'shade': '#1D1826', 'deep': '#100D16', 'hi': '#5E5478'}
CAP = (0.014, 0.050, 0.044, 0.030)
HAIRLINE = [(0, 40), (40, 34), (70, 12), (100, -10), (150, -20), (180, -24)]
use('lib/hair.py')

b = MeshBuf()
# bob: locks fall from the crown to the jaw line; tips turn out slightly
for az_c in (180, 166, -166, 152, -152, 138, -138):
    sg = 1 if az_c > 0 else -1
    petal(b, [(az_c * 0.9, 86), (az_c, 50), (az_c, 4), (az_c + 2 * sg, -34)], w=0.19, th=0.040, lift=0.008,
          flick=0.012, wpeak=0.55, tp=0.45, inner=0.2, cup=0.03)
for sg in (1, -1):
    m = lambda c: [(a_ * sg, e_) for (a_, e_) in c]
    petal(b, m([(110, 86), (118, 52), (122, 8), (124, -36)]), w=0.18, th=0.040, lift=0.008, flick=0.012,
          wpeak=0.55, tp=0.45, inner=0.2, cup=0.03)
    petal(b, m([(76, 84), (90, 50), (96, 6), (98, -38)]), w=0.18, th=0.040, lift=0.010, flick=0.012,
          wpeak=0.55, tp=0.45, inner=0.2, cup=0.03)
    petal(b, m([(50, 82), (64, 48), (70, 6), (70, -36)]), w=0.15, th=0.036, lift=0.012, flick=0.010,
          wpeak=0.55, tp=0.45, inner=0.2, cup=0.03)
objs['Hair_Back'] = build_obj("Hair_Back", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Back')

b = MeshBuf()
# side part at the character's left (az ~ +26); fringe sweeps across to the right temple
for ctrl, w, lf in (
        ([(28, 84), (10, 62), (-18, 44), (-46, 26), (-62, 4)], 0.14, 0.016),
        ([(30, 80), (18, 58), (-6, 40), (-30, 24), (-48, 10)], 0.13, 0.020),
        ([(34, 76), (40, 54), (44, 30), (52, 6)], 0.12, 0.016),
        ([(-4, 86), (-30, 66), (-52, 44), (-66, 20)], 0.13, 0.014)):
    petal(b, ctrl, w=w, th=0.036, lift=lf, cup=0.03, inner=0.14, wpeak=0.32, tp=1.0)
objs['Hair_Bangs'] = build_obj("Hair_Bangs", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Bangs')
finish_hair(('Hair_Base', 'Hair_Back', 'Hair_Bangs'))

use('lib/face.py')
build_lashes()

# ---- rig ------------------------------------------------------------------------------------
EXTRA_EDIT_BONES, EXTRA_POSE = [], []
use('lib/rig.py')
skin_face(('Hair_Base', 'Hair_Back', 'Hair_Bangs'))
skin(objs['Torso'], C=spine_low + neck[:1], power=4)
for nm in ('Top', 'Buttons', 'Seam'):
    skin(objs[nm], C=spine_low, power=4)
skin_limbs()

use('lib/finish.py')
finish_character({'Hair_Back': 0.0045, 'Hair_Bangs': 0.0045, 'Hair_Base': 0.0050, 'Hands': 0.0035,
                  'Neck': 0.0035, 'Shoes': 0.0035, 'Top': 0.0025, 'Buttons': 0.0020, 'Seam': 0.0010},
                 thickness={'Hair_Base': (0.020, -1.0)})
