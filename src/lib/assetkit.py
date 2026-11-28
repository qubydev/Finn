"""
Realistic asset helpers (exec'd after lib/setkit.py, lib/propkit.py, lib/roomkit.py).
  tex_mat(key, tex, size=1.0, tint=None, rough=None, bump=0.6)
        PBR material from a Poly Haven texture folder (assets/polyhaven/textures/<tex>), box-projected
        in object space so any box / wall gets correctly scaled texture (size = metres per tile).
        Registered as MATS[key] so box()/wall()/... can use it by name.
  ph(model, loc, rz=0, scale=1.0, parent=None, pick=None, name=None)
        place a Poly Haven glTF model (assets/polyhaven/models/<model>) under a group empty.
        pick = substring: keep only those objects of a multi-variant pack (re-centred on the origin).
"""
import glob as _glob
PH = os.path.join(ROOT, 'assets', 'polyhaven')

def _img(nt, path, non_color=False):
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = bpy.data.images.load(path, check_existing=True)
    if non_color:
        n.image.colorspace_settings.name = 'Non-Color'
    n.projection = 'BOX'; n.projection_blend = 0.25
    return n

def tex_mat(key, tex, size=1.0, tint=None, rough=None, bump=0.6, sat=1.0):
    d = os.path.join(PH, 'textures', tex)
    m = bpy.data.materials.new('M_' + key)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    L(bs.outputs[0], out.inputs[0])
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / size,) * 3
    L(tc.outputs['Object'], mp.inputs['Vector'])
    f = lambda s: os.path.join(d, '%s_%s.jpg' % (tex, s))
    if os.path.exists(f('diff')):
        di = _img(nt, f('diff')); L(mp.outputs['Vector'], di.inputs['Vector'])
        col = di.outputs['Color']
        if sat != 1.0:
            hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat
            L(col, hs.inputs['Color']); col = hs.outputs['Color']
        if tint:
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0; mx.inputs['B'].default_value = srgb(tint)
            L(col, mx.inputs['A']); col = mx.outputs['Result']
        L(col, bs.inputs['Base Color'])
    if os.path.exists(f('rough')) and rough is None:
        ro = _img(nt, f('rough'), True); L(mp.outputs['Vector'], ro.inputs['Vector']); L(ro.outputs['Color'], bs.inputs['Roughness'])
    else:
        bs.inputs['Roughness'].default_value = rough if rough is not None else 0.6
    if os.path.exists(f('nor_gl')) and bump:
        no = _img(nt, f('nor_gl'), True); L(mp.outputs['Vector'], no.inputs['Vector'])
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
        L(no.outputs['Color'], nm.inputs['Color']); L(nm.outputs['Normal'], bs.inputs['Normal'])
    try:
        bs.inputs['Specular IOR Level'].default_value = 0.4
    except Exception:
        pass
    MATS[key] = m
    return m

def plain_mat(key, hexcol, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new('M_' + key)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = srgb(hexcol)
    bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    if emit:
        bs.inputs['Emission Color'].default_value = srgb(hexcol); bs.inputs['Emission Strength'].default_value = emit
    MATS[key] = m
    return m

def _import(model, pick=None):
    g = _glob.glob(os.path.join(PH, 'models', model, '*.gltf'))
    if not g:
        print('MISSING MODEL', model); return []
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=g[0])
    new = [o for o in bpy.data.objects if o not in before]
    if pick:
        keep = [o for o in new if pick.lower() in o.name.lower()]
        for o in new:
            if o not in keep and not any(k.parent == o or _is_anc(o, k) for k in keep):
                bpy.data.objects.remove(o)
        new = [o for o in bpy.data.objects if o in set(new) or o in keep]
        new = [o for o in new if o.name in bpy.data.objects]
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
    # recentre: bbox centre on origin in XY, bottom on z = 0
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == 'MESH']
    if meshes:
        pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2
        cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
        z0 = min(p.z for p in pts)
        for o in new:
            if o.parent is None:
                o.location -= Vector((cx, cy, z0))
    return new

def _is_anc(a, o):
    p = o.parent
    while p is not None:
        if p == a:
            return True
        p = p.parent
    return False

def ph(model, loc, rz=0.0, scale=1.0, parent=None, pick=None, name=None):
    new = _import(model, pick)
    g = group(name or ('PH_' + model), (0, 0, 0), 0, None)
    for o in new:
        COL.objects.link(o)
        if o.parent is None:
            o.parent = g
    g.location = Vector(loc); g.rotation_euler = (0, 0, math.radians(rz)); g.scale = (scale,) * 3
    if parent is not None:
        g.parent = parent
    return g
