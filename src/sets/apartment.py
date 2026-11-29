"""
Finn's one-bedroom college apartment (episode 1). Closed, fully furnished rooms with real
(Poly Haven, CC0) furniture, PBR textures, an HDRI city view through the windows and day / night lights.
  Main room  x 0..7,  y 0..5   kitchen (x < 3.4) + living room (x > 3.6); front door on the front wall
  Bedroom    x 7.12..11.4, y 0..5  door at x = 7.06, y ~ 1.0
Collections: Apartment (geometry), Light_Day, Light_Night (toggle hide_render per shot), Marks, Cameras
Build:  blender -b --factory-startup -P src/sets/apartment.py      Output: sets/apartment/apartment.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SRC)

def use(rel):
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME = 'Apartment'
OUT = os.path.join(ROOT, 'sets', 'apartment', 'apartment.blend')
WALL_SHADOW = True
use('lib/setkit.py')
use('lib/propkit.py')
use('lib/roomkit.py')
use('lib/assetkit.py')
H = 2.7

# ---- materials ---------------------------------------------------------------------------------
tex_mat('ap_floor', 'wood_floor', size=2.2, sat=0.9)
tex_mat('ap_wall', 'beige_wall_001', size=2.5, tint='#FFF4E6')
tex_mat('ap_wall_bed', 'painted_plaster_wall', size=2.5, tint='#C9D6E8')
tex_mat('ap_tiles', 'long_white_tiles', size=0.9)
tex_mat('ap_counter', 'marble_01', size=1.4, rough=0.25)
tex_mat('ap_wood', 'fine_grained_wood', size=1.0)
tex_mat('ap_wood_dark', 'wood_table_001', size=1.2, tint='#B08B6E')
tex_mat('ap_rug', 'poly_wool_herringbone', size=0.8, tint='#D9C8B4')
tex_mat('ap_rug_bed', 'knitted_fleece', size=0.6, tint='#9DB4D6')
tex_mat('ap_linen', 'rough_linen', size=0.6, tint='#F4F1EA')
plain_mat('ap_duvet', '#86A2CC', rough=0.95)
plain_mat('ap_velvet', '#4E5F86', rough=0.8)
tex_mat('ap_curtain', 'cotton_jersey', size=0.8, tint='#E8D8C0')
tex_mat('ap_concrete', 'brushed_concrete', size=2.0)
plain_mat('ap_cab', '#5E7F72', rough=0.45)          # sage-green kitchen cabinets
plain_mat('ap_cab_up', '#EDE7DC', rough=0.5)
plain_mat('ap_steel', '#C8CCD2', rough=0.22, metal=1.0)
plain_mat('ap_black', '#1A1B1F', rough=0.35)
plain_mat('ap_ceil', '#F3F0EA', rough=0.9)
plain_mat('ap_trim', '#F7F5F0', rough=0.5)
plain_mat('ap_door', '#E9E4DA', rough=0.45)
plain_mat('ap_frontdoor', '#2F4F6F', rough=0.4)
plain_mat('ap_brass', '#C9A45C', rough=0.3, metal=1.0)
plain_mat('ap_tvscreen', '#7FB4FF', rough=0.2, emit=2.5)
plain_mat('ap_shade', '#F4E9D2', rough=0.8)
plain_mat('ap_milk', '#F8F8F8', rough=0.5)
plain_mat('ap_milklabel', '#4C8FD8', rough=0.5)
for k, c in (('mug_r', '#D9564A'), ('mug_y', '#F0C04A'), ('mug_b', '#4C7FD1'), ('mug_w', '#F2EFE8'), ('mug_g', '#6FAF84')):
    plain_mat(k, c, rough=0.3)
MATS['trim'] = MATS['ap_trim']

room('Apartment')
A = group('Apartment', (0, 0, 0))

# =================================================================================================
# SHELL
# =================================================================================================
MW, MD = 7.0, 5.0             # main room
BX0, BX1 = 7.12, 11.4         # bedroom x range
box('Floor_Main', (MW, MD, 0.06), (MW / 2, MD / 2, -0.03), 'ap_floor', parent=A, bevel=0, ol=0)
box('Floor_Bed', (BX1 - BX0, MD, 0.06), ((BX0 + BX1) / 2, MD / 2, -0.03), 'ap_floor', parent=A, bevel=0, ol=0)
box('Ceiling', (BX1 + 0.3, MD + 0.3, 0.08), (BX1 / 2, MD / 2, H + 0.04), 'ap_ceil', parent=A, bevel=0, ol=0)
# back wall (y = MD): kitchen window above the sink, living-room window, bedroom window
wall('W_Back_Main', -WALL_T / 2, MW + WALL_T / 2, MD + WALL_T / 2, MD + WALL_T / 2, H, 'ap_wall', A,
     [(1.95 + WALL_T / 2, 1.0, 1.0, 1.15), (5.4 + WALL_T / 2, 1.6, 1.55, 0.75)])
wall('W_Back_Bed', BX0 - WALL_T / 2, BX1 + WALL_T / 2, MD + WALL_T / 2, MD + WALL_T / 2, H, 'ap_wall_bed', A,
     [(10.35 - (BX0 - WALL_T / 2), 1.0, 1.4, 0.85)])
# front wall (y = 0): front door at x = 1.0
wall('W_Front_Main', -WALL_T / 2, MW + WALL_T / 2, -WALL_T / 2, -WALL_T / 2, H, 'ap_wall', A, [(1.0 + WALL_T / 2, 0.95, 2.1, 0)])
wall('W_Front_Bed', BX0 - WALL_T / 2, BX1 + WALL_T / 2, -WALL_T / 2, -WALL_T / 2, H, 'ap_wall_bed', A)
wall('W_Left', -WALL_T / 2, -WALL_T / 2, 0, MD, H, 'ap_wall', A)
# partition main | bedroom (both faces painted per room), bedroom door at y = 1.0
wall('W_Mid', MW + WALL_T / 2, MW + WALL_T / 2, 0, MD, H, 'ap_wall', A, [(1.05, 0.9, 2.05, 0)])
wall('W_Right', BX1 + WALL_T / 2, BX1 + WALL_T / 2, 0, MD, H, 'ap_wall_bed', A, [(2.0, 1.2, 1.3, 0.9)])
# baseboards
for nm, sz, loc in (('Base_Back', (MW, 0.02, 0.1), (MW / 2, MD - 0.01, 0.05)), ('Base_Left', (0.02, MD, 0.1), (0.01, MD / 2, 0.05)),
                    ('Base_Front', (MW, 0.02, 0.1), (MW / 2, 0.01, 0.05)), ('Base_BedBack', (BX1 - BX0, 0.02, 0.1), ((BX0 + BX1) / 2, MD - 0.01, 0.05)),
                    ('Base_BedFront', (BX1 - BX0, 0.02, 0.1), ((BX0 + BX1) / 2, 0.01, 0.05))):
    box(nm, sz, loc, 'ap_trim', parent=A, bevel=0.003, ol=0)
# windows (frames + glass) and curtains
window('Win_Kitchen', (1.95, MD - 0.01, 1.65), 0, A, w=1.0, h=1.0)
window('Win_Living', (5.4, MD - 0.01, 1.525), 0, A, w=1.6, h=1.55, curtains='ap_curtain')
window('Win_Bed', (10.35, MD - 0.01, 1.55), 0, A, w=1.0, h=1.4, curtains='ap_curtain')
window('Win_BedSide', (BX1 - 0.01, 2.0, 1.55), -90, A, w=1.2, h=1.3)
for o in bpy.data.objects:
    if o.name.endswith('_glass'):
        o.data.materials.clear(); o.data.materials.append(MATS['glass'])

# doors
door('Door_Front', (1.0, -WALL_T / 2, 0), 180, A, w=0.95, h=2.1, mat='ap_frontdoor')
door('Door_Bed', (MW + WALL_T / 2, 1.05, 0), -90, A, w=0.9, h=2.05, mat='ap_door', swing=-75)

# =================================================================================================
# KITCHEN (back-left)
# =================================================================================================
K = group('Kitchen', (0, 0, 0), 0, A)
CT = 0.90                    # counter height
# fridge (left of the run)
box('K_Fridge', (0.78, 0.70, 1.95), (0.42, MD - 0.38, 0.975), 'ap_steel', parent=K, bevel=0.03, ol=0)
box('K_FridgeGap', (0.78, 0.005, 0.01), (0.42, MD - 0.735, 1.28), 'ap_black', parent=K, bevel=0, ol=0)
for z0, z1 in ((1.36, 1.8), (0.5, 1.18)):
    tube('K_FridgeHandle%d' % int(z0 * 10), [(0.74, MD - 0.76, z0), (0.74, MD - 0.76, z1)], 0.014, 'ap_black', parent=K, ol=0, nu=10)
for k, (x, z, c) in enumerate(((0.25, 1.6, 'mug_r'), (0.5, 1.55, 'mug_y'), (0.36, 1.42, 'mug_b'))):
    box('K_Magnet%d' % k, (0.05, 0.012, 0.05), (x, MD - 0.737, z), c, parent=K, bevel=0.01, ol=0)
box('K_FridgeNote', (0.14, 0.004, 0.18), (0.5, MD - 0.737, 1.48), 'paper', rot=(0, 6, 0), parent=K, bevel=0, ol=0)
# base cabinets along the back wall
cx0, cx1 = 0.84, 3.35
box('K_Base', (cx1 - cx0, 0.60, CT - 0.10), ((cx0 + cx1) / 2, MD - 0.30, (CT - 0.10) / 2 + 0.06), 'ap_cab', parent=K, bevel=0.006, ol=0)
box('K_Kick', (cx1 - cx0, 0.55, 0.08), ((cx0 + cx1) / 2, MD - 0.27, 0.04), 'ap_black', parent=K, bevel=0, ol=0)
box('K_Top', (cx1 - cx0 + 0.03, 0.64, 0.04), ((cx0 + cx1) / 2, MD - 0.32, CT - 0.02), 'ap_counter', parent=K, bevel=0.004, ol=0)
nd = 5
for k in range(nd):
    x = cx0 + (cx1 - cx0) * (k + 0.5) / nd
    box('K_Door%d' % k, ((cx1 - cx0) / nd - 0.025, 0.02, CT - 0.2), (x, MD - 0.61, (CT - 0.2) / 2 + 0.1), 'ap_cab', parent=K, bevel=0.008, ol=0)
    box('K_Pull%d' % k, (0.16, 0.025, 0.014), (x, MD - 0.63, CT - 0.17), 'ap_brass', parent=K, bevel=0.004, ol=0)
# backsplash tiles + sink + tap + hob
box('K_Splash', (cx1 - cx0, 0.012, 0.62), ((cx0 + cx1) / 2, MD - 0.006, CT + 0.31), 'ap_tiles', parent=K, bevel=0, ol=0)
box('K_Sink', (0.55, 0.40, 0.012), (1.95, MD - 0.33, CT + 0.001), 'ap_steel', parent=K, bevel=0.01, ol=0)
tube('K_Tap', [(1.95, MD - 0.07, CT), (1.95, MD - 0.07, CT + 0.32), (1.95, MD - 0.22, CT + 0.36), (1.95, MD - 0.27, CT + 0.28)], 0.014, 'ap_steel', parent=K, ol=0, nu=12)
box('K_Hob', (0.6, 0.52, 0.01), (2.9, MD - 0.32, CT + 0.002), 'ap_black', parent=K, bevel=0.004, ol=0)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl('K_Ring%d%d' % (sx, sy), 0.085, 0.003, (2.9 + sx * 0.15, MD - 0.32 + sy * 0.12, CT + 0.008), 'dgrey', parent=K, ol=0, bevel=0)
ph('pot_enamel_01', (2.75, MD - 0.25, CT + 0.01), 20, parent=K)
ph('vintage_electric_kettle', (3.15, MD - 0.18, CT), -30, scale=0.8, parent=K)
ph('wooden_cutting_board', (1.25, MD - 0.12, CT + 0.12), 0, parent=K).rotation_euler.x = math.radians(80)
ph('jug_01', (1.05, MD - 0.25, CT), 40, scale=0.8, parent=K)
ph('potted_plant_04', (1.75, MD - 0.06, CT + 0.27), 0, parent=K)       # on the window sill
ph('potted_plant_04', (2.15, MD - 0.06, CT + 0.27), 90, parent=K)
# open shelves above the counter (THE top shelf with the mugs)
for k, z in enumerate((1.55, 1.92)):
    for x0, x1 in ((0.88, 1.38), (2.52, 3.32)):
        box('K_Shelf%d_%d' % (k, int(x0 * 10)), (x1 - x0, 0.26, 0.035), ((x0 + x1) / 2, MD - 0.13, z), 'ap_wood', parent=K, bevel=0.004, ol=0)
        for bx in (x0 + 0.05, x1 - 0.05):
            box('K_Bracket%d_%d_%d' % (k, int(x0 * 10), int(bx * 100)), (0.02, 0.2, 0.06), (bx, MD - 0.11, z - 0.045), 'ap_black', parent=K, bevel=0, ol=0)
def simple_mug(nm, loc, mat, rz=0):
    g = group(nm, loc, rz, K)
    cyl(nm + '_b', 0.042, 0.10, (0, 0, 0.05), mat, parent=g, ol=0, bevel=0.003)
    cyl(nm + '_in', 0.036, 0.004, (0, 0, 0.0985), 'ap_black', parent=g, ol=0, bevel=0)
    tube(nm + '_h', [(0.040, 0, 0.078), (0.066, 0, 0.070), (0.066, 0, 0.032), (0.040, 0, 0.026)], 0.007, mat, parent=g, ol=0, nu=8)
    return g
for k, (x, m) in enumerate(((2.62, 'mug_r'), (2.74, 'mug_w'), (2.86, 'mug_y'), (2.98, 'mug_b'), (3.10, 'mug_g'), (3.22, 'mug_w'))):
    simple_mug('K_TopMug%d' % k, (x, MD - 0.13, 1.9375), m, rz=30 * k)
ph('tea_set_01', (1.1, MD - 0.13, 1.5675), 0, scale=0.55, parent=K, pick='teapot')
ph('ceramic_vase_02', (3.18, MD - 0.13, 1.5675), 0, scale=0.6, parent=K)
for k in range(3):
    cyl('K_Jar%d' % k, 0.05, 0.16, (2.62 + 0.13 * k, MD - 0.13, 1.6475), 'glass', parent=K, ol=0)
    cyl('K_JarLid%d' % k, 0.052, 0.025, (2.62 + 0.13 * k, MD - 0.13, 1.74), 'ap_wood', parent=K, ol=0)
    cyl('K_JarFill%d' % k, 0.045, 0.10 - 0.02 * k, (2.62 + 0.13 * k, MD - 0.13, 1.625 - 0.01 * k), ['cereal', 'pancake', 'offwhite'][k], parent=K, ol=0)
# island with pendant lamps + bar stools
IX, IY = 2.0, 2.85
box('K_Island', (1.7, 0.72, CT - 0.06), (IX, IY, (CT - 0.06) / 2), 'ap_cab', parent=K, bevel=0.006, ol=0)
box('K_IslandTop', (1.82, 0.84, 0.04), (IX, IY, CT - 0.02), 'ap_counter', parent=K, bevel=0.004, ol=0)
for k, x in enumerate((IX - 0.5, IX + 0.5)):
    ph('bar_chair_round_01', (x, IY - 0.62, 0), 0, parent=K, name='K_Stool%d' % k)
    ph('hanging_industrial_lamp', (x, IY, H - 0.82), 0, scale=0.6, parent=K, name='K_Pendant%d' % k)
# breakfast on the island: Rosie's cereal, the expired milk, Finn's mug
cereal_bowl((IX - 0.25, IY - 0.05, CT), 0, K, name='K_CerealBowl')
cereal_box((IX + 0.25, IY + 0.18, CT), -15, K, name='K_CerealBox')
mk = group('K_Milk', (IX + 0.58, IY - 0.05, CT), 20, K)
box('K_Milk_body', (0.09, 0.09, 0.20), (0, 0, 0.10), 'ap_milk', parent=mk, bevel=0.004, ol=0)
box('K_Milk_label', (0.092, 0.092, 0.07), (0, 0, 0.09), 'ap_milklabel', parent=mk, bevel=0.002, ol=0)
cyl('K_Milk_cap', 0.016, 0.02, (0.02, 0.02, 0.21), 'mug_b', parent=mk, ol=0)
text('K_Milk_word', 'MILK', (0, -0.0465, 0.135), 0.024, mat='ap_milklabel', parent=mk)
text('K_Milk_exp', 'EXP 10/24', (0, -0.0465, 0.035), 0.011, mat='ap_black', parent=mk)
mug((IX - 0.62, IY + 0.12, CT), -30, K, name='K_FinnMug')
ph('wooden_bowl_01', (IX + 0.35, IY - 0.15, CT), 0, parent=K, name='K_FruitBowl')
ph('bananas', (IX + 0.35, IY - 0.15, CT + 0.03), 30, scale=0.9, parent=K, name='K_Bananas')
for k in range(3):
    ph('food_apple_01', (IX + 0.25 + 0.09 * k, IY - 0.22 + 0.05 * (k % 2), CT + 0.03), 40 * k, parent=K, name='K_Apple%d' % k)
ph('metal_trash_can', (0.25, 3.6, 0), 90, scale=0.5, parent=K, pick='trash', name='K_Bin')
# entry: front door mat, coat hooks with a jacket, shoes, key table
box('E_Mat', (0.9, 0.55, 0.012), (1.0, 0.4, 0.006), 'ap_rug', parent=A, bevel=0.004, ol=0)
box('E_HookRail', (0.7, 0.03, 0.06), (0.03, 1.6, 1.7), 'ap_wood', rot=(0, 0, 90), parent=A, bevel=0.005, ol=0)
for k in range(3):
    tube('E_Hook%d' % k, [(0.04, 1.4 + 0.2 * k, 1.68), (0.10, 1.4 + 0.2 * k, 1.66), (0.12, 1.4 + 0.2 * k, 1.70)], 0.008, 'ap_brass', parent=A, ol=0, nu=8)
backpack((0.16, 1.7, 1.12), -90, A, name='E_Backpack', color='navy')
for k in range(2):
    box('E_Shoe%d' % k, (0.11, 0.28, 0.09), (0.45 + 0.14 * k, 0.75, 0.045), 'white' if k else 'red', rot=(0, 0, 8 * k), parent=A, bevel=0.03, ol=0)
ph('side_table_tall_01', (1.85, 0.3, 0), 0, parent=A, name='E_KeyTable')
cyl('E_KeyBowl', 0.09, 0.04, (1.85, 0.3, 0.78), 'ap_brass', r2=0.12, parent=A, ol=0)
ph('wall_clock', (0.02, 3.0, 2.05), 90, parent=A, name='E_Clock')

# =================================================================================================
# LIVING ROOM (right side of the main room)
# =================================================================================================
LV = group('Living', (0, 0, 0), 0, A)
box('L_Rug', (2.8, 2.0, 0.015), (5.3, 2.55, 0.0075), 'ap_rug', parent=LV, bevel=0.005, ol=0)
# media console + flat TV + console + gamepad
ph('modern_wooden_cabinet', (5.3, MD - 0.30, 0), 0, scale=0.85, parent=LV, name='L_Console')
tv = group('L_TV', (5.3, MD - 0.25, 0.60), 0, LV)
box('L_TV_bezel', (1.25, 0.05, 0.72), (0, 0, 0.42), 'ap_black', parent=tv, bevel=0.01, ol=0)
box('L_TV_screen', (1.19, 0.004, 0.66), (0, -0.027, 0.42), 'ap_tvscreen', parent=tv, bevel=0, ol=0)
box('L_TV_stand', (0.35, 0.18, 0.03), (0, 0, 0.015), 'ap_black', parent=tv, bevel=0.005, ol=0)
box('L_TV_neck', (0.06, 0.04, 0.08), (0, 0.0, 0.06), 'ap_black', parent=tv, bevel=0.005, ol=0)
ph('gaming_console', (4.55, MD - 0.28, 0.585), 90, parent=LV, name='L_GameConsole')
ph('boombox', (6.15, MD - 0.30, 0.585), 0, scale=0.5, parent=LV, name='L_Speaker')
# the "window" end: big window with curtains is above the console; sofa faces it
ph('sofa_03', (5.3, 1.25, 0), 180, scale=0.9, parent=LV, name='L_Sofa')
ph('modern_coffee_table_01', (5.3, 2.55, 0), 90, parent=LV, name='L_CoffeeTable')
ph('gamepad', (5.0, 2.5, 0.39), 20, scale=0.45, parent=LV, name='L_Gamepad')
for k in range(3):    # instant noodle cups
    cyl('L_Noodle%d' % k, 0.05, 0.09, (5.55 + 0.11 * k, 2.65 - 0.05 * k, 0.435), ['red', 'yellow', 'red'][k], r2=0.058, parent=LV, ol=0)
ph('ArmChair_01', (6.55, 2.6, 0), -100, parent=LV, name='L_ArmChair')
shelf('L_BookShelf', (6.83, 3.9, 0), -90, LV, w=1.0, h=1.95, d=0.32, mat='ap_wood', n=5)
ph('book_encyclopedia_set_01', (6.82, 3.75, 1.48), -90, scale=0.8, parent=LV, name='L_Books1')
ph('Ukulele_01', (6.9, 3.4, 1.35), -90, parent=LV, name='L_Ukulele')
ph('potted_plant_01', (4.05, MD - 0.45, 0), 0, parent=LV, name='L_PlantBig')
ph('potted_plant_02', (6.6, 0.45, 0), 0, parent=LV, name='L_Plant2')
ph('hanging_picture_frame_02', (6.93, 2.6, 1.75), -90, parent=LV, name='L_Picture')
ph('cardboard_box_01', (4.2, 0.45, 0), 15, parent=LV, name='L_Box')
ph('football', (3.9, 1.0, 0), 50, scale=0.7, parent=LV, name='L_Ball', pick=None)
ph('ceiling_fan', (5.3, 2.6, H - 0.02), 0, scale=0.85, parent=LV, name='L_Fan')
ph('modern_ceiling_lamp_01', (1.4, 1.4, H - 0.95), 0, parent=A, name='E_Lamp')

# =================================================================================================
# BEDROOM
# =================================================================================================
B = group('Bedroom', (0, 0, 0), 0, A)
BCX = 9.35                     # bed centre x
bed_g = group('B_Bed', (BCX, MD - 1.05, 0), 0, B)
box('B_BedFrame', (1.70, 2.10, 0.30), (0, 0, 0.18), 'ap_wood_dark', parent=bed_g, bevel=0.02, ol=0)
box('B_Mattress', (1.60, 2.00, 0.22), (0, 0, 0.44), 'ap_linen', parent=bed_g, bevel=0.05, ol=0)
box('B_Duvet', (1.66, 1.35, 0.09), (0, -0.36, 0.58), 'ap_duvet', parent=bed_g, bevel=0.04, ol=0)
box('B_DuvetFold', (1.68, 0.22, 0.10), (0, 0.28, 0.60), 'ap_duvet', parent=bed_g, bevel=0.045, ol=0)
for k, x in enumerate((-0.42, 0.42)):
    box('B_Pillow%d' % k, (0.66, 0.40, 0.16), (x, 0.76, 0.63), 'ap_linen', rot=(-12, 0, 0), parent=bed_g, bevel=0.07, ol=0)
box('B_Headboard', (1.80, 0.10, 1.05), (0, 1.06, 0.62), 'ap_velvet', parent=bed_g, bevel=0.04, ol=0)
box('B_Rug', (1.4, 2.4, 0.015), (BCX - 1.45, MD - 1.3, 0.0075), 'ap_rug_bed', parent=B, bevel=0.005, ol=0)
for k, (x, model) in enumerate(((BCX - 1.15, 'ClassicNightstand_01'), (BCX + 1.15, 'painted_wooden_nightstand'))):
    ph(model, (x, MD - 0.30, 0), 0, scale=0.95, parent=B, name='B_Nightstand%d' % k)
    lg = group('B_Lamp%d' % k, (x, MD - 0.30, 0.66), 0, B)
    cyl('B_Lamp%d_base' % k, 0.07, 0.25, (0, 0, 0.125), 'ap_brass', r2=0.03, parent=lg, ol=0)
    cyl('B_Lamp%d_shade' % k, 0.16, 0.20, (0, 0, 0.34), 'ap_shade', r2=0.11, parent=lg, ol=0)
ph('alarm_clock_01', (BCX + 1.05, MD - 0.22, 0.62), -20, parent=B, name='B_Alarm')
phone((BCX - 1.05, MD - 0.35, 0.70), 15, B, name='B_Phone')
# desk on the front wall with Finn's art stuff
DX = 10.2
desk_g = group('B_Desk', (DX, 0.38, 0), 180, B)
box('B_DeskTop', (1.4, 0.65, 0.04), (0, 0, 0.74), 'ap_wood', parent=desk_g, bevel=0.006, ol=0)
for sx in (-1, 1):
    box('B_DeskLeg%d' % sx, (0.04, 0.6, 0.72), (sx * 0.66, 0, 0.36), 'ap_black', parent=desk_g, bevel=0.004, ol=0)
ph('desk_lamp_arm_01', (DX + 0.55, 0.22, 0.76), 200, parent=B, name='B_DeskLamp')
ph('classic_laptop', (DX - 0.35, 0.30, 0.76), 170, scale=0.7, parent=B, pick='laptop', name='B_Laptop')
sketchbook((DX + 0.12, 0.42, 0.76), 175, B, name='B_Sketchbook')
markers((DX + 0.35, 0.55, 0.76), 80, B, name='B_Markers', n=5)
pencil_case((DX - 0.05, 0.62, 0.76), 10, B, name='B_PencilCase')
ph('rubber_duck_toy', (DX + 0.55, 0.62, 0.76), 160, scale=0.35, parent=B, name='B_Duck')
ph('stationery_supplies', (DX - 0.6, 0.2, 0.76), 180, scale=0.8, parent=B, name='B_Stationery')
for k in range(5):     # loose comic pages
    box('B_Page%d' % k, (0.21, 0.29, 0.002), (DX - 0.05 + 0.05 * k, 0.45 - 0.03 * k, 0.762 + 0.002 * k), 'paper', rot=(0, 0, 8 * k - 15), parent=B, bevel=0, ol=0)
chair('B_DeskChair', (DX, 0.95, 0), 180, B, mat='ap_black')
ph('drawer_cabinet', (BX0 + 0.62, MD - 0.30, 0), 0, scale=0.95, parent=B, name='B_Wardrobe')
shelf('B_Shelf', (BX1 - 0.2, 3.85, 0), -90, B, w=1.1, h=1.7, d=0.32, mat='ap_wood_dark', n=4)
ph('potted_plant_01', (BX0 + 0.45, 0.45, 0), 30, scale=0.9, parent=B, name='B_Plant')
ph('dartboard', (BX0 + 0.01, 2.6, 1.6), 90, parent=B, name='B_Dartboard')
ph('hanging_picture_frame_01', (BCX - 0.45, MD - 0.01, 1.85), 0, scale=0.7, parent=B, name='B_Art1')
ph('hanging_picture_frame_03', (BCX + 0.45, MD - 0.01, 1.8), 0, scale=0.8, parent=B, name='B_Art2')
# comic posters on the wall above the desk
for k, (x, c) in enumerate(((DX - 0.4, 'purple'), (DX + 0.35, 'orange'))):
    poster('B_Poster%d' % k, (x, 0.01, 1.65), 180, B, mat=c, art=['star', 'circle'][k], w=0.45, h=0.6)
# string lights above the bed
for k in range(25):
    t = k / 24
    p = Vector((BCX - 1.6 + 3.2 * t, MD - 0.03, 2.3 - 0.18 * math.sin(math.pi * t)))
    ball('B_Fairy%d' % k, (0.018, 0.018, 0.024), tuple(p), 'glow', parent=B, ol=0, nu=8, nv=6, shadow=False)

# =================================================================================================
# LIGHTS: day (morning sun through the windows + soft room fill) and night (moonlight + lamps)
# =================================================================================================
# the little air vent in the bedroom wall, between Rosie's room and the couch Finn sleeps on (part 2)
air_vent((MW + WALL_T / 2 - WALL_T / 2 - 0.005, 1.95, 0.62), -90, A, name='L_Vent')      # living-room side (faces -X)
air_vent((BX0 + 0.005, 1.95, 0.62), 90, A, name='B_Vent')                               # bedroom side (faces +X)

# =================================================================================================
# BUILDING CORRIDOR outside the front door (seen when the front door is open: Leo with the pizzas)
# =================================================================================================
tex_mat('ap_corr_wall', 'plastered_wall_02', size=2.5, tint='#E6D9C6')
plain_mat('ap_corr_door', '#7A4B3A', rough=0.45)
CR = group('Corridor', (0, 0, 0), 0, A)
CY0, CY1 = -1.9, -WALL_T
box('Corr_Floor', (6.0, CY1 - CY0, 0.06), (1.0, (CY0 + CY1) / 2, -0.03), 'ap_concrete', parent=CR, bevel=0, ol=0)
box('Corr_Ceiling', (6.0, CY1 - CY0, 0.08), (1.0, (CY0 + CY1) / 2, H + 0.04), 'ap_ceil', parent=CR, bevel=0, ol=0)
wall('Corr_WBack', -2.0, 4.0, CY0 - WALL_T / 2, CY0 - WALL_T / 2, H, 'ap_corr_wall', CR)
wall('Corr_WL', -2.0, -2.0, CY0, CY1, H, 'ap_corr_wall', CR)
wall('Corr_WR', 4.0, 4.0, CY0, CY1, H, 'ap_corr_wall', CR)
for nm_, x0_, x1_ in (('Corr_FrontFaceL', -2.0, 0.49), ('Corr_FrontFaceR', 1.51, 4.0)):      # corridor face of the front wall (doorway left open)
    box(nm_, (x1_ - x0_, 0.01, H), ((x0_ + x1_) / 2, CY1 - 0.005, H / 2), 'ap_corr_wall', parent=CR, bevel=0, ol=0)
box('Corr_FrontFaceTop', (1.02, 0.01, H - 2.18), (1.0, CY1 - 0.005, (H + 2.18) / 2), 'ap_corr_wall', parent=CR, bevel=0, ol=0)
box('Corr_Runner', (5.6, 0.8, 0.01), (1.0, (CY0 + CY1) / 2, 0.005), 'ap_rug_bed', parent=CR, bevel=0.003, ol=0)
nd_ = group('Corr_NeighbourDoor', (2.6, CY0 + 0.01, 0), 0, CR)
box('Corr_ND_slab', (0.92, 0.05, 2.08), (0, 0.03, 1.04), 'ap_corr_door', parent=nd_, bevel=0.008, ol=0)
box('Corr_ND_num', (0.12, 0.01, 0.08), (0, 0.06, 1.65), 'ap_brass', parent=nd_, bevel=0.002, ol=0)
ball('Corr_ND_knob', (0.03, 0.03, 0.03), (0.36, 0.07, 1.0), 'ap_brass', parent=nd_, ol=0)
box('Corr_Num4B', (0.14, 0.01, 0.09), (1.75, CY1 - 0.012, 1.85), 'ap_brass', parent=CR, bevel=0.002, ol=0)
text('Corr_Num4B_t', '4B', (1.75, CY1 - 0.02, 1.85), 0.06, mat='ap_black', rot=(90, 0, 180), parent=CR)
ph('potted_plant_02', (-1.5, CY0 + 0.4, 0), 0, scale=0.9, parent=CR, name='Corr_Plant')
ph('modern_ceiling_lamp_01', (1.0, (CY0 + CY1) / 2, H - 0.95), 0, scale=0.8, parent=CR, name='Corr_Lamp')

# =================================================================================================
# BATHROOM corner (insert shots only): x 14..16.6, y 0..2.2  - "products you can't pronounce"
# =================================================================================================
BT = group('Bathroom', (0, 0, 0), 0, A)
box('Bath_Floor', (2.6, 2.2, 0.06), (15.3, 1.1, -0.03), 'ap_tiles', parent=BT, bevel=0, ol=0)
box('Bath_Ceiling', (2.9, 2.5, 0.08), (15.3, 1.1, 2.54), 'ap_ceil', parent=BT, bevel=0, ol=0)
wall('Bath_WBack', 13.94, 16.66, 2.26, 2.26, 2.5, 'ap_tiles', BT)
wall('Bath_WL', 13.94, 13.94, 0, 2.2, 2.5, 'ap_tiles', BT)
wall('Bath_WR', 16.66, 16.66, 0, 2.2, 2.5, 'ap_tiles', BT)
wall('Bath_WFront', 13.94, 16.66, -0.06, -0.06, 2.5, 'ap_wall', BT)
box('Bath_Vanity', (1.2, 0.5, 0.82), (15.3, 1.95, 0.41), 'ap_cab', parent=BT, bevel=0.01, ol=0)
box('Bath_Top', (1.26, 0.54, 0.04), (15.3, 1.95, 0.84), 'ap_counter', parent=BT, bevel=0.004, ol=0)
cyl('Bath_Sink', 0.2, 0.02, (15.3, 1.93, 0.86), 'white', parent=BT, ol=0)
tube('Bath_Tap', [(15.3, 2.15, 0.86), (15.3, 2.15, 1.05), (15.3, 2.02, 1.05)], 0.012, 'ap_steel', parent=BT, ol=0, nu=10)
box('Bath_Mirror', (0.9, 0.02, 0.8), (15.3, 2.19, 1.55), 'glass', parent=BT, bevel=0.01, ol=0.002)
box('Bath_MirrorFrame', (0.96, 0.015, 0.86), (15.3, 2.2, 1.55), 'ap_wood', parent=BT, bevel=0.01, ol=0)
for sh, z in enumerate((1.05, 2.05)):
    box('Bath_Shelf%d' % sh, (1.1, 0.18, 0.025), (15.3, 2.13, z), 'ap_wood', parent=BT, bevel=0.004, ol=0)
cols = ['pink', 'purple', 'teal', 'yellow', 'mug_g', 'orange', 'white', 'pink', 'blue', 'mug_r']
k = 0
for sh, z in enumerate((0.86, 2.065)):
    for i in range(10 if sh == 0 else 9):
        x = 14.82 + 0.1 * i + (0.05 if sh else 0)
        if sh == 0 and 15.1 < x < 15.5:
            continue
        hgt = 0.09 + 0.07 * ((i * 7 + sh) % 4) / 3
        cyl('Bath_Bottle%d' % k, 0.028 + 0.008 * (i % 2), hgt, (x, 2.1 - 0.04 * (i % 2), z + hgt / 2), cols[(i + sh * 3) % 10], parent=BT, ol=0.0015)
        cyl('Bath_Cap%d' % k, 0.014, 0.03, (x, 2.1 - 0.04 * (i % 2), z + hgt + 0.015), ['white', 'gold', 'black'][i % 3], parent=BT, ol=0.001)
        k += 1
ph('potted_plant_04', (14.3, 2.05, 0.86), 0, scale=0.8, parent=BT, name='Bath_Plant')

# =================================================================================================
# PARKING LOT + building entrance + outside stairs (the ending): x 20..38, y 0..16, building face at y 15
# =================================================================================================
plain_mat('ap_asphalt', '#45474F', rough=0.9)
plain_mat('ap_brickwall', '#9A5544', rough=0.85)
plain_mat('ap_pave', '#A8A39C', rough=0.9)
PK = group('ParkingLot', (0, 0, 0), 0, A)
box('PK_Asphalt', (18.0, 12.0, 0.05), (29.0, 6.0, -0.025), 'ap_asphalt', parent=PK, bevel=0, ol=0)
for k in range(8):
    box('PK_Line%d' % k, (0.1, 4.8, 0.004), (21.5 + 2.6 * k, 3.4, 0.002), 'white', parent=PK, bevel=0, ol=0, shadow=False)
box('PK_Walk', (18.0, 3.0, 0.15), (29.0, 13.5, 0.075), 'ap_pave', parent=PK, bevel=0, ol=0)
box('PK_Facade', (18.0, 0.4, 9.0), (29.0, 15.2, 4.5), 'ap_brickwall', parent=PK, bevel=0, ol=0)
for fl in range(3):
    for c in range(7):
        if fl == 0 and c == 3:
            continue
        x = 21.0 + 2.6 * c
        box('PK_Win%d_%d' % (fl, c), (1.3, 0.06, 1.3), (x, 14.98, 1.6 + 2.8 * fl), 'sky_win', parent=PK, bevel=0.01, ol=0.003)
        box('PK_WinSill%d_%d' % (fl, c), (1.45, 0.14, 0.06), (x, 14.95, 0.92 + 2.8 * fl), 'ap_trim', parent=PK, bevel=0.005, ol=0.002)
box('PK_Entrance', (1.6, 0.08, 2.5), (28.8, 14.98, 1.4), 'ap_frontdoor', parent=PK, bevel=0.01, ol=0.003)
box('PK_Canopy', (2.4, 1.0, 0.1), (28.8, 14.5, 2.85), 'ap_black', parent=PK, bevel=0.01, ol=0.003)
text('PK_Sign', 'MAPLE COURT', (28.8, 14.94, 3.1), 0.22, mat='ap_trim', parent=PK)
# outside stairs coming down along the facade (right of the entrance)
for k in range(12):
    box('PK_Step%d' % k, (1.2, 0.3, 0.18), (31.2 + 0.3 * k, 14.4, 2.16 - 0.18 * k), 'ap_concrete', parent=PK, bevel=0.005, ol=0.002)
box('PK_Landing', (1.4, 1.2, 0.18), (30.4, 14.4, 2.16), 'ap_concrete', parent=PK, bevel=0.005, ol=0.002)
tube('PK_Rail', [(30.2, 13.8, 3.2), (31.1, 13.8, 3.2), (34.6, 13.8, 0.9 + 0.12)], 0.025, 'ap_black', parent=PK, ol=0.002, nu=8)
for k, (x, c) in enumerate(((22.8, 'teal'), (25.4, 'yellow'), (33.2, 'red'))):
    car((x, 3.4, 0), 90, PK, name='PK_Car%d' % k, color=c, packed=False)
car((28.0, 3.4, 0), 90, PK, name='PK_RosieCar', color='purple', packed=False)
suitcase((29.1, 6.0, 0), 20, PK, name='PK_Suitcase', color='purple')
for k, x in enumerate((21.0, 36.5)):
    tree((x, 13.3, 0.15), 40 * k, PK, name='PK_Tree%d' % k, h=4.2)
for k, x in enumerate((24.0, 34.0)):
    cyl('PK_LampPole%d' % k, 0.06, 4.5, (x, 12.0, 2.25), 'ap_black', parent=PK, ol=0.003)
    ball('PK_LampHead%d' % k, (0.25, 0.25, 0.1), (x, 12.0, 4.5), 'ap_shade', parent=PK, ol=0.003)

room('Light_Day')
day = sun(5.5, rot=(-62, 0, -20), color='#FFD2A0', name='Key')
for nm, loc, sz, e in (('Fill_Kitchen', (1.8, 2.6, H - 0.05), (2.6, 2.0), 260), ('Fill_Living', (5.3, 2.5, H - 0.05), (2.6, 2.4), 220),
                       ('Fill_Bed', (9.3, 2.5, H - 0.05), (3.0, 2.6), 240)):
    d = bpy.data.lights.new(nm, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = sz; d.energy = e
    d.color = srgb('#FFF0DC')[:3]
    o = bpy.data.objects.new(nm, d); COL.objects.link(o); o.location = loc
for k, x in enumerate((IX - 0.5, IX + 0.5)):
    point('Pendant%d' % k, (x, IY, H - 1.45), energy=25, color='#FFD9A8', radius=0.06)
point('CorrLight', (1.0, -1.0, H - 0.35), energy=90, color='#FFE2B8', radius=0.3)
point('BathLight', (15.3, 1.1, 2.3), energy=60, color='#FFF2DE', radius=0.3)
room('Light_Night')
moon = sun(0.9, rot=(-60, 0, -30), color='#9DB2FF', name='Moon')
for k, x in enumerate((BCX - 1.15, BCX + 1.15)):
    point('NightLamp%d' % k, (x, MD - 0.30, 1.0), energy=140, color='#FFB66B', radius=0.12)
point('NightFairy', (BCX, MD - 0.25, 2.2), energy=60, color='#FFC98A', radius=0.8)
for nm, loc in (('NightFillBed', (BCX, 2.5, H - 0.05)), ('NightFillMain', (3.5, 2.5, H - 0.05))):
    d = bpy.data.lights.new(nm, 'AREA'); d.size = 2.5; d.energy = 45; d.color = srgb('#8FA2E8')[:3]
    o = bpy.data.objects.new(nm, d); COL.objects.link(o); o.location = loc
point('CorrLightN', (1.0, -1.0, H - 0.35), energy=90, color='#FFE2B8', radius=0.3)
point('BathLightN', (15.3, 1.1, 2.3), energy=60, color='#FFF2DE', radius=0.3)
point('NightTV', (5.3, MD - 0.8, 1.0), energy=30, color='#8FB8FF', radius=0.4)
bpy.data.collections['Light_Night'].hide_render = True
bpy.data.collections['Light_Night'].hide_viewport = True

# =================================================================================================
# MARKS + CAMERAS
# =================================================================================================
room('Marks')
mark('Kit_Island_Front', (IX - 0.25, IY - 0.62, 0), 0)          # Rosie at the island, eating cereal (faces -Y)
mark('Kit_CounterSit', (1.25, MD - 0.36, CT), 0)                 # sitting on the counter (needs sit pose)
mark('Kit_Hallway', (1.0, 1.0, 0), 180)                          # Finn coming in from the bedroom side
mark('Kit_FacingIsland', (IX - 0.25, IY - 1.45, 0), 180)         # Finn facing Rosie across the island
mark('Kit_TopShelf', (2.95, MD - 0.75, 0), 180)                  # reaching for the mugs (faces the shelf)
mark('Kit_BehindTopShelf', (2.95, MD - 1.05, 0), 180)
mark('Liv_Sofa_L', (4.75, 1.3, 0.45), 180)
mark('Liv_Sofa_R', (5.85, 1.3, 0.45), 180)
mark('Liv_Center', (5.3, 3.4, 0), 0)
mark('Front_Door_In', (1.0, 0.75, 0), 0)
mark('Bed_Door', (MW + 0.6, 1.05, 0), -90)
mark('Bed_Desk', (DX, 0.95, 0), 180)
mark('Bed_SitEdge', (BCX, MD - 2.15, 0.5), 0)
mark('Bed_LieLeft', (BCX - 0.45, MD - 1.0, 0.55), 0)
mark('Bed_LieRight', (BCX + 0.45, MD - 1.0, 0.55), 0)
mark('Bed_Foot', (BCX, MD - 2.6, 0), 0)
mark('PK_RosieCar', (29.4, 5.6, 0), 0)
mark('PK_StairsBottom', (34.8, 13.4, 0.15), 0)
room('Cameras')
cam('CAM_Kitchen_Wide', (4.6, 0.6, 1.55), (1.6, 3.6, 1.0), 24)
cam('CAM_Kitchen_Island', (IX - 0.1, IY - 2.2, 1.35), (IX - 0.25, IY - 0.6, 1.2), 35)
cam('CAM_Living_Wide', (3.6, 0.5, 1.6), (5.6, 3.8, 0.8), 24)
cam('CAM_Bedroom_Wide', (BX0 + 0.5, 0.4, 1.7), (BCX + 0.3, MD - 1.2, 0.6), 22)
cam('CAM_Bedroom_Bed', (BCX, MD - 3.3, 1.5), (BCX, MD - 1.0, 0.6), 30)

# =================================================================================================
# look: HDRI city view through the windows, cinematic renderer
# =================================================================================================
def hdri_world(name, cam_strength=1.0, light_strength=0.25, rot=0.0):
    w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World')
    scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputWorld')
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
    L(tc.outputs['Generated'], mp.inputs['Vector'])
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(os.path.join(PH, 'hdris', name + '.hdr'))
    L(mp.outputs['Vector'], env.inputs['Vector'])
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'FLOAT'
    mx.inputs[2].default_value = light_strength; mx.inputs[3].default_value = cam_strength
    L(lp.outputs['Is Camera Ray'], mx.inputs['Factor'])
    bg = nt.nodes.new('ShaderNodeBackground')
    L(env.outputs['Color'], bg.inputs['Color']); L(mx.outputs[0], bg.inputs['Strength'])
    L(bg.outputs[0], out.inputs['Surface'])

hdri_world('sunset_jhbcentral', cam_strength=0.9, light_strength=0.18, rot=40)
render_settings(0.55, samples=32)
scene.view_layers[0].use_pass_mist = True
scene.world.mist_settings.start = 3.0; scene.world.mist_settings.depth = 40.0
compositor(bloom=0.5, vignette=0.32, warm=0.05, haze=0.06, haze_col='#FFD9B8')
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.fps = 24
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
