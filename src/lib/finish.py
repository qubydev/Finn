"""
Shared finishing: inverted-hull outlines, rig custom properties + drivers, render setup, save.
"""

def apply_outlines(out_w, no_outline=(), thickness=None):
    """thickness: {object: (solidify thickness, offset)} real thickness added before the outline"""
    thickness = thickness or {}
    for name, ob in objs.items():
        if name in thickness:
            th, off = thickness[name]
            sm = ob.modifiers.new("Thickness", 'SOLIDIFY')
            sm.thickness = th; sm.offset = off; sm.use_rim = True
            sm.use_even_offset = True
        if name in no_outline:
            continue
        k = len(ob.data.materials)
        for _ in range(k):
            ob.data.materials.append(MATS['outline'])
        sm = ob.modifiers.new("Outline", 'SOLIDIFY')
        sm.thickness = out_w.get(name, OUTLINE_W)
        sm.offset = 1.0
        sm.use_flip_normals = True
        sm.use_rim = False
        sm.material_offset = k
        sm.use_even_offset = False


FACE_PROPS = {
    'mouth_open': 0.0, 'mouth_smile': 0.0, 'mouth_frown': 0.0, 'mouth_wide': 0.0, 'mouth_small': 0.0,
    'blink_L': 0.0, 'blink_R': 0.0, 'squint_L': 0.0, 'squint_R': 0.0, 'eyes_wide': 0.0,
    'eyes_happy': 0.0, 'eyes_half': 0.0, 'brow_raise_L': 0.0, 'brow_raise_R': 0.0, 'brow_angry': 0.0,
    'brow_sad': 0.0, 'sweat': 0.0, 'blush': 0.0,
}

def add_props(props):
    """custom properties on the rig object: floats are 0..1 sliders, ints are on/off toggles"""
    for k, v in props.items():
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


def drive_mat_colors(mat, alt_base, alt_shade, prop):
    """toon material: blend its base / shade colours to an alternate outfit colour as rig[prop] goes 0 -> 1"""
    nt = mat.node_tree
    mixes = [n for n in nt.nodes if n.type == 'MIX' and n.data_type == 'RGBA' and n.blend_type == 'MIX'
             and not n.inputs['A'].is_linked and not n.inputs['B'].is_linked]
    if not mixes:
        return
    mx = mixes[0]
    for sock, alt in ((mx.inputs['A'], srgb(alt_shade)), (mx.inputs['B'], srgb(alt_base))):
        a = tuple(sock.default_value)
        for i in range(3):
            fc = sock.driver_add('default_value', i)
            drv = fc.driver; drv.type = 'SCRIPTED'
            var = drv.variables.new(); var.name = 'v'; var.type = 'SINGLE_PROP'
            var.targets[0].id_type = 'OBJECT'; var.targets[0].id = rig
            var.targets[0].data_path = '["%s"]' % prop
            drv.expression = '%.5f + (%.5f) * v' % (a[i], alt[i] - a[i])

def drive_vis(ob, expr, props):
    for path in ('hide_viewport', 'hide_render'):
        drive(ob, path, expr, props)

def face_drivers():
    """mouth + eye shape keys follow the rig sliders"""
    mk = objs['Mouth'].data.shape_keys
    for sk in ('open', 'smile', 'frown', 'wide', 'small'):
        drive(mk.key_blocks[sk], 'value', 'v', [('v', 'mouth_' + sk)])
    for side, sfx in ((1, 'L'), (-1, 'R')):
        ek = objs['Eye.' + sfx].data.shape_keys
        drive(ek.key_blocks['closed'], 'value', 'v', [('v', 'blink_' + sfx)])
        drive(ek.key_blocks['squint'], 'value', 'v', [('v', 'squint_' + sfx)])
        drive(ek.key_blocks['wide'], 'value', 'v', [('v', 'eyes_wide')])
        drive(ek.key_blocks['happy'], 'value', 'v', [('v', 'eyes_happy')])
        drive(ek.key_blocks['half'], 'value', 'v', [('v', 'eyes_half')])
        bk = objs['Brow.' + sfx].data.shape_keys
        drive(bk.key_blocks['raise'], 'value', 'v', [('v', 'brow_raise_' + sfx)])
        drive(bk.key_blocks['angry'], 'value', 'v', [('v', 'brow_angry')])
        drive(bk.key_blocks['sad'], 'value', 'v', [('v', 'brow_sad')])
    for nm, prop in (('Sweat', 'sweat'), ('Blush', 'blush')):
        if nm in objs:
            for path in ('hide_viewport', 'hide_render'):
                drive(objs[nm], path, 'v < 0.5', [('v', prop)])



