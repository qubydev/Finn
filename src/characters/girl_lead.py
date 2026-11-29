"""
Girl lead: main female character (green jacket, skirt, long wavy red hair with soft-body physics).
Build:  blender -b --factory-startup -P src/characters/girl_lead.py
Output: girl_lead/girl_lead.blend      Hair: hair_girl_lead.py
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # .../video1/src
ROOT = os.path.dirname(SRC)                                             # .../video1

def use(rel):
    """run a shared module in this script's namespace"""
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME, COL_NAME, RIG_NAME = 'girl_lead', 'GirlLead', 'GirlLead_Rig'
OUT = os.path.join(ROOT, 'characters', NAME, NAME + '.blend')

# ---- proportions (meters; character faces -Y, +X is the character's LEFT) ----
HEAD_C = Vector((0.0, 0.0, 1.335))
HEAD_R = Vector((0.200, 0.190, 0.205))
NECK_BOT, NECK_TOP = 1.04, 1.25
SHOULDER = Vector((0.166, 0.010, 1.025))
ARM_DIR_DEG = 52.0           # A-pose: degrees below horizontal
UPPER_LEN, FORE_LEN, HAND_LEN = 0.215, 0.200, 0.10
HIP_Z, KNEE_Z, ANKLE_Z = 0.70, 0.37, 0.075
LEG_X = 0.068
OUTLINE_W = 0.0065
EYE_SIZE = (0.0140, 0.0215, 0.006)

PAL = {
    'skin':   ('#F3F0E9', '#C9C7D3'),
    'jacket': ('#22924A', '#13602F'),
    'zip':    ('#0E3D20', '#0A2A16'),
    'collar': ('#F7F6F2', '#C9C9D4'),
    'hair':   ('#F6CB62', '#DDA04A'),
    'skirt':  ('#2A2A33', '#121217'),
    'sock':   ('#FAFAFA', '#C9CBD5'),
    'shoe':   ('#30313A', '#16171C'),
    'sole':   ('#F2F2F2', '#BFC3CB'),
    'clip':   ('#FF7AA8', '#D94F82'),   # pink clip (gold vanished on blonde hair)
    'string': ('#F5F3EE', '#C8C8D2'),
    'eye':    ('#2A1E40', '#2A1E40'),
    'white':  ('#FFFFFF', '#FFFFFF'),
    'mouth':  ('#3E0C18', '#3E0C18'),
    'tongue': ('#E0646B', '#C04B55'),
    'brow':   ('#8A5A2E', '#8A5A2E'),
    'dress':  ('#0E9A6E', '#08684A'),   # the green dress: deeper emerald than the everyday jacket
    'sash':   ('#075238', '#04382A'),
    'gold':   ('#F4CE6A', '#C9993A'),
}
OUTLINE_COL = '#151A45'

T_LEVELS = [  # z, half-width, half-depth, yoff, exponent
    (0.640, 0.150, 0.100, 0.005, 3.0),
    (0.665, 0.155, 0.104, 0.005, 3.0),
    (0.700, 0.150, 0.100, 0.005, 3.0),
    (0.800, 0.141, 0.095, 0.005, 3.0),
    (0.900, 0.150, 0.102, 0.008, 3.0),
    (0.980, 0.153, 0.104, 0.010, 3.0),
    (1.030, 0.148, 0.100, 0.012, 2.8),
    (1.060, 0.132, 0.092, 0.012, 2.5),
    (1.085, 0.102, 0.078, 0.012, 2.2),
    (1.100, 0.058, 0.052, 0.010, 2.0),
]

use('lib/core.py')
use('lib/body.py')

# ---- body ---------------------------------------------------------------------
build_head_neck()
build_torso([(0.632, 0.154, 0.104), (0.640, 0.160, 0.109), (0.672, 0.161, 0.110), (0.680, 0.156, 0.105)], 'jacket')
build_pocket(0.120, 0.105, 0.028, 'jacket')

# Jacket collar ----------------------------------------------------------------
b = MeshBuf()
NU = 48
pts = []; rads = []
for j in range(NU):
    ph = 2 * math.pi * j / NU          # 0 = front
    cph = math.cos(ph)
    rx, ry = 0.066, 0.064
    dip = 0.040 * max(0.0, cph) ** 4
    pts.append(Vector((rx * math.sin(ph), 0.010 - ry * cph + 0.012 * (1 - cph) / 2, 1.096 - dip + 0.012 * (1 - cph) / 2)))
    rads.append(0.016 + 0.006 * ((1 - cph) / 2))
