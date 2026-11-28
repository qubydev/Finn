"""
Blonde boy: main male character (teal hoodie, solid stylised blonde hair).
Build:  blender -b --factory-startup -P src/characters/blonde_boy.py
Output: blonde_boy/blonde_boy.blend      Hair: hair_blonde_boy.py
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # .../video1/src
ROOT = os.path.dirname(SRC)                                             # .../video1

def use(rel):
    """run a shared module in this script's namespace"""
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME, COL_NAME, RIG_NAME = 'blonde_boy', 'BlondeBoy', 'BlondeBoy_Rig'
OUT = os.path.join(ROOT, 'characters', NAME, NAME + '.blend')

# ---- proportions (meters; character faces -Y, +X is the character's LEFT) ----
HEAD_C = Vector((0.0, 0.0, 1.335))
HEAD_R = Vector((0.200, 0.190, 0.205))
NECK_BOT, NECK_TOP = 1.04, 1.25
SHOULDER = Vector((0.176, 0.010, 1.025))
ARM_DIR_DEG = 52.0           # A-pose: degrees below horizontal
UPPER_LEN, FORE_LEN, HAND_LEN = 0.215, 0.200, 0.10
HIP_Z, KNEE_Z, ANKLE_Z = 0.70, 0.37, 0.075
LEG_X = 0.082
OUTLINE_W = 0.0065
EYE_SIZE = (0.0135, 0.0205, 0.006)

PAL = {
    'skin':   ('#F3F0E9', '#C9C7D3'),
    'hoodie': ('#16C5C3', '#0A949C'),
    'hood_in':('#0F9EA4', '#086A72'),
    'hair':   ('#F9D282', '#DDA24E'),
    'pants':  ('#202229', '#0C0D11'),
    'shoe':   ('#F4F4F4', '#BFC4D0'),
    'sole':   ('#BFC3CB', '#8E93A0'),
    'string': ('#F5F3EE', '#C8C8D2'),
    'eye':    ('#2A1E40', '#2A1E40'),
    'tee':    ('#6F95D2', '#4D70AE'),     # day tee: soft blue (duck_print 1 turns it white)
    'duck':   ('#FFD54A', '#E0A920'),
    'beak':   ('#FF8A3D', '#D8661F'),
    'white':  ('#FFFFFF', '#FFFFFF'),
    'mouth':  ('#3E0C18', '#3E0C18'),
    'tongue': ('#E0646B', '#C04B55'),
    'brow':   ('#3A2418', '#3A2418'),
}
OUTLINE_COL = '#151A45'

T_LEVELS = [  # z, half-width, half-depth, yoff, exponent
    (0.640, 0.160, 0.106, 0.005, 3.0),
    (0.665, 0.167, 0.112, 0.005, 3.0),
    (0.700, 0.165, 0.110, 0.005, 3.0),
    (0.800, 0.160, 0.108, 0.005, 3.0),
    (0.900, 0.163, 0.111, 0.008, 3.0),
    (0.980, 0.165, 0.112, 0.010, 3.0),
    (1.030, 0.160, 0.108, 0.012, 2.8),
    (1.060, 0.142, 0.098, 0.012, 2.5),
    (1.085, 0.110, 0.082, 0.012, 2.2),
    (1.100, 0.060, 0.055, 0.010, 2.0),
]

use('lib/core.py')
use('lib/body.py')

# ---- body ---------------------------------------------------------------------
build_head_neck()
build_torso([(0.632, 0.164, 0.110), (0.640, 0.171, 0.116), (0.672, 0.172, 0.117), (0.680, 0.167, 0.112)], 'hoodie')
build_pocket(0.135, 0.118, 0.030, 'hoodie')

# Hood (down) collar ---------------------------------------------------------
b = MeshBuf()
NU = 48
ctrl = []
pts = []; rads = []
for j in range(NU):
    ph = 2 * math.pi * j / NU          # 0 = front
    cph = math.cos(ph)
    rx, ry = 0.078, 0.075
    dip = 0.055 * max(0.0, cph) ** 4
    p = Vector((rx * math.sin(ph), 0.012 - ry * cph + 0.03 * (1 - cph) / 2, 1.095 - dip + 0.01 * (1 - cph) / 2))
    pts.append(p)
    rads.append(0.022 + 0.020 * ((1 - cph) / 2) ** 1.5)
