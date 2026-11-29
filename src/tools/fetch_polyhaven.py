"""
Download CC0 assets from Poly Haven (polyhaven.com) into video1/assets/polyhaven/.
  python3 src/tools/fetch_polyhaven.py            (skips what is already there)
Models: glTF @1k (with textures). Textures: diffuse / normal(GL) / roughness @2k. HDRIs: 2k .hdr
All Poly Haven assets are CC0 (no attribution required).
"""
import json, os, sys, urllib.request, concurrent.futures as cf

UA = {"User-Agent": "asset-fetch/1.0"}
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets', 'polyhaven')

MODELS = [
    # living room
    'sofa_02', 'sofa_03', 'modern_coffee_table_01', 'coffee_table_round_01', 'Television_01', 'television_02',
    'gaming_console', 'gamepad', 'Shelf_01', 'side_table_01', 'side_table_tall_01', 'decorative_book_set_01',
    'book_encyclopedia_set_01', 'potted_plant_01', 'potted_plant_02', 'potted_plant_04', 'calathea_orbifolia_01',
    'pachira_aquatica_01', 'hanging_picture_frame_01', 'hanging_picture_frame_02', 'hanging_picture_frame_03',
    'ArmChair_01', 'Ottoman_01', 'ceiling_fan', 'modern_ceiling_lamp_01', 'wall_clock', 'boombox', 'Ukulele_01',
    'dartboard', 'cardboard_box_01', 'football', 'ceramic_vase_01', 'ceramic_vase_02', 'ceramic_vase_03',
    # bedroom / desk
    'desk_lamp_arm_01', 'classic_laptop', 'binder_notebook', 'office_notepads', 'stationery_supplies',
    'rubber_duck_toy', 'ClassicNightstand_01', 'painted_wooden_nightstand', 'WoodenTable_02', 'metal_office_desk',
    'wooden_bookshelf_worn', 'alarm_clock_01', 'modern_arm_chair_01', 'drawer_cabinet', 'modern_wooden_cabinet',
    'plastic_crate_01', 'digital_wrist_watch',
    # kitchen
    'bar_chair_round_01', 'vintage_microwave', 'vintage_electric_kettle', 'tea_set_01', 'bananas', 'food_apple_01',
    'croissant', 'lemon', 'wooden_cutting_board', 'jug_01', 'wooden_bowl_01', 'wooden_bowl_02', 'wooden_spoon',
    'pot_enamel_01', 'brass_pan_01', 'hanging_industrial_lamp', 'plastic_bottle_gallon', 'metal_trash_can',
]
TEXTURES = ['wood_floor', 'oak_wood_planks', 'beige_wall_001', 'painted_plaster_wall', 'plastered_wall_02',
            'marble_01', 'long_white_tiles', 'square_tiles', 'interior_tiles', 'terrazzo_tiles', 'kitchen_wood',
            'wood_cabinet_worn_long', 'fine_grained_wood', 'wood_table_001', 'fabric_pattern_05', 'fabric_pattern_07',
            'cotton_jersey', 'knitted_fleece', 'poly_wool_herringbone', 'rough_linen', 'terry_cloth', 'velour_velvet',
            'waffle_pique_cotton', 'wool_boucle', 'ribbed_corduroy', 'denim_fabric', 'dirty_carpet', 'brushed_concrete',
            'concrete_floor_painted', 'laminate_floor_02']
HDRIS = ['kiara_3_morning', 'sunset_jhbcentral', 'potsdamer_platz', 'kloofendal_48d_partly_cloudy_puresky',
         'qwantani_morning_puresky', 'satara_night', 'rooftop_night', 'moonlit_golf', 'venice_sunset']

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()

def save(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = get(url)
    open(path, 'wb').write(data)

def files(asset):
    return json.loads(get('https://api.polyhaven.com/files/%s' % asset))

def model(m):
    g = files(m)['gltf']['1k']['gltf']
    d = os.path.join(ROOT, 'models', m)
    save(g['url'], os.path.join(d, os.path.basename(g['url'])))
    for rel, inc in g.get('include', {}).items():
        save(inc['url'], os.path.join(d, rel))
    return m

def texture(t):
    f = files(t)
    d = os.path.join(ROOT, 'textures', t)
    for key, out in (('Diffuse', 'diff'), ('nor_gl', 'nor_gl'), ('Rough', 'rough'), ('AO', 'ao')):
        if key in f and '2k' in f[key]:
            u = f[key]['2k']['jpg']['url']
            save(u, os.path.join(d, '%s_%s.jpg' % (t, out)))
    return t

def hdri(h):
    u = files(h)['hdri']['2k']['hdr']['url']
    save(u, os.path.join(ROOT, 'hdris', h + '.hdr'))
    return h

jobs = [(model, m) for m in MODELS] + [(texture, t) for t in TEXTURES] + [(hdri, h) for h in HDRIS]
with cf.ThreadPoolExecutor(6) as ex:
    futs = {ex.submit(fn, a): a for fn, a in jobs}
    for fu in cf.as_completed(futs):
        try:
            print('ok', fu.result())
        except Exception as e:
            print('FAIL', futs[fu], e)