rings = []
for j in range(NU):
    t = (pts[(j + 1) % NU] - pts[j - 1]).normalized()
    out = Vector((pts[j].x, pts[j].y - 0.010, 0)).normalized()
    up = t.cross(out).normalized()
    rings.append([pts[j] + (out * math.cos(2 * math.pi * k / 16) * 1.1 + up * math.sin(2 * math.pi * k / 16) * 1.5) * rads[j]
                  for k in range(16)])
rings.append(rings[0])
b.add_grid(rings)
objs['Collar'] = build_obj("Collar", b.v, b.f, ['jacket'], b.fm)

# White shirt collar points (peek out at the neck)
b = MeshBuf()
for sx in (-1, 1):
    tipp = torso_surface(0.054 * sx, 1.040, 0.020)
    a0 = torso_surface(0.004 * sx, 1.070, 0.028)
    a1 = torso_surface(0.034 * sx, 1.098, 0.022)
    nrm = Vector((0, -1, 0.3)).normalized()
    base_i = len(b.v)
    for p in (a0, a1, tipp):
        b.v.append(p + nrm * 0.004)
    for p in (a0, a1, tipp):
        b.v.append(p - nrm * 0.004)
    b.f += [(base_i, base_i + 1, base_i + 2), (base_i + 5, base_i + 4, base_i + 3),
            (base_i, base_i + 3, base_i + 4, base_i + 1), (base_i + 1, base_i + 4, base_i + 5, base_i + 2),
            (base_i + 2, base_i + 5, base_i + 3, base_i)]
    b.fm += [0] * 5
objs['ShirtCollar'] = build_obj("ShirtCollar", b.v, b.f, ['collar'], b.fm, smooth=False)

# Zipper line down the jacket front
b = MeshBuf()
zp = [torso_surface(0.0, z, 0.003) for z in [1.07 - 0.43 * i / 19 for i in range(20)]]
add_tube(b, zp, [0.0034] * len(zp), nu=8, cap0='flat', cap1='flat')
add_ellipsoid(b, torso_surface(0.0, 1.035, 0.008), Vector((0.007, 0.004, 0.011)), nu=12, nv=8)
objs['Zipper'] = build_obj("Zipper", b.v, b.f, ['zip'], b.fm)

build_sleeves(0.058, 0.008, 0.003, 'jacket')
build_hands(0.038, (0.030, 0.042, 0.044), 0.080, (0.025, 0.038, 0.033))

# Skirt (pleated A-line) -----------------------------------------------------------
b = MeshBuf()
SK = 96
rings = []
for i in range(14):
    t = i / 13
    z = 0.705 - 0.205 * t
    ax = 0.140 + 0.072 * t ** 1.1
    ay = 0.095 + 0.062 * t ** 1.1
    ring = []
    for j in range(SK):
        ph = 2 * math.pi * j / SK
        saw = abs(((j / SK) * 16) % 1.0 - 0.5) * 2          # 16 pleats
        r = 1 + 0.055 * (saw - 0.5) * t
        ring.append(Vector((ax * r * math.sin(ph), 0.005 - ay * r * math.cos(ph), z)))
    rings.append(ring)
b.add_grid(rings)
objs['Skirt'] = build_obj("Skirt", b.v, b.f, ['skirt'], b.fm)

# Legs (bare) + socks ---------------------------------------------------------------
b = MeshBuf()
for side in (1, -1):
    x = LEG_X * side
    ctrl = [Vector((x * 0.9, 0.0, 0.66)), Vector((x, -0.004, (HIP_Z + KNEE_Z) / 2)),
            Vector((x, -0.008, KNEE_Z)), Vector((x, -0.002, (KNEE_Z + ANKLE_Z) / 2)), Vector((x, 0.0, ANKLE_Z + 0.01))]
    p = smooth_poly(ctrl, 24)
    rr = [0.040 - 0.009 * (i / 23) + 0.002 * math.sin(math.pi * i / 23) for i in range(24)]
    add_tube(b, p, rr, nu=20, cap0='round', cap1='flat')
