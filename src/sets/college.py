"""
College (Finn and Rosie's college): the campus café / commons and a classroom hallway, built in the apartment's
reference-quality style (Poly Haven textures + models, closed rooms, HDRI view through the windows, day / night lights).
  Commons   x 0..12,  y 0..8   (H 3.4)  food counter on the left wall, doors + notice board + vending machine on
            the right wall, three big windows on the back wall. Long tables in rows at y = 2.7 / 4.85 / 6.9.
            Finn's table: front row centre (6.0, 2.7). The seat behind Finn (back to back) is Caf_BehindSeat.
  Hallway   x 16..27, y 0..3.6 (H 3.2)  classroom doors B204 / B206 + lockers on the back wall, windows on the front wall.
Collections: College (geometry), Light_Day, Light_Night, Marks, Cameras
Build:  blender -b --factory-startup -P src/sets/college.py      Output: sets/college/college.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SRC)

def use(rel):
    exec(open(os.path.join(SRC, rel)).read(), globals())

NAME = 'College'
OUT = os.path.join(ROOT, 'sets', 'college', 'college.blend')
WALL_SHADOW = True
use('lib/setkit.py')
use('lib/propkit.py')
use('lib/roomkit.py')
use('lib/assetkit.py')

# ---- materials ---------------------------------------------------------------------------------
tex_mat('co_floor', 'terrazzo_tiles', size=2.4, sat=0.8)
tex_mat('co_wall', 'painted_plaster_wall', size=2.5, tint='#F4E9DA')
tex_mat('co_tiles', 'long_white_tiles', size=0.9, tint='#E3F0E8')
tex_mat('co_wood', 'fine_grained_wood', size=1.2)
tex_mat('co_wood_dark', 'wood_table_001', size=1.2, tint='#B08B6E')
tex_mat('co_hall_floor', 'laminate_floor_02', size=2.0, sat=0.85)
tex_mat('co_hall_wall', 'plastered_wall_02', size=2.5, tint='#DCE6E4')
tex_mat('co_cork', 'rough_linen', size=0.5, tint='#C79A63')
plain_mat('co_ceil', '#F4F1EB', rough=0.9)
plain_mat('co_trim', '#F7F5F0', rough=0.5)
plain_mat('co_metal', '#2B2D33', rough=0.35, metal=0.6)
plain_mat('co_steel', '#C8CCD2', rough=0.22, metal=1.0)
plain_mat('co_teal', '#2F6F73', rough=0.45)
plain_mat('co_navy', '#26385E', rough=0.45)
plain_mat('co_locker', '#3E8C8C', rough=0.4)
plain_mat('co_door', '#E4DCCB', rough=0.45)
plain_mat('co_fridge_glow', '#DDF2FF', rough=0.2, emit=1.6)
plain_mat('co_vend_glow', '#FFE9B8', rough=0.2, emit=1.8)
plain_mat('co_menu', '#1F2A26', rough=0.7)
for k, c in (('ch_mustard', '#E2A93B'), ('ch_teal', '#3E8C8C'), ('ch_coral', '#E0735A'), ('ch_cream', '#EFE6D2')):
    plain_mat(k, c, rough=0.45)
for k, c in (('cup_w', '#F5F2EA'), ('cup_r', '#D9564A'), ('cup_g', '#6FAF84'), ('can_b', '#4C7FD1'), ('can_r', '#E2483D')):
    plain_mat(k, c, rough=0.3)
MATS['trim'] = MATS['co_trim']
H = 3.4

room('College')
CO = group('College', (0, 0, 0))

# =================================================================================================
# COMMONS (café)
# =================================================================================================
CW, CD = 12.0, 8.0
CM = group('Commons', (0, 0, 0), 0, CO)
box('C_Floor', (CW, CD, 0.06), (CW / 2, CD / 2, -0.03), 'co_floor', parent=CM, bevel=0, ol=0)
box('C_Ceiling', (CW + 0.3, CD + 0.3, 0.08), (CW / 2, CD / 2, H + 0.04), 'co_ceil', parent=CM, bevel=0, ol=0)
WINS = (2.6, 6.0, 9.4)
wall('C_WBack', -WALL_T / 2, CW + WALL_T / 2, CD + WALL_T / 2, CD + WALL_T / 2, H, 'co_wall', CM,
     [(x + WALL_T / 2, 2.3, 2.1, 0.75) for x in WINS])
wall('C_WFront', -WALL_T / 2, CW + WALL_T / 2, -WALL_T / 2, -WALL_T / 2, H, 'co_wall', CM)
wall('C_WLeft', -WALL_T / 2, -WALL_T / 2, 0, CD, H, 'co_wall', CM)
wall('C_WRight', CW + WALL_T / 2, CW + WALL_T / 2, 0, CD, H, 'co_wall', CM, [(2.2, 1.8, 2.3, 0)])
for nm, sz, loc in (('C_BaseBack', (CW, 0.02, 0.1), (CW / 2, CD - 0.01, 0.05)), ('C_BaseFront', (CW, 0.02, 0.1), (CW / 2, 0.01, 0.05)),
                    ('C_BaseLeft', (0.02, CD, 0.1), (0.01, CD / 2, 0.05)), ('C_BaseRight', (0.02, CD, 0.1), (CW - 0.01, CD / 2, 0.05))):
    box(nm, sz, loc, 'co_trim', parent=CM, bevel=0.003, ol=0)
# teal wainscot band on the front + right walls (adds colour behind the reverse shots)
box('C_BandFront', (CW, 0.015, 1.05), (CW / 2, 0.012, 0.525), 'co_teal', parent=CM, bevel=0, ol=0)
box('C_BandFrontCap', (CW, 0.04, 0.03), (CW / 2, 0.02, 1.06), 'co_wood', parent=CM, bevel=0.004, ol=0)
for k, x in enumerate(WINS):
    window('C_Win%d' % k, (x, CD - 0.01, 0.75 + 1.05), 0, CM, w=2.3, h=2.1)
for o in bpy.data.objects:
    if o.name.endswith('_glass'):
        o.data.materials.clear(); o.data.materials.append(MATS['glass'])
# college name above the windows + a pennant banner row
text('C_Name', 'HOLLOWAY COLLEGE', (6.0, CD - 0.02, 3.12), 0.2, mat='co_navy', parent=CM)
for k in range(9):
    x = 1.6 + 1.1 * k
    box('C_Pennant%d' % k, (0.32, 0.01, 0.42), (x, 0.03, 2.55), ['ch_mustard', 'co_navy', 'ch_coral'][k % 3], rot=(0, 0, 0), parent=CM,
        bevel=0, ol=0.002)
text('C_FrontSign', 'GO HAWKS!', (6.0, 0.03, 2.05), 0.22, mat='co_navy', rot=(90, 0, 180), parent=CM)
# doors (right wall) + exit sign
door('C_DoorA', (CW + WALL_T / 2, 2.2 - 0.45, 0), -90, CM, w=0.9, h=2.3, mat='co_door', knob_side=-1)
door('C_DoorB', (CW + WALL_T / 2, 2.2 + 0.45, 0), -90, CM, w=0.9, h=2.3, mat='co_door')
box('C_Exit', (0.03, 0.34, 0.14), (CW - 0.03, 2.2, 2.55), 'red', parent=CM, bevel=0.004, ol=0)
text('C_ExitT', 'EXIT', (CW - 0.05, 2.2, 2.55), 0.08, mat='white', rot=(90, 0, -90), parent=CM)

# ---- food counter (left wall) ------------------------------------------------------------------
FC = group('FoodCounter', (0, 0, 0), 0, CM)
box('C_TileWall', (0.015, 5.6, 2.2), (0.012, 3.9, 1.1), 'co_tiles', parent=FC, bevel=0, ol=0)
box('C_Counter', (0.85, 4.4, 0.92), (0.45, 3.8, 0.46), 'co_wood_dark', parent=FC, bevel=0.01, ol=0)
box('C_CounterTop', (0.95, 4.5, 0.04), (0.47, 3.8, 0.94), 'co_steel', parent=FC, bevel=0.004, ol=0)
box('C_Sneeze', (0.02, 4.2, 0.36), (0.88, 3.8, 1.18), 'glass', parent=FC, bevel=0, ol=0.002)
for k in range(6):
    box('C_Pan%d' % k, (0.5, 0.55, 0.06), (0.42, 1.95 + 0.72 * k, 0.97),
        ['orange', 'yellow', 'green', 'red', 'pancake', 'brown'][k], parent=FC, bevel=0.01, ol=0.002)
mg = group('C_Menu', (0.03, 3.8, 2.45), 90, FC)
box('C_Menu_board', (2.8, 0.04, 0.9), (0, -0.02, 0), 'co_menu', parent=mg, bevel=0.01, ol=0.004)
text('C_Menu_t', 'CAMPUS CAFE', (0, -0.045, 0.22), 0.18, mat='ch_mustard', parent=mg)
text('C_Menu_l', 'SOUP  4.50     WRAPS  6.00\nPIZZA  3.00     COFFEE  2.00', (0, -0.045, -0.15), 0.085, mat='white', parent=mg)
for k in range(5):
    box('C_TrayStack%d' % k, (0.40, 0.30, 0.02), (0.42, 6.35, 0.97 + 0.022 * k), 'orange', parent=FC, bevel=0.008, ol=0.002)
# drinks fridge (glowing) + coffee machine
box('C_Fridge', (0.7, 0.9, 2.0), (0.38, 7.35, 1.0), 'co_metal', parent=FC, bevel=0.02, ol=0)
box('C_FridgeGlass', (0.02, 0.74, 1.7), (0.74, 7.35, 1.05), 'co_fridge_glow', parent=FC, bevel=0, ol=0)
for r in range(4):
    for k in range(5):
        cyl('C_Bottle%d_%d' % (r, k), 0.03, 0.2, (0.70, 7.07 + 0.14 * k, 0.4 + 0.42 * r), ['can_b', 'can_r', 'cup_g', 'ch_mustard'][r],
            parent=FC, ol=0)
box('C_Coffee', (0.4, 0.35, 0.5), (0.42, 1.25, 1.19), 'co_metal', parent=FC, bevel=0.03, ol=0)
cyl('C_CoffeeCup', 0.04, 0.1, (0.62, 1.25, 1.0), 'cup_w', parent=FC, ol=0)

# ---- tables + chairs ---------------------------------------------------------------------------
def cafe_chair(nm, loc, rz, mat):
    """shell chair, seat 0.45 high. Backrest at local +Y (sit facing -Y)"""
    g = group(nm, loc, rz, CM)
    box(nm + '_seat', (0.44, 0.42, 0.05), (0, 0, 0.45), mat, parent=g, bevel=0.02, ol=0.003)
    box(nm + '_back', (0.44, 0.05, 0.38), (0, 0.2, 0.68), mat, rot=(-8, 0, 0), parent=g, bevel=0.02, ol=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube('%s_leg%d%d' % (nm, sx, sy), [(sx * 0.17, sy * 0.16, 0.43), (sx * 0.19, sy * 0.18, 0.0)], 0.012, 'co_metal',
                 parent=g, ol=0.0015, nu=8)
    return g

def long_table(nm, x, y, chairs=True, seed=0):
    g = group(nm, (x, y, 0), 0, CM)
    box(nm + '_top', (2.2, 0.85, 0.05), (0, 0, 0.74), 'co_wood', parent=g, bevel=0.01, ol=0.003)
    for sx in (-1, 1):
        box('%s_leg%d' % (nm, sx), (0.06, 0.7, 0.05), (sx * 0.9, 0, 0.03), 'co_metal', parent=g, bevel=0.005, ol=0.002)
        box('%s_post%d' % (nm, sx), (0.06, 0.06, 0.7), (sx * 0.9, 0, 0.38), 'co_metal', parent=g, bevel=0.005, ol=0.002)
    if chairs:
        mats = ['ch_mustard', 'ch_teal', 'ch_coral', 'ch_cream']
        for side, rz_ in ((1, 0), (-1, 180)):
            for k, dx in enumerate((-0.7, 0.0, 0.7)):
                cafe_chair('%s_chair%d%d' % (nm, side + 1, k), (x + dx, y + side * 0.62, 0), rz_,
                           mats[(k + seed + side) % 4])
    return g

ROWS = (2.7, 4.85, 6.9)
COLS = (2.4, 6.0, 9.6)
for r, y in enumerate(ROWS):
    for c, x in enumerate(COLS):
        long_table('C_Table%d%d' % (r, c), x, y, seed=r * 3 + c)
FX, FY = COLS[1], ROWS[0]           # Finn's table
# Finn's table dressing (Finn sits at x = FX - 0.7 facing -Y, Leo across)
lunch_tray((FX - 0.7, FY + 0.18, 0.765), 180, CM, name='C_FinnTray', pudding=False)
lunch_tray((FX - 0.7, FY - 0.18, 0.765), 0, CM, name='C_LeoTray', pudding=True)
for k, (dx, dy, m) in enumerate(((-0.35, 0.25, 'cup_r'), (-1.0, -0.25, 'cup_w'))):
    cyl('C_FinnCup%d' % k, 0.04, 0.12, (FX + dx, FY + dy, 0.825), m, r2=0.034, parent=CM, ol=0.002)
    cyl('C_FinnCupLid%d' % k, 0.042, 0.012, (FX + dx, FY + dy, 0.89), 'cup_w', parent=CM, ol=0.001)
ph('binder_notebook', (FX + 0.35, FY + 0.12, 0.765), 20, scale=0.8, parent=CM, name='C_FinnNotebook')
backpack((FX - 1.25, FY + 0.95, 0), 160, CM, name='C_FinnBackpack', color='navy')
# background tables: trays, laptops, notebooks, cups, bags
dress = [(0, 0, 'tray'), (0, 2, 'laptop'), (1, 0, 'cups'), (1, 2, 'tray'), (2, 0, 'laptop'), (2, 1, 'tray'), (2, 2, 'cups'),
         (0, 1, 'cups'), (1, 1, 'tray')]
for r, c, kind in dress:
    x, y = COLS[c], ROWS[r]
    nm = 'C_Dress%d%d' % (r, c)
    if kind == 'tray':
        lunch_tray((x + 0.45, y + 0.15, 0.765), 180, CM, name=nm + '_tray', pudding=(r + c) % 2 == 0)
        lunch_tray((x - 0.55, y - 0.18, 0.765), 0, CM, name=nm + '_tray2', pudding=False)
    elif kind == 'laptop':
        ph('classic_laptop', (x - 0.3, y + 0.1, 0.765), 180, scale=0.7, parent=CM, pick='laptop', name=nm + '_laptop')
        ph('office_notepads', (x + 0.4, y - 0.1, 0.765), 30, scale=0.8, parent=CM, name=nm + '_pads')
    else:
        for k in range(3):
            cyl('%s_cup%d' % (nm, k), 0.04, 0.12, (x - 0.6 + 0.55 * k, y + (0.2 if k % 2 else -0.2), 0.825), ['cup_w', 'cup_g', 'cup_r'][k],
                r2=0.034, parent=CM, ol=0.002)
    if (r + c) % 3 == 0:
        backpack((x + 1.25, y - 0.95, 0), 20 + 40 * c, CM, name=nm + '_bag', color=['blue', 'purple', 'red'][c])

# ---- right wall: notice board, vending machine, plants, bins -------------------------------------
nb = group('C_Notice', (CW - 0.02, 4.6, 1.55), -90, CM)
box('C_Notice_board', (1.8, 0.03, 1.0), (0, -0.015, 0), 'co_cork', parent=nb, bevel=0.005, ol=0.003)
box('C_Notice_frame', (1.86, 0.02, 1.06), (0, 0.0, 0), 'co_wood', parent=nb, bevel=0.005, ol=0)
for k, (x, z, c, t) in enumerate(((-0.55, 0.22, 'yellow', 'FILM\nCLUB'), (0.05, 0.18, 'pink', 'OPEN MIC\nFRIDAY'),
                                    (0.6, 0.2, 'white', 'LOST:\nGREY HOODIE'), (-0.3, -0.25, 'sky_win', 'ROOM\nFOR RENT'),
                                    (0.4, -0.22, 'ch_mustard', 'COMIC\nJAM'))):
    pg = group('C_Flyer%d' % k, (x, -0.035, z), 0, nb)
    box('C_Flyer%d_p' % k, (0.36, 0.006, 0.36), (0, 0, 0), c, rot=(0, (k - 2) * 5, 0), parent=pg, bevel=0, ol=0.0015)
    text('C_Flyer%d_t' % k, t, (0, -0.006, 0.02), 0.045, mat='ink', parent=pg)
vm = group('C_Vending', (CW - 0.45, 6.6, 0), -90, CM)
box('C_Vending_body', (0.9, 0.8, 1.9), (0, 0, 0.95), 'can_r', parent=vm, bevel=0.03, ol=0.004)
box('C_Vending_glass', (0.62, 0.02, 1.25), (-0.1, -0.41, 1.15), 'co_vend_glow', parent=vm, bevel=0, ol=0)
for r in range(5):
    for k in range(4):
        box('C_Snack%d_%d' % (r, k), (0.1, 0.02, 0.14), (-0.34 + 0.155 * k, -0.43, 0.62 + 0.24 * r),
            ['yellow', 'blue', 'green', 'orange'][(r + k) % 4], parent=vm, bevel=0.005, ol=0.001)
box('C_Vending_pad', (0.16, 0.02, 0.4), (0.33, -0.41, 1.25), 'co_metal', parent=vm, bevel=0.005, ol=0)
text('C_Vending_t', 'SNACKS', (0, -0.41, 1.83), 0.09, mat='white', parent=vm)
for nm, model, loc, rz, sc_ in (('C_PlantA', 'pachira_aquatica_01', (CW - 0.5, CD - 0.5, 0), 0, 1.0),
                                ('C_PlantB', 'calathea_orbifolia_01', (1.2, CD - 0.45, 0), 40, 1.2),
                                ('C_PlantC', 'potted_plant_01', (CW - 0.45, 0.5, 0), 0, 1.0),
                                ('C_PlantD', 'potted_plant_02', (1.3, 0.45, 0), 0, 1.0)):
    ph(model, loc, rz, scale=sc_, parent=CM, name=nm)
for k, (x, y) in enumerate(((CW - 0.4, 3.45), (CW - 0.4, 0.95))):
    ph('metal_trash_can', (x, y, 0), 90, scale=0.55, parent=CM, pick='trash', name='C_Bin%d' % k)
ph('wall_clock', (CW - 0.02, 5.9, 2.5), -90, parent=CM, name='C_Clock')
# ceiling: pendants over the tables + light strips
for r, y in enumerate(ROWS):
    for c, x in enumerate(COLS):
        ph('hanging_industrial_lamp', (x, y, H - 0.82), 0, scale=0.6, parent=CM, name='C_Pendant%d%d' % (r, c))
for k in range(2):
    box('C_Strip%d' % k, (10.0, 0.12, 0.03), (6.0, 1.3 + 4.6 * k, H - 0.02), 'glow', parent=CM, bevel=0, ol=0, shadow=False)

# =================================================================================================
# HALLWAY (outside the classrooms)
# =================================================================================================
HX0, HX1, HD, HH = 16.0, 27.0, 3.6, 3.2
HW = group('Hallway', (0, 0, 0), 0, CO)
box('H_Floor', (HX1 - HX0, HD, 0.06), ((HX0 + HX1) / 2, HD / 2, -0.03), 'co_hall_floor', parent=HW, bevel=0, ol=0)
box('H_Ceiling', (HX1 - HX0 + 0.3, HD + 0.3, 0.08), ((HX0 + HX1) / 2, HD / 2, HH + 0.04), 'co_ceil', parent=HW, bevel=0, ol=0)
DOORS = (18.4, 24.4)
wall('H_WBack', HX0 - WALL_T / 2, HX1 + WALL_T / 2, HD + WALL_T / 2, HD + WALL_T / 2, HH, 'co_hall_wall', HW,
     [(x - HX0 + WALL_T / 2, 1.0, 2.2, 0) for x in DOORS])
HWINS = (18.0, 21.4, 24.8)
wall('H_WFront', HX0 - WALL_T / 2, HX1 + WALL_T / 2, -WALL_T / 2, -WALL_T / 2, HH, 'co_hall_wall', HW,
     [(x - HX0 + WALL_T / 2, 1.9, 1.7, 0.9) for x in HWINS])
wall('H_WLeft', HX0 - WALL_T / 2, HX0 - WALL_T / 2, 0, HD, HH, 'co_hall_wall', HW)
wall('H_WRight', HX1 + WALL_T / 2, HX1 + WALL_T / 2, 0, HD, HH, 'co_hall_wall', HW)
for k, x in enumerate(HWINS):
    window('H_Win%d' % k, (x, 0.01, 0.9 + 0.85), 180, HW, w=1.9, h=1.7)
for o in bpy.data.objects:
    if o.name.startswith('H_Win') and o.name.endswith('_glass'):
        o.data.materials.clear(); o.data.materials.append(MATS['glass'])
box('H_Band', (HX1 - HX0, 0.015, 1.0), ((HX0 + HX1) / 2, HD - 0.012, 0.5), 'co_navy', parent=HW, bevel=0, ol=0)
box('H_BandCap', (HX1 - HX0, 0.04, 0.03), ((HX0 + HX1) / 2, HD - 0.02, 1.01), 'co_wood', parent=HW, bevel=0.004, ol=0)
for nm, sz, loc in (('H_BaseFront', (HX1 - HX0, 0.02, 0.1), ((HX0 + HX1) / 2, 0.01, 0.05)),):
    box(nm, sz, loc, 'co_trim', parent=HW, bevel=0.003, ol=0)
for k, x in enumerate(DOORS):
    door('H_Door%d' % k, (x, HD + WALL_T / 2, 0), 0, HW, w=1.0, h=2.2, mat='co_door')
    box('H_DoorWin%d' % k, (0.22, 0.02, 0.6), (x + 0.2, HD - 0.005, 1.55), 'glass', parent=HW, bevel=0, ol=0.002)
    box('H_Sign%d' % k, (0.36, 0.02, 0.16), (x + 0.85, HD - 0.01, 1.75), 'co_navy', parent=HW, bevel=0.004, ol=0.001)
    text('H_SignT%d' % k, ['B204', 'B206'][k], (x + 0.85, HD - 0.025, 1.75), 0.07, mat='white', parent=HW)
# lockers between the doors
for k in range(9):
    x = 19.7 + 0.42 * k
    lg = group('H_Locker%d' % k, (x, HD - 0.24, 0), 0, HW)
    box('H_Locker%d_b' % k, (0.40, 0.42, 1.45), (0, 0, 0.8), 'co_locker', parent=lg, bevel=0.006, ol=0.003)
    for j in range(4):
        box('H_Locker%d_v%d' % (k, j), (0.22, 0.006, 0.012), (0, -0.214, 1.42 - 0.035 * j), 'co_metal', parent=lg, bevel=0, ol=0)
    box('H_Locker%d_h' % k, (0.03, 0.03, 0.1), (0.13, -0.225, 0.86), 'co_steel', parent=lg, bevel=0.005, ol=0.001)
box('H_LockerBase', (9 * 0.42, 0.42, 0.08), (19.7 + 0.42 * 4, HD - 0.24, 0.04), 'co_metal', parent=HW, bevel=0.004, ol=0.002)
# notice board + posters + water fountain + bench + plant
nb2 = group('H_Notice', (22.0, HD - 0.02, 2.35), 0, HW)
box('H_Notice_board', (1.6, 0.03, 0.7), (0, -0.015, 0), 'co_cork', parent=nb2, bevel=0.005, ol=0.003)
for k, (x, z, c, t) in enumerate(((-0.5, 0.05, 'yellow', 'EXAM\nWEEK'), (0.0, 0.0, 'pink', 'PARTY\nSAT 9PM'), (0.5, 0.05, 'white', 'STUDY\nGROUP'))):
    pg = group('H_Flyer%d' % k, (x, -0.035, z), 0, nb2)
    box('H_Flyer%d_p' % k, (0.34, 0.006, 0.42), (0, 0, 0), c, rot=(0, (k - 1) * 6, 0), parent=pg, bevel=0, ol=0.0015)
    text('H_Flyer%d_t' % k, t, (0, -0.006, 0.02), 0.05, mat='ink', parent=pg)
fg = group('H_Fountain', (26.2, HD - 0.2, 0), 0, HW)
box('H_Fountain_body', (0.45, 0.3, 0.85), (0, 0, 0.55), 'co_steel', parent=fg, bevel=0.03, ol=0.002)
box('H_Fountain_bowl', (0.42, 0.34, 0.06), (0, -0.04, 0.95), 'co_steel', parent=fg, bevel=0.02, ol=0.002)
bg = group('H_Bench', (21.4, 0.45, 0), 0, HW)
box('H_Bench_seat', (1.6, 0.4, 0.05), (0, 0, 0.45), 'co_wood', parent=bg, bevel=0.01, ol=0.003)
for sx in (-1, 1):
    box('H_Bench_leg%d' % sx, (0.05, 0.36, 0.43), (sx * 0.7, 0, 0.215), 'co_metal', parent=bg, bevel=0.004, ol=0.002)
ph('potted_plant_02', (HX0 + 0.45, HD - 0.45, 0), 0, parent=HW, name='H_Plant')
ph('metal_trash_can', (26.5, 0.4, 0), 0, scale=0.55, parent=HW, pick='trash', name='H_Bin')
for k in range(3):
    box('H_Light%d' % k, (1.6, 0.3, 0.03), (17.8 + 3.6 * k, HD / 2, HH - 0.02), 'glow', parent=HW, bevel=0, ol=0, shadow=False)
backpack((24.95, HD - 0.4, 0), 30, HW, name='H_Backpack', color='purple')

# =================================================================================================
# PARTY (a friend's big loft living room, night): x 30..42, y 0..9
# =================================================================================================
tex_mat('co_party_floor', 'oak_wood_planks', size=2.0, sat=0.85)
tex_mat('co_party_wall', 'painted_plaster_wall', size=2.5, tint='#3B3550')
plain_mat('co_sofa', '#6B4E8C', rough=0.8)
plain_mat('co_neon_pink', '#FF5FA8', rough=0.3, emit=4.0)
plain_mat('co_neon_blue', '#5FC8FF', rough=0.3, emit=4.0)
plain_mat('co_bulb', '#FFE3A0', rough=0.3, emit=5.0)
PX0, PX1, PD, PRH = 30.0, 42.0, 9.0, 3.6
PT = group('Party', (0, 0, 0), 0, CO)
box('P_Floor', (PX1 - PX0, PD, 0.06), ((PX0 + PX1) / 2, PD / 2, -0.03), 'co_party_floor', parent=PT, bevel=0, ol=0)
box('P_Ceiling', (PX1 - PX0 + 0.3, PD + 0.3, 0.08), ((PX0 + PX1) / 2, PD / 2, PRH + 0.04), 'co_ceil', parent=PT, bevel=0, ol=0)
wall('P_WBack', PX0 - WALL_T / 2, PX1 + WALL_T / 2, PD + WALL_T / 2, PD + WALL_T / 2, PRH, 'co_party_wall', PT,
     [(3.0 + WALL_T / 2, 2.0, 2.0, 0.8), (9.0 + WALL_T / 2, 2.0, 2.0, 0.8)])
wall('P_WFront', PX0 - WALL_T / 2, PX1 + WALL_T / 2, -WALL_T / 2, -WALL_T / 2, PRH, 'co_party_wall', PT, [(2.0 + WALL_T / 2, 1.0, 2.2, 0)])
wall('P_WLeft', PX0 - WALL_T / 2, PX0 - WALL_T / 2, 0, PD, PRH, 'co_party_wall', PT)
wall('P_WRight', PX1 + WALL_T / 2, PX1 + WALL_T / 2, 0, PD, PRH, 'co_party_wall', PT)
for k, x in enumerate((PX0 + 3.0, PX0 + 9.0)):
    window('P_Win%d' % k, (x, PD - 0.01, 0.8 + 1.0), 0, PT, w=2.0, h=2.0, night=True)
door('P_Door', (PX0 + 2.0, -WALL_T / 2, 0), 180, PT, w=1.0, h=2.2, mat='co_door', swing=-70)
# string lights zig-zagging across the ceiling
for r in range(4):
    y = 1.5 + 2.0 * r
    pts = [(PX0 + 0.3 + 11.4 * k / 24, y + 0.25 * math.sin(k * 1.3), PRH - 0.25 - 0.18 * abs(math.sin(k * math.pi / 6))) for k in range(25)]
    tube('P_Wire%d' % r, pts, 0.004, 'black', parent=PT, ol=0, nu=6, shadow=False)
    for k in range(0, 25, 2):
        ball('P_Bulb%d_%d' % (r, k), (0.03, 0.03, 0.04), (pts[k][0], pts[k][1], pts[k][2] - 0.04), 'co_bulb', parent=PT, ol=0, shadow=False)
# neon sign + banner
text('P_Neon', 'GOOD VIBES', (36.0, PD - 0.04, 2.95), 0.32, mat='co_neon_pink', parent=PT)
for k in range(11):
    x = PX0 + 1.0 + 1.0 * k
    box('P_Flag%d' % k, (0.3, 0.01, 0.38), (x, 0.06, 2.9), ['pink', 'yellow', 'teal', 'purple'][k % 4], rot=(0, 0, 0), parent=PT, bevel=0, ol=0.002)
# DJ table + speakers
box('P_DJ', (1.6, 0.7, 0.95), (39.6, PD - 1.0, 0.475), 'co_metal', parent=PT, bevel=0.02, ol=0)
box('P_DJTop', (1.7, 0.75, 0.04), (39.6, PD - 1.0, 0.97), 'black', parent=PT, bevel=0.005, ol=0)
for sx in (-1, 1):
    cyl('P_Deck%d' % sx, 0.15, 0.03, (39.6 + sx * 0.45, PD - 1.0, 1.0), 'dgrey', parent=PT, ol=0.002)
    box('P_Speaker%d' % sx, (0.5, 0.45, 1.2), (39.6 + sx * 1.3, PD - 0.9, 0.6), 'black', parent=PT, bevel=0.02, ol=0.003)
    for j, (zz, rr) in enumerate(((0.35, 0.16), (0.85, 0.09))):
        cyl('P_Cone%d_%d' % (sx, j), rr, 0.02, (39.6 + sx * 1.3, PD - 1.13, zz), 'dgrey', rot=(90, 0, 0), parent=PT, ol=0.002)
box('P_DJLight', (1.6, 0.02, 0.06), (39.6, PD - 1.36, 0.85), 'co_neon_blue', parent=PT, bevel=0, ol=0)
# sofas + coffee table (left), snack table with red cups (right front)
for k, (x, y, rz_) in enumerate(((31.6, 6.6, 90), (33.2, 8.3, 180))):
    sg = group('P_Sofa%d' % k, (x, y, 0), rz_, PT)
    box('P_Sofa%d_base' % k, (2.0, 0.85, 0.42), (0, 0, 0.21), 'co_sofa', parent=sg, bevel=0.05, ol=0.004)
    box('P_Sofa%d_back' % k, (2.0, 0.22, 0.45), (0, 0.32, 0.62), 'co_sofa', parent=sg, bevel=0.06, ol=0.004)
    for sx in (-1, 1):
        box('P_Sofa%d_arm%d' % (k, sx), (0.2, 0.85, 0.6), (sx * 0.95, 0, 0.3), 'co_sofa', parent=sg, bevel=0.06, ol=0.004)
box('P_Coffee', (1.0, 0.6, 0.4), (33.0, 6.6, 0.2), 'co_wood_dark', parent=PT, bevel=0.01, ol=0.003)
box('P_Snacks', (2.2, 0.8, 0.76), (39.8, 1.4, 0.38), 'co_wood', parent=PT, bevel=0.01, ol=0.003)
for k in range(9):
    red_cup((39.0 + 0.2 * (k % 5), 1.25 + 0.25 * (k // 5), 0.76), 0, PT, name='P_Cup%d' % k)
for k in range(3):
    box('P_Chips%d' % k, (0.3, 0.2, 0.08), (40.3 + 0.0, 1.2 + 0.25 * k, 0.8), ['yellow', 'orange', 'red'][k], parent=PT, bevel=0.02, ol=0.002)
pizza_box((40.4, 1.6, 0.76), 15, PT, name='P_Pizza')
# balloons
for k in range(10):
    x = PX0 + 0.6 + 1.15 * k
    y = PD - 0.5 if k % 2 else 0.5
    ball('P_Balloon%d' % k, (0.16, 0.16, 0.2), (x, y, 2.9 - 0.15 * (k % 3)), ['pink', 'teal', 'yellow', 'purple'][k % 4], parent=PT, ol=0.003)
    tube('P_String%d' % k, [(x, y, 2.7 - 0.15 * (k % 3)), (x, y, 1.6)], 0.002, 'white', parent=PT, ol=0, nu=4, shadow=False)
ph('potted_plant_01', (PX1 - 0.5, 3.5, 0), 0, parent=PT, name='P_Plant')
ph('pachira_aquatica_01', (PX0 + 0.5, 0.6, 0), 0, parent=PT, name='P_Plant2')

# =================================================================================================
# CLASSROOM (B204 art room, day): x 46..54, y 0..7
# =================================================================================================
plain_mat('co_board', '#F6F7F4', rough=0.3)
KX0, KX1, KD, KH = 46.0, 54.0, 7.0, 3.2
KR = group('Classroom', (0, 0, 0), 0, CO)
box('K_Floor', (KX1 - KX0, KD, 0.06), ((KX0 + KX1) / 2, KD / 2, -0.03), 'co_hall_floor', parent=KR, bevel=0, ol=0)
box('K_Ceiling', (KX1 - KX0 + 0.3, KD + 0.3, 0.08), ((KX0 + KX1) / 2, KD / 2, KH + 0.04), 'co_ceil', parent=KR, bevel=0, ol=0)
wall('K_WBack', KX0 - WALL_T / 2, KX1 + WALL_T / 2, KD + WALL_T / 2, KD + WALL_T / 2, KH, 'co_wall', KR)
wall('K_WFront', KX0 - WALL_T / 2, KX1 + WALL_T / 2, -WALL_T / 2, -WALL_T / 2, KH, 'co_wall', KR)
wall('K_WLeft', KX0 - WALL_T / 2, KX0 - WALL_T / 2, 0, KD, KH, 'co_wall', KR, [(1.8, 1.8, 1.7, 0.9), (4.6, 1.8, 1.7, 0.9)])
wall('K_WRight', KX1 + WALL_T / 2, KX1 + WALL_T / 2, 0, KD, KH, 'co_wall', KR)
for k, y in enumerate((1.8, 4.6)):
    window('K_Win%d' % k, (KX0 + 0.01, y, 0.9 + 0.85), -90, KR, w=1.8, h=1.7)
for o in bpy.data.objects:
    if o.name.startswith('K_Win') and o.name.endswith('_glass'):
        o.data.materials.clear(); o.data.materials.append(MATS['glass'])
box('K_Board', (3.6, 0.03, 1.2), (50.0, KD - 0.03, 1.6), 'co_board', parent=KR, bevel=0.01, ol=0.003)
box('K_BoardFrame', (3.7, 0.02, 1.3), (50.0, KD - 0.015, 1.6), 'co_metal', parent=KR, bevel=0.005, ol=0)
text('K_BoardT', 'ART 204 - FIGURE DRAWING', (50.0, KD - 0.05, 2.0), 0.12, mat='co_navy', parent=KR)
text('K_BoardT2', 'due friday: 10 gesture sketches', (50.0, KD - 0.05, 1.6), 0.08, mat='red', parent=KR)
for r in range(3):
    for c in range(3):
        x, y = 47.6 + 2.4 * c, 1.6 + 1.6 * r
        dg = group('K_Desk%d%d' % (r, c), (x, y, 0), 0, KR)
        box('K_Desk%d%d_top' % (r, c), (1.3, 0.6, 0.04), (0, 0, 0.74), 'co_wood', parent=dg, bevel=0.006, ol=0.002)
        for sx in (-1, 1):
            box('K_Desk%d%d_leg%d' % (r, c, sx), (0.04, 0.5, 0.72), (sx * 0.6, 0, 0.36), 'co_metal', parent=dg, bevel=0.004, ol=0)
        for j, dx in enumerate((-0.32, 0.32)):
            cafe_chair('K_Chair%d%d%d' % (r, c, j), (x + dx, y - 0.55, 0), 180, ['ch_teal', 'ch_mustard', 'ch_coral'][(r + c + j) % 3])
        ph('office_notepads', (x + 0.3, y + 0.05, 0.76), 20 * c, scale=0.7, parent=KR, name='K_Pads%d%d' % (r, c))
for k in range(3):
    box('K_Light%d' % k, (1.6, 0.3, 0.03), (47.5 + 2.5 * k, KD / 2, KH - 0.02), 'glow', parent=KR, bevel=0, ol=0, shadow=False)
ph('wall_clock', (KX1 - 0.02, 4.0, 2.4), -90, parent=KR, name='K_Clock')

# =================================================================================================
# NIGHT STREET (the walk home): x 60..78, sidewalk along y 2..4, road y -2..2, buildings at y 7
# =================================================================================================
plain_mat('co_asphalt', '#3A3C44', rough=0.9)
plain_mat('co_pave', '#8E8A86', rough=0.9)
plain_mat('co_brick', '#7E4A3A', rough=0.85)
plain_mat('co_win_lit', '#FFD9A0', rough=0.4, emit=2.5)
plain_mat('co_grass_n', '#3E6B45', rough=0.9)
ST = group('Street', (0, 0, 0), 0, CO)
box('ST_Road', (22.0, 6.0, 0.05), (69.0, -1.0, -0.025), 'co_asphalt', parent=ST, bevel=0, ol=0)
for k in range(10):
    box('ST_Line%d' % k, (1.0, 0.1, 0.004), (60.5 + 2.0 * k, -1.0, 0.002), 'white', parent=ST, bevel=0, ol=0, shadow=False)
box('ST_Curb', (22.0, 0.25, 0.14), (69.0, 2.1, 0.07), 'co_pave', parent=ST, bevel=0.01, ol=0.003)
box('ST_Walk', (22.0, 2.6, 0.12), (69.0, 3.5, 0.06), 'co_pave', parent=ST, bevel=0, ol=0)
for k in range(22):
    box('ST_Joint%d' % k, (0.02, 2.6, 0.004), (58.5 + 1.0 * k, 3.5, 0.122), 'dgrey', parent=ST, bevel=0, ol=0, shadow=False)
box('ST_Grass', (22.0, 2.4, 0.1), (69.0, 6.0, 0.05), 'co_grass_n', parent=ST, bevel=0, ol=0)
for k, x in enumerate((60.0, 66.0, 72.0, 78.0)):
    bw = 5.0
    box('ST_Bldg%d' % k, (bw, 2.0, 6.0 + 1.5 * (k % 2)), (x, 8.2, 3.0 + 0.75 * (k % 2)), 'co_brick', parent=ST, bevel=0.02, ol=0.004)
    for r in range(2 + k % 2):
        for c in range(3):
            lit = (r + c + k) % 3 != 0
            box('ST_W%d_%d_%d' % (k, r, c), (0.9, 0.05, 1.0), (x - 1.5 + 1.5 * c, 7.18, 1.6 + 2.0 * r), 'co_win_lit' if lit else 'night_win', parent=ST, bevel=0.01, ol=0.002)
for k, x in enumerate((62.0, 68.0, 74.0)):
    lg = group('ST_Lamp%d' % k, (x, 2.5, 0.12), 0, ST)
    cyl('ST_Lamp%d_pole' % k, 0.05, 3.6, (0, 0, 1.8), 'co_metal', parent=lg, ol=0.003)
    box('ST_Lamp%d_arm' % k, (0.08, 0.6, 0.06), (0, -0.3, 3.55), 'co_metal', parent=lg, bevel=0.01, ol=0.002)
    ball('ST_Lamp%d_bulb' % k, (0.18, 0.18, 0.1), (0, -0.6, 3.48), 'co_bulb', parent=lg, ol=0.003, shadow=False)
for k, x in enumerate((64.5, 70.5, 76.5)):
    tree((x, 5.6, 0.1), 30 * k, ST, name='ST_Tree%d' % k, h=3.6)
car((65.0, 0.9, 0.0), 0, ST, name='ST_Car', color='red', packed=False)
box('ST_Bench', (1.4, 0.4, 0.06), (70.0, 4.4, 0.55), 'co_wood', parent=ST, bevel=0.01, ol=0.003)

# =================================================================================================
# LIGHTS
# =================================================================================================
room('Light_Day')
day = sun(5.0, rot=(-58, 0, -25), color='#FFE0B8', name='Key')
for nm, loc, sz, e in (('Fill_CommonsA', (3.5, 4.0, H - 0.05), (5.0, 6.0), 520), ('Fill_CommonsB', (8.5, 4.0, H - 0.05), (5.0, 6.0), 520),
                       ('Fill_Hall', (21.5, 1.8, HH - 0.05), (9.0, 2.6), 520), ('Fill_HallWin', (21.5, 0.6, 1.8), (9.0, 1.6), 120)):
    d = bpy.data.lights.new(nm, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = sz; d.energy = e
    d.color = srgb('#FFF3E2')[:3]
    o = bpy.data.objects.new(nm, d); COL.objects.link(o); o.location = loc
    if nm == 'Fill_HallWin':
        o.rotation_euler = (math.radians(-90), 0, 0)
for r, y in enumerate(ROWS):
    for c, x in enumerate(COLS):
        point('Pendant%d%d' % (r, c), (x, y, H - 1.45), energy=18, color='#FFD9A8', radius=0.06)
d = bpy.data.lights.new('Fill_Class', 'AREA'); d.size = 6.0; d.energy = 520; d.color = srgb('#FFF3E2')[:3]
o = bpy.data.objects.new('Fill_Class', d); COL.objects.link(o); o.location = (50.0, 3.5, 3.15)
room('Light_Night')
moon = sun(0.6, rot=(-60, 0, -30), color='#9DB2FF', name='Moon')
for nm, loc in (('NightFillC', (6.0, 4.0, H - 0.05)), ('NightFillH', (21.5, 1.8, HH - 0.05))):
    d = bpy.data.lights.new(nm, 'AREA'); d.size = 4.0; d.energy = 160; d.color = srgb('#FFE2BC')[:3]
    o = bpy.data.objects.new(nm, d); COL.objects.link(o); o.location = loc
for k, (x, y, c) in enumerate(((32.5, 4.5, '#FF6FB5'), (36.0, 5.5, '#7A8CFF'), (39.5, 6.5, '#5FD0FF'), (35.0, 2.0, '#FFB46A'))):
    point('PartyLight%d' % k, (x, y, PRH - 0.6), energy=220, color=c, radius=0.4)
d = bpy.data.lights.new('PartyFill', 'AREA'); d.size = 6.0; d.energy = 260; d.color = srgb('#B9A2FF')[:3]
o = bpy.data.objects.new('PartyFill', d); COL.objects.link(o); o.location = (36.0, 4.5, PRH - 0.05)
for k, x in enumerate((62.0, 68.0, 74.0)):
    point('StreetLamp%d' % k, (x, 1.9, 3.4), energy=420, color='#FFC27A', radius=0.25)
d = bpy.data.lights.new('StreetFill', 'AREA'); d.size = 14.0; d.energy = 300; d.color = srgb('#7F95D8')[:3]
o = bpy.data.objects.new('StreetFill', d); COL.objects.link(o); o.location = (69.0, 3.0, 6.0)
bpy.data.collections['Light_Night'].hide_render = True
bpy.data.collections['Light_Night'].hide_viewport = True

# =================================================================================================
# MARKS + CAMERAS
# =================================================================================================
room('Marks')
mark('Caf_FinnSeat', (FX - 0.7, FY + 0.62, 0.45), 0)          # Finn: facing -Y (the camera side)
mark('Caf_LeoSeat', (FX - 0.7, FY - 0.62, 0.45), 180)         # Leo across from Finn, facing +Y
mark('Caf_BehindSeat', (FX - 0.7, ROWS[1] - 0.62, 0.45), 180)  # back to back with Finn (the headphones guy)
mark('Caf_SideSeat', (FX + 0.0, FY + 0.62, 0.45), 0)          # next to Finn
mark('Caf_RosieStop', (FX + 1.4, FY + 0.05, 0), -90)          # standing at the table end, facing Finn's side
mark('Caf_AisleL', (1.6, 1.35, 0), -90)                        # front aisle, walking -> +X
mark('Caf_AisleR', (10.8, 1.35, 0), 90)
mark('Caf_Door', (CW - 0.7, 2.2, 0), 90)
mark('Hall_ClassDoor', (DOORS[0], HD - 0.6, 0), 0)             # coming out of B204
mark('Hall_Finn', (20.6, 1.9, 0), -90)
mark('Hall_Jace', (21.4, 1.9, 0), 90)
mark('Party_Door', (32.0, 0.8, 0), 180)
mark('Party_Dance', (36.0, 4.5, 0), 0)
mark('Class_FinnSeat', (50.0 - 0.32, 1.6 - 0.55, 0.45), 180)
mark('Street_Walk', (62.0, 3.3, 0.12), -90)
room('Cameras')
cam('CAM_Party_Wide', (41.4, 0.6, 2.3), (35.0, 6.0, 0.9), 22)
cam('CAM_Class_Wide', (53.4, 0.6, 2.2), (48.0, 5.0, 0.9), 22)
cam('CAM_Street_Wide', (73.0, 0.2, 1.6), (66.0, 3.5, 1.0), 26)
cam('CAM_Caf_Wide', (11.2, 0.6, 2.3), (5.0, 5.0, 0.9), 22)
cam('CAM_Caf_Table', (FX + 1.9, 0.9, 1.3), (FX - 0.7, FY, 1.0), 30)
cam('CAM_Caf_Reverse', (FX - 0.4, CD - 1.6, 1.6), (FX - 0.7, FY, 1.0), 28)
cam('CAM_Hall_Wide', (26.4, 0.5, 1.75), (20.0, 2.6, 1.0), 22)
cam('CAM_Hall_Doors', (21.0, 0.7, 1.5), (18.6, 3.4, 1.2), 28)

# =================================================================================================
# look: HDRI view through the windows, cinematic renderer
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

hdri_world('kiara_3_morning', cam_strength=0.9, light_strength=0.2, rot=0)
render_settings(0.55, samples=32)
scene.view_layers[0].use_pass_mist = True
scene.world.mist_settings.start = 3.0; scene.world.mist_settings.depth = 40.0
compositor(bloom=0.5, vignette=0.32, warm=0.05, haze=0.05, haze_col='#FFE2C4')
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.fps = 24
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
