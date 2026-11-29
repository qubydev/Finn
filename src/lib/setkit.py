"""
Set / prop building kit (exec'd by every set or prop script, instead of a character's setup).
Uses the same toon + inverted-hull outline look as the characters (lib/core.py).

The script defines NAME, OUT and optionally EXTRA_PAL {key: (base, shade)} before use('lib/setkit.py').
Provides:
  room(name)                     start a new collection; everything built next goes in it
  group(name, loc, rz, parent)   empty that parents a prop's parts (move the empty = move the prop)
  box / cyl / ball / tube / text / panel    primitives (local coords when parent= is given)
  mark(name, loc, rz)            placement marker for characters (MARK_*), used when animating
  cam(name, loc, target, lens)   named camera
  sun / point / area / world     lights
  save()                         render settings + save to OUT
"""
HEAD_C = Vector((0.0, 0.0, 1.335))         # same head as the characters (for face accessories)
HEAD_R = Vector((0.200, 0.190, 0.205))
OUTLINE_COL = '#151A45'
COL_NAME = NAME
PAL = {
    # neutrals
    'white':    ('#F7F5F0', '#CFCCD6'),
    'offwhite': ('#EFE9DD', '#C9C0B4'),
    'grey':     ('#B9BCC6', '#8B8F9C'),
    'dgrey':    ('#5B5F6B', '#3B3E47'),
    'black':    ('#2A2B33', '#15161B'),
    'metal':    ('#D5D9E0', '#9DA3AF'),
    # wood + floors
    'wood':     ('#C98E5A', '#9C6638'),
    'wood_lt':  ('#E2B27E', '#B98453'),
    'wood_dk':  ('#8A5A36', '#5E3A20'),
    'floor':    ('#D9A673', '#AD784A'),
    'tile':     ('#E8E4DA', '#BDB7AA'),
    'carpet':   ('#9FB7D6', '#7590B4'),
    # walls
    'wall_yel': ('#F6E7BE', '#D3BE8C'),
    'wall_blu': ('#C9DCF0', '#99B3CF'),
    'wall_grn': ('#D3E8C8', '#A5C496'),
    'wall_pnk': ('#F5D6D6', '#D2A9AC'),
    'wall_sch': ('#E9E2CF', '#C2B99F'),
    'brick':    ('#B85B45', '#8A3E2D'),
    'trim':     ('#FFFFFF', '#D2D3DC'),
    # colours
    'red':      ('#E2483D', '#A92E26'),
    'orange':   ('#F29A3D', '#C46F1E'),
    'yellow':   ('#F6CF4E', '#C89E24'),
    'gold':     ('#F6C453', '#C68F2A'),
    'green':    ('#5DBB63', '#3A8A41'),
    'dgreen':   ('#2F7A45', '#1C5530'),
    'teal':     ('#16C5C3', '#0A949C'),
    'blue':     ('#4C7FD1', '#2F5AA3'),
    'navy':     ('#2C3A66', '#1A2445'),
    'purple':   ('#8E6BC9', '#6648A0'),
    'pink':     ('#F08A9A', '#C25E70'),
    'brown':    ('#8B5E3C', '#5F3D24'),
    'cardboard':('#D4A66C', '#A97B45'),
    'paper':    ('#FFFDF6', '#DAD6CC'),
    'cereal':   ('#F2B84B', '#C98A22'),
    'pancake':  ('#E8A85A', '#B77A33'),
    'clay':     ('#8FCB6B', '#62A045'),
    'grass':    ('#7CC46A', '#559A47'),
    'road':     ('#6A6E78', '#4B4E57'),
    'concrete': ('#C9C6BF', '#9D9A93'),
    'sky_win':  ('#BFE3F7', '#8FC3E3'),
    'ink':      ('#20223A', '#20223A'),
}
PAL.update(globals().get('EXTRA_PAL', {}))