objs['Legs'] = build_obj("Legs", b.v, b.f, ['skin'], b.fm)
b = MeshBuf()
for side in (1, -1):
    x = LEG_X * side
    p = [Vector((x, 0.0, ANKLE_Z + 0.050 - 0.06 * i / 5)) for i in range(6)]
    add_tube(b, p, [0.0345] * 6, nu=20, cap0='flat', cap1='flat')
objs['Socks'] = build_obj("Socks", b.v, b.f, ['sock'], b.fm)

build_shoes(-0.026, 0.038, (0.046, 0.088, 0.038), (0.050, 0.093, 0.013))

use('characters/hair_girl_lead.py')
use('lib/face.py')
use('lib/outfit.py')

# ---- wardrobe extras: Finn's oversized teal hoodie (hood roll, strings, long hem) + bare feet ------
build_hood_collar('jacket', name='HoodRoll')
build_skirt('jacket', z0=0.700, length=0.175, ax0=0.162, ay0=0.112, flare=(0.020, 0.014), pleats=0, name='HoodHem')
b = MeshBuf()
for sx in (-1, 1):
    top = torso_surface(0.034 * sx, 1.050, 0.030)
    mid = torso_surface(0.040 * sx, 0.96, 0.016)
    bot = torso_surface(0.044 * sx, 0.875, 0.016)
    p = bezier_pts(top, mid, bot, 10)
    add_tube(b, p, [0.0070] * len(p), nu=10, cap0='flat', cap1='flat')
    add_ellipsoid(b, bot + Vector((0, -0.002, -0.006)), Vector((0.009, 0.008, 0.012)), nu=14, nv=8)
objs['HoodStrings'] = build_obj('HoodStrings', b.v, b.f, ['string'], b.fm)
b = MeshBuf()
for side in (1, -1):
    x = LEG_X * side
    add_ellipsoid(b, Vector((x, -0.035, 0.040)), Vector((0.040, 0.085, 0.034)), nu=24, nv=12)
    add_ellipsoid(b, Vector((x, 0.0, 0.075)), Vector((0.034, 0.040, 0.040)), nu=16, nv=10)
objs['Feet'] = build_obj('Feet', b.v, b.f, ['skin'], b.fm)

# ---- the green dress (rig prop "dress" = 1): fitted bodice with a straight neckline, bare shoulders + arms,
#      knee-length flared skirt, dark sash, thin gold necklace. Hides the jacket, collar, zipper, pocket, skirt, socks.
def _lev(z):
    for i in range(len(T_LEVELS) - 1):
        z0, a0, d0, y0, n0 = T_LEVELS[i]; z1, a1, d1, y1, n1 = T_LEVELS[i + 1]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return (a0 + (a1 - a0) * t, d0 + (d1 - d0) * t, y0 + (y1 - y0) * t, n0 + (n1 - n0) * t)
    return T_LEVELS[-1][1:]
def _shell(z0, z1, grow, n_rows=14):
    rows = []
    for i in range(n_rows):
        z = z0 + (z1 - z0) * i / (n_rows - 1)
        a, d, yo, n = _lev(z)
        rows.append(superellipse_ring(z, a + grow, d + grow, yo, n))
    return rows
b = MeshBuf()      # skin over the shoulders / upper chest (covers the jacket torso there)
b.add_grid(_shell(0.975, 1.100, 0.0035), cap1=Vector((0, 0.01, 1.103)))
objs['DressChest'] = build_obj('DressChest', b.v, b.f, ['skin'], b.fm)
b = MeshBuf()      # bodice
b.add_grid(_shell(0.690, 0.992, 0.0075))
objs['DressBodice'] = build_obj('DressBodice', b.v, b.f, ['dress'], b.fm)
b = MeshBuf()      # sash at the waist
b.add_grid(_shell(0.700, 0.738, 0.0110, 4))
objs['DressSash'] = build_obj('DressSash', b.v, b.f, ['sash'], b.fm)
build_skirt('dress', z0=0.712, length=0.300, ax0=0.152, ay0=0.106, flare=(0.095, 0.080), pleats=0, name='DressSkirt')
b = MeshBuf()      # necklace + tiny pendant
ring = [Vector((0.064 * math.sin(2 * math.pi * k / 40), 0.010 - 0.060 * math.cos(2 * math.pi * k / 40),
                1.092 - 0.026 * max(0.0, math.cos(2 * math.pi * k / 40)) ** 2)) for k in range(41)]
