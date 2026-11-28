"""
Mrs. Hart: Ivy's mom, works late (navy blazer, white blouse, grey pencil skirt, red hair in a high
bun with a pencil stuck through it, glasses).
Build:  blender -b --factory-startup -P src/characters/mrs_hart.py
Output: mrs_hart/mrs_hart.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # .../video1/src
ROOT = os.path.dirname(SRC)                                             # .../video1

def use(rel):
    """run a shared module in this script's namespace"""
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME, COL_NAME, RIG_NAME = 'mrs_hart', 'MrsHart', 'MrsHart_Rig'
OUT = os.path.join(ROOT, 'characters', NAME, NAME + '.blend')
CHAR_SCALE = 1.08

HEAD_C = Vector((0.0, 0.0, 1.335))
HEAD_R = Vector((0.190, 0.184, 0.208))
NECK_BOT, NECK_TOP = 1.04, 1.25
SHOULDER = Vector((0.168, 0.010, 1.028))
ARM_DIR_DEG = 52.0
UPPER_LEN, FORE_LEN, HAND_LEN = 0.215, 0.200, 0.10
HIP_Z, KNEE_Z, ANKLE_Z = 0.70, 0.37, 0.075
LEG_X = 0.064
OUTLINE_W = 0.0065
EYE_SIZE = (0.0132, 0.0200, 0.006)

PAL = {
    'skin':    ('#F5EEE6', '#D0C4C6'),
    'blazer':  ('#2C3A66', '#1A2445'),
    'blouse':  ('#FBFBFB', '#CDD0DA'),
    'skirt':   ('#5A5D69', '#3A3C45'),
    'button':  ('#E9C46A', '#B88E35'),
    'shoe':    ('#22232B', '#101116'),
    'sole':    ('#22232B', '#101116'),
    'frame':   ('#5A1E2E', '#3A1420'),
    'pencil':  ('#F6C453', '#C68F2A'),
    'eraser':  ('#F08A9A', '#C25E70'),
    'hair':    ('#D9442A', '#A82C18'),
    'eye':     ('#2A1E40', '#2A1E40'),
    'white':   ('#FFFFFF', '#FFFFFF'),
    'mouth':   ('#3E0C18', '#3E0C18'),
    'tongue':  ('#E0646B', '#C04B55'),
    'brow':    ('#7A2414', '#7A2414'),
}
OUTLINE_COL = '#151A45'

T_LEVELS = [  # tailored: cinched waist
    (0.640, 0.150, 0.102, 0.005, 3.0),
    (0.665, 0.156, 0.106, 0.005, 3.0),
    (0.700, 0.150, 0.102, 0.005, 3.0),
    (0.800, 0.136, 0.094, 0.005, 3.0),
    (0.900, 0.150, 0.104, 0.008, 3.0),
    (0.980, 0.156, 0.106, 0.010, 3.0),
    (1.030, 0.152, 0.102, 0.012, 2.8),
    (1.060, 0.134, 0.093, 0.012, 2.5),
    (1.085, 0.103, 0.079, 0.012, 2.2),
    (1.100, 0.058, 0.052, 0.010, 2.0),
]

use('lib/core.py')
use('lib/body.py')
use('lib/outfit.py')

build_head_neck()
build_torso([(0.632, 0.158, 0.108), (0.640, 0.163, 0.112), (0.668, 0.164, 0.113), (0.676, 0.158, 0.108)], 'blazer')
build_front_panel('blouse', 'Blouse', 0, 0, 0.860, 1.085, off=0.004,
                  shape=lambda t: (-(0.003 + 0.052 * t ** 1.1), 0.003 + 0.052 * t ** 1.1))
build_shirt_collar('blouse', tip=(0.060, 1.030), spread=1.1)
build_buttons('button', 'Buttons', [0.830, 0.760], off=0.006, r=0.0085)
# lapel edges
b = MeshBuf()
for sx in (-1, 1):
    zp = [torso_surface(sx * (0.004 + 0.056 * t ** 1.1), 0.860 + 0.225 * t, 0.006) for t in [i / 15 for i in range(16)]]
    add_tube(b, zp, [0.0030] * len(zp), nu=8, cap0='flat', cap1='flat')
objs['Lapels'] = build_obj("Lapels", b.v, b.f, ['blazer'], b.fm)

build_sleeves(0.058, 0.008, 0.003, 'blazer')
build_hands(0.038, (0.030, 0.042, 0.044), 0.080, (0.025, 0.038, 0.033))
build_skirt('skirt', z0=0.705, length=0.300, ax0=0.148, ay0=0.100, flare=(-0.022, -0.012), pleats=0)
build_legs('skin', r=0.038)
build_shoes(-0.024, 0.030, (0.042, 0.086, 0.028), (0.044, 0.088, 0.012))

# ---- hair: sleek, swept up into a high bun --------------------------------------------------
HAIR_COL = {'base': '#E04A2A', 'shade': '#B5301A', 'deep': '#86200F', 'hi': '#FF9F78'}
CAP = (0.010, 0.036, 0.016, 0.016)
CAP_EDGE = (0.97, 0.0)
HAIRLINE = [(0, 38), (40, 34), (70, 12), (100, -6), (150, -16), (180, -20)]
use('lib/hair.py')

