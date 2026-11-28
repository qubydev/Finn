# ---------------------------------------------------------------------------
# Long wavy red hair for the girl lead  (exec'd from build_girl.py)
#
#   Hair_Base   : sleek solid cap (side part, high hairline -> forehead visible)
#   Hair_Top    : short layered locks on the scalp (part definition)
#   Hair_FrontL : long wavy front curtain (her left)  -> chain hair_front.L
#   Hair_FrontR : long wavy front curtain (her right) -> chain hair_front.R
#   Hair_Back   : long wavy back curtain             -> chains hair_back.L / hair_back / hair_back.R
#   Hair_Clip   : gold double-bar clip
#
# Long locks: scalp segment hugs the cap, leaves the head at the jaw / nape and
# then hangs around the body (collision-free paths built from the torso shape),
# with coherent S-waves. Same thick lens cross-section + outline as the boys.
# ---------------------------------------------------------------------------

def smoothstep(a, b_, x):
    t = max(0.0, min(1.0, (x - a) / (b_ - a)))
    return t * t * (3 - 2 * t)

def dir_azel(d):
    d = d.normalized()
    return math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(max(-1, min(1, d.z))))

def surf_dir(d, off):
    az, el = dir_azel(d)
    return surf(az, el, off)

PART_AZ = 14.0          # side part (her left)

# ---- volume ---------------------------------------------------------------------
CAP_BASE, CAP_TOP, CAP_SIDE, CAP_BACK = 0.010, 0.030, 0.016, 0.020

def cap_off(d):
    d = d.normalized()
    az, el = dir_azel(d)
    a = abs(az)
    top = max(0.0, d.z)
    side = math.exp(-((a - 95) / 45) ** 2) * math.exp(-((el - 0) / 40) ** 2)
    back = max(0.0, -math.cos(math.radians(az))) * math.exp(-((el - 0) / 45) ** 2)
    return CAP_BASE + CAP_TOP * top ** 2 + CAP_SIDE * side + CAP_BACK * back

def hairline(az):
    a = abs(az)
    pts = [(0, 46), (25, 44), (50, 26), (75, -12), (100, -28), (150, -32), (180, -33)]
    for (a0, e0), (a1, e1) in zip(pts, pts[1:]):
        if a <= a1:
            t = smoothstep(a0, a1, a)
            return e0 + (e1 - e0) * t
    return pts[-1][1]

# ---- material (toon + crevice shade + two shine streaks per lock) -----------------------
HAIR_COL = {'base': '#F6CB62', 'shade': '#DDA04A', 'deep': '#B0742E', 'hi': '#FFF2C8'}   # honey blonde