add_tube(b, ring, [0.0022] * len(ring), nu=8, cap0='flat', cap1='flat')
add_ellipsoid(b, Vector((0, -0.054, 1.058)), Vector((0.008, 0.005, 0.010)), nu=12, nv=8)
objs['DressNecklace'] = build_obj('DressNecklace', b.v, b.f, ['gold'], b.fm)
_sl = objs['Sleeves']
build_sleeves(0.036, 0.006, 0.001, 'skin')          # bare arms (only shown with the dress)
objs['DressArms'] = objs['Sleeves']; objs['DressArms'].name = 'DressArms'; objs['Sleeves'] = _sl

# Eyelashes: two flicks at the upper-outer corner of each eye
def lash_geo(side):
    v, f = [], []
    for (th0, ln, ang, w0) in ((38, 0.0075, 52, 0.0030), (14, 0.0080, 28, 0.0030)):
        t0 = math.radians(th0)
        u0, v0 = EYE_RX * 1.05 * math.cos(t0), EYE_RZ * 1.02 * math.sin(t0)
        a = math.radians(ang)
        base_i = len(v)
        for i in range(6):
            s_ = i / 5
            bend = 0.0015 * s_ * s_
            uu = u0 + math.cos(a) * ln * s_ + bend
            vv = v0 + math.sin(a) * ln * s_ - bend * 0.6
            w = w0 * (1 - s_) + 0.0004
            nx, ny = -math.sin(a), math.cos(a)
            for sg in (1, -1):
                v.append(face_uv(EYE_AZ * side, EYE_EL, side * (uu + nx * w * 0.5 * sg), vv + ny * w * 0.5 * sg, 0.0018)[0])
        for i in range(5):
            k = base_i + 2 * i
            f.append((k, k + 2, k + 3, k + 1))
    return v, f
for side in (1, -1):
    v, f = lash_geo(side)
    ob = build_obj("Lash." + ("L" if side > 0 else "R"), v, f, ['eye'], smooth=False)
    ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name="closed")
    _, en = surf(EYE_AZ * side, EYE_EL, 0.0)
    upv = frame_from_normal(en).col[1]
    for i, vtx in enumerate(ob.data.vertices):
        k.data[i].co = vtx.co - upv * 0.013
    objs[ob.name] = ob


# ---- rig: shared rig + five hair chains (posable FK, rigify simple_tentacle) ------------
def girl_hair_bones():
    for cname, cp in HAIR_CHAINS.items():
        prev = 'spine.006'
        for k in range(3):
            nm = cname if k == 0 else '%s.%03d' % (cname, k)
            outv = Vector((cp[k].x, cp[k].y - 0.01, 0)).normalized()
            new_bone(nm, cp[k], cp[k + 1], prev, connect=(k > 0), z=outv)
            prev = nm

def girl_hair_pose():
    hair_c = ensure_coll('Hair', 3)
    for cname in HAIR_CHAINS:
        pb[cname].rigify_type = 'limbs.simple_tentacle'
        for k in range(3):
            hair_c.assign(arm.bones[cname if k == 0 else '%s.%03d' % (cname, k)])

EXTRA_EDIT_BONES, EXTRA_POSE = [girl_hair_bones], [girl_hair_pose]
use('lib/rig.py')

# ---- hair physics bones: PHYS-* deform the hair; they copy the animated DEF hair chain
#      and are then aimed at a soft-body guide strand (secondary motion) ----------------
def chain_names(cname, prefix):
    return [prefix + (cname if k == 0 else '%s.%03d' % (cname, k)) for k in range(3)]

PHYS = {}
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
reb = rig.data.edit_bones
phys_coll = rig.data.collections.new('Hair Physics')
new_phys = []
for cname in HAIR_CHAINS:
    prev = None
    for dn, pn_ in zip(chain_names(cname, 'DEF-'), chain_names(cname, 'PHYS-')):
        src = reb[dn]
        e = reb.new(pn_)
        e.head = src.head.copy(); e.tail = src.tail.copy(); e.roll = src.roll
        e.parent = reb['DEF-spine.006'] if prev is None else prev
        e.use_connect = prev is not None
        e.use_deform = True
        e.bbone_segments = 6
        src.use_deform = False
        prev = e
        new_phys.append(pn_)
    PHYS[cname] = chain_names(cname, 'PHYS-')
