"""
Shared body parts. Each builder takes the per-character shape values as arguments.
Globals used: T_LEVELS (torso cross-sections), SHOULDER, ARM_DIR_DEG, UPPER_LEN, FORE_LEN, HAND_LEN, LEG_X.
"""

def build_head_neck():
    b = MeshBuf()
    add_ellipsoid(b, HEAD_C, HEAD_R, nu=64, nv=32)
    objs['Head'] = build_obj("Head", b.v, b.f, ['skin'], b.fm)
    b = MeshBuf()
    add_tube(b, [Vector((0, 0.005, z)) for z in (NECK_BOT, 1.12, 1.18, NECK_TOP)], [0.036] * 4, nu=20,
             cap0='flat', cap1='flat')
    objs['Neck'] = build_obj("Neck", b.v, b.f, ['skin'], b.fm)


def superellipse_ring(z, a, b_, yoff=0.0, n=3.2, nu=48):
    ring = []
    for j in range(nu):
        ph = 2 * math.pi * j / nu
        c, s = math.cos(ph), math.sin(ph)
        x = a * math.copysign(abs(c) ** (2 / n), c)
        y = b_ * math.copysign(abs(s) ** (2 / n), s)
        ring.append(Vector((x, y + yoff, z)))
    return ring


def build_torso(hem_levels, mat):
    """T_LEVELS: (z, half-width, half-depth, yoff, exponent) rows; hem_levels: (z, a, d) rows"""
    b = MeshBuf()
    rings = [superellipse_ring(z, a, d, yo, n) for (z, a, d, yo, n) in T_LEVELS]
    dense = []
    for i in range(len(rings) - 1):
        for k in range(3):
            t = k / 3
            dense.append([ra.lerp(rb, t) for ra, rb in zip(rings[i], rings[i + 1])])
    dense.append(rings[-1])
    b.add_grid(dense, cap0=Vector((0, 0.005, 0.638)), cap1=Vector((0, 0.01, 1.102)))
    hem = [superellipse_ring(z, a, d, 0.005, 3.0) for (z, a, d) in hem_levels]
    b.add_grid(hem, mat=0)
    objs['Torso'] = build_obj("Torso", b.v, b.f, [mat], b.fm)


def torso_surface(x, z, off):
    """front surface point of the torso at (x, z), pushed out by off (front = -y)"""
    for i in range(len(T_LEVELS) - 1):
        z0, a0, d0, y0, n0 = T_LEVELS[i]; z1, a1, d1, y1, n1 = T_LEVELS[i + 1]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            a = a0 + (a1 - a0) * t; d = d0 + (d1 - d0) * t; yo = y0 + (y1 - y0) * t; n = n0 + (n1 - n0) * t
            break
    else:
        z0, a, d, yo, n = T_LEVELS[-1]
    u = min(abs(x) / a, 0.999)
    y = d * (1 - u ** n) ** (1 / n)
    return Vector((x, yo - y - off, z))


def build_pocket(height, halfw, taper, mat):
    """kangaroo pocket: bottom at z=0.69, given height / bottom half-width / top narrowing"""
    b = MeshBuf()
    PK = 14
    rows = []
    for i in range(7):
        z = 0.69 + height * i / 6
        hw = halfw - taper * (i / 6)
        rows.append([torso_surface(-hw + 2 * hw * j / (PK - 1), z, 0.006) for j in range(PK)])
    b.add_grid(rows, closed=False)
    nb = len(b.v)
    for r in rows:
        b.v.extend([torso_surface(p.x, p.z, 0.001) for p in r])
    for i in range(len(rows) - 1):
        for j in range(PK - 1):
            a_ = nb + i * PK + j
            b.f.append((a_ + 1, a_, a_ + PK, a_ + PK + 1)); b.fm.append(0)
    front_border = list(range(0, PK)) + [i * PK + PK - 1 for i in range(1, 7)] + \
        [6 * PK + j for j in range(PK - 2, -1, -1)] + [i * PK for i in range(5, -1, -1)]
    back_border = [nb + i for i in front_border]
    for k in range(len(front_border) - 1):
        b.f.append((front_border[k], front_border[k + 1], back_border[k + 1], back_border[k])); b.fm.append(0)
    objs['Pocket'] = build_obj("Pocket", b.v, b.f, [mat], b.fm)


