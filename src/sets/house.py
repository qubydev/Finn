"""
Finn's house (interior). One collection per room, rooms side by side (they are separate stages):
  Kitchen        (0, 0)    counter Ivy sits on, breakfast table, fridge, stove, sink
  LivingRoom     (10, 0)   couch, coffee table with the board game, candles, storm window
  Entry          (20, 0)   front door (opens onto a porch), THE staircase, coat rack
  Bedrooms       (0, 10)   Finn's room | shared wall with THE AIR VENT | guest room (Finn's studio)
  Hallway        (0, 20)   upstairs hall: Finn's door, bathroom door (+ bathroom behind it), guest door
Build:  blender -b --factory-startup -P src/sets/house.py      Output: sets/house/house.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SRC)

def use(rel):
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME = 'House'
OUT = os.path.join(ROOT, 'sets', 'house', 'house.blend')
SET_LOOK = 'day_in'
use('lib/setkit.py')
use('lib/propkit.py')
use('lib/roomkit.py')
H = 2.6   # wall height

def bo(w, x):
    """back-wall opening offset for an opening centred at room x"""
    return x + w / 2 + WALL_T / 2

# =============================================================================================
# KITCHEN
# =============================================================================================
room('Kitchen')
K = group('Kitchen', (0, 0, 0))
W, D = 5.0, 3.6
shell('K', W, D, H, 'wall_yel', 'tile', K, back_openings=[(bo(W, -0.7), 1.0, 1.0, 1.15)],
      left_openings=[(1.6, 0.9, 2.0, 0.0)])
door('K_DoorLeft', (-W / 2 - WALL_T / 2, 1.6, 0), 90, K)
# counter run along the back wall
cx0, cx1 = -2.45, 1.0
cw = cx1 - cx0
box('K_Cabinets', (cw, 0.6, 0.80), ((cx0 + cx1) / 2, D - 0.30, 0.42), 'wood_lt', parent=K, bevel=0.01, ol=0.005)
box('K_Kick', (cw, 0.55, 0.06), ((cx0 + cx1) / 2, D - 0.28, 0.03), 'wood_dk', parent=K, bevel=0, ol=0.003)
box('K_Countertop', (cw + 0.04, 0.66, 0.045), ((cx0 + cx1) / 2, D - 0.32, 0.845), 'offwhite', parent=K, bevel=0.008, ol=0.004)
for k in range(5):
    x = cx0 + cw * (k + 0.5) / 5
    box('K_CabDoor%d' % k, (cw / 5 - 0.05, 0.015, 0.62), (x, D - 0.61, 0.45), 'wood_lt', parent=K, bevel=0.01, ol=0.0025)
    box('K_CabHandle%d' % k, (0.12, 0.02, 0.02), (x, D - 0.625, 0.72), 'metal', parent=K, bevel=0.005, ol=0.0015)
# sink + tap under the window
box('K_Sink', (0.62, 0.40, 0.01), (-0.7, D - 0.32, 0.87), 'metal', parent=K, bevel=0.0, ol=0.002)
tube('K_Tap', [(-0.7, D - 0.08, 0.87), (-0.7, D - 0.08, 1.12), (-0.7, D - 0.25, 1.15), (-0.7, D - 0.28, 1.06)], 0.014, 'metal',
     parent=K, ol=0.002, nu=10)
window('K_Window', (-0.7, D - 0.01, 1.65), 0, K, w=1.0, h=1.0, curtains='red')
# stove
box('K_Stove', (0.76, 0.62, 0.86), (1.42, D - 0.31, 0.43), 'white', parent=K, bevel=0.01, ol=0.005)
box('K_StoveTop', (0.74, 0.60, 0.02), (1.42, D - 0.31, 0.87), 'black', parent=K, bevel=0.004, ol=0.002)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl('K_Burner%d%d' % (sx, sy), 0.09, 0.012, (1.42 + sx * 0.18, D - 0.31 + sy * 0.15, 0.885), 'dgrey', parent=K, ol=0.0015)
box('K_OvenDoor', (0.62, 0.02, 0.48), (1.42, D - 0.63, 0.40), 'dgrey', parent=K, bevel=0.01, ol=0.003)
box('K_OvenWin', (0.44, 0.01, 0.24), (1.42, D - 0.645, 0.42), 'black', parent=K, bevel=0.01, ol=0)
tube('K_OvenHandle', [(1.18, D - 0.67, 0.68), (1.66, D - 0.67, 0.68)], 0.012, 'metal', parent=K, ol=0.0015, nu=8)
# fridge
box('K_Fridge', (0.80, 0.72, 1.90), (2.07, D - 0.38, 0.95), 'white', parent=K, bevel=0.04, ol=0.006)
box('K_FridgeSplit', (0.80, 0.01, 0.02), (2.07, D - 0.745, 1.25), 'grey', parent=K, bevel=0, ol=0)
for z0, z1 in ((1.32, 1.75), (0.40, 1.15)):
    tube('K_FridgeHandle%d' % int(z0 * 10), [(1.74, D - 0.77, z0), (1.74, D - 0.77, z1)], 0.015, 'metal', parent=K, ol=0.002, nu=8)
for k, (c, x, z) in enumerate((('red', 1.95, 1.55), ('yellow', 2.2, 1.45), ('blue', 2.05, 1.0))):
    box('K_Magnet%d' % k, (0.05, 0.015, 0.05), (x, D - 0.75, z), c, parent=K, bevel=0.01, ol=0.0015)
# upper cabinets
for k, (x0, x1) in enumerate(((-2.45, -1.45), (0.05, 1.0))):
    box('K_Upper%d' % k, (x1 - x0, 0.36, 0.70), ((x0 + x1) / 2, D - 0.18, 1.85), 'wood_lt', parent=K, bevel=0.01, ol=0.005)
    for j in range(2):
        xx = x0 + (x1 - x0) * (j + 0.5) / 2
        box('K_UpperDoor%d%d' % (k, j), ((x1 - x0) / 2 - 0.04, 0.012, 0.62), (xx, D - 0.365, 1.85), 'wood_lt', parent=K, bevel=0.008, ol=0.002)
wall_clock('K_Clock', (-W / 2 + 0.01, 2.8, 1.95), -90, K, hh=6, mm=58)
# breakfast table + chairs
table_round('K_Table', (-1.0, 1.25, 0), K)
for k, a in enumerate((90, 210, 330)):
    r = 0.78
    chair('K_Chair%d' % k, (-1.0 + r * math.cos(math.radians(a)), 1.25 + r * math.sin(math.radians(a)), 0), a - 90 + 180, K)
rug('K_Mat', (0.6, 2.4), K, w=1.4, d=0.6, mat='red')
# props from the script
cereal_bowl((-1.70, D - 0.42, 0.87), 15, K, name='K_CerealBowl')
cereal_box((-2.15, D - 0.25, 0.87), 10, K, name='K_CerealBox')
mug((-1.40, D - 0.30, 0.87), -20, K, name='K_Mug')
pancake_plate((-1.0, 1.25, 0.68), 0, K, name='K_Pancakes')
fork((-0.78, 1.10, 0.68), 30, K, name='K_Fork')
flour_bag((0.25, D - 0.35, 0.87), -10, K, name='K_FlourBag')
mixing_bowl((-0.15, D - 0.40, 0.87), 0, K, name='K_MixingBowl')
for k in range(3):
    egg((0.55 + 0.06 * k, D - 0.45, 0.87), 0, K, name='K_Egg%d' % k)
suitcase((-1.9, 0.75, 0), 20, K, name='K_Suitcase1', color='purple')
suitcase((-2.25, 1.0, 0), 35, K, name='K_Suitcase2', color='teal')
# where characters go
mark('Kitchen_CounterSit', (-1.95, D - 0.40, 0.87), 0, K)        # Ivy sits on the counter, eating cereal
mark('Kitchen_Doorway', (-2.1, 1.6, 0), -90, K)
mark('Kitchen_Floor', (0.2, 1.4, 0), 0, K)                       # flour war, lying on the floor
for k, a in enumerate((90, 210, 330)):
    mark('Kitchen_TableSeat%d' % k, (-1.0 + 0.78 * math.cos(math.radians(a)), 1.25 + 0.78 * math.sin(math.radians(a)), 0), a + 90, K)
cam('CAM_Kitchen_Wide', (0.0, -4.6, 2.0), (-0.2, 2.0, 1.0), 26, parent=K)
cam('CAM_Kitchen_Counter', (-0.9, -0.6, 1.45), (-1.9, D - 0.4, 1.3), 35, parent=K)
cam('CAM_Kitchen_Table', (0.9, -0.9, 1.5), (-1.0, 1.3, 0.85), 30, parent=K)

# =============================================================================================
# LIVING ROOM
# =============================================================================================
room('LivingRoom')
L = group('LivingRoom', (10, 0, 0))
W, D = 5.5, 4.0
shell('L', W, D, H, 'wall_grn', 'floor', L, back_openings=[(bo(W, 1.6), 1.3, 1.25, 0.85)], right_openings=[(2.0, 0.9, 2.0, 0)])
door('L_DoorRight', (W / 2 + WALL_T / 2, 2.0, 0), -90, L, swing=60)
window('L_Window', (1.6, D - 0.01, 1.475), 0, L, w=1.3, h=1.25, curtains='navy')
couch('L_Couch', (-0.6, D - 0.55, 0), 0, L, w=2.3, mat='teal', cushion='teal')
table_rect('L_CoffeeTable', (-0.6, 1.9, 0), 0, L, w=1.15, d=0.62, h=0.40)
board_game((-0.6, 1.9, 0.40), 8, L, name='L_BoardGame')
rug('L_Rug', (-0.6, 2.0), L, w=3.0, d=2.0, mat='carpet')
lamp_floor('L_FloorLamp', (-2.25, D - 0.40, 0), L)
table_rect('L_SideTable', (0.85, D - 0.40, 0), 0, L, w=0.45, d=0.45, h=0.55, mat='wood_dk')
for k in range(2):
    candle((0.78 + 0.13 * k, D - 0.40, 0.55), 0, L, name='L_Candle%d' % k, h=0.10 + 0.05 * k)
flashlight((-0.3, 1.75, 0.40), 40, L, name='L_Flashlight')
shelf('L_Shelf', (-W / 2 + 0.20, 1.2, 0), 90, L, w=1.0, h=1.9)
plant('L_Plant', (2.35, D - 0.35, 0), L)
frame_pic('L_Pic1', (-1.2, D - 0.01, 1.55), 0, L)
frame_pic('L_Pic2', (-0.2, D - 0.01, 1.65), 0, L, mat='wall_pnk', w=0.30, h=0.40)
chips_bag((-0.95, 1.95, 0.40), 20, L, name='L_ChipsBag')
mark('Living_CouchLeft', (-1.2, D - 0.62, 0.0), 0, L)
mark('Living_CouchRight', (0.0, D - 0.62, 0.0), 0, L)
mark('Living_FloorByTable', (-0.6, 1.1, 0), 0, L)                # sitting on the floor across the board
mark('Living_FloorBehindTable', (-0.6, 2.55, 0), 180, L)
cam('CAM_Living_Wide', (0.0, -4.4, 2.0), (-0.3, 2.2, 0.9), 26, parent=L)
cam('CAM_Living_Game', (0.6, 0.2, 0.75), (-0.6, 2.2, 0.55), 30, parent=L)
cam('CAM_Living_Couch', (-0.2, 0.4, 1.2), (-0.6, D - 0.6, 0.75), 32, parent=L)

# =============================================================================================
# ENTRY (front door + THE staircase)
# =============================================================================================
room('Entry')
E = group('Entry', (20, 0, 0))
W, D = 4.2, 3.2
shell('E', W, D, H, 'wall_yel', 'floor', E, back_openings=[(bo(W, -0.4), 0.95, 2.05, 0)], right=False)
door('E_FrontDoor', (-0.4, D + WALL_T / 2, 0), 0, E, w=0.95, h=2.05, mat='red', swing=0)
# porch outside the door (Jace stands here with the poster)
box('E_Porch', (2.4, 1.6, 0.06), (-0.4, D + WALL_T + 0.8, -0.03), 'concrete', parent=E, bevel=0.01, ol=0.004)
panel('E_Outside', 9.0, 5.0, (-0.4, D + 6.0, 2.0), 'sky_win', parent=E)
box('E_OutsideLawn', (9.0, 5.2, 0.04), (-0.4, D + 3.4, -0.06), 'grass', parent=E, bevel=0, ol=0)
# staircase along the right side, going up toward the back
for k in range(11):
    sh, sd = 0.21, 0.27
    box('E_Step%d' % k, (0.95, sd, sh * (k + 1)), (1.55, 0.35 + sd * k + sd / 2, sh * (k + 1) / 2), 'wood', parent=E, bevel=0.008, ol=0.004)
box('E_StairWall', (0.12, 3.2, H), (2.1, 1.6, H / 2), 'wall_yel', parent=E, bevel=0, ol=0.004, shadow=False)
tube('E_Rail', [(1.06, 0.35, 1.0), (1.06, 0.35 + 0.27 * 11, 1.0 + 0.21 * 11)], 0.025, 'wood_dk', parent=E, ol=0.003, nu=10)
for k in range(0, 11, 2):
    y = 0.35 + 0.27 * k + 0.13
    tube('E_Baluster%d' % k, [(1.06, y, 0.21 * (k + 1)), (1.06, y, 1.0 + 0.21 * k + 0.13 * 0.78)], 0.012, 'white', parent=E, ol=0.002, nu=8)
cyl('E_Newel', 0.05, 1.15, (1.06, 0.30, 0.575), 'wood_dk', parent=E, ol=0.003)
# coat rack, mat, key table
cyl('E_CoatRack', 0.025, 1.75, (-1.7, D - 0.3, 0.875), 'wood_dk', parent=E, ol=0.003)
for k in range(3):
    a = 2 * math.pi * k / 3
    tube('E_Hook%d' % k, [(-1.7, D - 0.3, 1.65), (-1.7 + 0.14 * math.cos(a), D - 0.3 + 0.14 * math.sin(a), 1.72)], 0.012, 'wood_dk', parent=E, ol=0.002, nu=8)
ball('E_Coat', (0.16, 0.10, 0.36), (-1.62, D - 0.30, 1.30), 'navy', parent=E, ol=0.004)
box('E_DoorMat', (1.0, 0.6, 0.015), (-0.4, D - 0.4, 0.0075), 'brown', parent=E, bevel=0.003, ol=0.003)
table_rect('E_KeyTable', (-1.6, 1.2, 0), 90, E, w=0.8, d=0.35, h=0.80, mat='wood_dk')
cyl('E_KeyBowl', 0.10, 0.05, (-1.6, 1.2, 0.825), 'blue', r2=0.13, parent=E, ol=0.002)
frame_pic('E_Mirror', (-W / 2 + 0.01, 1.2, 1.45), -90, E, w=0.5, h=0.65, mat='sky_win')
mark('Entry_DoorInside', (-0.4, D - 0.55, 0), 180, E)            # Ivy opening the door (facing out)
mark('Entry_Porch', (-0.4, D + 0.75, 0), 0, E)                    # Jace on the porch, facing in
mark('Entry_StairsBottom', (1.0, 0.25, 0), 0, E)
mark('Entry_Hall', (0.3, 1.2, 0), 0, E)
cam('CAM_Entry_Wide', (0.2, -3.8, 1.9), (0.0, 1.8, 1.1), 26, parent=E)
cam('CAM_Entry_Door', (0.5, 1.0, 1.45), (-0.4, D + 0.6, 1.25), 32, parent=E)       # over Ivy's shoulder to the porch
cam('CAM_Entry_Porch', (-0.4, D + 3.2, 1.5), (-0.4, D - 0.2, 1.1), 30, parent=E)   # from outside looking in (door must be open)

# =============================================================================================
# BEDROOMS: Finn's room (x < 0) | shared wall with the air vent | guest room / studio (x > 0)
# =============================================================================================
room('Bedrooms')
B = group('Bedrooms', (0, 10, 0))
RW, D = 4.2, 3.6
floor('B_FloorFinn', RW, D, 'floor', B).location.x = -RW / 2
floor('B_FloorGuest', RW, D, 'floor', B).location.x = RW / 2
rug('B_RugFinn', (-2.2, 1.5), B, w=1.6, d=1.1, mat='blue')
rug('B_RugGuest', (2.4, 1.6), B, w=1.4, mat='pink', round_=True)
wall('B_WallBackFinn', -RW - WALL_T / 2, -WALL_T / 2, D + WALL_T / 2, D + WALL_T / 2, H, 'wall_blu', B,
     [(RW - 1.5 + WALL_T / 2 - 0.0, 1.1, 1.2, 0.9)])
wall('B_WallBackGuest', WALL_T / 2, RW + WALL_T / 2, D + WALL_T / 2, D + WALL_T / 2, H, 'wall_grn', B, [(2.6, 1.1, 1.2, 0.9)])
wall('B_WallFinnLeft', -RW - WALL_T / 2, -RW - WALL_T / 2, 0, D, H, 'wall_blu', B, [(0.9, 0.86, 2.0, 0)])
wall('B_WallGuestRight', RW + WALL_T / 2, RW + WALL_T / 2, 0, D, H, 'wall_grn', B, [(0.9, 0.86, 2.0, 0)])
# the shared wall (two paint colours, one per side)
box('B_SharedWall_Finn', (WALL_T / 2, D, H), (-WALL_T / 4, D / 2, H / 2), 'wall_blu', parent=B, bevel=0, ol=0.004, shadow=False)
box('B_SharedWall_Guest', (WALL_T / 2, D, H), (WALL_T / 4, D / 2, H / 2), 'wall_grn', parent=B, bevel=0, ol=0.004, shadow=False)
door('B_FinnDoor', (-RW - WALL_T / 2, 0.9, 0), 90, B, mat='white')
door('B_GuestDoor', (RW + WALL_T / 2, 0.9, 0), -90, B, mat='white', knob_side=-1)
VY, VZ = D - 0.55, 0.62
air_vent((-WALL_T / 2 - 0.001, VY, VZ), -90, B, name='B_Vent_FinnSide')
air_vent((WALL_T / 2 + 0.001, VY, VZ), 90, B, name='B_Vent_GuestSide')
# --- Finn's room
window('B_FinnWindow', (-1.5, D - 0.01, 1.5), 0, B, w=1.1, h=1.2, curtains='navy')
bed('B_FinnBed', (-0.60, D - 1.05, 0), 0, B, w=1.0, L=2.0, blanket='teal')
box('B_FinnNightstand', (0.45, 0.40, 0.52), (-1.40, D - 0.25, 0.26), 'wood', parent=B, bevel=0.012, ol=0.004)
lamp_desk('B_FinnBedLamp', (-1.45, D - 0.25, 0.52), 30, B, mat='yellow')
phone((-1.30, D - 0.28, 0.52), 10, B, name='B_FinnPhone')
desk('B_FinnDesk', (-3.30, 2.2, 0), 90, B, w=1.3, d=0.62)
chair('B_FinnChair', (-2.75, 2.2, 0), -90, B, mat='blue')
lamp_desk('B_FinnDeskLamp', (-3.45, 2.75, 0.68), -60, B, mat='teal')
clip_jar((-3.35, 2.45, 0.68), 0, B, n=8, name='B_ClipJar')
sketchbook((-3.30, 1.95, 0.68), 80, B, name='B_FinnSketchbook')
markers((-3.25, 1.62, 0.68), 90, B, name='B_FinnMarkers', n=5)
pencil_case((-3.45, 1.45, 0.68), 75, B, name='B_PencilCase')
backpack((-2.55, 1.15, 0), -30, B, name='B_Backpack', color='blue')
shelf('B_FinnShelf', (-2.70, D - 0.18, 0), 0, B, w=0.9, h=1.6, n=4)
for k, (x, c, art) in enumerate(((-3.7, 'purple', 'star'), (-0.35, 'orange', 'circle'))):
    poster('B_FinnPoster%d' % k, (x, D - 0.01, 1.75 if k == 0 else 1.55), 0, B, mat=c, art=art, w=0.42, h=0.58)
poster('B_FinnPoster2', (-RW + 0.01, 2.7, 1.6), -90, B, mat='red', art='stripes', w=0.45, h=0.6)
# --- guest room (Finn's studio until Ivy moved in)
window('B_GuestWindow', (2.6 + WALL_T / 2, D - 0.01, 1.5), 0, B, w=1.1, h=1.2, curtains='pink')
bed('B_GuestBed', (0.60, D - 1.05, 0), 0, B, w=1.0, L=2.0, blanket='pink', pillow='yellow')
box('B_GuestNightstand', (0.45, 0.40, 0.52), (1.40, D - 0.25, 0.26), 'wood_lt', parent=B, bevel=0.012, ol=0.004)
candle((1.45, D - 0.25, 0.52), 0, B, name='B_GuestCandle', light=False)
# drawing desk with a tilted top, by the right wall
dg = group('B_DrawingDesk', (3.55, 2.0, 0), -90, B)
for sx in (-1, 1):
    box('B_DrawingDesk_leg%d' % sx, (0.05, 0.60, 0.74), (sx * 0.62, 0, 0.37), 'wood_lt', parent=dg, bevel=0.008, ol=0.003)
box('B_DrawingDesk_top', (1.35, 0.70, 0.035), (0, 0, 0.80), 'wood_lt', rot=(-14, 0, 0), parent=dg, bevel=0.008, ol=0.004)
comic((-0.25, 0.0, 0.83), 10, dg, name='B_ComicPages')
markers((0.35, 0.05, 0.82), 0, dg, name='B_StudioMarkers')
chair('B_StudioStool', (2.90, 2.0, 0), 90, B, mat='yellow')
suitcase((1.9, 0.6, 0), -25, B, name='B_GuestSuitcase', color='purple')
shelf('B_GuestShelf', (RW - 0.6, D - 0.18, 0), 0, B, w=0.7, h=1.2, n=3)
poster('B_GuestPoster', (1.25, D - 0.01, 1.70), 0, B, mat='teal', art='star', w=0.40, h=0.55)
# marks
mark('FinnRoom_BedLying', (-0.60, D - 0.40, 0.50), 180, B)        # head by the vent, lying on his back
mark('FinnRoom_VentFace', (-0.30, VY, 0.50), -90, B)               # face pressed to the vent
mark('FinnRoom_Desk', (-2.75, 2.2, 0), 90, B)
mark('FinnRoom_Door', (-3.7, 0.9, 0), -90, B)
mark('FinnRoom_Center', (-2.2, 1.3, 0), 0, B)
mark('GuestRoom_BedLying', (0.60, D - 0.40, 0.50), 180, B)
mark('GuestRoom_VentFace', (0.30, VY, 0.50), 90, B)
mark('GuestRoom_Desk', (2.90, 2.0, 0), -90, B)
mark('GuestRoom_Center', (2.0, 1.4, 0), 0, B)
cam('CAM_Bedrooms_Split', (0.0, -6.2, 2.4), (0.0, 1.8, 0.9), 24, parent=B)          # both rooms, the wall + vent in the middle
cam('CAM_FinnRoom_Wide', (-1.6, -3.0, 1.9), (-2.0, 2.0, 0.9), 26, parent=B)
cam('CAM_FinnRoom_Vent', (-1.25, D - 1.9, 1.05), (-0.1, VY, 0.62), 32, parent=B)
cam('CAM_GuestRoom_Wide', (1.8, -3.0, 1.9), (2.1, 2.0, 0.9), 26, parent=B)
cam('CAM_GuestRoom_Vent', (1.25, D - 1.9, 1.05), (0.1, VY, 0.62), 32, parent=B)
cam('CAM_FinnRoom_Desk', (-2.2, 0.9, 1.5), (-3.35, 2.25, 0.8), 30, parent=B)

# =============================================================================================
# UPSTAIRS HALLWAY (+ bathroom behind its door)
# =============================================================================================
room('Hallway')
HW = group('Hallway', (0, 20, 0))
W, D = 6.0, 2.2
shell('HW', W, D, H, 'wall_pnk', 'floor', HW,
      back_openings=[(bo(W, -2.0), 0.86, 2.0, 0), (bo(W, 0.0), 0.86, 2.0, 0), (bo(W, 1.3), 0.86, 2.0, 0)])
hw_finn = door('HW_FinnDoor', (-2.0, D + WALL_T / 2, 0), 0, HW, mat='white')
door('HW_BathDoor', (0.0, D + WALL_T / 2, 0), 0, HW, mat='white', swing=0)
door('HW_GuestDoor', (1.3, D + WALL_T / 2, 0), 0, HW, mat='white', knob_side=-1)
text('HW_FinnSign', 'FINN', (0.43, -0.03, 1.72), 0.07, mat='teal', parent=hw_finn)   # on the door, opens with it
for x in (-2.0, 1.3):     # dark rooms behind the bedroom doors
    panel('HW_Behind%d' % int(x * 10), 0.9, H, (x, D + 0.9, H / 2), 'dgrey', parent=HW)
box('HW_Runner', (4.8, 0.8, 0.012), (0, 1.0, 0.006), 'red', parent=HW, bevel=0.004, ol=0.003)
for k, x in enumerate((-1.0, 2.4)):
    frame_pic('HW_Pic%d' % k, (x, D - 0.01, 1.5), 0, HW, mat=['wall_blu', 'wall_grn'][k])
ceiling_lamp('HW_Light', (0, 1.0, H - 0.05), HW)
# stair rail at the right end (top of the stairs)
box('HW_StairHole', (0.95, 1.6, 0.02), (2.45, 0.80, 0.002), 'dgrey', parent=HW, bevel=0, ol=0)
tube('HW_Rail', [(1.95, 0.0, 0.95), (1.95, 1.6, 0.95)], 0.025, 'wood_dk', parent=HW, ol=0.003, nu=10)
for k in range(5):
    tube('HW_Baluster%d' % k, [(1.95, 0.15 + 0.32 * k, 0), (1.95, 0.15 + 0.32 * k, 0.95)], 0.012, 'white', parent=HW, ol=0.002, nu=8)
# bathroom behind the middle door
BR = group('Bathroom', (0, D + WALL_T, 0), 0, HW)
box('BR_Floor', (1.6, 2.0, 0.04), (0, 1.0, -0.02), 'tile', parent=BR, bevel=0, ol=0.003)
for nm, sz, loc in (('BR_WallBack', (1.6, 0.1, H), (0, 2.05, H / 2)), ('BR_WallL', (0.1, 2.0, H), (-0.85, 1.0, H / 2)),
                    ('BR_WallR', (0.1, 2.0, H), (0.85, 1.0, H / 2))):
    box(nm, sz, loc, 'wall_blu', parent=BR, bevel=0, ol=0.003, shadow=False)
box('BR_Vanity', (0.8, 0.5, 0.80), (0.3, 1.75, 0.40), 'white', parent=BR, bevel=0.01, ol=0.004)
cyl('BR_Basin', 0.20, 0.06, (0.3, 1.72, 0.83), 'white', parent=BR, ol=0.003)
box('BR_Mirror', (0.6, 0.02, 0.75), (0.3, 1.99, 1.45), 'sky_win', parent=BR, bevel=0.02, ol=0.004)
box('BR_Towel', (0.40, 0.06, 0.55), (-0.50, 1.97, 1.25), 'pink', parent=BR, bevel=0.02, ol=0.003)
ceiling_lamp('BR_Light', (0, 1.0, H - 0.05), BR)
mark('Hall_BathDoor', (0.0, D - 0.55, 0), 0, HW)                 # Finn knocking (facing the door: rotate 180)
mark('Hall_BathDoorway', (0.0, D + 0.35, 0), 0, HW)               # Ivy in the doorway (face mask)
mark('Hall_Center', (-0.8, 1.0, 0), 0, HW)
cam('CAM_Hallway_Wide', (0.0, -4.0, 1.8), (0.0, 1.8, 1.1), 28, parent=HW)
cam('CAM_Hallway_BathDoor', (0.9, 0.2, 1.4), (0.0, D + 0.3, 1.25), 30, parent=HW)
cam('CAM_Hallway_OverFinn', (-0.5, 0.0, 1.55), (0.1, D + 0.4, 1.3), 34, parent=HW)

# =============================================================================================
room('Lights')
world()
sun()
save()