bpy.ops.object.mode_set(mode='OBJECT')
for nm in new_phys:
    phys_coll.assign(rig.data.bones[nm])
phys_coll.is_visible = False
DEF = DEF + new_phys

# ---- hair follow: chain root stays on the head, chain orientation blends head <-> chest,
#      so long hair keeps resting on the chest/back when the head turns -----------------
bpy.ops.object.mode_set(mode='EDIT')
reb = rig.data.edit_bones
mch_new = []
for cname in HAIR_CHAINS:
    ctl = reb[cname]
    for suffix, par in (('head', 'ORG-spine.006'), ('chest', 'ORG-spine.003'), ('follow', None)):
        e = reb.new('MCH-%s.%s' % (cname, suffix))
        e.head = ctl.head.copy(); e.tail = ctl.tail.copy(); e.roll = ctl.roll
        e.parent = reb[par] if par else None
        e.use_deform = False
        mch_new.append(e.name)
    ctl.parent = reb['MCH-%s.follow' % cname]
bpy.ops.object.mode_set(mode='OBJECT')
for nm in mch_new:
    phys_coll.assign(rig.data.bones[nm])
FOLLOW_CONS = []
for cname in HAIR_CHAINS:
    f = rig.pose.bones['MCH-%s.follow' % cname]
    c = f.constraints.new('COPY_TRANSFORMS'); c.target = rig; c.subtarget = 'MCH-%s.head' % cname
    c2 = f.constraints.new('COPY_ROTATION'); c2.target = rig; c2.subtarget = 'MCH-%s.chest' % cname
    c2.name = 'Rest On Body'
    FOLLOW_CONS.append(c2)

def skin_hair(ob, chains):
    """head weights on the scalp, smooth hand-off to the hair chains below the departure point"""
    ob.vertex_groups.clear()
    bones = rig.data.bones
    head = 'DEF-spine.006'
    cdefs = {c: PHYS[c] for c in chains}
    groups = {head: ob.vertex_groups.new(name=head)}
    for lst in cdefs.values():
        for n in lst:
            groups[n] = ob.vertex_groups.new(name=n)
    for v in ob.data.vertices:
        p = v.co
        cw = []
        for c, lst in cdefs.items():
            dmin = min(seg_dist(p, bones[n].head_local, bones[n].tail_local) for n in lst)
            cw.append((1.0 / (dmin ** 4 + 1e-12), c))
        tot = sum(w for w, _ in cw)
        weights = {}
        hang = 0.0
        for w, c in cw:
            share = w / tot
            if share < 0.02:
                continue
            lst = cdefs[c]
            zdep = bones[lst[0]].head_local.z
            s_ = smoothstep(zdep + 0.03, zdep - 0.06, p.z)
            bw = [(1.0 / (seg_dist(p, bones[n].head_local, bones[n].tail_local) ** 4 + 1e-12), n) for n in lst]
            bt = sum(x for x, _ in bw)
            for x, n in bw:
                if x / bt > 0.02:
                    weights[n] = weights.get(n, 0.0) + s_ * share * x / bt
            hang += s_ * share
        weights[head] = weights.get(head, 0.0) + max(0.0, 1.0 - hang)
        for n, w in weights.items():
            if w > 0.004:
                groups[n].add([v.index], w, 'REPLACE')
    mod = ob.modifiers.new("Armature", 'ARMATURE'); mod.object = rig
    ob.parent = rig

def skin_skirt(ob):
    ob.vertex_groups.clear()
    gS = ob.vertex_groups.new(name='DEF-spine')
    gL = ob.vertex_groups.new(name='DEF-thigh.L')
    gR = ob.vertex_groups.new(name='DEF-thigh.R')
    for v in ob.data.vertices:
        p = v.co
        k = 0.45 * smoothstep(0.68, 0.50, p.z)
        sl = smoothstep(-0.07, 0.07, p.x)
        gS.add([v.index], 1 - k, 'REPLACE')
        if k * sl > 0.004: gL.add([v.index], k * sl, 'REPLACE')
        if k * (1 - sl) > 0.004: gR.add([v.index], k * (1 - sl), 'REPLACE')
    mod = ob.modifiers.new("Armature", 'ARMATURE'); mod.object = rig
    ob.parent = rig

