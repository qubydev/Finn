"""
Toon city on a clear bright morning, for aerial shots (crush_roommate ending): simple pastel block buildings with window bands,
flat roofs with a parapet, a road grid, a park with round trees, the morning sun toward -X -Y (behind the aerial cameras, so facades are sunlit). Low detail on purpose: it is seen
from 40-120 m up and must match the characters' clean 3D cartoon look (no photo textures).
  City centre (0, 0); blocks every 30 m (22 m block + 8 m road), downtown towers near the centre.
Build:  blender -b --factory-startup -P src/sets/city.py      Output: sets/city/city.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SRC)

def use(rel):
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME = 'City'
OUT = os.path.join(ROOT, 'sets', 'city', 'city.blend')
SET_LOOK = 'morning'
SET_LOOK_KW = dict(bloom=0.12, vignette=0.15, warm=0.02)    # crisp: little glow, light vignette
BCOL = ['b_cream', 'b_peach', 'b_blue', 'b_sage', 'b_terra', 'b_grey', 'b_lilac']
EXTRA_PAL = {'b_cream': ('#F2E3C6', '#CDB894'), 'b_peach': ('#F4B998', '#C98B6C'), 'b_blue': ('#9EC1E0', '#7096BA'),
             'b_sage': ('#B5CDA3', '#87A274'), 'b_terra': ('#D98C6A', '#A9603F'), 'b_grey': ('#C8CCD6', '#9AA0AE'),
             'b_lilac': ('#C3B1DC', '#9682B5'), 'b_win': ('#6F93BC', '#4F729A'), 'b_roof': ('#E4E0D8', '#B7B2A8'),
             'b_walk': ('#D2CEC6', '#A8A49C'), 'b_far': ('#9DB08E', '#7E916F')}
use('lib/setkit.py')
use('lib/propkit.py')

w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World')
scene.world = w
w.mist_settings.start = 250.0; w.mist_settings.depth = 4000.0   # haze only on the far horizon
scene.view_layers[0].use_pass_mist = True

R = lambda k: (math.sin(k * 12.9898 + 78.233) * 43758.5453) % 1.0
C = group('City', (0, 0, 0), 0)

def add_box(buf, x0, y0, z0, x1, y1, z1, mi):
    n = len(buf.v)
    buf.v += [Vector(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                  (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    buf.f += [(n, n + 3, n + 2, n + 1), (n + 4, n + 5, n + 6, n + 7), (n, n + 1, n + 5, n + 4),
              (n + 1, n + 2, n + 6, n + 5), (n + 2, n + 3, n + 7, n + 6), (n + 3, n, n + 4, n + 7)]
    buf.fm += [mi] * 6

def finish(name, buf, mats, ol):
    ob = build_obj(name, buf.v, buf.f, mats, buf.fm, smooth=False)
    _finish(ob, mats, (0, 0, 0), (0, 0, 0), C, 0, ol, True)
    return ob

# ground: road everywhere
cyl('CT_Road', 700, 0.2, (0, 0, -0.1), 'road', parent=C, bevel=0, ol=0, n=96)          # the city's streets (round, ends among the outskirts)
cyl('CT_Fields', 2100, 0.2, (0, 0, -0.32), 'b_far', parent=C, bevel=0, ol=0, n=96)     # green countryside to the horizon

PITCH, BLOCK, N = 30.0, 22.0, 9
walks, bodies, wins, roofs = MeshBuf(), MeshBuf(), MeshBuf(), MeshBuf()
park = {(1, -2), (-2, 1), (-1, -1)}
trees = []
for i in range(-N, N + 1):
    for j in range(-N, N + 1):
        cx, cy = i * PITCH, j * PITCH
        r = math.hypot(cx, cy)
        if r > N * PITCH + 5:
            continue
        add_box(walks, cx - BLOCK / 2, cy - BLOCK / 2, 0, cx + BLOCK / 2, cy + BLOCK / 2, 0.25, 0)
        k = (i + 50) * 131 + (j + 50)
        if (i, j) in park:
            trees += [(cx + (R(k + t) - 0.5) * 16, cy + (R(k + t + 7) - 0.5) * 16, 5 + 3 * R(k + t + 3)) for t in range(7)]
            continue
        down = math.exp(-(r / 75.0) ** 2)               # downtown: tall towers in the middle
        split = 1 if down > 0.45 else (2 if R(k) < 0.5 else 4)
        for q in range(split):
            if split == 1:
                x0, y0, x1, y1 = cx - 9, cy - 9, cx + 9, cy + 9
            elif split == 2:
                x0, y0, x1, y1 = (cx - 10, cy - 10 + q * 10.5, cx + 10, cy - 0.5 + q * 10.5)
            else:
                qx, qy = q % 2, q // 2
                x0, y0 = cx - 10 + qx * 10.5, cy - 10 + qy * 10.5; x1, y1 = x0 + 9.5, y0 + 9.5
            s = R(k * 7 + q)
            ins = 0.6 + 1.6 * R(k * 3 + q)                # a little setback, so blocks are not one wall
            x0 += ins; y0 += ins; x1 -= ins; y1 -= ins
            h = 7 + 18 * s + 85 * down * (0.55 + 0.45 * R(k + q * 5))
            h = round(h / 3.2) * 3.2 + 1.0
            mi = int(R(k * 11 + q * 3) * len(BCOL)) % len(BCOL)
            add_box(bodies, x0, y0, 0.25, x1, y1, h, mi)
            add_box(roofs, x0 - 0.25, y0 - 0.25, h, x1 + 0.25, y1 + 0.25, h + 0.6, 0)    # parapet cap
            if h > 22 and R(k + q * 13) < 0.6:                                         # one rooftop box
                ux, uy = x0 + (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.3
                add_box(roofs, ux, uy, h + 0.6, ux + 3, uy + 2.5, h + 2.4, 0)
            for z in [3.2 * f + 1.4 for f in range(1, int((h - 2.0) / 3.2))]:          # window bands, all four sides
                add_box(wins, x0 + 0.8, y0 - 0.08, z, x1 - 0.8, y0 + 0.2, z + 1.3, 0)
                add_box(wins, x0 + 0.8, y1 - 0.2, z, x1 - 0.8, y1 + 0.08, z + 1.3, 0)
                add_box(wins, x0 - 0.08, y0 + 0.8, z, x0 + 0.2, y1 - 0.8, z + 1.3, 0)
                add_box(wins, x1 - 0.2, y0 + 0.8, z, x1 + 0.08, y1 - 0.8, z + 1.3, 0)
# outskirts to the horizon: low plain blocks (no windows), so the city never ends in a hard edge
far = MeshBuf()
for i in range(-22, 23):
    for j in range(-22, 23):
        cx, cy = i * PITCH, j * PITCH; r = math.hypot(cx, cy)
        if r <= N * PITCH + 5 or r > 22 * PITCH:
            continue
        k = (i + 90) * 211 + (j + 90)
        h = 5 + 14 * R(k) * math.exp(-((r - N * PITCH) / 300.0))
        add_box(far, cx - 9 + 2 * R(k + 1), cy - 9 + 2 * R(k + 2), 0, cx + 9 - 2 * R(k + 3), cy + 9 - 2 * R(k + 4), h, int(R(k + 5) * len(BCOL)) % len(BCOL))
finish('CT_Outskirts', far, BCOL, 0)
finish('CT_Walks', walks, ['b_walk'], 0)
finish('CT_Buildings', bodies, BCOL, 0.06)
finish('CT_Roofs', roofs, ['b_roof'], 0.04)
finish('CT_Windows', wins, ['b_win'], 0)
for p in park:
    box('CT_Park%d_%d' % p, (BLOCK - 1, BLOCK - 1, 0.3), (p[0] * PITCH, p[1] * PITCH, 0.15), 'grass', parent=C, bevel=0, ol=0)
for t, (x, y, h) in enumerate(trees):
    tree((x, y, 0.3), t * 37, C, name='CT_Tree%d' % t, h=h)
# street trees along two avenues
for t in range(-8, 9):
    for ax in (0, 1):
        x, y = (t * PITCH + 7, 15.0) if ax == 0 else (15.0, t * PITCH + 7)
        if math.hypot(x, y) < N * PITCH:
            tree((x, y, 0), t * 53 + ax, C, name='CT_Ave%d_%d' % (ax, t + 9), h=5.5)
# the sun, low in +X (matches the 'sunrise' key light), behind the towers
MATS['sun'] = _flat_mat('M_sun', '#FFF1D6', 8.0)
ball('CT_Sun', (26, 26, 26), (-540, -720, 560), 'sun', parent=C, ol=0, shadow=False)
# sky dome: its own bright gradient (the world colour only lights the city; seen directly it looked slate grey)
m = bpy.data.materials.new('M_CitySky'); m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.15
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 900.0
nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
mx.inputs['A'].default_value = srgb('#D4ECFC'); mx.inputs['B'].default_value = srgb('#5AAEF5')
nt.links.new(mr.outputs[0], mx.inputs['Factor']); nt.links.new(mx.outputs['Result'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs[0])
MATS['city_sky'] = m
bs = MeshBuf(); add_ellipsoid(bs, Vector((0, 0, 0)), Vector((2200, 2200, 2200)), nu=48, nv=24)
dome = build_obj('CT_SkyDome', bs.v, bs.f, ['city_sky'], bs.fm)
dome.visible_shadow = False
# a few simple cartoon clouds (flat-bottomed white puffs, no shadow)
MATS['cloud'] = _flat_mat('M_cloud', '#FFFFFF', 1.6)
for k in range(26):
    a_ = R(k + 300) * 2 * math.pi; d_ = 380 + 520 * R(k + 400); z_ = 120 + 90 * R(k + 500)
    cx_, cy_ = d_ * math.cos(a_), d_ * math.sin(a_); sz = 22 + 26 * R(k + 600)
    for q in range(4):
        ball('CT_Cloud%d_%d' % (k, q), (sz * (0.8 + 0.4 * R(k * 9 + q)), sz * 0.6, sz * (0.38 + 0.2 * R(k * 5 + q))),
             (cx_ + (q - 1.5) * sz * 0.7, cy_ + (R(k * 3 + q) - 0.5) * sz * 0.5, z_ + sz * 0.15 * (q % 2)), 'cloud', parent=C, ol=0, nu=16, nv=8, shadow=False)
cam('CAM_City_Aerial', (-170, -60, 55), (0, 0, 25), 28)
save()