def hair_material():
    m = bpy.data.materials.new("M_hair_red")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); out.location = (1800, 0)
    emit = N('ShaderNodeEmission'); emit.location = (1600, 0)
    L(emit.outputs[0], out.inputs[0])
    diff = N('ShaderNodeBsdfDiffuse'); diff.location = (-900, 200)
    s2r = N('ShaderNodeShaderToRGB'); s2r.location = (-700, 200)
    L(diff.outputs[0], s2r.inputs[0])
    bw = N('ShaderNodeRGBToBW'); bw.location = (-520, 200)
    L(s2r.outputs[0], bw.inputs[0])
    lit = N('ShaderNodeMapRange'); lit.location = (-340, 200)
    lit.interpolation_type = 'SMOOTHERSTEP'
    lit.inputs['From Min'].default_value = 0.20
    lit.inputs['From Max'].default_value = 0.40
    L(bw.outputs[0], lit.inputs['Value'])
    mix1 = N('ShaderNodeMix'); mix1.location = (0, 200); mix1.data_type = 'RGBA'
    mix1.inputs['A'].default_value = srgb(HAIR_COL['shade'])
    mix1.inputs['B'].default_value = srgb(HAIR_COL['base'])
    L(lit.outputs[0], mix1.inputs['Factor'])
    ao = N('ShaderNodeAmbientOcclusion'); ao.location = (-700, -150)
    ao.inputs['Distance'].default_value = 0.035
    aom = N('ShaderNodeMapRange'); aom.location = (-340, -150)
    aom.inputs['From Min'].default_value = 0.45
    aom.inputs['From Max'].default_value = 0.85
    aom.inputs['To Min'].default_value = 0.80
    aom.inputs['To Max'].default_value = 0.0
    L(ao.outputs['AO'], aom.inputs['Value'])
    mix2 = N('ShaderNodeMix'); mix2.location = (300, 100); mix2.data_type = 'RGBA'
    mix2.inputs['B'].default_value = srgb(HAIR_COL['deep'])
    L(mix1.outputs['Result'], mix2.inputs['A'])
    L(aom.outputs[0], mix2.inputs['Factor'])

    lk = N('ShaderNodeAttribute'); lk.location = (-1300, -500); lk.attribute_name = 'lk'
    sp = N('ShaderNodeSeparateXYZ'); sp.location = (-1120, -500)
    L(lk.outputs['Vector'], sp.inputs[0])

    def M(op, a, b_=None, c=None):
        nd = N('ShaderNodeMath'); nd.operation = op
        for k, x in enumerate((a, b_, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                nd.inputs[k].default_value = x
            else:
                L(x, nd.inputs[k])
        return nd.outputs[0]
    u_, v_, r_ = sp.outputs['X'], sp.outputs['Y'], sp.outputs['Z']

    def streak(v0, vr, l0, lr, wid, seed):
        vc = M('MULTIPLY_ADD', r_, vr, v0)
        ln_ = M('MULTIPLY_ADD', r_, lr, l0)
        s_ = M('DIVIDE', M('SUBTRACT', v_, vc), ln_)
        inside = M('MULTIPLY', M('GREATER_THAN', s_, 0.0), M('LESS_THAN', s_, 1.0))
        # taper both ends (spindle shape)
        taper = M('MULTIPLY', M('SINE', M('MULTIPLY', s_, math.pi)), wid)
        rnd2 = M('FRACT', M('MULTIPLY', r_, seed))
        u0 = M('MULTIPLY_ADD', rnd2, 0.40, -0.20)
        du = M('ABSOLUTE', M('SUBTRACT', u_, u0))
        edge = M('SUBTRACT', taper, du)
        crisp = N('ShaderNodeMapRange')
        crisp.inputs['From Min'].default_value = 0.0
        crisp.inputs['From Max'].default_value = 0.03
        L(edge, crisp.inputs['Value'])
        return M('MULTIPLY', crisp.outputs[0], inside)

    s1 = streak(0.05, 0.10, 0.16, 0.06, 0.26, 7.13)      # on the scalp part
    s2 = streak(0.40, 0.14, 0.13, 0.05, 0.22, 3.71)      # on the hanging part
    st = M('MAXIMUM', s1, s2)
    g2 = M('MULTIPLY', st, lit.outputs[0])
    hm2 = M('MULTIPLY', g2, 0.85)
    mix3 = N('ShaderNodeMix'); mix3.location = (1300, 0); mix3.data_type = 'RGBA'
    mix3.inputs['B'].default_value = srgb(HAIR_COL['hi'])
    L(mix2.outputs['Result'], mix3.inputs['A'])
    L(hm2, mix3.inputs['Factor'])
    L(mix3.outputs['Result'], emit.inputs['Color'])
    m.diffuse_color = srgb(HAIR_COL['base'])
    return m

MATS['hair'] = hair_material()

def tag_hp(ob):
    me = ob.data
    at = me.attributes.new('hp', 'FLOAT_VECTOR', 'POINT')
    for i, v in enumerate(me.vertices):
        at.data[i].vector = v.co - HEAD_C

LK = {}
CUR_LK = []
_lock_id = [0]

def _rnd():
    _lock_id[0] += 1
    return (math.sin(_lock_id[0] * 12.9898) * 43758.5453) % 1.0

def flush_lk(name):
    LK[name] = list(CUR_LK); CUR_LK.clear()

# ---- body clearance helpers (built from the torso levels) ---------------------------
def torso_level(z):
    z = max(T_LEVELS[0][0], min(T_LEVELS[-1][0], z))
    for i in range(len(T_LEVELS) - 1):
        z0, a0, d0, y0, n0 = T_LEVELS[i]; z1, a1, d1, y1, n1 = T_LEVELS[i + 1]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return a0 + (a1 - a0) * t, d0 + (d1 - d0) * t, y0 + (y1 - y0) * t, n0 + (n1 - n0) * t
    z0, a, d, yo, n = T_LEVELS[-1]
    return a, d, yo, n

def body_y(x, z, off, front=True):
    a, d, yo, n = torso_level(z)
    u = min(abs(x) / a, 0.999)
    y = d * (1 - u ** n) ** (1 / n)
    return (yo - y - off) if front else (yo + y + off)

# ---- Hair_Base ------------------------------------------------------------------
b = MeshBuf()
NUH, NRH = 128, 36
rings = []
for i in range(1, NRH + 1):
    s_ = i / NRH
    ring = []
    for j in range(NUH):
        az = -180.0 + 360.0 * j / NUH
        L_ = hairline(az)
        el = 89.5 - (89.5 - L_) * s_
        off = cap_off(hdir(az, el))
        edge = smoothstep(0.80, 1.0, s_)
        off = off * (1 - 0.5 * edge) + 0.004 * edge
        ring.append(surf(az, el, off)[0])
    rings.append(ring)
b.add_grid(rings, cap0=surf(0, 90, cap_off(Vector((0, 0, 1))))[0])
objs['Hair_Base'] = build_obj("Hair_Base", b.v, b.f, ['hair'], b.fm)

# ---- shared ring builder ------------------------------------------------------------
def spline_dirs(ctrl, n):
    P = [hdir(a, e) for (a, e) in ctrl]
    return [p.normalized() for p in smooth_poly(P, n)]

def emit_lock(buf, pts, nrm, widths, thick, nu=18, cup=0.03, inner=0.25, bulge=0.60):
    n = len(pts)
    rings = []
    for i in range(n):
        a = pts[max(i - 1, 0)]; c = pts[min(i + 1, n - 1)]
        T = (c - a).normalized()
        Nn = (nrm[i] - T * nrm[i].dot(T)).normalized()
        B = T.cross(Nn)
        ww, tt = widths[i], thick[i]
        ring = []
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            u, v = math.cos(ph), math.sin(ph)
            y = tt * (bulge * max(v, 0.0) ** 0.8 - inner * max(-v, 0.0) ** 0.8) - cup * ww * u * u
            ring.append(pts[i] + B * u * ww * 0.5 + Nn * y)
        rings.append(ring)
    rnd = _rnd()
    # arc-length parameter for the shine streaks
    acc = [0.0]
    for i in range(1, n):
        acc.append(acc[-1] + (pts[i] - pts[i - 1]).length)
    tot = acc[-1] or 1.0
    for i in range(n):
        for j in range(nu):
            CUR_LK.append((math.cos(2 * math.pi * j / nu), acc[i] / tot, rnd))
    CUR_LK.append((0.0, 0.0, rnd)); CUR_LK.append((0.0, 1.0, rnd))
    buf.add_grid(rings, cap0=pts[0], cap1=pts[-1])

def petal(buf, ctrl, w=0.10, th=0.026, lift=0.012, root_sink=0.022, wpeak=0.30, tp=0.85, n=30):
    dirs = spline_dirs(ctrl, n)
    pts, ns, ws, ts = [], [], [], []
    for i, d in enumerate(dirs):
        t = i / (n - 1)
        off = cap_off(d) + lift - root_sink * (1 - smoothstep(0.0, 0.24, t))
        p, nn = surf_dir(d, off)
        pts.append(p); ns.append(nn)
        prof = (0.7 + 0.3 * math.sin(0.5 * math.pi * t / wpeak)) if t < wpeak else ((1 - t) / (1 - wpeak)) ** tp
        ws.append(w * prof + 0.001)
        ts.append(th * (1 - 0.7 * t ** 1.2) + 0.001)
    emit_lock(buf, pts, ns, ws, ts)

def cr_sample(P, n):
    """Catmull-Rom through P[1]..P[-2] (P[0], P[-1] are phantoms)"""
    segs = len(P) - 3
    out = []
    for i in range(n):
        u = i / (n - 1) * segs
        k = min(int(u), segs - 1); t = u - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                          (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out

BODY_C = Vector((0.0, 0.010, 0.0))

def long_lock(buf, scalp_ctrl, hang, w=0.078, th=0.026, lift=0.012, amp=0.018, wl=0.165, phase=0.0,
              n_s=16, n_h=46, root_sink=0.022, tip_frac=0.20, wroot=0.70):
    """returns the (unwaved) hang centre-line for rig chains"""
    dirs = spline_dirs(scalp_ctrl, n_s)
    S, SN = [], []
    for i, d in enumerate(dirs):
        t = i / (n_s - 1)
        off = cap_off(d) + lift - root_sink * (1 - smoothstep(0.0, 0.35, t))
        p, nn = surf_dir(d, off)
        S.append(p); SN.append(nn)
    dep = S[-1]
    tdir = (S[-1] - S[-2]).normalized()
    P = [dep - tdir * 0.06, dep] + hang
    P.append(hang[-1] + (hang[-1] - hang[-2]))
    H = cr_sample(P, n_h)
    base = [h.copy() for h in H]
    # coherent waves across the curtain
    HW, HN = [], []
    for i, h in enumerate(H):
        a = H[max(i - 1, 0)]; c = H[min(i + 1, len(H) - 1)]
        T = (c - a).normalized()
        out = Vector((h.x - BODY_C.x, h.y - BODY_C.y, 0.0))
        out = out.normalized() if out.length > 1e-6 else Vector((0, -1, 0))
        lat = T.cross(out)
        lat = lat.normalized() if lat.length > 1e-6 else Vector((1, 0, 0))
        drop = dep.z - h.z
        ramp = smoothstep(0.0, 0.16, drop)
        ph = 2 * math.pi * drop / wl + phase
        HW.append(h + lat * (amp * ramp * math.sin(ph)) + out * (0.25 * amp * ramp * math.cos(ph)))
        k = smoothstep(0, 6, i)
        HN.append((SN[-1] * (1 - k) + out * k).normalized())
    pts = S + HW[1:]
    nrm = SN + HN[1:]
    acc = [0.0]
    for i in range(1, len(pts)):
        acc.append(acc[-1] + (pts[i] - pts[i - 1]).length)
    tot = acc[-1]
    ws, ts = [], []
    for i in range(len(pts)):
        t = acc[i] / tot
        if t < 0.10:
            prof = wroot + (1 - wroot) * math.sin(0.5 * math.pi * t / 0.10)
        elif t > 1 - tip_frac:
            prof = ((1 - t) / tip_frac) ** 0.8
        else:
            prof = 1.0
        ws.append(w * prof + 0.001)
        ts.append(th * (1 - 0.45 * t) * min(1.0, prof * 1.6) + 0.001)
    emit_lock(buf, pts, nrm, ws, ts)
    return base

def front_hang(xs, z_tip, off0):
    zs = [1.115, 1.03, 0.95, z_tip + 0.07, z_tip]
    offs = [0.050, 0.034, 0.030, 0.030, 0.030]
    return [Vector((x, body_y(x, z, off0 + o, True), z)) for x, z, o in zip(xs, zs, offs)]

def back_hang(xs, z_tip, off0):
    zs = [1.12, 1.03, 0.95, z_tip + 0.08, z_tip]
    offs = [0.060, 0.040, 0.034, 0.034, 0.034]
    out = []
    for x, z, o in zip(xs, zs, offs):
        y = max(body_y(x, z, off0 + o, False), 0.10 + off0 + o * 0.5)
        out.append(Vector((x, y, z)))
    return out

HAIR_CHAINS = {}

def chain_from(base):
    n = len(base)
    return [base[0], base[n // 3], base[2 * n // 3], base[-1]]

# ---- Hair_Back (long, behind) --------------------------------------------------------------
b = MeshBuf()
BACK = [  # az_dep, x_tip, z_tip, layer, phase
    (112, 0.142, 0.84, 0, 0.6), (130, 0.122, 0.79, 1, 2.0), (148, 0.092, 0.76, 0, 1.1),
    (165, 0.046, 0.73, 1, 2.7), (180, 0.000, 0.71, 0, 0.0), (-165, -0.046, 0.73, 1, 1.6),
    (-148, -0.092, 0.76, 0, 2.4), (-130, -0.122, 0.79, 1, 0.8), (-112, -0.142, 0.84, 0, 1.9),
]
backs = {}
for az_d, x_tip, z_tip, layer, ph in BACK:
    root_az = PART_AZ + (az_d - PART_AZ) * 0.35 if az_d > 0 else PART_AZ + (az_d - PART_AZ) * 0.35
    ctrl = [(root_az, 86), (az_d * 0.97, 52), (az_d, 12), (az_d, -28)]
    dep, _ = surf(az_d, -28, 0.0)
    x0 = max(-0.15, min(0.15, dep.x))
    xs = [x0, x0 * 0.98 + x_tip * 0.02, x0 * 0.6 + x_tip * 0.4, x0 * 0.2 + x_tip * 0.8, x_tip]
    base = back_hang(xs, z_tip, 0.010 + 0.015 * layer)
    backs[az_d] = long_lock(b, ctrl, base, w=0.096, th=0.028, lift=0.010 + 0.010 * layer, phase=ph, amp=0.022, wl=0.17)
# inner fill layer (darker, sits behind, prevents any gaps)
for az_d, x_tip, z_tip, ph in ((139, 0.105, 0.77, 0.5), (172, 0.022, 0.73, 0.2), (-172, -0.022, 0.73, 0.6), (-139, -0.105, 0.77, 0.1)):
    ctrl = [(az_d * 0.4, 84), (az_d, 50), (az_d, 10), (az_d, -26)]
    dep, _ = surf(az_d, -26, 0.0)
    x0 = max(-0.15, min(0.15, dep.x))
    xs = [x0, x0, x0 * 0.6 + x_tip * 0.4, x0 * 0.2 + x_tip * 0.8, x_tip]
    long_lock(b, ctrl, back_hang(xs, z_tip, 0.0), w=0.095, th=0.024, lift=0.004, phase=ph)
objs['Hair_Back'] = build_obj("Hair_Back", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Back')
HAIR_CHAINS['hair_back.L'] = chain_from(backs[148])
HAIR_CHAINS['hair_back'] = chain_from(backs[180])
HAIR_CHAINS['hair_back.R'] = chain_from(backs[-148])

# ---- front curtains ---------------------------------------------------------------------
FRONT = {
    'L': [  # scalp ctrl, xs (5 pts), z_tip, layer, phase      (part side: steeper)
        ([(PART_AZ + 2, 74), (60, 60), (86, 32), (94, 4), (92, -22)], [0.166, 0.153, 0.149, 0.147, 0.143], 0.80, 0, 2.6),
        ([(PART_AZ + 2, 66), (52, 54), (76, 30), (84, 2), (84, -23)], [0.160, 0.140, 0.130, 0.126, 0.122], 0.75, 1, 1.7),
        ([(PART_AZ + 2, 58), (42, 48), (64, 26), (74, 0), (77, -24)], [0.150, 0.124, 0.110, 0.104, 0.100], 0.78, 2, 0.8),
        ([(PART_AZ + 2, 50), (32, 40), (50, 22), (62, -2), (69, -24)], [0.138, 0.108, 0.092, 0.084, 0.078], 0.83, 3, 0.0),
    ],
    'R': [  # sweep across the top of the forehead from the part
        ([(PART_AZ - 2, 76), (-24, 68), (-62, 52), (-86, 26), (-92, 2), (-91, -22)], [-0.166, -0.153, -0.149, -0.147, -0.143], 0.81, 0, 2.2),
        ([(PART_AZ - 2, 68), (-18, 62), (-52, 48), (-76, 24), (-84, 0), (-84, -23)], [-0.160, -0.140, -0.130, -0.126, -0.122], 0.76, 1, 1.4),
        ([(PART_AZ - 2, 59), (-12, 55), (-42, 42), (-64, 20), (-74, -2), (-77, -24)], [-0.150, -0.124, -0.110, -0.104, -0.100], 0.79, 2, 0.5),
        ([(PART_AZ - 2, 50), (-6, 47), (-30, 38), (-52, 18), (-63, -4), (-69, -24)], [-0.138, -0.108, -0.092, -0.084, -0.078], 0.84, 3, 3.1),
    ],
}
for sd in ('L', 'R'):
    b = MeshBuf()
    mid = None
    for k, (ctrl, xs, z_tip, layer, ph) in enumerate(FRONT[sd]):
        base = long_lock(b, ctrl, front_hang(xs, z_tip, 0.008 + 0.013 * layer), w=0.086, th=0.027,
                         lift=0.008 + 0.007 * layer, phase=ph, amp=0.024, wl=0.17)
        if k == 1:
            mid = base
    nm = 'Hair_Front' + sd
    objs[nm] = build_obj(nm, b.v, b.f, ['hair'], b.fm)
    flush_lk(nm)
    HAIR_CHAINS['hair_front.' + sd] = chain_from(mid)

# ---- Hair_Top: short layered locks that define the part --------------------------------
b = MeshBuf()
TOP = [
    [(PART_AZ + 1, 76), (48, 70), (80, 52)],
    [(PART_AZ + 1, 84), (86, 76), (116, 54)],
    [(PART_AZ - 1, 78), (-26, 74), (-62, 60)],
    [(PART_AZ - 1, 86), (-70, 80), (-108, 58)],
    [(PART_AZ, 88), (150, 82), (164, 60)],
    [(PART_AZ, 88), (-150, 82), (-164, 60)],
]
for ctrl in TOP:
    petal(b, ctrl, w=0.120, th=0.020, lift=0.016)
objs['Hair_Top'] = build_obj("Hair_Top", b.v, b.f, ['hair'], b.fm)
flush_lk('Hair_Top')

# ---- Hair_Clip: gold double bar on her left, above the temple ---------------------------
b = MeshBuf()
for (az, el) in ((33, 55), (31, 47)):
    d = hdir(az, el)
    c, nn = surf(az, el, cap_off(d) + 0.036)
    across = Vector((0, 0, 1)).cross(nn).normalized()
    upv = nn.cross(across).normalized()
    tilt = math.radians(-14)
    ax = across * math.cos(tilt) + upv * math.sin(tilt)
    pts = [c - ax * 0.033 + ax * (0.066 * i / 7) + nn * (-0.004 * (1 - (2 * i / 7 - 1) ** 2)) for i in range(8)]
    add_tube(b, pts, [0.0108] * 8, nu=16, cap0='round', cap1='round')
objs['Hair_Clip'] = build_obj("Hair_Clip", b.v, b.f, ['clip'], b.fm)

for nm in ('Hair_Base', 'Hair_Back', 'Hair_FrontL', 'Hair_FrontR', 'Hair_Top', 'Hair_Clip'):
    tag_hp(objs[nm])
for nm, data in LK.items():
    me = objs[nm].data
    assert len(data) == len(me.vertices), (nm, len(data), len(me.vertices))
    at = me.attributes.new('lk', 'FLOAT_VECTOR', 'POINT')
    for i, val in enumerate(data):
        at.data[i].vector = val