BUN_AZ, BUN_EL = 180, 50
b = MeshBuf()
# swept-up locks: hairline -> bun base
for a in (-150, -125, -100, 100, 125, 150):   # front stays a sleek smooth cap
    sg = 1 if a >= 0 else -1
    if abs(a) < 100:      # front: straight back over the crown
        ctrl = [(a * 0.9, 70), (a * 0.6, 86), (sg * (180 - abs(a) * 0.3), BUN_EL + 8)]
    else:                 # sides: diagonally up and back
        ctrl = [(a, hairline(a) + 26), (a + sg * 0.4 * (180 - abs(a)), 28), (sg * (180 - (180 - abs(a)) * 0.3), BUN_EL - 2)]
    petal(b, ctrl, w=0.16, th=0.030, lift=0.006, root_sink=0.045, wpeak=0.35, tp=1.2, inner=0.15, cup=0.03,
          tip_off=0.040)
for a in (160, -160, 180):
    petal(b, [(a, hairline(a) + 12), (a, 20), (a, BUN_EL - 6)], w=0.17, th=0.030, lift=0.006, root_sink=0.045,
          wpeak=0.35, tp=1.2, inner=0.15, cup=0.03, tip_off=0.040)
objs['Hair_Swept'] = build_obj("Hair_Swept", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Swept')

b = MeshBuf()
# loose face-framing strands
for sg in (1, -1):
    petal(b, [(58 * sg, 34), (68 * sg, 14), (71 * sg, -6), (69 * sg, -24)], w=0.050, th=0.016, lift=0.003,
          root_sink=0.020, wpeak=0.25, tp=1.0, inner=0.14, cup=0.02, flick=0.010)
objs['Hair_Strands'] = build_obj("Hair_Strands", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Strands')

# bun: two stacked lobes + a pencil stuck through it
bp, bn = surf(BUN_AZ, BUN_EL, cap_off(hdir(BUN_AZ, BUN_EL)) + 0.036)
rot = frame_from_normal(bn)
b = MeshBuf()
add_ellipsoid(b, bp, Vector((0.078, 0.070, 0.056)), rot, nu=32, nv=16)
add_ellipsoid(b, bp + bn * 0.040 + rot.col[1] * 0.006, Vector((0.050, 0.046, 0.034)), rot, nu=28, nv=14)
objs['Hair_Bun'] = build_obj("Hair_Bun", b.v, b.f, ['hair'], b.fm)
b = MeshBuf()
pdir = (rot.col[0] * 1.0 + rot.col[1] * 0.45).normalized()
p0 = bp + bn * 0.030 - pdir * 0.120
p1 = bp + bn * 0.030 + pdir * 0.105
add_tube(b, [p0.lerp(p1, i / 6) for i in range(7)], [0.0075] * 7, nu=6, cap0='flat', cap1='flat', mat=0)
add_tube(b, [p1, p1 + pdir * 0.018], [0.0075, 0.0075], nu=12, cap0='flat', cap1='round', mat=1)
add_tube(b, [p0 - pdir * 0.022, p0], [0.0010, 0.0072], nu=8, cap0='flat', cap1='flat', mat=0)
objs['Pencil'] = build_obj("Pencil", b.v, b.f, ['pencil', 'eraser'], b.fm, smooth=False)
finish_hair(('Hair_Base', 'Hair_Swept', 'Hair_Strands', 'Hair_Bun'))

use('lib/face.py')
build_lashes()
build_glasses('frame')

# ---- rig ----------------------------------------------------------------------------------
EXTRA_EDIT_BONES, EXTRA_POSE = [], []
use('lib/rig.py')
skin_face(('Hair_Base', 'Hair_Swept', 'Hair_Strands', 'Hair_Bun', 'Pencil', 'Glasses'))
skin(objs['Torso'], C=spine_low + neck[:1], power=4)
for nm in ('Blouse', 'Buttons', 'Lapels'):
    skin(objs[nm], C=spine_low, power=4)
skin(objs['ShirtCollar'], C=spine_low[2:] + neck, power=4)
skin_skirt(objs['Skirt'], leg=0.75, z_hi=0.66, z_lo=0.42)
skin_limbs(legs=('Legs',))

use('lib/finish.py')
finish_character({'Hair_Swept': 0.0042, 'Hair_Strands': 0.0030, 'Hair_Bun': 0.0045, 'Hair_Base': 0.0050,
                  'Pencil': 0.0022, 'Glasses': 0.0012, 'Hands': 0.0035, 'Neck': 0.0035, 'Shoes': 0.0035,
                  'Blouse': 0.0025, 'ShirtCollar': 0.0028, 'Buttons': 0.0020, 'Lapels': 0.0018,
                  'Skirt': 0.0050, 'Legs': 0.0040},
                 thickness={'Hair_Base': (0.020, -1.0)})