skin(objs['Head'], C=headb)
for nm in ('Hair_Base', 'Hair_Top', 'Hair_Clip'):
    skin(objs[nm], C=headb)
skin_hair(objs['Hair_FrontL'], ['hair_front.L'])
skin_hair(objs['Hair_FrontR'], ['hair_front.R'])
skin_hair(objs['Hair_Back'], ['hair_back.L', 'hair_back', 'hair_back.R'])
skin(objs['Neck'], C=neck + headb, power=4)
skin(objs['Torso'], C=spine_low + neck[:1], power=4)
skin(objs['Pocket'], C=spine_low, power=4)
skin(objs['Collar'], C=spine_low[2:] + neck, power=4)
skin(objs['ShirtCollar'], C=spine_low[2:] + neck, power=4)
skin(objs['Zipper'], C=spine_low, power=4)
skin(objs['Sleeves'], L=ARM_L, R=ARM_R, power=5)
skin(objs['Hands'], L=HAND_L, R=HAND_R, power=6)
skin_skirt(objs['Skirt'])
skin(objs['Legs'], C=spine_low[:1], L=LEG_L, R=LEG_R, power=5)
skin(objs['Socks'], L=LEG_L + FOOT_L, R=LEG_R + FOOT_R, power=6)
skin(objs['Shoes'], L=FOOT_L, R=FOOT_R, power=6)
skin(objs['Eye.L'], C=['DEF-eye.L'])
skin(objs['Eye.R'], C=['DEF-eye.R'])
skin(objs['Lash.L'], C=['DEF-eye.L'])
skin(objs['Lash.R'], C=['DEF-eye.R'])
skin(objs['Brow.L'], C=['DEF-brow.L'])
skin(objs['Brow.R'], C=['DEF-brow.R'])
skin(objs['Mouth'], C=['DEF-mouth'])
for nm in ('Sweat', 'Blush'):
    skin(objs[nm], C=headb)
skin(objs['HoodRoll'], C=spine_low[2:] + neck, power=4)
skin(objs['HoodStrings'], C=spine_low[1:], power=4)
skin_skirt(objs['HoodHem'])
skin(objs['Feet'], L=FOOT_L, R=FOOT_R, power=6)
for nm in ('DressChest', 'DressBodice', 'DressSash', 'DressNecklace'):
    skin(objs[nm], C=spine_low + neck[:1], power=4)
skin(objs['DressArms'], L=ARM_L, R=ARM_R, power=5)
skin_skirt(objs['DressSkirt'])


use('lib/finish.py')
apply_outlines(
    {'Hair_Back': 0.0045, 'Hair_FrontL': 0.0045, 'Hair_FrontR': 0.0045, 'Hair_Top': 0.0042, 'Hair_Base': 0.0050,
     'Hair_Clip': 0.0032, 'Collar': 0.0040, 'ShirtCollar': 0.0028, 'Zipper': 0.0018, 'Socks': 0.0030,
     'Skirt': 0.0050, 'Hands': 0.0035, 'Pocket': 0.0030, 'Neck': 0.0035, 'Shoes': 0.0040,
     'DressBodice': 0.0040, 'DressSash': 0.0025, 'DressSkirt': 0.0050, 'DressNecklace': 0.0012,
     'DressArms': 0.0035},
    no_outline={'DressChest', 'Eye.L', 'Eye.R', 'Brow.L', 'Brow.R', 'Mouth', 'Lash.L', 'Lash.R', 'Blush'},
    thickness={'Skirt': (0.007, 1.0), 'HoodHem': (0.007, 1.0), 'DressSkirt': (0.007, 1.0), 'Hair_Base': (0.020, -1.0)})
add_props(dict(FACE_PROPS, hair_physics=1.0, hair_follow_head=0.35, outfit=0, barefoot=0, dress=0))
face_drivers()
for sfx in ('L', 'R'):      # lashes close with the blink sliders
    drive(objs['Lash.' + sfx].data.shape_keys.key_blocks['closed'], 'value', 'v', [('v', 'blink_' + sfx)])

