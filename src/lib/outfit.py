"""
Reusable outfit pieces for supporting characters (exec'd after lib/body.py).
Each builder registers its object in objs[] under the given name.
"""

def build_hood_collar(mat, name='Hood_Down'):
    """hoodie: soft rolled collar + hood lying flat on the back"""
    b = MeshBuf()
    NU = 48
    pts, rads = [], []
    for j in range(NU):
        ph = 2 * math.pi * j / NU
        cph = math.cos(ph)
        dip = 0.055 * max(0.0, cph) ** 4
        pts.append(Vector((0.078 * math.sin(ph), 0.012 - 0.075 * cph + 0.03 * (1 - cph) / 2,
                           1.095 - dip + 0.01 * (1 - cph) / 2)))
        rads.append(0.022 + 0.020 * ((1 - cph) / 2) ** 1.5)
    rings = []
    for j in range(NU):
        t = (pts[(j + 1) % NU] - pts[j - 1]).normalized()
        out = Vector((pts[j].x, pts[j].y - 0.012, 0)).normalized()
        up = t.cross(out).normalized()
        rings.append([pts[j] + (out * math.cos(2 * math.pi * k / 16) * 1.15 + up * math.sin(2 * math.pi * k / 16)) * rads[j]
                      for k in range(16)])
    rings.append(rings[0])
    b.add_grid(rings)
    add_ellipsoid(b, Vector((0, 0.118, 0.985)), Vector((0.13, 0.045, 0.115)),
                  Matrix.Rotation(math.radians(-12), 3, 'X'), nu=32, nv=16)
    objs[name] = build_obj(name, b.v, b.f, [mat], b.fm)


def build_ring_collar(mat, name='Collar', rx=0.066, ry=0.064, r0=0.016, r1=0.006, z=1.096, dip=0.040, tall=1.5):
    """knit / jacket collar ring around the neck base"""
    b = MeshBuf()
    NU = 48
    pts, rads = [], []
    for j in range(NU):
        ph = 2 * math.pi * j / NU
        cph = math.cos(ph)
        pts.append(Vector((rx * math.sin(ph), 0.010 - ry * cph + 0.012 * (1 - cph) / 2,
                           z - dip * max(0.0, cph) ** 4 + 0.012 * (1 - cph) / 2)))
        rads.append(r0 + r1 * ((1 - cph) / 2))
    rings = []
    for j in range(NU):
        t = (pts[(j + 1) % NU] - pts[j - 1]).normalized()
        out = Vector((pts[j].x, pts[j].y - 0.010, 0)).normalized()
        up = t.cross(out).normalized()
        rings.append([pts[j] + (out * math.cos(2 * math.pi * k / 16) * 1.1 + up * math.sin(2 * math.pi * k / 16) * tall) * rads[j]
                      for k in range(16)])
    rings.append(rings[0])
    b.add_grid(rings)
    objs[name] = build_obj(name, b.v, b.f, [mat], b.fm)


def build_shirt_collar(mat, name='ShirtCollar', tip=(0.054, 1.040), spread=1.0):
    """two pointed shirt-collar tips at the neck"""
    b = MeshBuf()
    for sx in (-1, 1):
        tipp = torso_surface(tip[0] * sx * spread, tip[1], 0.020)
        a0 = torso_surface(0.004 * sx, 1.070, 0.028)
        a1 = torso_surface(0.034 * sx * spread, 1.098, 0.022)
        nrm = Vector((0, -1, 0.3)).normalized()
        i0 = len(b.v)
        for p in (a0, a1, tipp):
            b.v.append(p + nrm * 0.004)
        for p in (a0, a1, tipp):
            b.v.append(p - nrm * 0.004)
        b.f += [(i0, i0 + 1, i0 + 2), (i0 + 5, i0 + 4, i0 + 3), (i0, i0 + 3, i0 + 4, i0 + 1),
                (i0 + 1, i0 + 4, i0 + 5, i0 + 2), (i0 + 2, i0 + 5, i0 + 3, i0)]
        b.fm += [0] * 5
    objs[name] = build_obj(name, b.v, b.f, [mat], b.fm, smooth=False)


