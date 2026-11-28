"""
Shared foundation for every character build (exec'd into the character script's namespace).
Expects the character script to define: COL_NAME, PAL, OUTLINE_COL, HEAD_C, HEAD_R and the
other proportion constants. Provides: srgb, scene + collection, toon / outline materials (MATS),
mesh helpers (MeshBuf, add_ellipsoid, add_tube, ...) and head-surface mapping (surf, face_uv, ...).
"""
def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)

# ----------------------------------------------------------------------------
# Scene reset
# ----------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
COL = bpy.data.collections.new(COL_NAME)
scene.collection.children.link(COL)

# ----------------------------------------------------------------------------
# Materials
# ----------------------------------------------------------------------------
MATS = {}

def toon_mat(name, base, shade, flat=False, rib=0, hl=0.10, hl_lo=0.95):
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
    mr2.inputs['From Min'].default_value = hl_lo
    mr2.inputs['From Max'].default_value = hl_lo + 0.25
    mr2.inputs['To Max'].default_value = hl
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

PAL.setdefault('sweat', ('#9AD8FF', '#5FB4EC'))
PAL.setdefault('blush', ('#FF9BA8', '#FF9BA8'))
for k, (b, s) in PAL.items():
    flat = k in ('eye', 'white', 'mouth', 'brow')
    MATS[k] = toon_mat("M_" + k, b, s, flat=flat,
                       hl=(0.60 if k == 'hair' else 0.10), hl_lo=(0.78 if k == 'hair' else 0.95))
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

objs = {}     # every generated mesh object, by name
