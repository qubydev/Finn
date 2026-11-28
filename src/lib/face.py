"""
Shared face: eyes (with blink / squint / wide shape keys), brows, mouth (open / smile / frown /
wide / small shape keys). Expects EYE_SIZE = (rx, rz, depth). Defines EYE_AZ, EYE_EL, MOUTH_EL,
eyes{}, strip_obj() and face_uv-based helpers for character-specific extras (e.g. lashes).
"""
# Face features ---------------------------------------------------------------
EYE_AZ, EYE_EL = 17.0, -4.0
EYE_RX, EYE_RZ, EYE_RD = EYE_SIZE
def eye_obj(side):
    b = MeshBuf()
    p, n = surf(EYE_AZ * side, EYE_EL, -0.0015)
    rot = frame_from_normal(n)
    add_ellipsoid(b, p, Vector((EYE_RX, EYE_RZ, EYE_RD)), rot, nu=24, nv=12, mat=0)
    nmain = len(b.v)
    hp = p + rot.col[0] * (0.004 * side) + rot.col[1] * 0.008 + n * 0.0045
    add_ellipsoid(b, hp, Vector((0.0042, 0.0050, 0.0016)), rot, nu=12, nv=8, mat=1)
    ob = build_obj("Eye." + ("L" if side > 0 else "R"), b.v, b.f, ['eye', 'white'], b.fm)
    return ob, p, n, rot, nmain
eyes = {}
for side in (1, -1):
    ob, p, n, rot, nmain = eye_obj(side)
    eyes[side] = (ob, p, n, rot, nmain)
    objs[ob.name] = ob

def strip_obj(name, az0, el0, us, vtop, vbot, off, mat, n=16):
    """flat strip on head surface defined by u samples and top/bottom v curves"""
    v, f = [], []
    for i, u in enumerate(us):
        v.append(face_uv(az0, el0, u, vtop[i], off)[0])
        v.append(face_uv(az0, el0, u, vbot[i], off)[0])
    for i in range(len(us) - 1):
        a = 2 * i
        f.append((a, a + 2, a + 3, a + 1))
    return v, f

# Brows
for side in (1, -1):
    us = [-0.017 + 0.034 * i / 11 for i in range(12)]
    vt = [0.0026 + 0.003 * (1 - (u / 0.017) ** 2) for u in us]
    vb = [-0.0026 + 0.003 * (1 - (u / 0.017) ** 2) + 0.0012 * abs(u / 0.017) for u in us]
    v, f = strip_obj("Brow", EYE_AZ * side, EYE_EL + 12.5, us, vt, vb, 0.0016, 'brow')
    ob = build_obj("Brow." + ("L" if side > 0 else "R"), v, f, ['brow'])
    objs[ob.name] = ob

# Mouth with shape keys: 3 curves (upper lip, tongue line, lower lip)
MOUTH_EL = -27.0
MN = 17
MW = 0.020
def mouth_curves(W, up, lowd, corner):
    us = [-W + 2 * W * i / (MN - 1) for i in range(MN)]
    top, mid, bot = [], [], []
    for u in us:
        q = (u / W) ** 2
        c = corner * q
        t = up + c
        bt = -lowd * math.sqrt(max(0.0, 1 - q)) + c - 0.0012 * (1 - q)
        top.append(t + 0.0019)
        bot.append(min(bt, t) - 0.0019)
        mid.append(bot[-1] + (top[-1] - bot[-1]) * 0.42 * (1 - q) ** 0.5)
    return us, top, mid, bot

def mouth_verts(W, up, lowd, corner):
    us, top, mid, bot = mouth_curves(W, up, lowd, corner)
    v = []
    for i, u in enumerate(us):
        v.append(face_uv(0, MOUTH_EL, u, top[i], 0.0016)[0])
        v.append(face_uv(0, MOUTH_EL, u, mid[i], 0.0017)[0])
        v.append(face_uv(0, MOUTH_EL, u, bot[i], 0.0016)[0])
    return v

base_v = mouth_verts(MW, 0.0, 0.0, 0.0035)
mf, mfm = [], []
for i in range(MN - 1):
    a = 3 * i
    mf.append((a, a + 3, a + 4, a + 1)); mfm.append(0)
    mf.append((a + 1, a + 4, a + 5, a + 2)); mfm.append(1)
mouth = build_obj("Mouth", base_v, mf, ['mouth', 'tongue'], mfm)
objs['Mouth'] = mouth
mouth.shape_key_add(name="Basis")
SK = {
    'open':  mouth_verts(MW * 1.05, 0.0015, 0.030, 0.0015),
    'smile': mouth_verts(MW * 1.10, 0.0, 0.0, 0.0105),
    'frown': mouth_verts(MW * 0.95, -0.0010, 0.0, -0.0070),
    'wide':  mouth_verts(MW * 1.55, 0.0, 0.0, 0.0035),
    'small': mouth_verts(MW * 0.45, 0.0, 0.0, 0.0010),
}
for name, verts in SK.items():
    k = mouth.shape_key_add(name=name)
    for i, p in enumerate(verts):
        k.data[i].co = p
    k.slider_min = 0.0; k.slider_max = 1.0

