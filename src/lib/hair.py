"""
Shared stylised solid hair (exec'd by a character's hair file).
Optional overrides defined before use(): HAIR_COL {base, shade, deep, hi}, CAP (base, top, side, back
volume offsets), HAIRLINE [(azimuth, elevation), ...].
Provides: M_hair material, Hair_Base cap, petal() locks, flush_lk(), finish_hair().

Every lock is a thick "petal": wide in the first third, tapering to a sharp, curved point, with a
lens/crescent cross-section. Roots sink into the cap so the outline fades like a drawn stroke.
"""
def smoothstep(a, b_, x):
    t = max(0.0, min(1.0, (x - a) / (b_ - a)))
    return t * t * (3 - 2 * t)

def dir_azel(d):
    d = d.normalized()
    return math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(max(-1, min(1, d.z))))

def surf_dir(d, off):
    az, el = dir_azel(d)
    return surf(az, el, off)

# ---- overall volume -----------------------------------------------------------
CAP_BASE, CAP_TOP, CAP_SIDE, CAP_BACK = globals().get('CAP', (0.012, 0.054, 0.036, 0.020))

def cap_off(d):
    d = d.normalized()
    az, el = dir_azel(d)
    a = abs(az)
    top = max(0.0, d.z)
    side = math.exp(-((a - 95) / 45) ** 2) * math.exp(-((el - 14) / 34) ** 2)
    back = max(0.0, -math.cos(math.radians(az))) * math.exp(-((el - 10) / 40) ** 2)
    return CAP_BASE + CAP_TOP * top ** 2 + CAP_SIDE * side + CAP_BACK * back

CAP_EDGE = globals().get('CAP_EDGE', (0.55, 0.004))   # how the cap thins out at the hairline
HAIRLINE = globals().get('HAIRLINE', [(0, 34), (42, 32), (70, 8), (100, -12), (150, -22), (180, -26)])

def hairline(az):
    a = abs(az)
    pts = HAIRLINE
    for (a0, e0), (a1, e1) in zip(pts, pts[1:]):
        if a <= a1:
            t = smoothstep(a0, a1, a)
            return e0 + (e1 - e0) * t
    return pts[-1][1]

# ---- hair material: toon + crevice darkening + painted anime highlight band ------
HAIR_COL = globals().get('HAIR_COL', {'base': '#FAD68E', 'shade': '#EDB767', 'deep': '#D08F45', 'hi': '#FFF8E2'})

