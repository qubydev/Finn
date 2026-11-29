"""
The "cinematic" look: lit (PBR) set materials with procedural texture, soft sun shadows, bounce light
(fast GI), atmospheric haze, AgX colour, bloom, warm grade, vignette.
Exec'd by lib/setkit.py. Also usable on any open file: blender -b x.blend -P src/tools/relook.py

  lit_mat(key, base, shade)      PBR material with a texture chosen by palette key
  apply_look(preset)             lights + world + render settings + compositor
       presets: 'golden'  (exterior, warm low sun)      'day_in'  (interior, sun through the open side)
                'night_out' (moon + practicals)           'night_in' (lamps / candles)
"""
import bpy, math
from mathutils import Vector

def _hex(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

# ---- materials ------------------------------------------------------------------------------
TEX = {   # palette key -> texture kind
    'floor': 'planks', 'gymfloor': 'planks', 'wood': 'grain', 'wood_lt': 'grain', 'wood_dk': 'grain', 'board': 'grain',
    'tile': 'tiles', 'brick': 'bricks', 'nightbrick': 'bricks', 'grass': 'grass', 'nightgrass': 'grass',
    'road': 'speckle', 'concrete': 'speckle', 'carpet': 'fabric', 'blue': 'soft', 'red': 'soft',
    'wall_yel': 'wall', 'wall_blu': 'wall', 'wall_grn': 'wall', 'wall_pnk': 'wall', 'wall_sch': 'wall',
    'siding': 'siding', 'siding2': 'siding', 'roof': 'shingles', 'roof2': 'shingles', 'cardboard': 'soft',
}
GLOSSY = {'metal': (0.30, 1.0), 'locker': (0.35, 0.6), 'glass': (0.05, 0.0), 'sky_win': (0.06, 0.0), 'black': (0.4, 0.0),
          'screen': (0.1, 0.0), 'teal': (0.45, 0.0), 'white': (0.5, 0.0), 'gold': (0.3, 1.0)}

def _N(nt, t, loc=(0, 0)):
    n = nt.nodes.new(t); n.location = loc
    return n

def _texture(nt, kind, base, shade):
    """returns (color socket, roughness-ish float socket or None, bump height socket or None)"""
    L = nt.links.new
    tc = _N(nt, 'ShaderNodeTexCoord', (-1400, 0))
    co = tc.outputs['Object']
    def ramp_mix(fac, a, b):
        m = _N(nt, 'ShaderNodeMix', (-300, 0)); m.data_type = 'RGBA'
        m.inputs['A'].default_value = a; m.inputs['B'].default_value = b
        L(fac, m.inputs['Factor'])
        return m.outputs['Result']
    def noise(scale, detail=3.0, loc=(-1100, 0), vec=None):
        n = _N(nt, 'ShaderNodeTexNoise', loc); n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        L(vec or co, n.inputs['Vector'])
        return n.outputs['Fac']
    def remap(sock, a, b, lo=0.0, hi=1.0):
        m = _N(nt, 'ShaderNodeMapRange', (-700, 0))
        m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b
        m.inputs['To Min'].default_value = lo; m.inputs['To Max'].default_value = hi
        L(sock, m.inputs['Value'])
        return m.outputs['Result']
    def brick(sx, sy, mortar, rows_vec=None, offset=0.5):
        b = _N(nt, 'ShaderNodeTexBrick', (-1000, 200))
        b.offset = offset
        b.inputs['Scale'].default_value = 1.0
        b.inputs['Brick Width'].default_value = sx; b.inputs['Row Height'].default_value = sy
        b.inputs['Mortar Size'].default_value = mortar
        b.inputs['Mortar Smooth'].default_value = 0.2
        b.inputs['Color1'].default_value = (1, 1, 1, 1); b.inputs['Color2'].default_value = (0.78, 0.78, 0.78, 1)
        b.inputs['Mortar'].default_value = (0, 0, 0, 1)
        L(rows_vec or co, b.inputs['Vector'])
        return b
    lo = tuple(x * 0.82 for x in shade[:3]) + (1,)
    if kind == 'planks':
        b = brick(1.2, 0.14, 0.006)
        var = remap(b.outputs['Color'], 0.0, 1.0, 0.0, 1.0)
        n = noise(18.0, 6.0)
        mixf = _N(nt, 'ShaderNodeMath', (-500, 0)); mixf.operation = 'MULTIPLY'
        L(var, mixf.inputs[0]); L(remap(n, 0.3, 0.7, 0.75, 1.0), mixf.inputs[1])
        return ramp_mix(mixf.outputs[0], shade, base), None, b.outputs['Fac']
    if kind in ('tiles', 'bricks', 'siding', 'shingles'):
        w, h, m, off = {'tiles': (0.30, 0.30, 0.008, 0.0), 'bricks': (0.24, 0.075, 0.012, 0.5),
                        'siding': (4.0, 0.25, 0.006, 0.0), 'shingles': (0.35, 0.20, 0.01, 0.5)}[kind]
        b = brick(w, h, m, offset=off)
        n = noise(6.0)
        f = _N(nt, 'ShaderNodeMath', (-500, 0)); f.operation = 'MULTIPLY'
        L(b.outputs['Color'], f.inputs[0]); L(remap(n, 0.3, 0.7, 0.85, 1.0), f.inputs[1])
        mortar_col = (0.85, 0.83, 0.80, 1) if kind == 'tiles' else lo
        c = ramp_mix(f.outputs[0], shade, base)
        mm = _N(nt, 'ShaderNodeMix', (-150, 0)); mm.data_type = 'RGBA'
        L(b.outputs['Fac'], mm.inputs['Factor']); mm.inputs['A'].default_value = mortar_col
        L(c, mm.inputs['B'])
        return mm.outputs['Result'], None, b.outputs['Fac']
    if kind == 'grain':
        mp = _N(nt, 'ShaderNodeMapping', (-1250, 0)); mp.inputs['Scale'].default_value = (1.0, 1.0, 12.0)
        L(co, mp.inputs['Vector'])
        n = noise(9.0, 4.0, vec=mp.outputs['Vector'])
        return ramp_mix(remap(n, 0.35, 0.65, 0.35, 1.0), shade, base), None, None
    if kind == 'grass':
        n = noise(3.0, 5.0); n2 = noise(40.0, 2.0, (-1100, -250))
        f = _N(nt, 'ShaderNodeMath', (-500, 0)); f.operation = 'MULTIPLY'
        L(remap(n, 0.3, 0.7, 0.4, 1.0), f.inputs[0]); L(remap(n2, 0.3, 0.7, 0.7, 1.0), f.inputs[1])
        return ramp_mix(f.outputs[0], shade, base), None, n2
    if kind == 'speckle':
        n = noise(60.0, 2.0); n2 = noise(2.5, 3.0, (-1100, -250))
        f = _N(nt, 'ShaderNodeMath', (-500, 0)); f.operation = 'MULTIPLY'
        L(remap(n, 0.35, 0.65, 0.8, 1.0), f.inputs[0]); L(remap(n2, 0.3, 0.7, 0.8, 1.0), f.inputs[1])
        return ramp_mix(f.outputs[0], shade, base), None, n
    if kind == 'fabric':
        n = noise(120.0, 1.0)
        return ramp_mix(remap(n, 0.3, 0.7, 0.6, 1.0), shade, base), None, n
    if kind == 'wall':
        n = noise(1.5, 3.0)
        return ramp_mix(remap(n, 0.3, 0.7, 0.86, 1.0), shade, base), None, None
    n = noise(4.0, 2.0)      # 'soft' / default: barely-there variation so nothing is flat
    return ramp_mix(remap(n, 0.3, 0.7, 0.88, 1.0), shade, base), None, None

def lit_mat(key, base_hex, shade_hex):
    m = bpy.data.materials.new('M_' + key)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = _N(nt, 'ShaderNodeOutputMaterial', (600, 0))
    bs = _N(nt, 'ShaderNodeBsdfPrincipled', (200, 0))
    nt.links.new(bs.outputs[0], out.inputs[0])
    base, shade = _hex(base_hex), _hex(shade_hex)
    rough, metal = GLOSSY.get(key, (0.62, 0.0))
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    try:
        bs.inputs['Specular IOR Level'].default_value = 0.35
    except Exception:
        pass
    col, _, height = _texture(nt, TEX.get(key, 'soft'), base, shade)
    nt.links.new(col, bs.inputs['Base Color'])
    if height is not None:
        bump = _N(nt, 'ShaderNodeBump', (0, -300)); bump.inputs['Strength'].default_value = 0.25
        bump.inputs['Distance'].default_value = 0.004
        nt.links.new(height, bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    if key in ('sky_win',):     # windows: glossy + a little sky glow so they read as glass
        bs.inputs['Emission Color'].default_value = base
        bs.inputs['Emission Strength'].default_value = 0.6
    m.diffuse_color = base
    return m

# ---- world, lights, render, compositor ---------------------------------------------------------
PRESETS = {
    #            sun energy, sun colour, sun rot (deg), sky top, sky horizon, world strength, haze (0-1 mist mix), exposure
    'golden':    (12.0, '#FFB07A', (75, 0, -40), '#6F8FE8', '#FFC3A6', 0.60, 0.20, 0.45),
    'day_in':    (6.0, '#FFD3A0', (62, 0, -32), '#A9C8F0', '#FFE2C8', 0.70, 0.10, 0.0),
    'sunrise':   (9.0, '#FFBE8F', (80, 0, 90), '#6E98E6', '#FFD3B8', 0.60, 0.08, 0.20),
    'morning':   (14.0, '#FFEBD2', (58, 0, -37), '#4AA0F2', '#BFE0FA', 0.85, 0.02, 0.30),   # clear bright morning, sun 32 deg up toward -X -Y (behind the city cameras)   # low sun in +X (city set)
    'night_out': (0.8, '#8FA6FF', (55, 0, 30), '#0B1030', '#2A2F66', 0.30, 0.35, 0.5),
    'night_in':  (0.2, '#8FA6FF', (55, 0, 30), '#0B1030', '#1E2350', 0.20, 0.05, 0.7),
}

def world_gradient(top, horizon, strength, haze):
    w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = _N(nt, 'ShaderNodeOutputWorld', (600, 0))
    bg = _N(nt, 'ShaderNodeBackground', (400, 0))
    tc = _N(nt, 'ShaderNodeTexCoord', (-600, 0))
    sep = _N(nt, 'ShaderNodeSeparateXYZ', (-400, 0))
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    mr = _N(nt, 'ShaderNodeMapRange', (-200, 0))
    mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.6
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    mx = _N(nt, 'ShaderNodeMix', (100, 0)); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = _hex(horizon); mx.inputs['B'].default_value = _hex(top)
    nt.links.new(mr.outputs[0], mx.inputs['Factor'])
    nt.links.new(mx.outputs['Result'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    # haze is done in the compositor from the mist pass (world volumes black out EEVEE scenes here)
    sc = bpy.context.scene
    sc.view_layers[0].use_pass_mist = True
    w.mist_settings.start = 4.0; w.mist_settings.depth = 70.0; w.mist_settings.falloff = 'QUADRATIC'
    w['haze'] = haze; w['haze_col'] = horizon

def compositor(exposure_grade=True, bloom=0.45, vignette=0.35, warm=0.08, haze=0.0, haze_col='#FFC9A8'):
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new('Look', 'CompositorNodeTree')
    sc.compositing_node_group = ng
    try:
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    except Exception:
        pass
    N = lambda t, loc: _N(ng, t, loc); L = ng.links.new
    rl = N('CompositorNodeRLayers', (-1200, 0))
    hz = N('ShaderNodeMix', (-1050, 0)); hz.data_type = 'RGBA'
    hm = N('ShaderNodeMapRange', (-1100, -250)); hm.inputs['To Max'].default_value = haze
    L(rl.outputs['Mist'], hm.inputs['Value'])
    L(hm.outputs[0], hz.inputs['Factor'])
    L(rl.outputs['Image'], hz.inputs['A'])
    hz.inputs['B'].default_value = _hex(haze_col)
    gl = N('CompositorNodeGlare', (-900, 0))
    gl.inputs['Type'].default_value = 'Bloom'
    gl.inputs['Threshold'].default_value = 0.75
    gl.inputs['Strength'].default_value = bloom
    try:
        gl.inputs['Size'].default_value = 0.55
    except Exception:
        pass
    L(hz.outputs['Result'], gl.inputs['Image'])
    fg = N('CompositorNodeGlare', (-650, 0))       # soft haze glow around bright areas
    fg.inputs['Type'].default_value = 'Fog Glow'
    fg.inputs['Threshold'].default_value = 0.9
    fg.inputs['Strength'].default_value = 0.25
    L(gl.outputs['Image'], fg.inputs['Image'])
    cb = N('CompositorNodeColorBalance', (-400, 0))
    try:
        cb.inputs['Type'].default_value = 'Lift/Gamma/Gain'
    except Exception:
        pass
    socks = [s for s in cb.inputs if s.name in ('Lift', 'Gamma', 'Gain') and s.type == 'RGBA']
    for s in socks:
        if s.name == 'Lift':
            s.default_value = (1.0 + warm * 0.2, 0.98, 1.0 + warm * 0.5, 1)      # lilac shadows
        elif s.name == 'Gain':
            s.default_value = (1.0 + warm, 1.0 + warm * 0.35, 1.0 - warm * 0.4, 1)  # peach highlights
    L(fg.outputs['Image'], cb.inputs['Image'])
    hs = N('CompositorNodeHueSat', (-280, 0))
    hs.inputs['Saturation'].default_value = 1.08
    L(cb.outputs['Image'], hs.inputs['Image'])
    ld = N('CompositorNodeLensdist', (-150, 0))
    ld.inputs['Dispersion'].default_value = 0.012
    L(hs.outputs['Image'], ld.inputs['Image'])
    # vignette: blurred ellipse mask multiplied in
    em = N('CompositorNodeEllipseMask', (-150, -300))
    try:
        em.inputs['Size'].default_value = (0.95, 0.85)
    except Exception:
        pass
    bl = N('CompositorNodeBlur', (50, -300))
    try:
        bl.inputs['Size'].default_value = (220, 220)
    except Exception:
        pass
    L(em.outputs[0], bl.inputs['Image'])
    vm = N('ShaderNodeMapRange', (250, -300))
    vm.inputs['To Min'].default_value = 1.0 - vignette
    L(bl.outputs[0], vm.inputs['Value'])
    mul = N('ShaderNodeMix', (450, 0)); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    L(ld.outputs['Image'], mul.inputs['A'])
    L(vm.outputs[0], mul.inputs['B'])
    out = N('NodeGroupOutput', (700, 0))
    L(mul.outputs['Result'], out.inputs[0])
    try:
        sc.render.use_compositing = True
    except Exception:
        pass

def render_settings(exposure=0.0, samples=64):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    for k, v in (('use_raytracing', True), ('use_fast_gi', True), ('use_shadows', True), ('taa_render_samples', samples),
                 ('shadow_ray_count', 2), ('shadow_step_count', 8), ('fast_gi_distance', 2.0), ('fast_gi_quality', 0.5),
                 ('use_volumetric_shadows', True), ('volumetric_samples', 48), ('volumetric_end', 60.0),
                 ('volumetric_tile_size', '4')):
        try:
            setattr(ee, k, v)
        except Exception:
            pass
    try:
        ee.ray_tracing_method = 'SCREEN'
    except Exception:
        pass
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    sc.view_settings.exposure = exposure

def key_sun(energy, color, rot, name='Key'):
    ob = bpy.data.objects.get(name)
    if ob is None or ob.type != 'LIGHT':
        d = bpy.data.lights.new(name, 'SUN')
        ob = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(ob)
    ob.data.energy = energy; ob.data.color = _hex(color)[:3]
    try:
        ob.data.angle = math.radians(3.0)
    except Exception:
        pass
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob

def apply_look(preset='golden', **kw):
    e, col, rot, top, hor, ws, haze, expo = PRESETS[preset]
    key_sun(e, col, rot)
    world_gradient(top, hor, ws, kw.get('haze', haze))
    render_settings(expo)
    compositor(bloom=kw.get('bloom', 0.45), vignette=kw.get('vignette', 0.35), warm=kw.get('warm', 0.04),
               haze=kw.get('haze', haze), haze_col=hor)

# ---- characters: make the toon materials react to the scene's light -----------------------------
LIGHT_REF = 1.0     # ShaderToRGB luminance of a fully sunlit surface in the cinematic presets

def relight_toon(materials=None, E=LIGHT_REF, tint_amt=0.45, curve=0.25):
    """Toon materials are emission (they ignore light colour). This rescales their light thresholds
    for the brighter cinematic lighting and multiplies them by the light's colour and (softened)
    intensity, so characters pick up golden-hour warmth, room light and cast shadows."""
    done = 0
    for m in (materials or bpy.data.materials):
        if not m.use_nodes or m.get('relit'):
            continue
        nt = m.node_tree
        s2r = [n for n in nt.nodes if n.type in ('SHADERTORGB', 'SHADER_TO_RGB')]
        em = [n for n in nt.nodes if n.type == 'EMISSION']
        if not s2r or not em:
            continue
        s2r, em = s2r[0], em[0]
        bws = [l.to_node for l in nt.links if l.from_node == s2r and l.to_node.type == 'RGBTOBW']
        for bw in bws:
            for l in list(nt.links):
                if l.from_node == bw and l.to_node.type == 'MAP_RANGE' and l.to_socket.name == 'Value':
                    mr = l.to_node
                    mr.inputs['From Min'].default_value *= E
                    mr.inputs['From Max'].default_value *= E
        col_links = [l for l in nt.links if l.to_node == em and l.to_socket.name == 'Color']
        if not col_links or not bws:
            continue
        src = col_links[0].from_socket
        L = nt.links.new
        lum = bws[0].outputs[0]
        mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0.002
        L(lum, mx.inputs[0])
        nrm = nt.nodes.new('ShaderNodeMix'); nrm.data_type = 'RGBA'; nrm.blend_type = 'DIVIDE'
        nrm.inputs['Factor'].default_value = 1.0
        L(s2r.outputs['Color'], nrm.inputs['A'])
        cv = nt.nodes.new('ShaderNodeCombineColor')
        for k in range(3):
            L(mx.outputs[0], cv.inputs[k])
        L(cv.outputs[0], nrm.inputs['B'])
        tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'
        tint.inputs['Factor'].default_value = tint_amt
        tint.inputs['A'].default_value = (1, 1, 1, 1)
        L(nrm.outputs['Result'], tint.inputs['B'])
        it = nt.nodes.new('ShaderNodeMath'); it.operation = 'DIVIDE'; it.inputs[1].default_value = E
        L(lum, it.inputs[0])
        cl = nt.nodes.new('ShaderNodeClamp'); cl.inputs['Min'].default_value = 0.45; cl.inputs['Max'].default_value = 1.6
        L(it.outputs[0], cl.inputs['Value'])
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = curve
        L(cl.outputs[0], pw.inputs[0])
        sc = nt.nodes.new('ShaderNodeMix'); sc.data_type = 'RGBA'; sc.blend_type = 'MULTIPLY'
        sc.inputs['Factor'].default_value = 1.0
        L(tint.outputs['Result'], sc.inputs['A'])
        cpw = nt.nodes.new('ShaderNodeCombineColor')
        for k in range(3):
            L(pw.outputs[0], cpw.inputs[k])
        L(cpw.outputs[0], sc.inputs['B'])
        fin = nt.nodes.new('ShaderNodeMix'); fin.data_type = 'RGBA'; fin.blend_type = 'MULTIPLY'
        fin.inputs['Factor'].default_value = 1.0
        L(src, fin.inputs['A']); L(sc.outputs['Result'], fin.inputs['B'])
        L(fin.outputs['Result'], em.inputs['Color'])
        m['relit'] = 1
        done += 1
    return done


def dust(cam, n=90, near=1.2, far=10.0, seed=1, size=0.0028):
    """floating dust motes in front of a camera (tiny glowing specks that catch the bloom)"""
    import random
    rnd = random.Random(seed)
    m = bpy.data.materials.get('M_dust')
    if m is None:
        m = bpy.data.materials.new('M_dust'); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value = _hex('#FFE9C8'); e.inputs['Strength'].default_value = 4.0
        nt.links.new(e.outputs[0], o.inputs[0])
    me = bpy.data.meshes.new('Dust')
    import bmesh
    bm = bmesh.new()
    cd = cam.data
    half = math.tan(cd.angle / 2)
    mw = cam.matrix_world
    for i in range(n):
        d = near + (far - near) * rnd.random() ** 1.6
        x = (rnd.random() * 2 - 1) * half * d * 1.05
        y = (rnd.random() * 2 - 1) * half * d * 0.6
        p = mw @ Vector((x, y, -d))
        r = size * (0.5 + rnd.random()) * (0.6 + d / far)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=__import__('mathutils').Matrix.Translation(p))
    bm.to_mesh(me); bm.free()
    me.materials.append(m)
    ob = bpy.data.objects.new('Dust', me)
    bpy.context.scene.collection.objects.link(ob)
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    return ob