# ---------------------------------------------------------------------------------------------------
# 2D face decals (reference style): drawn sprites from assets/faces/*.png projected on the head.
# Rig props (integers = sprite index, see assets/faces/atlas.json):
#   eye_L, eye_R (eyes_m / eyes_f), brow_L, brow_R (brows), mouth (mouth)
#   fx_blush, fx_dread, fx_sweat, fx_tear, fx_vein, fx_sparkle (0 / 1 show)
# Replaces the old 3D Eye / Brow / Mouth / Lash / Sweat / Blush objects.
# ---------------------------------------------------------------------------------------------------
import json as _json
FACE_DIR = os.path.join(ROOT, 'assets', 'faces')
FEMALE = {'girl_lead', 'mom', 'mrs_hart', 'student_mia'}

def _decal_mat(name, atlas_key):
    meta = _json.load(open(os.path.join(FACE_DIR, 'atlas.json'), encoding='utf-8'))[atlas_key]
    m = bpy.data.materials.new('M_face_' + name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    uv = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'Cell'
    mp.inputs['Scale'].default_value = (1.0 / meta['cols'], 1.0 / meta['rows'], 1)
    mp.inputs['Location'].default_value = (0, (meta['rows'] - 1) / meta['rows'], 0)
    L(uv.outputs['UV'], mp.inputs['Vector'])
    im = nt.nodes.new('ShaderNodeTexImage')
    im.image = bpy.data.images.load(os.path.join(FACE_DIR, meta['file']), check_existing=True)
    im.extension = 'CLIP'; im.interpolation = 'Linear'
    L(mp.outputs['Vector'], im.inputs['Vector'])
    em = nt.nodes.new('ShaderNodeEmission'); L(im.outputs['Color'], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    L(im.outputs['Alpha'], mx.inputs['Fac']); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs['Surface'])
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        m.blend_method = 'CLIP'
    m.use_backface_culling = True
    return m, meta

def _decal(name, az0, el0, w, h, atlas_key, mirror=False, off=0.0022, n=10, prop=None, fixed=None):
    v, f, uvs = [], [], []
    for i in range(n + 1):
        for j in range(n + 1):
            u, vv = (j / n - 0.5) * w, (i / n - 0.5) * h
            v.append(face_uv(az0, el0, u * (1 if az0 >= 0 or not mirror else 1), vv, off)[0])
            uvs.append(((1 - j / n) if mirror else j / n, i / n))
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            f.append((a, a + 1, a + n + 2, a + n + 1))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.update()
    uvl = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    mat, meta = _decal_mat(name, atlas_key)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); COL.objects.link(ob)
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    skin(ob, C=headb)
    mp = mat.node_tree.nodes['Cell']
    cols, rows = meta['cols'], meta['rows']
    if prop:
        for k, expr in ((0, '(v - %d * floor(v / %d)) / %d' % (cols, cols, cols)), (1, '(%d - floor(v / %d)) / %d' % (rows - 1, cols, rows))):
            fc = mp.inputs['Location'].driver_add('default_value', k)
            drv = fc.driver; drv.type = 'SCRIPTED'
            var = drv.variables.new(); var.name = 'v'; var.type = 'SINGLE_PROP'
            var.targets[0].id_type = 'OBJECT'; var.targets[0].id = rig; var.targets[0].data_path = '["%s"]' % prop
            drv.expression = expr
    elif fixed is not None:
        mp.inputs['Location'].default_value = ((fixed % cols) / cols, (rows - 1 - fixed // cols) / rows, 0)
    return ob

def build_face_decals():
    fem = NAME in FEMALE
    ek = 'eyes_f' if fem else 'eyes_m'
    meta = _json.load(open(os.path.join(FACE_DIR, 'atlas.json'), encoding='utf-8'))
    EYE_CELL = 2 * EYE_SIZE[1] / 0.41 * 1.38
    props = {'eye_L': 0, 'eye_R': 0, 'brow_L': 0, 'brow_R': 0, 'mouth': meta['mouth']['names'].index('small')}
    for fx in ('blush', 'dread', 'sweat', 'tear', 'vein', 'sparkle'):
        props['fx_' + fx] = 0
    for k, val in props.items():
        rig[k] = val
        rig.id_properties_ui(k).update(min=0, max=63)
    for side, sfx in ((1, 'L'), (-1, 'R')):
        _decal('Face_Eye.' + sfx, EYE_AZ * side, EYE_EL, EYE_CELL, EYE_CELL, ek, mirror=(side < 0), prop='eye_' + sfx)
        _decal('Face_Brow.' + sfx, EYE_AZ * side, EYE_EL + 15.0, 0.068, 0.068, 'brows', mirror=(side < 0), prop='brow_' + sfx)
        tc = _decal('Face_Tear.' + sfx, EYE_AZ * side, EYE_EL - 17, 0.04, 0.08, 'fx', mirror=(side < 0), fixed=meta['fx']['names'].index('tear'))
        bl = _decal('Face_Blush.' + sfx, EYE_AZ * side * 1.7, EYE_EL - 13, 0.085, 0.085, 'fx', mirror=(side < 0), fixed=meta['fx']['names'].index('blush'))
        for ob, pr in ((tc, 'fx_tear'), (bl, 'fx_blush')):
            for path in ('hide_viewport', 'hide_render'):
                drive(ob, path, 'v < 0.5', [('v', pr)])
    _decal('Face_Mouth', 0, MOUTH_EL + 0.5, 0.18, 0.18, 'mouth', prop='mouth')
    _decal('Face_Nose', 0, (EYE_EL + MOUTH_EL) / 2 + 1.5, 0.045, 0.045, 'fx', fixed=meta['fx']['names'].index('nose'))
    for nm, az, el, size in (('dread', -20, 26, 0.10), ('sweat', -36, 14, 0.075), ('vein', 38, 34, 0.06), ('sparkle', 58, 8, 0.08)):
        ob = _decal('Face_' + nm.capitalize(), az, el, size, size, 'fx', fixed=meta['fx']['names'].index(nm), off=0.003)
        for path in ('hide_viewport', 'hide_render'):
            drive(ob, path, 'v < 0.5', [('v', 'fx_' + nm)])
    # retire the old 3D face features
    for nm in ('Eye.L', 'Eye.R', 'Brow.L', 'Brow.R', 'Mouth', 'Lash.L', 'Lash.R', 'Sweat', 'Blush'):
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)

def finalize():
    if os.path.exists(os.path.join(FACE_DIR, 'atlas.json')):
        build_face_decals()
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

    if globals().get('CHAR_LOOK', 'cinematic') == 'cinematic':
        # light-reactive toon + the cinematic renderer (same as the sets) -> drop-in ready for shots
        use('lib/look.py')
        relight_toon()
        apply_look('day_in')
    rig.show_in_front = True
    os.makedirs(os.path.dirname(OUT), exist_ok=True)      # a new character's folder may not exist yet
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT)