fr = frames_along(pts + pts[:2])
rings = []
for j in range(NU):
    t, n, bb = fr[j]
    t = (pts[(j + 1) % NU] - pts[j - 1]).normalized()
    out = Vector((pts[j].x, pts[j].y - 0.012, 0)).normalized()
    up = t.cross(out).normalized()
    ring = []
    for k in range(16):
        a = 2 * math.pi * k / 16
        ring.append(pts[j] + (out * math.cos(a) * 1.15 + up * math.sin(a)) * rads[j])
    rings.append(ring)
rings.append(rings[0])
b.add_grid(rings)
# hood flap on back
add_ellipsoid(b, Vector((0, 0.118, 0.985)), Vector((0.13, 0.045, 0.115)),
              Matrix.Rotation(math.radians(-12), 3, 'X'), nu=32, nv=16)
objs['Hood_Down'] = build_obj("Hood_Down", b.v, b.f, ['hoodie'], b.fm)

# Hood (up) -----------------------------------------------------------------
# surface of revolution around the forward axis -> smooth face opening
HC = HEAD_C + Vector((0, 0.036, 0.030))
HRAD = Vector((0.278, 0.282, 0.292))
NA, NP = 30, 72
A_MAX = math.radians(122)
rings = []
for i in range(1, NA + 1):
    al = A_MAX * i / NA
    ring = []
    for j in range(NP):
        ph = 2 * math.pi * j / NP
        x = math.sin(al) * math.cos(ph)
        z = math.sin(al) * math.sin(ph)
        y = math.cos(al)
        # pointed peak at the top-front like a real hood
        peak = 0.06 * max(0.0, z) ** 3 * max(0.0, -y + 0.3)
        lz = z * HRAD.z + peak
        if lz < 0:
            lz *= 1.38
            x *= 1.0 + 0.18 * (-z)
        ring.append(HC + Vector((x * HRAD.x, y * HRAD.y, lz)))
    rings.append(ring)
b = MeshBuf()
b.add_grid(rings, cap0=HC + Vector((0, HRAD.y, 0)))
objs['Hood_Up'] = build_obj("Hood_Up", b.v, b.f, ['hoodie'], b.fm)

# Drawstrings ---------------------------------------------------------------
b = MeshBuf()
for sx in (-1, 1):
    top = torso_surface(0.036 * sx, 1.050, 0.030)
    mid = torso_surface(0.042 * sx, 0.96, 0.016)
    bot = torso_surface(0.047 * sx, 0.875, 0.016)
    p = bezier_pts(top, mid, bot, 10)
    add_tube(b, p, [0.0075] * len(p), nu=10, cap0='flat', cap1='flat')
    add_ellipsoid(b, bot + Vector((0, -0.002, -0.006)), Vector((0.0095, 0.0085, 0.013)), nu=14, nv=8)
objs['Drawstrings'] = build_obj("Drawstrings", b.v, b.f, ['string'], b.fm)

build_sleeves(0.066, 0.010, 0.004, 'hoodie')
build_hands(0.040, (0.033, 0.046, 0.048), 0.086, (0.027, 0.042, 0.036))

# Pants -----------------------------------------------------------------
b = MeshBuf()
for side in (1, -1):
    x = LEG_X * side
    ctrl = [Vector((x * 0.95, 0.0, HIP_Z)), Vector((x, -0.004, (HIP_Z + KNEE_Z) / 2)),
            Vector((x, -0.010, KNEE_Z)), Vector((x, -0.004, (KNEE_Z + ANKLE_Z) / 2)), Vector((x, 0.0, ANKLE_Z - 0.01))]
    p = smooth_poly(ctrl, 24)
    rr = [0.071 + 0.004 * (i / 23) for i in range(24)]
    add_tube(b, p, rr, nu=28, cap0='round', cap1='cuff')