def build_front_panel(mat, name, x0, x1, z0, z1, off=0.004, nx=10, nz=14, shape=None):
    """flat panel lying on the torso front (V-neck insert, shirt front, stripe...).
    shape(t) -> (left x, right x) multipliers along the height t in 0..1 (0 = bottom)"""
    b = MeshBuf()
    rows = []
    for i in range(nz):
        t = i / (nz - 1)
        z = z0 + (z1 - z0) * t
        l, r = shape(t) if shape else (x0, x1)
        rows.append([torso_surface(l + (r - l) * j / (nx - 1), z, off) for j in range(nx)])
    b.add_grid(rows, closed=False)
    nb = len(b.v)
    for r in rows:
        b.v.extend([torso_surface(p.x, p.z, off - 0.003) for p in r])
    for i in range(nz - 1):
        for j in range(nx - 1):
            a_ = nb + i * nx + j
            b.f.append((a_ + 1, a_, a_ + nx, a_ + nx + 1)); b.fm.append(0)
    border = list(range(nx)) + [i * nx + nx - 1 for i in range(1, nz)] + \
        [(nz - 1) * nx + j for j in range(nx - 2, -1, -1)] + [i * nx for i in range(nz - 2, -1, -1)]
    for k in range(len(border) - 1):
        a_, c_ = border[k], border[k + 1]
        b.f.append((a_, c_, nb + c_, nb + a_)); b.fm.append(0)
    objs[name] = build_obj(name, b.v, b.f, [mat], b.fm, smooth=False)


def build_buttons(mat, name, zs, x=0.0, off=0.006, r=0.0085):
    b = MeshBuf()
    for z in zs:
        add_ellipsoid(b, torso_surface(x, z, off), Vector((r, r * 0.55, r)), nu=14, nv=8)
    objs[name] = build_obj(name, b.v, b.f, [mat], b.fm)


def build_pants(mat, r0=0.071, r1=0.075, name='Pants', hip=(0.150, 0.098, 0.075)):
    b = MeshBuf()
    for side in (1, -1):
        x = LEG_X * side
        ctrl = [Vector((x * 0.95, 0.0, HIP_Z)), Vector((x, -0.004, (HIP_Z + KNEE_Z) / 2)),
                Vector((x, -0.010, KNEE_Z)), Vector((x, -0.004, (KNEE_Z + ANKLE_Z) / 2)), Vector((x, 0.0, ANKLE_Z - 0.01))]
        p = smooth_poly(ctrl, 24)
        add_tube(b, p, [r0 + (r1 - r0) * (i / 23) for i in range(24)], nu=28, cap0='round', cap1='cuff')
    add_ellipsoid(b, Vector((0, 0.005, HIP_Z + 0.005)), Vector(hip), nu=32, nv=14)
    objs[name] = build_obj(name, b.v, b.f, [mat], b.fm)


def build_legs(mat, top=0.66, r=0.040, name='Legs'):
    b = MeshBuf()
    for side in (1, -1):
        x = LEG_X * side
        ctrl = [Vector((x * 0.9, 0.0, top)), Vector((x, -0.004, (HIP_Z + KNEE_Z) / 2)),
                Vector((x, -0.008, KNEE_Z)), Vector((x, -0.002, (KNEE_Z + ANKLE_Z) / 2)), Vector((x, 0.0, ANKLE_Z + 0.01))]
        p = smooth_poly(ctrl, 24)
        add_tube(b, p, [r - 0.009 * (i / 23) + 0.002 * math.sin(math.pi * i / 23) for i in range(24)], nu=20,
                 cap0='round', cap1='flat')
    objs[name] = build_obj(name, b.v, b.f, [mat], b.fm)


def build_skirt(mat, z0=0.705, length=0.205, ax0=0.140, ay0=0.095, flare=(0.072, 0.062), pleats=16, depth=0.055,
                name='Skirt'):
    """A-line (flare > 0) or pencil (flare ~ 0, pleats 0) skirt"""
    b = MeshBuf()
    SK = 96
    rings = []
    for i in range(14):
        t = i / 13
        z = z0 - length * t
        ax = ax0 + flare[0] * t ** 1.1
        ay = ay0 + flare[1] * t ** 1.1
        ring = []
        for j in range(SK):
            ph = 2 * math.pi * j / SK
            r = 1.0
            if pleats:
                saw = abs(((j / SK) * pleats) % 1.0 - 0.5) * 2
                r = 1 + depth * (saw - 0.5) * t
            ring.append(Vector((ax * r * math.sin(ph), 0.005 - ay * r * math.cos(ph), z)))
        rings.append(ring)
    b.add_grid(rings)
    objs[name] = build_obj(name, b.v, b.f, [mat], b.fm)


def build_glasses(mat, name='Glasses', rx=0.030, rz=0.024, off=0.010):
    """round-cornered frames over both eyes + bridge"""
    b = MeshBuf()
    for side in (1, -1):
        pts = []
        for k in range(41):
            a = 2 * math.pi * k / 40
            c, s = math.cos(a), math.sin(a)
            u = rx * math.copysign(abs(c) ** 0.7, c)
            v = rz * math.copysign(abs(s) ** 0.7, s)
            pts.append(face_uv(EYE_AZ * side, EYE_EL, u, v, off)[0])
        add_tube(b, pts, [0.0022] * len(pts), nu=8, cap0='flat', cap1='flat')
        # temple arm back toward the ear
        a0 = face_uv(EYE_AZ * side, EYE_EL, rx * side, 0.006, off)[0]
        a1 = surf(62 * side, EYE_EL + 2, 0.006)[0]
        a2 = surf(88 * side, EYE_EL, 0.004)[0]
        add_tube(b, bezier_pts(a0, a1, a2, 10), [0.0018] * 10, nu=6, cap0='flat', cap1='flat')
    l = face_uv(EYE_AZ, EYE_EL, -rx, 0.004, off)[0]
    r = face_uv(-EYE_AZ, EYE_EL, rx, 0.004, off)[0]
    m = surf(0, EYE_EL + 1, off + 0.004)[0]
    add_tube(b, bezier_pts(l, m, r, 10), [0.0020] * 10, nu=6, cap0='flat', cap1='flat')
    objs[name] = build_obj(name, b.v, b.f, [mat], b.fm)