# ---- soft-body hair guides (built-in physics, no add-ons) ------------------------------
# goal = how strongly each guide point sticks to the animated pose (1 = pinned root)
HAIR_GOALS = [1.0, 0.80, 0.66, 0.55]
phys_obj_col = bpy.data.collections.new("HairPhysics")
COL.children.link(phys_obj_col)
for cname, cp in HAIR_CHAINS.items():
    defs_ = chain_names(cname, 'DEF-')
    me = bpy.data.meshes.new('PHYS_' + cname)
    me.from_pydata([tuple(p) for p in cp], [(0, 1), (1, 2), (2, 3)], [])
    gob = bpy.data.objects.new('PHYS_' + cname, me)
    phys_obj_col.objects.link(gob)
    gg = gob.vertex_groups.new(name='goal')
    for i, w in enumerate(HAIR_GOALS):
        gg.add([i], w, 'REPLACE')
    for i in (1, 2, 3):
        gob.vertex_groups.new(name='p%d' % i).add([i], 1.0, 'REPLACE')
    for i, bn in enumerate([defs_[0], defs_[0], defs_[1], defs_[2]]):
        hm = gob.modifiers.new('Hook%d' % i, 'HOOK')
        hm.object = rig; hm.subtarget = bn
        hm.vertex_indices_set([i])
        hm.matrix_inverse = rig.data.bones[bn].matrix_local.inverted()
    gob.modifiers.new('Softbody', 'SOFT_BODY')
    sb = gob.soft_body
    sb.use_goal = True
    sb.vertex_group_goal = 'goal'
    sb.goal_default = 1.0; sb.goal_min = 0.0; sb.goal_max = 1.0
    sb.goal_spring = 0.45
    sb.goal_friction = 6.0
    sb.mass = 0.5
    sb.friction = 1.0
    sb.use_edges = True
    sb.pull = 0.95; sb.push = 0.95; sb.damping = 3.0
    sb.effector_weights.gravity = 0.0
    pc = gob.modifiers['Softbody'].point_cache
    pc.frame_start = 1; pc.frame_end = 2500
    gob.hide_render = True
    gob.display_type = 'WIRE'
    gob.show_in_front = True
    proxy = gob
    for k, nm in enumerate(PHYS[cname]):
        pbn = rig.pose.bones[nm]
        if k == 0:
            c = pbn.constraints.new('COPY_TRANSFORMS')
        else:
            c = pbn.constraints.new('COPY_ROTATION')
        c.target = rig; c.subtarget = defs_[k]
        dt = pbn.constraints.new('DAMPED_TRACK')
        dt.name = 'Hair Physics'
        dt.target = proxy; dt.subtarget = 'p%d' % (k + 1); dt.track_axis = 'TRACK_Y'
        drive(dt, 'influence', 'v', [('v', 'hair_physics')])
for c2 in FOLLOW_CONS:
    drive(c2, 'influence', '1 - v', [('v', 'hair_follow_head')])

# outfit 1 = Finn's teal hoodie (oversized, no skirt); barefoot 1 = no socks / shoes
drive_mat_colors(MATS['jacket'], '#16C5C3', '#0A949C', 'outfit')
# dress 1 = the green dress (wins over outfit): hide everything of the jacket outfit, show the dress pieces
for nm in ('Collar', 'ShirtCollar', 'Zipper', 'Skirt', 'Pocket'):
    drive_vis(objs[nm], '(o > 0.5) + (d > 0.5) > 0', [('o', 'outfit'), ('d', 'dress')])
drive_vis(objs['Sleeves'], 'd > 0.5', [('d', 'dress')])
for nm in ('HoodRoll', 'HoodStrings', 'HoodHem'):
    drive_vis(objs[nm], '(o < 0.5) + (d > 0.5) > 0', [('o', 'outfit'), ('d', 'dress')])
for nm in ('DressChest', 'DressBodice', 'DressSash', 'DressSkirt', 'DressNecklace', 'DressArms'):
    drive_vis(objs[nm], 'd < 0.5', [('d', 'dress')])
drive_vis(objs['Socks'], '(b > 0.5) + (d > 0.5) > 0', [('b', 'barefoot'), ('d', 'dress')])
drive_vis(objs['Shoes'], 'b > 0.5', [('b', 'barefoot')])
drive_vis(objs['Feet'], 'b < 0.5', [('b', 'barefoot')])
finalize()
