"""
Procedural build of the beanie/hoodie boy character.
Run:  blender -b --factory-startup -P build_beanie_boy.py  (archived first version)
Outputs: beanie_boy.blend next to this script.

Everything (mesh, toon materials, outlines, Rigify rig, weights, face controls)
is generated here so it can be tweaked and rebuilt.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "beanie_boy.blend")

# ----------------------------------------------------------------------------
# Proportions (meters, character faces -Y, +X is character's LEFT)
# ----------------------------------------------------------------------------
HEAD_C = Vector((0.0, 0.0, 1.335))
HEAD_R = Vector((0.200, 0.190, 0.205))
NECK_BOT, NECK_TOP = 1.04, 1.25
SHOULDER = Vector((0.176, 0.010, 1.025))
ARM_DIR_DEG = 52.0           # A-pose: degrees below horizontal
UPPER_LEN, FORE_LEN, HAND_LEN = 0.215, 0.200, 0.10
HIP_Z, KNEE_Z, ANKLE_Z = 0.70, 0.37, 0.075
LEG_X = 0.082
OUTLINE_W = 0.0065

def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)

PAL = {
    'skin':   ('#F3F0E9', '#C9C7D3'),
    'hoodie': ('#2C6CDB', '#1A45A6'),
    'hood_in':('#2257BE', '#14347F'),
    'beanie': ('#3270D6', '#1D459F'),
    'hair':   ('#A9471A', '#6B270C'),
    'pants':  ('#202229', '#0C0D11'),
    'shoe':   ('#F4F4F4', '#BFC4D0'),
    'sole':   ('#BFC3CB', '#8E93A0'),
    'string': ('#F5F3EE', '#C8C8D2'),
    'eye':    ('#2A1E40', '#2A1E40'),
    'white':  ('#FFFFFF', '#FFFFFF'),
    'mouth':  ('#3E0C18', '#3E0C18'),
    'tongue': ('#E0646B', '#C04B55'),
    'brow':   ('#3A2418', '#3A2418'),
}
OUTLINE_COL = '#151A45'

# ----------------------------------------------------------------------------
# Scene reset
# ----------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
COL = bpy.data.collections.new("BeanieBoy")
scene.collection.children.link(COL)

# ----------------------------------------------------------------------------
# Materials
# ----------------------------------------------------------------------------
MATS = {}

def toon_mat(name, base, shade, flat=False, rib=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (900, 0)
    emit = nt.nodes.new('ShaderNodeEmission'); emit.location = (700, 0)
    nt.links.new(emit.outputs[0], out.inputs[0])
    if flat:
        emit.inputs['Color'].default_value = srgb(base)
        m.diffuse_color = srgb(base)
        return m
    diff = nt.nodes.new('ShaderNodeBsdfDiffuse'); diff.location = (-600, 0)
    s2r = nt.nodes.new('ShaderNodeShaderToRGB'); s2r.location = (-400, 0)
    nt.links.new(diff.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new('ShaderNodeRGBToBW'); bw.location = (-220, 0)
    nt.links.new(s2r.outputs[0], bw.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.location = (-40, 0)
    mr.interpolation_type = 'SMOOTHERSTEP'
    mr.inputs['From Min'].default_value = 0.22
    mr.inputs['From Max'].default_value = 0.42
    nt.links.new(bw.outputs[0], mr.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.location = (200, 0)
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = srgb(shade)
    mix.inputs['B'].default_value = srgb(base)
    nt.links.new(mr.outputs[0], mix.inputs['Factor'])
    col_out = mix.outputs['Result']
    # soft highlight band
    mr2 = nt.nodes.new('ShaderNodeMapRange'); mr2.location = (-40, -250)
    mr2.interpolation_type = 'SMOOTHERSTEP'
    mr2.inputs['From Min'].default_value = 0.95
    mr2.inputs['From Max'].default_value = 1.25
    mr2.inputs['To Max'].default_value = 0.10
    nt.links.new(bw.outputs[0], mr2.inputs['Value'])
    mixh = nt.nodes.new('ShaderNodeMix'); mixh.location = (400, 0)
    mixh.data_type = 'RGBA'; mixh.blend_type = 'SCREEN'
    mixh.inputs['B'].default_value = (1, 1, 1, 1)
    nt.links.new(mr2.outputs[0], mixh.inputs['Factor'])
    nt.links.new(col_out, mixh.inputs['A'])
    col_out = mixh.outputs['Result']
    if rib:
        # knit ribs: darken thin stripes around object Z axis
        tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-900, -400)
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); sep.location = (-720, -400)
        nt.links.new(tc.outputs['Object'], sep.inputs[0])
        at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; at.location = (-540, -400)
        nt.links.new(sep.outputs['Y'], at.inputs[0]); nt.links.new(sep.outputs['X'], at.inputs[1])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.location = (-360, -400)
        mul.inputs[1].default_value = rib / (2 * math.pi)
        nt.links.new(at.outputs[0], mul.inputs[0])
        fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; fr.location = (-200, -400)
        nt.links.new(mul.outputs[0], fr.inputs[0])
        pp = nt.nodes.new('ShaderNodeMath'); pp.operation = 'PINGPONG'; pp.location = (-40, -400)
        pp.inputs[1].default_value = 0.5
        nt.links.new(fr.outputs[0], pp.inputs[0])
        st = nt.nodes.new('ShaderNodeMapRange'); st.location = (120, -400)
        st.inputs['From Min'].default_value = 0.0
        st.inputs['From Max'].default_value = 0.09
        st.inputs['To Min'].default_value = 0.30
        st.inputs['To Max'].default_value = 0.0
        nt.links.new(pp.outputs[0], st.inputs['Value'])
        mixr = nt.nodes.new('ShaderNodeMix'); mixr.location = (560, -150)
        mixr.data_type = 'RGBA'; mixr.blend_type = 'MULTIPLY'
        mixr.inputs['B'].default_value = srgb(shade)
        nt.links.new(st.outputs[0], mixr.inputs['Factor'])
        nt.links.new(col_out, mixr.inputs['A'])
        col_out = mixr.outputs['Result']
    nt.links.new(col_out, emit.inputs['Color'])
    m.diffuse_color = srgb(base)
    return m

def outline_mat():
    m = bpy.data.materials.new("Outline")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (600, 0)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); geo.location = (0, 200)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.location = (200, 100)
    em = nt.nodes.new('ShaderNodeEmission'); em.location = (200, -50)
    em.inputs['Color'].default_value = srgb(OUTLINE_COL)
    mix = nt.nodes.new('ShaderNodeMixShader'); mix.location = (400, 0)
    nt.links.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m.use_backface_culling = True
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    m.diffuse_color = srgb(OUTLINE_COL)
    return m

for k, (b, s) in PAL.items():
    flat = k in ('eye', 'white', 'mouth', 'brow')
    MATS[k] = toon_mat("M_" + k, b, s, flat=flat,
                       rib=(56 if k == 'beanie' else 0))
MATS['outline'] = outline_mat()

# ----------------------------------------------------------------------------
# Geometry helpers
# ----------------------------------------------------------------------------
def build_obj(name, verts, faces, mat_names, face_mats=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    for mn in mat_names:
        me.materials.append(MATS[mn])
    if face_mats:
        for p, mi in zip(me.polygons, face_mats):
            p.material_index = mi
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    # recalc normals outward
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return ob

class MeshBuf:
    def __init__(self):
        self.v = []; self.f = []; self.fm = []
    def add_grid(self, rings, closed=True, cap0=None, cap1=None, mat=0):
        """rings: list of lists of Vectors (same count). caps: Vector center or None."""
        n = len(rings[0]); base = len(self.v)
        for r in rings:
            self.v.extend(r)
        nr = len(rings)
        seg = n if closed else n - 1
        for i in range(nr - 1):
            for j in range(seg):
                a = base + i * n + j
                b = base + i * n + (j + 1) % n
                c = base + (i + 1) * n + (j + 1) % n
                d = base + (i + 1) * n + j
                self.f.append((a, b, c, d)); self.fm.append(mat)
        if cap0 is not None:
            ci = len(self.v); self.v.append(cap0)
            for j in range(seg):
                self.f.append((base + (j + 1) % n, base + j, ci)); self.fm.append(mat)
        if cap1 is not None:
            ci = len(self.v); self.v.append(cap1)
            last = base + (nr - 1) * n
            for j in range(seg):
                self.f.append((last + j, last + (j + 1) % n, ci)); self.fm.append(mat)

def ellipsoid_rings(center, radii, rot=Matrix.Identity(3), nu=32, nv=16, v0=0.0, v1=math.pi):
    rings = []
    for i in range(nv + 1):
        th = v0 + (v1 - v0) * i / nv     # 0 = top (+Z local)
        ring = []
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            p = Vector((radii[0] * math.sin(th) * math.cos(ph),
                        radii[1] * math.sin(th) * math.sin(ph),
                        radii[2] * math.cos(th)))
            ring.append(center + rot @ p)
        rings.append(ring)
    return rings

def add_ellipsoid(buf, center, radii, rot=Matrix.Identity(3), nu=32, nv=16, mat=0):
    rings = ellipsoid_rings(center, radii, rot, nu, nv, 0.0001, math.pi - 0.0001)
    top = center + rot @ Vector((0, 0, radii[2]))
    bot = center + rot @ Vector((0, 0, -radii[2]))
    buf.add_grid(rings[1:-1], cap0=top, cap1=bot, mat=mat)

def frames_along(points):
    """parallel transport frames: returns list of (T, N, B)"""
    T = []
    for i in range(len(points)):
        a = points[max(i - 1, 0)]; b = points[min(i + 1, len(points) - 1)]
        T.append((b - a).normalized())
    ref = Vector((0, 1, 0)) if abs(T[0].y) < 0.9 else Vector((1, 0, 0))
    N = (ref - T[0] * ref.dot(T[0])).normalized()
    out = []
    for i, t in enumerate(T):
        if i > 0:
            N = (N - t * N.dot(t)).normalized()
        out.append((t, N, t.cross(N)))
    return out

def add_tube(buf, pts, radii, nu=24, cap0='round', cap1='round', mat=0, squash=None):
    fr = frames_along(pts)
    rings = []
    def ring_at(c, t, n, b, r, sq=(1, 1)):
        return [c + (n * math.cos(2 * math.pi * j / nu) * sq[0] + b * math.sin(2 * math.pi * j / nu) * sq[1]) * r
                for j in range(nu)]
    sq = squash or [(1, 1)] * len(pts)
    # start cap
    c0 = None
    if cap0 == 'round':
        t, n, b = fr[0]
        for k in range(5, 0, -1):
            a = math.pi / 2 * k / 6
            rings.append(ring_at(pts[0] - t * radii[0] * math.sin(a), t, n, b, radii[0] * math.cos(a), sq[0]))
        c0 = pts[0] - t * radii[0]
    elif cap0 == 'flat':
        c0 = pts[0]
    for i, p in enumerate(pts):
        t, n, b = fr[i]
        rings.append(ring_at(p, t, n, b, radii[i], sq[i]))
    c1 = None
    if cap1 == 'round':
        t, n, b = fr[-1]
        for k in range(1, 6):
            a = math.pi / 2 * k / 6
            rings.append(ring_at(pts[-1] + t * radii[-1] * math.sin(a), t, n, b, radii[-1] * math.cos(a), sq[-1]))
        c1 = pts[-1] + t * radii[-1]
    elif cap1 == 'flat':
        c1 = pts[-1]
    elif cap1 == 'cuff':
        t, n, b = fr[-1]
        rings.append(ring_at(pts[-1] + t * 0.004, t, n, b, radii[-1] * 0.92, sq[-1]))
        rings.append(ring_at(pts[-1] - t * 0.01, t, n, b, radii[-1] * 0.80, sq[-1]))
        c1 = pts[-1] - t * 0.01
    buf.add_grid(rings, cap0=c0, cap1=c1, mat=mat)

def bezier_pts(p0, p1, p2, n):
    return [(1 - s) ** 2 * p0 + 2 * (1 - s) * s * p1 + s * s * p2 for s in [i / (n - 1) for i in range(n)]]

def smooth_poly(ctrl, n):
    """Catmull-Rom through control points"""
    out = []
    P = [ctrl[0]] + ctrl + [ctrl[-1]]
    segs = len(ctrl) - 1
    for i in range(n):
        u = i / (n - 1) * segs
        k = min(int(u), segs - 1); t = u - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                          (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out

# head surface mapping ------------------------------------------------------
def hdir(az, el):
    az, el = math.radians(az), math.radians(el)
    return Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))

def surf(az, el, off=0.0, c=HEAD_C, R=HEAD_R):
    d = hdir(az, el)
    t = 1.0 / math.sqrt((d.x / R.x) ** 2 + (d.y / R.y) ** 2 + (d.z / R.z) ** 2)
    p = d * t
    n = Vector((p.x / R.x ** 2, p.y / R.y ** 2, p.z / R.z ** 2)).normalized()
    return c + p + n * off, n

def face_uv(az0, el0, u, v, off):
    R = 0.2
    return surf(az0 + math.degrees(u / R), el0 + math.degrees(v / R), off)

def frame_from_normal(n):
    up = Vector((0, 0, 1))
    x = up.cross(n).normalized() if abs(n.z) < 0.95 else Vector((1, 0, 0))
    z = n.cross(x).normalized()
    return Matrix((x, z, n)).transposed()   # columns: x(across), z(up), n

# ----------------------------------------------------------------------------
# BODY PARTS
# ----------------------------------------------------------------------------
objs = {}

# Head ---------------------------------------------------------------------
b = MeshBuf()
add_ellipsoid(b, HEAD_C, HEAD_R, nu=64, nv=32)
objs['Head'] = build_obj("Head", b.v, b.f, ['skin'], b.fm)

# Neck
b = MeshBuf()
add_tube(b, [Vector((0, 0.005, z)) for z in (NECK_BOT, 1.12, 1.18, NECK_TOP)], [0.036] * 4, nu=20,
         cap0='flat', cap1='flat')
objs['Neck'] = build_obj("Neck", b.v, b.f, ['skin'], b.fm)

# Torso (hoodie body) -------------------------------------------------------
def superellipse_ring(z, a, b_, yoff=0.0, n=3.2, nu=48):
    ring = []
    for j in range(nu):
        ph = 2 * math.pi * j / nu
        c, s = math.cos(ph), math.sin(ph)
        x = a * math.copysign(abs(c) ** (2 / n), c)
        y = b_ * math.copysign(abs(s) ** (2 / n), s)
        ring.append(Vector((x, y + yoff, z)))
    return ring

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
b = MeshBuf()
rings = [superellipse_ring(z, a, d, yo, n) for (z, a, d, yo, n) in T_LEVELS]
# densify vertically
dense = []
for i in range(len(rings) - 1):
    for k in range(3):
        t = k / 3
        dense.append([ra.lerp(rb, t) for ra, rb in zip(rings[i], rings[i + 1])])
dense.append(rings[-1])
b.add_grid(dense, cap0=Vector((0, 0.005, 0.638)), cap1=Vector((0, 0.01, 1.102)))
# hem band
hem = [superellipse_ring(z, a, d, 0.005, 3.0) for (z, a, d) in
       [(0.632, 0.164, 0.110), (0.640, 0.171, 0.116), (0.672, 0.172, 0.117), (0.680, 0.167, 0.112)]]
b.add_grid(hem, mat=0)
objs['Torso'] = build_obj("Torso", b.v, b.f, ['hoodie'], b.fm)

def torso_surface(x, z, off):
    """front surface point of torso at (x, z): returns y (front = -y)"""
    # find level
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

# Kangaroo pocket -------------------------------------------------------------
b = MeshBuf()
PK = 14
rows = []
for i in range(7):
    z = 0.69 + 0.135 * i / 6
    halfw = 0.118 - 0.030 * (i / 6)
    rows.append([torso_surface(-halfw + 2 * halfw * j / (PK - 1), z, 0.006) for j in range(PK)])
b.add_grid(rows, closed=False)
# back side (inner) to give thickness
nb = len(b.v)
back = [[torso_surface(p.x, p.z, 0.001) for p in r] for r in rows]
for r in back:
    b.v.extend(r)
for i in range(len(rows) - 1):
    for j in range(PK - 1):
        a_ = nb + i * PK + j
        b.f.append((a_ + 1, a_, a_ + PK, a_ + PK + 1)); b.fm.append(0)
# side walls
def wall(idx_a, idx_b):
    for k in range(len(idx_a) - 1):
        b.f.append((idx_a[k], idx_a[k + 1], idx_b[k + 1], idx_b[k])); b.fm.append(0)
front_border = list(range(0, PK)) + [i * PK + PK - 1 for i in range(1, 7)] + \
    [6 * PK + j for j in range(PK - 2, -1, -1)] + [i * PK for i in range(5, -1, -1)]
back_border = [nb + i for i in front_border]
wall(front_border, back_border)
objs['Pocket'] = build_obj("Pocket", b.v, b.f, ['hoodie'], b.fm)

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
HC = HEAD_C + Vector((0, 0.030, 0.018))
HRAD = Vector((0.244, 0.250, 0.258))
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

# Arms (sleeves) + hands ----------------------------------------------------
def arm_points(side):
    a = math.radians(ARM_DIR_DEG)
    d = Vector((math.cos(a) * side, 0, -math.sin(a)))
    S = Vector((SHOULDER.x * side, SHOULDER.y, SHOULDER.z))
    E = S + d * UPPER_LEN + Vector((0, 0.022, 0))
    W = E + d * FORE_LEN - Vector((0, 0.022, 0))
    H = W + d * HAND_LEN
    return S, E, W, H, d

b = MeshBuf()
for side in (1, -1):
    S, E, W, H, d = arm_points(side)
    ctrl = [S, S.lerp(E, 0.5), E, E.lerp(W, 0.5), W]
    p = smooth_poly(ctrl, 26)
    n = len(p)
    rr = []
    for i in range(n):
        t = i / (n - 1)
        rr.append(0.066 - 0.010 * t + 0.004 * math.sin(math.pi * min(t / 0.5, 1)))
    add_tube(b, p, rr, nu=28, cap0='round', cap1='cuff')
objs['Sleeves'] = build_obj("Sleeves", b.v, b.f, ['hoodie'], b.fm)

b = MeshBuf()
for side in (1, -1):
    S, E, W, H, d = arm_points(side)
    # hand frame: x=d (down the arm), palm normal faces the body/down
    pn = Vector((-math.sin(math.radians(ARM_DIR_DEG)) * side, 0, -math.cos(math.radians(ARM_DIR_DEG))))
    wy = d.cross(pn).normalized()
    rot = Matrix((pn, wy, d)).transposed()   # local x=palm normal, y=width, z=along arm
    add_ellipsoid(b, W + d * 0.040, Vector((0.033, 0.046, 0.048)), rot, nu=28, nv=16)
    add_ellipsoid(b, W + d * 0.086 + pn * 0.005, Vector((0.027, 0.042, 0.036)), rot, nu=28, nv=16)
    # thumb: front side (-Y) of the hand
    th_rot = rot @ Matrix.Rotation(math.radians(-35 * side), 3, 'X')
    tw = W + d * 0.036 + Vector((0, -0.040, 0)) + pn * 0.008
    add_ellipsoid(b, tw, Vector((0.015, 0.015, 0.031)),
                  Matrix.Rotation(math.radians(30), 3, (pn.cross(d)).normalized()) @ rot, nu=16, nv=10)
objs['Hands'] = build_obj("Hands", b.v, b.f, ['skin'], b.fm)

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

# Shoes -------------------------------------------------------------------
b = MeshBuf()
for side in (1, -1):
    x = LEG_X * side
    base_v = len(b.v)
    add_ellipsoid(b, Vector((x, -0.030, 0.040)), Vector((0.054, 0.098, 0.042)), nu=32, nv=16, mat=0)
    for vi in range(base_v, len(b.v)):
        v = b.v[vi]
        if v.z < 0.012:
            b.v[vi] = Vector((v.x, v.y, 0.012))
    add_ellipsoid(b, Vector((x, -0.030, 0.012)), Vector((0.058, 0.103, 0.013)), nu=32, nv=10, mat=1)
    vv = b.v
    for vi in range(len(vv) - (32 * 9 + 2), len(vv)):
        if vv[vi].z < 0.0:
            vv[vi] = Vector((vv[vi].x, vv[vi].y, 0.0))
objs['Shoes'] = build_obj("Shoes", b.v, b.f, ['shoe', 'sole'], b.fm)

# Beanie --------------------------------------------------------------------
BEANIE_ORG = HEAD_C + Vector((0, 0.018, 0.063))
BEANIE_ROT = Matrix.Rotation(math.radians(-16), 3, 'X')
b = MeshBuf()
NUB = 112
cuff = []
RCX, RCY = 0.219, 0.214
for (h, rs) in [(0.0, 0.985), (0.005, 1.0), (0.040, 1.045), (0.074, 1.0), (0.080, 0.975)]:
    ring = []
    for j in range(NUB):
        ph = 2 * math.pi * j / NUB
        rib = 1 + 0.010 * math.cos(ph * 28 * 2)   # geometric ribs on the cuff
        ring.append(BEANIE_ORG + BEANIE_ROT @ Vector((RCX * rs * rib * math.sin(ph), -RCY * rs * rib * math.cos(ph), h)))
    cuff.append(ring)
inner = []
for (h, rs) in [(0.080, 0.94), (0.0, 0.94)]:
    inner.append([BEANIE_ORG + BEANIE_ROT @ Vector((RCX * rs * math.sin(2 * math.pi * j / NUB),
                                                     -RCY * rs * math.cos(2 * math.pi * j / NUB), h)) for j in range(NUB)])
b.add_grid(cuff + inner + [cuff[0]])
# dome
dome = []
NV = 18
for i in range(NV + 1):
    a = math.pi / 2 * i / NV
    if i == NV:
        break
    rs = 0.965 * math.cos(a) ** 0.9
    h = 0.066 + 0.250 * math.sin(a) ** 1.15
    ring = []
    for j in range(NUB // 2):
        ph = 2 * math.pi * j / (NUB // 2)
        ring.append(BEANIE_ORG + BEANIE_ROT @ Vector((RCX * rs * math.sin(ph), -RCY * rs * math.cos(ph) + 0.012 * math.sin(a) ** 2, h)))
    dome.append(ring)
top = BEANIE_ORG + BEANIE_ROT @ Vector((0, 0.012, 0.066 + 0.250))
b.add_grid(dome, cap1=top)
objs['Beanie'] = build_obj("Beanie", b.v, b.f, ['beanie'], b.fm)

# Hair ----------------------------------------------------------------------
def add_lock(buf, az0, el0, az1, el1, w=0.040, th=0.012, off0=0.004, off1=0.012, n=14, bend=0.0, nu=8):
    pts = []; ns = []
    for i in range(n):
        t = i / (n - 1)
        te = t ** 0.85
        az = az0 + (az1 - az0) * te
        el = el0 + (el1 - el0) * t + bend * math.sin(math.pi * t)
        off = off0 + (off1 - off0) * t ** 1.6
        p, nn = surf(az, el, off)
        pts.append(p); ns.append(nn)
    rings = []
    for i in range(n):
        t = i / (n - 1)
        a = pts[max(i - 1, 0)]; c = pts[min(i + 1, n - 1)]
        T = (c - a).normalized()
        N = (ns[i] - T * ns[i].dot(T)).normalized()
        B = T.cross(N)
        ww = w * max(1 - t, 0.0) ** 0.7 * (1 + 0.2 * math.sin(math.pi * min(t * 2, 1))) + 0.0008
        tt = th * (1 - 0.75 * t) + 0.0006
        ring = []
        for j in range(nu):
            ang = 2 * math.pi * j / nu
            ring.append(pts[i] + B * math.cos(ang) * ww * 0.5 + N * math.sin(ang) * tt * 0.5)
        rings.append(ring)
    buf.add_grid(rings, cap0=pts[0], cap1=pts[-1])

# Hair cap
b = MeshBuf()
rings = []
capR = HEAD_R * 1.045
cap_rings = ellipsoid_rings(HEAD_C, capR, nu=48, nv=24)
cv, cf = [], []
idx = {}
for i, r in enumerate(cap_rings):
    for j, p in enumerate(r):
        d = (p - HEAD_C)
        el = math.degrees(math.asin(max(-1, min(1, d.z / capR.z))))
        az = math.degrees(math.atan2(d.x, -d.y))
        aa = abs(az)
        if aa < 50: limit = 18
        elif aa < 100: limit = 18 - 22 * (aa - 50) / 50
        elif aa < 150: limit = -4 - 32 * (aa - 100) / 50
        else: limit = -36
        if el >= limit:
            idx[(i, j)] = len(cv); cv.append(p)
for i in range(len(cap_rings) - 1):
    for j in range(48):
        q = [(i, j), (i, (j + 1) % 48), (i + 1, (j + 1) % 48), (i + 1, j)]
        if all(k in idx for k in q):
            cf.append(tuple(idx[k] for k in q))
objs['Hair_Cap'] = build_obj("Hair_Cap", cv, cf, ['hair'])

# Bangs (visible under beanie and inside hood)
b = MeshBuf()
BANGS = [  # az0, el0, az1, el1, width, offset_end
    (-60, 40, -72, 8, 0.090, 0.034),
    (-44, 44, -52, 2, 0.092, 0.026),
    (-27, 46, -31, 0, 0.090, 0.020),
    (-10, 47, -10, -3, 0.090, 0.018),
    (7, 47, 11, 1, 0.090, 0.018),
    (23, 46, 30, -9, 0.092, 0.020),
    (39, 44, 47, -1, 0.090, 0.026),
    (55, 40, 66, 6, 0.088, 0.034),
    (-52, 46, -60, 18, 0.075, 0.016),
    (-35, 50, -39, 14, 0.075, 0.013),
    (-18, 52, -19, 12, 0.075, 0.011),
    (-1, 52, 2, 12, 0.075, 0.011),
    (15, 52, 19, 10, 0.075, 0.011),
    (31, 50, 37, 12, 0.075, 0.013),
    (47, 46, 55, 16, 0.075, 0.016),
]
for (a0, e0, a1, e1, w, o1) in BANGS:
    add_lock(b, a0, e0, a1, e1, w=w, th=0.020, off0=-0.006, off1=o1)
objs['Hair_Bangs'] = build_obj("Hair_Bangs", b.v, b.f, ['hair'], b.fm)

# Side / back spikes (hidden when hood is up)
b = MeshBuf()
SPIKES = []
for s in (1, -1):
    SPIKES += [
        (70 * s, 34, 86 * s, -2, 0.100, 0.008, 0.075),
        (84 * s, 32, 102 * s, -10, 0.105, 0.008, 0.095),
        (98 * s, 30, 116 * s, -4, 0.105, 0.008, 0.100),
        (112 * s, 24, 128 * s, -18, 0.105, 0.008, 0.080),
        (126 * s, 16, 140 * s, -30, 0.110, 0.008, 0.060),
        (141 * s, 12, 151 * s, -38, 0.110, 0.008, 0.045),
        (157 * s, 10, 163 * s, -44, 0.110, 0.008, 0.038),
        (172 * s, 10, 174 * s, -46, 0.110, 0.008, 0.034),
        # inner fill layer
        (92 * s, 32, 100 * s, 6, 0.090, 0.006, 0.040),
        (120 * s, 22, 128 * s, -10, 0.095, 0.006, 0.035),
        (148 * s, 14, 154 * s, -24, 0.095, 0.006, 0.026),
        (166 * s, 12, 170 * s, -30, 0.095, 0.006, 0.022),
    ]
for (a0, e0, a1, e1, w, o0, o1) in SPIKES:
    add_lock(b, a0, e0, a1, e1, w=w, th=0.022, off0=o0 - 0.012, off1=o1)
objs['Hair_Spikes'] = build_obj("Hair_Spikes", b.v, b.f, ['hair'], b.fm)

# Face features ---------------------------------------------------------------
EYE_AZ, EYE_EL = 17.0, -4.0
EYE_RX, EYE_RZ, EYE_RD = 0.0135, 0.0205, 0.006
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

# ----------------------------------------------------------------------------
# RIG (Rigify basic human, refit to this character)
# ----------------------------------------------------------------------------
bpy.ops.preferences.addon_enable(module='rigify')
bpy.ops.object.armature_basic_human_metarig_add()
meta = bpy.context.object
meta.name = "metarig"
for c in meta.users_collection:
    c.objects.unlink(meta)
COL.objects.link(meta)
bpy.context.view_layer.objects.active = meta
bpy.ops.object.mode_set(mode='EDIT')
eb = meta.data.edit_bones
zaxes = {e.name: e.z_axis.copy() for e in eb}

def setb(name, h, t, z=None):
    e = eb[name]
    e.head = h; e.tail = t
    e.align_roll(z if z is not None else zaxes[name])

for nm in ('breast.L', 'breast.R', 'pelvis.L', 'pelvis.R'):
    eb.remove(eb[nm])

setb('spine', (0, 0.012, 0.67), (0, 0.012, 0.79))
setb('spine.001', (0, 0.012, 0.79), (0, 0.012, 0.90))
setb('spine.002', (0, 0.012, 0.90), (0, 0.012, 0.985))
setb('spine.003', (0, 0.012, 0.985), (0, 0.010, 1.075))
setb('spine.004', (0, 0.010, 1.075), (0, 0.006, 1.115))
setb('spine.005', (0, 0.006, 1.115), (0, 0.003, 1.16))
setb('spine.006', (0, 0.003, 1.16), (0, 0.003, 1.60))

for side, sfx in ((1, '.L'), (-1, '.R')):
    S, E, W, H, d = arm_points(side)
    setb('shoulder' + sfx, (0.025 * side, -0.005, 1.065), (0.150 * side, 0.010, 1.065))
    setb('upper_arm' + sfx, S, E)
    setb('forearm' + sfx, E, W)
    setb('hand' + sfx, W, W + d * 0.055)
    x = LEG_X * side
    setb('thigh' + sfx, (x, 0.0, HIP_Z), (x, -0.010, KNEE_Z))
    setb('shin' + sfx, (x, -0.010, KNEE_Z), (x, 0.004, ANKLE_Z))
    setb('foot' + sfx, (x, 0.004, ANKLE_Z), (x, -0.075, 0.022))
    setb('toe' + sfx, (x, -0.075, 0.022), (x, -0.125, 0.022))
    setb('heel.02' + sfx, (x - 0.035 * side, 0.040, 0.0), (x + 0.035 * side, 0.040, 0.0))

# Extra bones: mitten fingers + thumb, face controls, beanie
def new_bone(name, h, t, parent, connect=False, z=Vector((0, 0, 1))):
    e = eb.new(name)
    e.head = h; e.tail = t
    e.parent = eb[parent]; e.use_connect = connect
    e.align_roll(z)
    return e

for side, sfx in ((1, '.L'), (-1, '.R')):
    S, E, W, H, d = arm_points(side)
    pn = Vector((-math.sin(math.radians(ARM_DIR_DEG)) * side, 0, -math.cos(math.radians(ARM_DIR_DEG))))
    new_bone('fingers.01' + sfx, W + d * 0.055, W + d * 0.077, 'hand' + sfx, z=pn)
    new_bone('fingers.02' + sfx, W + d * 0.077, W + d * 0.100, 'fingers.01' + sfx, connect=True, z=pn)
    tb = W + d * 0.018 + Vector((0, -0.022, 0)) + pn * 0.006
    tdir = (d * 0.8 + Vector((0, -0.6, 0))).normalized()
    new_bone('thumb.01' + sfx, tb, tb + tdir * 0.020, 'hand' + sfx, z=pn)
    new_bone('thumb.02' + sfx, tb + tdir * 0.020, tb + tdir * 0.040, 'thumb.01' + sfx, connect=True, z=pn)

FACE_BONES = {}
for side, sfx in ((1, '.L'), (-1, '.R')):
    p, n = surf(EYE_AZ * side, EYE_EL, 0.03)
    new_bone('eye' + sfx, HEAD_C, p, 'spine.006')
    p, n = surf(EYE_AZ * side, EYE_EL + 12.5, 0.03)
    new_bone('brow' + sfx, HEAD_C, p, 'spine.006')
p, n = surf(0, MOUTH_EL, 0.03)
new_bone('mouth', HEAD_C, p, 'spine.006')
bt = BEANIE_ORG + BEANIE_ROT @ Vector((0, 0.01, 0.075))
new_bone('beanie', bt, bt + BEANIE_ROT @ Vector((0, 0, 0.18)), 'spine.006', z=Vector((0, -1, 0)))

bpy.ops.object.mode_set(mode='POSE')
pb = meta.pose.bones
arm = meta.data
colls = arm.collections_all if hasattr(arm, 'collections_all') else arm.collections

def ensure_coll(name, row):
    c = colls.get(name)
    if c is None:
        c = arm.collections.new(name)
    try:
        c.rigify_ui_row = row
    except Exception:
        pass
    return c

face_c = ensure_coll('Face', 1)
fing_c = ensure_coll('Fingers', 2)
for side, sfx in ((1, '.L'), (-1, '.R')):
    for nm in ('fingers.01', 'thumb.01'):
        b_ = pb[nm + sfx]
        b_.rigify_type = 'limbs.super_finger'
        try:
            b_.rigify_parameters.make_extra_ik_control = False
        except Exception:
            pass
    for nm in ('fingers.01', 'fingers.02', 'thumb.01', 'thumb.02'):
        fing_c.assign(arm.bones[nm + sfx])
    for nm in ('eye', 'brow'):
        pb[nm + sfx].rigify_type = 'basic.super_copy'
        face_c.assign(arm.bones[nm + sfx])
pb['mouth'].rigify_type = 'basic.super_copy'
face_c.assign(arm.bones['mouth'])
pb['beanie'].rigify_type = 'basic.super_copy'
face_c.assign(arm.bones['beanie'])
for nm in ('eye.L', 'eye.R', 'brow.L', 'brow.R', 'mouth', 'beanie'):
    try:
        pb[nm].rigify_parameters.super_copy_widget_type = 'circle'
    except Exception:
        pass
# smoother rubber-hose limbs: more bbone segments
for nm in ('upper_arm.L', 'upper_arm.R', 'thigh.L', 'thigh.R'):
    try:
        pb[nm].rigify_parameters.bbones = 12
    except Exception:
        pass
bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.object.select_all(action='DESELECT')
meta.select_set(True)
bpy.context.view_layer.objects.active = meta
bpy.ops.pose.rigify_generate()
rig = bpy.data.objects.get('rig') or [o for o in bpy.data.objects if o.type == 'ARMATURE' and o != meta][0]
rig.name = "BeanieBoy_Rig"
meta.hide_viewport = True; meta.hide_render = True
for c in list(rig.users_collection):
    if c != COL:
        c.objects.unlink(rig)
if rig.name not in COL.objects:
    COL.objects.link(rig)

DEF = [b_.name for b_ in rig.data.bones if b_.name.startswith('DEF-')]
print("DEF bones:", DEF)

# ----------------------------------------------------------------------------
# Skinning (distance-based smooth weights restricted per part)
# ----------------------------------------------------------------------------
def seg_dist(p, a, b_):
    ab = b_ - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * t)).length

def defs(*prefixes):
    out = []
    for pfx in prefixes:
        out += [n for n in DEF if n == pfx or n.startswith(pfx + '.0') or n == pfx]
    return out

def sided(lst, sfx):
    return [n for n in lst if n.endswith(sfx)]

def skin(ob, C=(), L=(), R=(), power=5.0, maxinf=3, falloff=None):
    ob.vertex_groups.clear()
    bones = rig.data.bones
    groups = {}
    for nm in set(list(C) + list(L) + list(R)):
        groups[nm] = ob.vertex_groups.new(name=nm)
    for v in ob.data.vertices:
        p = ob.matrix_world @ v.co
        if p.x > 0.004:
            elig = list(C) + list(L)
        elif p.x < -0.004:
            elig = list(C) + list(R)
        else:
            elig = list(C) + list(L) + list(R)
        ws = []
        for nm in elig:
            bb = bones[nm]
            d = seg_dist(p, bb.head_local, bb.tail_local)
            ws.append((1.0 / (d ** power + 1e-9), nm))
        ws.sort(reverse=True)
        ws = ws[:maxinf]
        tot = sum(w for w, _ in ws)
        for w, nm in ws:
            if w / tot > 0.01:
                groups[nm].add([v.index], w / tot, 'REPLACE')
    mod = ob.modifiers.new("Armature", 'ARMATURE')
    mod.object = rig
    ob.parent = rig

SPINE = defs('DEF-spine')
spine_low = [n for n in SPINE if n in ('DEF-spine', 'DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003')]
neck = [n for n in SPINE if n in ('DEF-spine.004', 'DEF-spine.005')]
headb = ['DEF-spine.006']
print("spine", SPINE)

def limb(prefix, sfx):
    return [n for n in DEF if n.startswith(prefix) and (n.endswith(sfx) or (sfx + '.0') in n)]

for sfx in ('.L', '.R'):
    pass

ARM_L = limb('DEF-upper_arm', '.L') + limb('DEF-forearm', '.L')
ARM_R = limb('DEF-upper_arm', '.R') + limb('DEF-forearm', '.R')
HAND_L = limb('DEF-hand', '.L') + limb('DEF-fingers', '.L') + limb('DEF-thumb', '.L')
HAND_R = limb('DEF-hand', '.R') + limb('DEF-fingers', '.R') + limb('DEF-thumb', '.R')
LEG_L = limb('DEF-thigh', '.L') + limb('DEF-shin', '.L')
LEG_R = limb('DEF-thigh', '.R') + limb('DEF-shin', '.R')
FOOT_L = limb('DEF-foot', '.L') + limb('DEF-toe', '.L')
FOOT_R = limb('DEF-foot', '.R') + limb('DEF-toe', '.R')
print("ARM_L", ARM_L, "HAND_L", HAND_L, "LEG_L", LEG_L, "FOOT_L", FOOT_L)

skin(objs['Head'], C=headb)
skin(objs['Hair_Cap'], C=headb)
skin(objs['Hair_Bangs'], C=headb)
skin(objs['Hair_Spikes'], C=headb)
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
skin(objs['Beanie'], C=['DEF-beanie'] if 'DEF-beanie' in DEF else headb)

# ----------------------------------------------------------------------------
# Outlines (inverted hull) + extras
# ----------------------------------------------------------------------------
NO_OUTLINE = {'Eye.L', 'Eye.R', 'Brow.L', 'Brow.R', 'Mouth'}
OUT_W = {'Hair_Bangs': 0.0035, 'Hair_Spikes': 0.0038, 'Drawstrings': 0.0025, 'Hands': 0.0035,
         'Pocket': 0.0030, 'Neck': 0.0035, 'Shoes': 0.0040, 'Beanie': 0.0045, 'Hood_Down': 0.0045}
for name, ob in objs.items():
    if name == 'Hood_Up':
        sm = ob.modifiers.new("Thickness", 'SOLIDIFY')
        sm.thickness = 0.022; sm.offset = 1.0; sm.use_rim = True
        sm.use_even_offset = True
    if name in NO_OUTLINE:
        continue
    k = len(ob.data.materials)
    for _ in range(k):
        ob.data.materials.append(MATS['outline'])
    sm = ob.modifiers.new("Outline", 'SOLIDIFY')
    sm.thickness = OUT_W.get(name, OUTLINE_W)
    sm.offset = 1.0
    sm.use_flip_normals = True
    sm.use_rim = False
    sm.material_offset = k
    sm.use_even_offset = False

# ----------------------------------------------------------------------------
# Custom properties + drivers (face & wardrobe switches) on the rig object
# ----------------------------------------------------------------------------
PROPS = {
    'mouth_open': 0.0, 'mouth_smile': 0.0, 'mouth_frown': 0.0, 'mouth_wide': 0.0, 'mouth_small': 0.0,
    'blink_L': 0.0, 'blink_R': 0.0, 'squint_L': 0.0, 'squint_R': 0.0, 'eyes_wide': 0.0,
    'hood_up': 0, 'beanie': 1,
}
for k, v in PROPS.items():
    rig[k] = v
    ui = rig.id_properties_ui(k)
    if isinstance(v, int):
        ui.update(min=0, max=1, description="wardrobe toggle")
    else:
        ui.update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0)

def drive(id_owner, path, expr, props):
    fc = id_owner.driver_add(path)
    drv = fc.driver; drv.type = 'SCRIPTED'
    for vn, pn in props:
        var = drv.variables.new(); var.name = vn; var.type = 'SINGLE_PROP'
        var.targets[0].id_type = 'OBJECT'; var.targets[0].id = rig
        var.targets[0].data_path = '["%s"]' % pn
    drv.expression = expr
    return fc

mk = objs['Mouth'].data.shape_keys
for sk in ('open', 'smile', 'frown', 'wide', 'small'):
    drive(mk.key_blocks[sk], 'value', 'v', [('v', 'mouth_' + sk)])
for side, sfx in ((1, 'L'), (-1, 'R')):
    ek = objs['Eye.' + sfx].data.shape_keys
    drive(ek.key_blocks['closed'], 'value', 'v', [('v', 'blink_' + sfx)])
    drive(ek.key_blocks['squint'], 'value', 'v', [('v', 'squint_' + sfx)])
    drive(ek.key_blocks['wide'], 'value', 'v', [('v', 'eyes_wide')])

for path in ('hide_viewport', 'hide_render'):
    drive(objs['Hood_Up'], path, 'h < 0.5', [('h', 'hood_up')])
    drive(objs['Hood_Down'], path, 'h > 0.5', [('h', 'hood_up')])
    drive(objs['Hair_Spikes'], path, 'h > 0.5 or b > 0.5 and False', [('h', 'hood_up'), ('b', 'beanie')])
    drive(objs['Beanie'], path, 'b < 0.5', [('b', 'beanie')])

# ----------------------------------------------------------------------------
# Render setup (EEVEE toon look)
# ----------------------------------------------------------------------------
scene.render.engine = 'BLENDER_EEVEE'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
world = bpy.data.worlds.new("World"); scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.37, 0.42, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
sun_d = bpy.data.lights.new("Key", 'SUN'); sun_d.energy = 1.2
try:
    sun_d.angle = math.radians(8)
except Exception:
    pass
sun = bpy.data.objects.new("Key", sun_d); COL.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
try:
    scene.eevee.use_shadows = True
except Exception:
    pass

rig.show_in_front = True
rig.data.display_type = 'BBONE' if False else rig.data.display_type
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