add_ellipsoid(b, Vector((0, 0.005, HIP_Z + 0.005)), Vector((0.150, 0.098, 0.075)), nu=32, nv=14)
objs['Pants'] = build_obj("Pants", b.v, b.f, ['pants'], b.fm)

build_shoes(-0.030, 0.040, (0.054, 0.098, 0.042), (0.058, 0.103, 0.013))

use('characters/hair_blonde_boy.py')
use('lib/face.py')
use('lib/outfit.py')

# ---- wardrobe extras: crew-neck collar for the sleep tee + the cartoon duck print --------------
build_ring_collar('tee', name='TeeCollar', rx=0.062, ry=0.060, r0=0.010, r1=0.002, z=1.097, dip=0.03, tall=1.2)

# a REAL t-shirt shape (slimmer torso, short sleeves, bare forearms) instead of recolouring the hoodie
TS = 0.93
b = MeshBuf()
rings = [superellipse_ring(z, a * TS, d * TS, yo, n) for (z, a, d, yo, n) in T_LEVELS]
dense = []
for i in range(len(rings) - 1):
    for k in range(3):
        dense.append([ra.lerp(rb, k / 3) for ra, rb in zip(rings[i], rings[i + 1])])
dense.append(rings[-1])
hem = [superellipse_ring(z, a, d, 0.005, 3.0) for (z, a, d) in ((0.652, 0.156, 0.104), (0.658, 0.160, 0.107), (0.676, 0.159, 0.106))]
b.add_grid(hem + dense, cap1=Vector((0, 0.01, 1.102)))
objs['TeeTorso'] = build_obj('TeeTorso', b.v, b.f, ['tee'], b.fm)
b = MeshBuf(); ba = MeshBuf()
for side in (1, -1):
    S, E, W, H_, d = arm_points(side)
    sl_end = S.lerp(E, 0.48)
    p = smooth_poly([S, S.lerp(E, 0.25), sl_end], 10)
    add_tube(b, p, [0.064 - 0.002 * i / 9 for i in range(10)], nu=26, cap0='round', cap1='cuff')
    pa = smooth_poly([S.lerp(E, 0.40), E, E.lerp(W, 0.5), W], 18)
    add_tube(ba, pa, [0.040 - 0.006 * i / 17 for i in range(18)], nu=18, cap0='flat', cap1='flat')
objs['TeeSleeves'] = build_obj('TeeSleeves', b.v, b.f, ['tee'], b.fm)
objs['Arms'] = build_obj('Arms', ba.v, ba.f, ['skin'], ba.fm)
b = MeshBuf()
dc = torso_surface(0.0, 0.905, 0.010)
fr = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).transposed()       # flat on the chest, facing -Y
add_ellipsoid(b, dc + Vector((0.0, 0, -0.012)), Vector((0.052, 0.040, 0.006)), fr, nu=24, nv=8, mat=0)     # body
add_ellipsoid(b, dc + Vector((-0.032, -0.002, 0.035)), Vector((0.028, 0.028, 0.006)), fr, nu=20, nv=8, mat=0)  # head
add_ellipsoid(b, dc + Vector((0.030, -0.003, -0.004)), Vector((0.022, 0.012, 0.004)), fr, nu=16, nv=6, mat=0)   # wing
add_ellipsoid(b, dc + Vector((-0.064, -0.003, 0.030)), Vector((0.014, 0.008, 0.004)), fr, nu=14, nv=6, mat=1)   # beak
add_ellipsoid(b, dc + Vector((-0.040, -0.008, 0.044)), Vector((0.005, 0.005, 0.003)), fr, nu=10, nv=6, mat=2)   # eye
objs['DuckPrint'] = build_obj('DuckPrint', b.v, b.f, ['duck', 'beak', 'eye'], b.fm)

# ---- rig ------------------------------------------------------------------------
EXTRA_EDIT_BONES, EXTRA_POSE = [], []
use('lib/rig.py')