def _soften(base, shade, k=0.45):
    """sets: pull the shade colour halfway to the base so big surfaces stay bright"""
    b = [int(base.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    c = [int(shade.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * (1 - k)) for x, y in zip(b, c))
PAL = {k: (b_, _soften(b_, s_)) for k, (b_, s_) in PAL.items()}
use('lib/core.py')
ROOT_COL = COL
use('lib/look.py')
LOOK = globals().get('LOOK', 'cinematic')        # 'cinematic' (lit, textured) or 'toon' (flat, outlined)
SET_LOOK = globals().get('SET_LOOK', 'day_in')   # lighting preset from lib/look.py
if LOOK == 'cinematic':
    for _k, (_b, _s) in PAL.items():
        if _k != 'ink':
            MATS[_k] = lit_mat(_k, _b, _s)

def _flat_mat(name, hexcol, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = srgb(hexcol)
    em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    m.diffuse_color = srgb(hexcol)
    return m

def _glass_mat(name, hexcol, alpha=0.10):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = srgb(hexcol)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    fr = nt.nodes.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.35
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = alpha; mr.inputs['To Max'].default_value = min(1.0, alpha + 0.30)
    nt.links.new(fr.outputs['Facing'], mr.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mr.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    m.diffuse_color = srgb(hexcol)
    return m

MATS['glow'] = _flat_mat('M_glow', '#FFF3C4', 3.0)          # lamp shades, windows at night, flames
MATS['flame'] = _flat_mat('M_flame', '#FFB840', 4.0)
MATS['screen'] = _flat_mat('M_screen', '#9ED8FF', 1.6)
MATS['night_win'] = _flat_mat('M_night_win', '#1D2650', 1.0)
MATS['glass'] = _glass_mat('M_glass', '#D8F0FF')
MATS['ink'] = toon_mat('M_ink', PAL['ink'][0], PAL['ink'][1], flat=True)
if LOOK != 'cinematic':
    MATS['white'] = toon_mat('M_white_shaded', PAL['white'][0], PAL['white'][1])   # core makes 'white' flat (eyes)

# ---------------------------------------------------------------------------------------------
def room(name):
    """new collection (child of the file's main collection); later objects go into it"""
    global COL
    c = bpy.data.collections.new(name)
    ROOT_COL.children.link(c)
    COL = c
    return c

def _place(ob, loc, rot, parent):
    ob.location = Vector(loc)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    if parent is not None:
        ob.parent = parent

def group(name, loc=(0, 0, 0), rz=0.0, parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'; e.empty_display_size = 0.15
    COL.objects.link(e)
    _place(e, loc, (0, 0, rz), parent)
    return e

def mark(name, loc, rz=0.0, parent=None):
    """character placement marker: put a rig's root here (rz = facing, 0 = facing -Y / camera)"""
    e = bpy.data.objects.new('MARK_' + name, None)
    e.empty_display_type = 'SINGLE_ARROW'; e.empty_display_size = 0.4
    COL.objects.link(e)
    _place(e, loc, (0, 0, rz), parent)
    return e

def _outline(ob, w):
    if LOOK == 'cinematic':
        return
    k = len(ob.data.materials)
    for _ in range(k):
        ob.data.materials.append(MATS['outline'])
    sm = ob.modifiers.new("Outline", 'SOLIDIFY')
    sm.thickness = w; sm.offset = 1.0
    sm.use_flip_normals = True; sm.use_rim = False
    sm.material_offset = k; sm.use_even_offset = False

def _finish(ob, mats, loc, rot, parent, bevel, ol, shadow, smooth_angle=None):
    me = ob.data
    if smooth_angle is not None:
        for p in me.polygons:
            p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        except Exception:
            pass
    if bevel:
        bv = ob.modifiers.new("Bevel", 'BEVEL')
        bv.width = bevel; bv.segments = 2; bv.limit_method = 'ANGLE'
        try:
            bv.harden_normals = False
        except Exception:
            pass
    if ol:
        _outline(ob, ol)
    if not shadow:
        try:
            ob.visible_shadow = False
        except Exception:
            pass
    _place(ob, loc, rot, parent)
    return ob

def _mesh_obj(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for mn in mats:
        me.materials.append(MATS[mn])
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    return ob

def box(name, size, loc, mat, rot=(0, 0, 0), parent=None, bevel=0.012, ol=0.006, shadow=True):
    """axis-aligned box of size (x, y, z) centred on loc"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    ob = _mesh_obj(name, bm, [mat])
    return _finish(ob, [mat], loc, rot, parent, bevel, ol, shadow)

def cyl(name, r, h, loc, mat, r2=None, n=32, rot=(0, 0, 0), parent=None, bevel=0.004, ol=0.005, shadow=True):
    """cylinder / cone along local Z, centred on loc"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r,
                          radius2=r if r2 is None else r2, depth=h)
    ob = _mesh_obj(name, bm, [mat])
    return _finish(ob, [mat], loc, rot, parent, bevel, ol, shadow, smooth_angle=40)

def ball(name, radii, loc, mat, rot=(0, 0, 0), parent=None, ol=0.005, nu=32, nv=16, shadow=True):
    b = MeshBuf()
    add_ellipsoid(b, Vector((0, 0, 0)), Vector(radii), nu=nu, nv=nv)
    ob = build_obj(name, b.v, b.f, [mat], b.fm)
    return _finish(ob, [mat], loc, rot, parent, 0, ol, shadow)

def tube(name, pts, r, mat, parent=None, ol=0.004, nu=16, caps=('round', 'round'), shadow=True):
    """tube through local points; r = radius or list of radii"""
    b = MeshBuf()
    pts = [Vector(p) for p in pts]
    rr = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    add_tube(b, pts, rr, nu=nu, cap0=caps[0], cap1=caps[1])
    ob = build_obj(name, b.v, b.f, [mat], b.fm)
    return _finish(ob, [mat], (0, 0, 0), (0, 0, 0), parent, 0, ol, shadow)

def panel(name, w, h, loc, mat, rot=(90, 0, 0), parent=None, ol=0.0, shadow=False):
    """flat rectangle (local X by Y), default standing up facing -Y"""
    bm = bmesh.new()
    vs = [bm.verts.new((x * w / 2, y * h / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(vs)
    ob = _mesh_obj(name, bm, [mat])
    return _finish(ob, [mat], loc, rot, parent, 0, ol, shadow)

def text(name, s, loc, size, mat='ink', rot=(90, 0, 0), parent=None, extrude=0.0, align='CENTER',
         wrap_r=None, shadow=False):
    """text converted to a mesh. Default: standing up, readable from -Y.
    wrap_r: wrap the text around a vertical cylinder of that radius (mugs, cans)"""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = s; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = 'CENTER'
    tmp = bpy.data.objects.new(name + '_tmp', cu)
    COL.objects.link(tmp)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
    if wrap_r:
        for v in me.vertices:      # text x -> angle round the cylinder, text plane faces -Y after rot
            a = v.co.x / wrap_r
            v.co = Vector((wrap_r * math.sin(a), v.co.y, wrap_r * math.cos(a) - wrap_r + v.co.z))
    me.materials.append(MATS[mat])
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    return _finish(ob, [mat], loc, rot, parent, 0, 0, shadow)

# ---------------------------------------------------------------------------------------------
def sun(energy=1.2, rot=(50, 0, -35), color='#FFFFFF', name='Key'):
    d = bpy.data.lights.new(name, 'SUN'); d.energy = energy; d.color = srgb(color)[:3]
    try:
        d.angle = math.radians(8)
    except Exception:
        pass
    o = bpy.data.objects.new(name, d); COL.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o

def point(name, loc, energy=200, color='#FFE2B0', radius=0.1, parent=None):
    d = bpy.data.lights.new(name, 'POINT'); d.energy = energy; d.color = srgb(color)[:3]
    d.shadow_soft_size = radius
    o = bpy.data.objects.new(name, d); COL.objects.link(o)
    _place(o, loc, (0, 0, 0), parent)
    return o

def world(hexcol='#5A5F6B', strength=0.35):
    w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World')
    scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = srgb(hexcol)
    bg.inputs['Strength'].default_value = strength

def sky(top='#8CC8F2', horizon='#D8EEFB', name='Sky', r=120.0, stars=0):
    """big backdrop dome (flat colour gradient, casts no shadow) so exteriors get a real sky"""
    m = bpy.data.materials.new('M_' + name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = r * 0.5
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = srgb(horizon); mix.inputs['B'].default_value = srgb(top)
    nt.links.new(mr.outputs[0], mix.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs[0])
    MATS['sky_' + name] = m
    if LOOK == 'cinematic':      # the world gradient is the sky; keep only the stars
        for k in range(stars):
            a = _rs(k) * 2 * math.pi; e = 0.15 + 1.2 * _rs(k + 500)
            p = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * 90.0
            ball('%s_star%d' % (name, k), (0.2, 0.2, 0.2), tuple(p), 'glow', ol=0, nu=6, nv=4, shadow=False)
        return None
    b = MeshBuf()
    add_ellipsoid(b, Vector((0, 0, 0)), Vector((r, r, r)), nu=48, nv=24)
    ob = build_obj(name, b.v, b.f, ['sky_' + name], b.fm)
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    for k in range(stars):
        a = _rs(k) * 2 * math.pi; e = 0.15 + 1.2 * _rs(k + 500)
        p = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * (r * 0.97)
        s = ball('%s_star%d' % (name, k), (0.25, 0.25, 0.25), tuple(p), 'glow', ol=0, nu=6, nv=4, shadow=False)
    return ob

def _rs(seed):
    return (math.sin(seed * 12.9898 + 78.233) * 43758.5453) % 1.0

def cam(name, loc, target, lens=32, parent=None):
    """loc / target are in the parent's (room's) space"""
    d = bpy.data.cameras.new(name); d.lens = lens
    d.clip_start = 0.05; d.clip_end = 300
    o = bpy.data.objects.new(name, d); COL.objects.link(o)
    o.parent = parent
    o.location = Vector(loc)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if scene.camera is None:
        scene.camera = o
    return o

def save():
    if LOOK == 'cinematic':
        apply_look(SET_LOOK, **globals().get('SET_LOOK_KW', {}))
        scene.render.resolution_x = 1920; scene.render.resolution_y = 1080; scene.render.fps = 24
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=OUT)
        print('SAVED', OUT)
        return
    scene.render.engine = 'BLENDER_EEVEE'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.render.resolution_x = 1920; scene.render.resolution_y = 1080
    scene.render.fps = 24
    try:
        scene.eevee.use_shadows = True
    except Exception:
        pass
    if scene.world is None:
        world()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT)