def hair_material():
    m = bpy.data.materials.new("M_hair")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); out.location = (1600, 0)
    emit = N('ShaderNodeEmission'); emit.location = (1400, 0)
    L(emit.outputs[0], out.inputs[0])
    # lighting term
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
    # crevice darkening (between / under locks)
    ao = N('ShaderNodeAmbientOcclusion'); ao.location = (-700, -150)
    ao.inputs['Distance'].default_value = 0.035
    aom = N('ShaderNodeMapRange'); aom.location = (-340, -150)
    aom.inputs['From Min'].default_value = 0.45
    aom.inputs['From Max'].default_value = 0.85
    aom.inputs['To Min'].default_value = 0.85
    aom.inputs['To Max'].default_value = 0.0
    L(ao.outputs['AO'], aom.inputs['Value'])
    mix2 = N('ShaderNodeMix'); mix2.location = (300, 100); mix2.data_type = 'RGBA'
    mix2.inputs['B'].default_value = srgb(HAIR_COL['deep'])
    L(mix1.outputs['Result'], mix2.inputs['A'])
    L(aom.outputs[0], mix2.inputs['Factor'])
    # per-lock highlight streaks: attribute 'lk' = (u across, v along, random)
    lk = N('ShaderNodeAttribute'); lk.location = (-1300, -500); lk.attribute_name = 'lk'
    sp = N('ShaderNodeSeparateXYZ'); sp.location = (-1120, -500)
    L(lk.outputs['Vector'], sp.inputs[0])
    def M(op, a, b_=None, c=None, loc=(0, 0)):
        nd = N('ShaderNodeMath'); nd.operation = op; nd.location = loc
        for k, x in enumerate((a, b_, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                nd.inputs[k].default_value = x
            else:
                L(x, nd.inputs[k])
        return nd.outputs[0]
    u_, v_, r_ = sp.outputs['X'], sp.outputs['Y'], sp.outputs['Z']
    vc = M('MULTIPLY_ADD', r_, 0.16, 0.14, loc=(-940, -420))          # streak start along lock
    ln_ = M('MULTIPLY_ADD', r_, 0.12, 0.22, loc=(-940, -560))         # streak length
    s_ = M('DIVIDE', M('SUBTRACT', v_, vc, loc=(-780, -420)), ln_, loc=(-620, -460))
    inside = M('MULTIPLY', M('GREATER_THAN', s_, 0.0, loc=(-460, -400)),
               M('LESS_THAN', s_, 1.0, loc=(-460, -520)), loc=(-300, -460))
    taper = M('MULTIPLY', M('SUBTRACT', 1.0, s_, loc=(-460, -640)), 0.30, loc=(-300, -640))
    rnd2 = M('FRACT', M('MULTIPLY', r_, 7.13, loc=(-940, -760)), loc=(-780, -760))
    u0 = M('MULTIPLY_ADD', rnd2, 0.40, -0.20, loc=(-620, -760))
    du = M('ABSOLUTE', M('SUBTRACT', u_, u0, loc=(-460, -760)), loc=(-300, -760))
    edge = M('SUBTRACT', taper, du, loc=(-140, -700))
    crisp = N('ShaderNodeMapRange'); crisp.location = (20, -700)
    crisp.inputs['From Min'].default_value = 0.0
    crisp.inputs['From Max'].default_value = 0.035
    L(edge, crisp.inputs['Value'])
    streak = M('MULTIPLY', crisp.outputs[0], inside, loc=(200, -600))
    # keep streaks on the upper half of the head and on lit areas
    at = N('ShaderNodeAttribute'); at.location = (-1300, -950); at.attribute_name = 'hp'
    sep = N('ShaderNodeSeparateXYZ'); sep.location = (-1120, -950)
    L(at.outputs['Vector'], sep.inputs[0])
    vl = N('ShaderNodeVectorMath'); vl.location = (-1120, -1100); vl.operation = 'LENGTH'
    L(at.outputs['Vector'], vl.inputs[0])
    ez = M('DIVIDE', sep.outputs['Z'], vl.outputs['Value'], loc=(-940, -1000))
    up_g = N('ShaderNodeMapRange'); up_g.location = (-780, -1000)
    up_g.interpolation_type = 'SMOOTHSTEP'
    up_g.inputs['From Min'].default_value = -0.10
    up_g.inputs['From Max'].default_value = 0.40
    L(ez, up_g.inputs['Value'])
    g = M('MULTIPLY', streak, up_g.outputs[0], loc=(380, -600))
    g2 = M('MULTIPLY', g, lit.outputs[0], loc=(540, -600))
    hm2 = M('MULTIPLY', g2, 0.92, loc=(700, -600))
    mix3 = N('ShaderNodeMix'); mix3.location = (1200, 0); mix3.data_type = 'RGBA'
    mix3.inputs['B'].default_value = srgb(HAIR_COL['hi'])
    L(mix2.outputs['Result'], mix3.inputs['A'])
    L(hm2, mix3.inputs['Factor'])
    L(mix3.outputs['Result'], emit.inputs['Color'])
    m.diffuse_color = srgb(HAIR_COL['base'])
    return m

MATS['hair'] = hair_material()

def tag_hp(ob):
    """store rest position relative to the head centre (drives the highlight band)"""
    me = ob.data
    at = me.attributes.new('hp', 'FLOAT_VECTOR', 'POINT')
    for i, v in enumerate(me.vertices):
        at.data[i].vector = v.co - HEAD_C

# ---- Hair_Base: smooth solid cap ---------------------------------------------------
b = MeshBuf()
NUH, NRH = 128, 34
rings = []
for i in range(1, NRH + 1):
    s_ = i / NRH
    ring = []
    for j in range(NUH):
        az = -180.0 + 360.0 * j / NUH
        L_ = hairline(az)
        el = 89.5 - (89.5 - L_) * s_
        d = hdir(az, el)
        off = cap_off(d)
        edge = smoothstep(0.80, 1.0, s_)
        off = off * (1 - CAP_EDGE[0] * edge) + CAP_EDGE[1] * edge
        ring.append(surf(az, el, off)[0])
    rings.append(ring)
b.add_grid(rings, cap0=surf(0, 90, cap_off(Vector((0, 0, 1))))[0])
objs['Hair_Base'] = build_obj("Hair_Base", b.v, b.f, ['hair'], b.fm)

# ---- petal lock ------------------------------------------------------------------
def spline_dirs(ctrl, n):
    P = [hdir(a, e) for (a, e) in ctrl]
    pts = smooth_poly(P, n)
    return [p.normalized() for p in pts]

LK = {}   # object name -> list of per-vertex (u, v, rand) filled while building
CUR_LK = []
_lock_id = [0]

def petal(buf, ctrl, w=0.11, th=0.030, lift=0.010, tip_off=None, flick=0.0, root_sink=0.022,
          wpeak=0.30, cup=0.04, n=34, nu=18, wroot=0.70, tp=0.85, fl_start=0.55, inner=0.10, bulge=0.62):
    dirs = spline_dirs(ctrl, n)
    pts, ns = [], []
    for i, d in enumerate(dirs):
        t = i / (n - 1)
        off = cap_off(d) + lift
        if tip_off is not None:
            s_ = smoothstep(0.25, 1.0, t)
            off = off * (1 - s_) + tip_off * s_
        off -= root_sink * (1 - smoothstep(0.0, 0.24, t))
        off += flick * smoothstep(fl_start, 1.0, t) ** 1.6
        p, nn = surf_dir(d, off)
        pts.append(p); ns.append(nn)
    rings = []
    for i in range(n):
        t = i / (n - 1)
        a = pts[max(i - 1, 0)]; c = pts[min(i + 1, n - 1)]
        T = (c - a).normalized()
        Nn = (ns[i] - T * ns[i].dot(T)).normalized()
        B = T.cross(Nn)
        if t < wpeak:
            prof = wroot + (1 - wroot) * math.sin(0.5 * math.pi * t / wpeak)
        else:
            prof = ((1 - t) / (1 - wpeak)) ** tp
        ww = w * prof + 0.0010
        tt = th * (1 - 0.72 * t ** 1.2) + 0.0010
        ring = []
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            u, v = math.cos(ph), math.sin(ph)
            y = tt * (bulge * max(v, 0.0) ** 0.8 - inner * max(-v, 0.0) ** 0.8) - cup * ww * u * u
            ring.append(pts[i] + B * u * ww * 0.5 + Nn * y)
        rings.append(ring)
    _lock_id[0] += 1
    rnd = (math.sin(_lock_id[0] * 12.9898) * 43758.5453) % 1.0
    for i in range(n):
        for j in range(nu):
            CUR_LK.append((math.cos(2 * math.pi * j / nu), i / (n - 1), rnd))
    CUR_LK.append((0.0, 0.0, rnd)); CUR_LK.append((0.0, 1.0, rnd))   # cap centres
    buf.add_grid(rings, cap0=pts[0], cap1=pts[-1])

def flush_lk(name):
    LK[name] = list(CUR_LK); CUR_LK.clear()

def mirror(ctrl):
    return [(-a, e) for (a, e) in ctrl]


def finish_hair(names):
    """rest-position + per-lock attributes the hair material reads"""
    for nm in names:
        tag_hp(objs[nm])
    for nm, data in LK.items():
        me = objs[nm].data
        assert len(data) == len(me.vertices), (nm, len(data), len(me.vertices))
        at = me.attributes.new('lk', 'FLOAT_VECTOR', 'POINT')
        for i, val in enumerate(data):
            at.data[i].vector = val