skin(objs['Head'], C=headb)
skin(objs['Hair_Bangs'], C=headb)
skin(objs['Hair_Base'], C=headb)
skin(objs['Hair_Back'], C=headb)
skin(objs['Hair_Temple'], C=headb)
skin(objs['Neck'], C=neck + headb, power=4)
skin(objs['Torso'], C=spine_low + neck[:1], power=4)
skin(objs['Pocket'], C=spine_low, power=4)
skin(objs['Hood_Down'], C=spine_low[2:] + neck, power=4)
skin(objs['Drawstrings'], C=spine_low[1:], power=4)
skin(objs['Hood_Up'], C=headb + neck, power=3)
skin(objs['Sleeves'], L=ARM_L, R=ARM_R, power=5)
skin(objs['Hands'], L=HAND_L, R=HAND_R, power=6)
skin(objs['Pants'], C=spine_low[:1], L=LEG_L, R=LEG_R, power=5)
skin(objs['Shoes'], L=FOOT_L, R=FOOT_R, power=6)
skin(objs['Eye.L'], C=['DEF-eye.L'] if 'DEF-eye.L' in DEF else headb)
skin(objs['Eye.R'], C=['DEF-eye.R'] if 'DEF-eye.R' in DEF else headb)
skin(objs['Brow.L'], C=['DEF-brow.L'] if 'DEF-brow.L' in DEF else headb)
skin(objs['Brow.R'], C=['DEF-brow.R'] if 'DEF-brow.R' in DEF else headb)
skin(objs['Mouth'], C=['DEF-mouth'] if 'DEF-mouth' in DEF else headb)
for nm in ('Sweat', 'Blush'):
    skin(objs[nm], C=headb)
skin(objs['TeeCollar'], C=spine_low[2:] + neck, power=4)
skin(objs['TeeTorso'], C=spine_low + neck[:1], power=4)
skin(objs['TeeSleeves'], L=ARM_L, R=ARM_R, power=5)
skin(objs['Arms'], L=ARM_L, R=ARM_R, power=5)
skin(objs['DuckPrint'], C=spine_low, power=4)


use('lib/finish.py')
apply_outlines(
    {'Hair_Bangs': 0.0048, 'Hair_Back': 0.0048, 'Hair_Temple': 0.0048, 'Hair_Base': 0.0055, 'Drawstrings': 0.0025,
     'Hands': 0.0035, 'Pocket': 0.0030, 'Neck': 0.0035, 'Shoes': 0.0040, 'Hood_Down': 0.0045},
    no_outline={'Eye.L', 'Eye.R', 'Brow.L', 'Brow.R', 'Mouth', 'Blush'},
    thickness={'Hood_Up': (0.022, 1.0), 'Hair_Base': (0.020, -1.0)})
add_props(dict(FACE_PROPS, hood_up=0, outfit=0, duck_print=0, pajamas=0))
face_drivers()
# hood toggle: swap hood up/down, hide the outer hair layers inside the hood
for path in ('hide_viewport', 'hide_render'):
    drive(objs['Hood_Up'], path, 'h < 0.5', [('h', 'hood_up')])
    drive(objs['Hood_Down'], path, 'h > 0.5 or o > 0.5', [('h', 'hood_up'), ('o', 'outfit')])
    for nm in ('Hair_Back', 'Hair_Temple'):
        drive(objs[nm], path, 'h > 0.5', [('h', 'hood_up')])
# outfit 1 = long-sleeve sleep tee (duck_print shows the duck); pajamas 1 = soft blue PJ pants
drive_mat_colors(MATS['tee'], '#F4F2EE', '#C9C6D2', 'duck_print')       # duck shirt is white
drive_mat_colors(MATS['pants'], '#9A9CB0', '#73758A', 'pajamas')   # soft grey PJ pants
for nm in ('Pocket', 'Drawstrings', 'Torso', 'Sleeves'):
    drive_vis(objs[nm], 'o > 0.5', [('o', 'outfit')])
for nm in ('TeeCollar', 'TeeTorso', 'TeeSleeves', 'Arms'):
    drive_vis(objs[nm], 'o < 0.5', [('o', 'outfit')])
drive_vis(objs['DuckPrint'], 'o < 0.5 or d < 0.5', [('o', 'outfit'), ('d', 'duck_print')])
finalize()