# Eye blink shape keys (closed = happy-arc), hide highlight
for side in (1, -1):
    ob, p, n, rot, nmain = eyes[side]
    ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name="closed")
    X, Y, Z = rot.col[0], rot.col[1], rot.col[2]
    for i, vtx in enumerate(ob.data.vertices):
        co = vtx.co.copy()
        rel = co - p
        lx, ly, lz = rel.dot(X), rel.dot(Y), rel.dot(Z)
        if i < nmain:
            q = max(-1, min(1, lx / EYE_RX))
            ly2 = ly * 0.16 + 0.0075 * q * q - 0.003
            k.data[i].co = p + X * lx * 1.05 + Y * ly2 + Z * lz
        else:
            k.data[i].co = p - Z * 0.004
    k2 = ob.shape_key_add(name="squint")
    for i, vtx in enumerate(ob.data.vertices):
        co = vtx.co.copy(); rel = co - p
        lx, ly, lz = rel.dot(X), rel.dot(Y), rel.dot(Z)
        if i < nmain:
            ly2 = min(ly, 0.006) * 0.9
            k2.data[i].co = p + X * lx + Y * ly2 + Z * lz
        else:
            k2.data[i].co = p - Z * 0.004
    k3 = ob.shape_key_add(name="wide")
    for i, vtx in enumerate(ob.data.vertices):
        co = vtx.co.copy(); rel = co - p
        lx, ly, lz = rel.dot(X), rel.dot(Y), rel.dot(Z)
        k3.data[i].co = p + X * lx * 1.25 + Y * ly * 1.12 + Z * lz

# ---- expression extras (reference style): happy ^^ eyes, half-lidded eyes, brow shapes, sweat drop, blush
for side in (1, -1):
    ob, p, n, rot, nmain = eyes[side]
    X, Y, Z = rot.col[0], rot.col[1], rot.col[2]
    kh = ob.shape_key_add(name="happy")       # upside-down arc  ^
    kf = ob.shape_key_add(name="half")        # sleepy / unimpressed: top half cut off
    for i, vtx in enumerate(ob.data.vertices):
        rel = vtx.co - p
        lx, ly, lz = rel.dot(X), rel.dot(Y), rel.dot(Z)
        if i < nmain:
            q = max(-1, min(1, lx / EYE_RX))
            kh.data[i].co = p + X * lx * 1.1 + Y * (ly * 0.16 - 0.0085 * q * q + 0.0045) + Z * lz
            kf.data[i].co = p + X * lx + Y * (min(ly, -0.001) * 0.85) + Z * lz
        else:
            kh.data[i].co = p - Z * 0.004
            kf.data[i].co = p - Z * 0.004 + Y * (-0.006)

for side in (1, -1):
    ob = objs['Brow.' + ('L' if side > 0 else 'R')]
    c, nn = surf(EYE_AZ * side, EYE_EL + 12.5, 0.0)
    fr = frame_from_normal(nn)
    X, Y = fr.col[0], fr.col[1]
    ob.shape_key_add(name="Basis")
    keys = {nm: ob.shape_key_add(name=nm) for nm in ('raise', 'angry', 'sad')}
    for i, vtx in enumerate(ob.data.vertices):
        u = (vtx.co - c).dot(X) / 0.017           # -1 .. 1 across the brow (+X = character's left)
        inner = max(0.0, min(1.0, 0.5 - 0.5 * u * side))   # 1 at the nose end
        keys['raise'].data[i].co = vtx.co + Y * 0.010
        keys['angry'].data[i].co = vtx.co + Y * (-0.009 * inner + 0.004 * (1 - inner)) - X * side * 0.002
        keys['sad'].data[i].co = vtx.co + Y * (0.009 * inner - 0.003 * (1 - inner))

# sweat drop (forehead, character's right side) and blush (cheeks); toggled by rig sliders
b = MeshBuf()
sp, sn = surf(-48, 22, 0.012)
fr = frame_from_normal(sn)
drop = []
for k in range(12):
    t = k / 11
    drop.append(sp + fr.col[1] * (0.022 * (1 - t)) )
add_tube(b, drop, [0.0015 + 0.0085 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.8 for t in [k / 11 for k in range(12)]],
         nu=14, cap0='round', cap1='round')
objs['Sweat'] = build_obj('Sweat', b.v, b.f, ['sweat'], b.fm)
b = MeshBuf()
for side in (1, -1):
    bp, bn = surf(EYE_AZ * side * 1.55, EYE_EL - 13, 0.0025)
    add_ellipsoid(b, bp, Vector((0.022, 0.012, 0.0015)), frame_from_normal(bn), nu=20, nv=8)
objs['Blush'] = build_obj('Blush', b.v, b.f, ['blush'], b.fm)