def build_lashes(mat='eye'):
    """two flicks at the upper-outer corner of each eye, with a 'closed' shape key"""
    def lash_geo(side):
        v, f = [], []
        for (th0, ln, ang, w0) in ((38, 0.0075, 52, 0.0030), (14, 0.0080, 28, 0.0030)):
            t0 = math.radians(th0)
            u0, v0 = EYE_RX * 1.05 * math.cos(t0), EYE_RZ * 1.02 * math.sin(t0)
            a = math.radians(ang)
            i0 = len(v)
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
                k = i0 + 2 * i
                f.append((k, k + 2, k + 3, k + 1))
        return v, f
    for side in (1, -1):
        v, f = lash_geo(side)
        ob = build_obj("Lash." + ("L" if side > 0 else "R"), v, f, [mat], smooth=False)
        ob.shape_key_add(name="Basis")
        k = ob.shape_key_add(name="closed")
        _, en = surf(EYE_AZ * side, EYE_EL, 0.0)
        upv = frame_from_normal(en).col[1]
        for i, vtx in enumerate(ob.data.vertices):
            k.data[i].co = vtx.co - upv * 0.013
        objs[ob.name] = ob


def skin_skirt(ob, leg=0.45, z_hi=0.68, z_lo=0.50):
    """hips carry the waist; legs pull the hem (more 'leg' = tighter pencil skirt)"""
    ob.vertex_groups.clear()
    gS = ob.vertex_groups.new(name='DEF-spine')
    gL = ob.vertex_groups.new(name='DEF-thigh.L')
    gR = ob.vertex_groups.new(name='DEF-thigh.R')
    for v in ob.data.vertices:
        p = v.co
        k = leg * smoothstep(z_hi, z_lo, p.z)
        sl = smoothstep(-0.07, 0.07, p.x)
        gS.add([v.index], 1 - k, 'REPLACE')
        if k * sl > 0.004: gL.add([v.index], k * sl, 'REPLACE')
        if k * (1 - sl) > 0.004: gR.add([v.index], k * (1 - sl), 'REPLACE')
    mod = ob.modifiers.new("Armature", 'ARMATURE'); mod.object = rig
    ob.parent = rig


def skin_face(extra_head=()):
    """head, hair pieces and face features"""
    skin(objs['Head'], C=headb)
    for nm in extra_head:
        skin(objs[nm], C=headb)
    for nm in ('Eye.L', 'Eye.R', 'Brow.L', 'Brow.R', 'Lash.L', 'Lash.R'):
        if nm in objs:
            sfx = nm[-1]
            skin(objs[nm], C=['DEF-' + ('brow.' if nm.startswith('Brow') else 'eye.') + sfx])
    skin(objs['Mouth'], C=['DEF-mouth'])
    for nm in ('Sweat', 'Blush'):
        skin(objs[nm], C=headb)
    skin(objs['Neck'], C=neck + headb, power=4)


def skin_limbs(legs=('Pants',), feet=('Shoes',)):
    skin(objs['Sleeves'], L=ARM_L, R=ARM_R, power=5)
    skin(objs['Hands'], L=HAND_L, R=HAND_R, power=6)
    for nm in legs:
        skin(objs[nm], C=spine_low[:1], L=LEG_L, R=LEG_R, power=5)
    for nm in feet:
        skin(objs[nm], L=FOOT_L, R=FOOT_R, power=6)


def finish_character(out_w, thickness=None, props=None):
    face = {'Eye.L', 'Eye.R', 'Brow.L', 'Brow.R', 'Mouth', 'Lash.L', 'Lash.R', 'Blush'}
    apply_outlines(out_w, no_outline=face, thickness=thickness)
    add_props(dict(FACE_PROPS, **(props or {})))
    face_drivers()
    if 'Lash.L' in objs:
        for sfx in ('L', 'R'):
            drive(objs['Lash.' + sfx].data.shape_keys.key_blocks['closed'], 'value', 'v', [('v', 'blink_' + sfx)])
    s = globals().get('CHAR_SCALE', 1.0)
    rig.scale = (s, s, s)
    finalize()