def arm_points(side):
    a = math.radians(ARM_DIR_DEG)
    d = Vector((math.cos(a) * side, 0, -math.sin(a)))
    S = Vector((SHOULDER.x * side, SHOULDER.y, SHOULDER.z))
    E = S + d * UPPER_LEN + Vector((0, 0.022, 0))
    W = E + d * FORE_LEN - Vector((0, 0.022, 0))
    H = W + d * HAND_LEN
    return S, E, W, H, d


def build_sleeves(r0, dr, bulge, mat):
    """tube sleeves: radius r0 at the shoulder, r0-dr at the wrist, slight mid bulge"""
    b = MeshBuf()
    for side in (1, -1):
        S, E, W, H, d = arm_points(side)
        p = smooth_poly([S, S.lerp(E, 0.5), E, E.lerp(W, 0.5), W], 26)
        n = len(p)
        rr = [r0 - dr * (i / (n - 1)) + bulge * math.sin(math.pi * min((i / (n - 1)) / 0.5, 1)) for i in range(n)]
        add_tube(b, p, rr, nu=28, cap0='round', cap1='cuff')
    objs['Sleeves'] = build_obj("Sleeves", b.v, b.f, [mat], b.fm)


def build_hands(palm_off, palm_r, fing_off, fing_r):
    """mitten hands: palm + fingers ellipsoids along the arm, thumb in front"""
    b = MeshBuf()
    for side in (1, -1):
        S, E, W, H, d = arm_points(side)
        pn = Vector((-math.sin(math.radians(ARM_DIR_DEG)) * side, 0, -math.cos(math.radians(ARM_DIR_DEG))))
        wy = d.cross(pn).normalized()
        rot = Matrix((pn, wy, d)).transposed()   # local x=palm normal, y=width, z=along arm
        add_ellipsoid(b, W + d * palm_off, Vector(palm_r), rot, nu=28, nv=16)
        add_ellipsoid(b, W + d * fing_off + pn * 0.005, Vector(fing_r), rot, nu=28, nv=16)
        tw = W + d * 0.036 + Vector((0, -0.040, 0)) + pn * 0.008
        add_ellipsoid(b, tw, Vector((0.015, 0.015, 0.031)),
                      Matrix.Rotation(math.radians(30), 3, (pn.cross(d)).normalized()) @ rot, nu=16, nv=10)
    objs['Hands'] = build_obj("Hands", b.v, b.f, ['skin'], b.fm)


def build_shoes(y, body_z, body_r, sole_r):
    """sneakers: flattened body (material 'shoe') on a sole (material 'sole')"""
    b = MeshBuf()
    for side in (1, -1):
        x = LEG_X * side
        base_v = len(b.v)
        add_ellipsoid(b, Vector((x, y, body_z)), Vector(body_r), nu=32, nv=16, mat=0)
        for vi in range(base_v, len(b.v)):
            v = b.v[vi]
            if v.z < 0.012:
                b.v[vi] = Vector((v.x, v.y, 0.012))
        add_ellipsoid(b, Vector((x, y, 0.012)), Vector(sole_r), nu=32, nv=10, mat=1)
        vv = b.v
        for vi in range(len(vv) - (32 * 9 + 2), len(vv)):
            if vv[vi].z < 0.0:
                vv[vi] = Vector((vv[vi].x, vv[vi].y, 0.0))
    objs['Shoes'] = build_obj("Shoes", b.v, b.f, ['shoe', 'sole'], b.fm)
