"""
School: locker hallway (Finn's locker with the marker heart) and cafeteria.
  SchoolHallway  (0, 0)
  Cafeteria      (14, 0)
Build:  blender -b --factory-startup -P src/sets/school.py      Output: sets/school/school.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SRC)

def use(rel):
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME = 'School'
OUT = os.path.join(ROOT, 'sets', 'school', 'school.blend')
EXTRA_PAL = {'locker': ('#4C86D6', '#2F62AE'), 'board': ('#C69A6A', '#9B6E40'), 'menu': ('#2F4A3A', '#1E3327')}
SET_LOOK = 'day_in'
use('lib/setkit.py')
use('lib/propkit.py')
use('lib/roomkit.py')
H = 3.0

def bo(w, x):
    return x + w / 2 + WALL_T / 2

def locker(name, loc, parent, w=0.38, h=1.85, d=0.42, mat='locker', heart=False):
    g = group(name, loc, 0, parent)
    box(name + '_body', (w, d, h), (0, 0, h / 2 + 0.08), mat, parent=g, bevel=0.006, ol=0.004)
    box(name + '_door', (w - 0.04, 0.012, h - 0.06), (0, -d / 2 - 0.006, h / 2 + 0.08), mat, parent=g, bevel=0.006, ol=0.003)
    for k in range(4):
        box('%s_vent%d' % (name, k), (w * 0.55, 0.006, 0.012), (0, -d / 2 - 0.014, h - 0.06 - 0.035 * k), 'dgrey', parent=g, bevel=0, ol=0)
    box(name + '_handle', (0.03, 0.03, 0.12), (w / 2 - 0.07, -d / 2 - 0.02, h / 2 + 0.12), 'metal', parent=g, bevel=0.006, ol=0.0015)
    box(name + '_tag', (0.08, 0.006, 0.035), (0, -d / 2 - 0.014, h - 0.25), 'metal', parent=g, bevel=0, ol=0.001)
    if heart:   # the marker heart someone drew on Finn's locker
        pts = []
        for k in range(41):
            t = 2 * math.pi * k / 40
            x = 16 * math.sin(t) ** 3
            z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((x * 0.0085, -d / 2 - 0.015, h * 0.62 + z * 0.0085))
        tube(name + '_heart', pts, 0.0045, 'red', parent=g, ol=0, nu=8, caps=('flat', 'flat'))
        text(name + '_initials', 'F + I ?', (0, -d / 2 - 0.016, h * 0.62 - 0.02), 0.05, mat='red', parent=g)
    return g

# =============================================================================================
room('SchoolHallway')
S = group('SchoolHallway', (0, 0, 0))
W, D = 9.0, 3.4
shell('S', W, D, H, 'wall_sch', 'tile', S)
for sx in (-1, 1):     # closed double doors at both ends
    for j in (-1, 1):
        door('S_EndDoor%d_%d' % (sx, j), (sx * (W / 2 + WALL_T / 2), 1.0 + j * 0.42, 0), -sx * 90, S, w=0.82, h=2.3, mat='locker',
             knob_side=j * sx, frame=False)
box('S_WallStripe', (W, 0.02, 0.18), (0, D - 0.012, 1.2), 'navy', parent=S, bevel=0, ol=0.002, shadow=False)
FINN_LOCKER = 7
for k in range(18):
    x = -3.42 + 0.38 * k
    locker('S_Locker%02d' % k, (x, D - 0.22, 0), S, heart=(k == FINN_LOCKER))
box('S_LockerBase', (18 * 0.38, 0.42, 0.08), (-3.42 + 0.38 * 8.5, D - 0.22, 0.04), 'dgrey', parent=S, bevel=0.004, ol=0.003)
# floor checker strip + bulletin board + dance poster
for k in range(12):
    box('S_FloorTile%d' % k, (0.6, 0.6, 0.004), (-W / 2 + 0.3 + 0.75 * k, 1.2, 0.002), 'blue' if k % 2 else 'tile', parent=S, bevel=0, ol=0)
bb = group('S_Bulletin', (-W / 2 + 0.01, 2.55, 1.45), -90, S)
box('S_Bulletin_cork', (1.4, 0.03, 0.9), (0, -0.015, 0), 'board', parent=bb, bevel=0.005, ol=0.003)
for k, (x, z, c) in enumerate(((-0.4, 0.2, 'yellow'), (0.1, 0.15, 'pink'), (0.45, -0.15, 'white'), (-0.25, -0.2, 'sky_win'))):
    box('S_Bulletin_note%d' % k, (0.32, 0.006, 0.26), (x, -0.034, z), c, rot=(0, (k - 1.5) * 6, 0), parent=bb, bevel=0, ol=0.0015)
pg = group('S_DancePoster', (W / 2 - 0.01, 2.6, 1.55), 90, S)
box('S_DancePoster_paper', (1.1, 0.01, 0.75), (0, -0.005, 0), 'purple', parent=pg, bevel=0, ol=0.003)
text('S_DancePoster_t', 'SPRING\nDANCE', (0, -0.012, 0.08), 0.15, mat='yellow', parent=pg)
text('S_DancePoster_d', 'SATURDAY 7PM', (0, -0.012, -0.26), 0.06, mat='white', parent=pg)
wall_clock('S_Clock', (0.0, D - 0.01, 2.45), 0, S, hh=12, mm=15)
for k in range(3):
    box('S_Light%d' % k, (1.2, 0.3, 0.04), (-3 + 3 * k, 1.6, H - 0.02), 'glow', parent=S, bevel=0, ol=0, shadow=False)
backpack((-0.2, D - 0.75, 0), 15, S, name='S_FinnBackpack')
mark('Hall_FinnLocker', (-3.42 + 0.38 * FINN_LOCKER, D - 0.85, 0), 180, S)   # facing the locker
mark('Hall_Walk_L', (-3.6, 1.3, 0), -90, S)                                  # walking left -> right: face +X
mark('Hall_Walk_R', (3.6, 1.3, 0), 90, S)
cam('CAM_SchoolHall_Wide', (0.0, -5.0, 1.9), (0.0, 2.0, 1.2), 24, parent=S)
cam('CAM_SchoolHall_Locker', (-1.6, 0.6, 1.5), (-3.42 + 0.38 * FINN_LOCKER, D - 0.4, 1.3), 30, parent=S)
cam('CAM_SchoolHall_Heart', (-3.42 + 0.38 * FINN_LOCKER + 0.3, D - 1.3, 1.35), (-3.42 + 0.38 * FINN_LOCKER, D - 0.4, 1.25), 40, parent=S)

# =============================================================================================
room('Cafeteria')
C = group('Cafeteria', (14, 0, 0))
W, D = 10.0, 7.0
shell('C', W, D, H, 'wall_blu', 'tile', C, left_openings=[(2.0, 1.4, 1.4, 1.0), (4.5, 1.4, 1.4, 1.0)],
      back_openings=[(bo(W, -3.5), 1.6, 2.3, 0)])
for k, y in enumerate((2.0, 4.5)):
    window('C_Window%d' % k, (-W / 2 + 0.01, y, 1.7), -90, C, w=1.4, h=1.4)
door('C_DoorL', (-3.5 - 0.4, D + WALL_T / 2, 0), 0, C, w=0.8, h=2.3, mat='locker', frame=False)
door('C_DoorR', (-3.5 + 0.4, D + WALL_T / 2, 0), 0, C, w=0.8, h=2.3, mat='locker', knob_side=-1, frame=False)
# serving counter + menu board
box('C_Counter', (4.4, 0.8, 0.95), (2.2, D - 0.6, 0.475), 'metal', parent=C, bevel=0.01, ol=0.005)
box('C_CounterGlass', (4.2, 0.05, 0.35), (2.2, D - 0.95, 1.15), 'glass', parent=C, bevel=0, ol=0.002)
for k in range(6):
    box('C_Pan%d' % k, (0.55, 0.4, 0.06), (0.5 + 0.68 * k, D - 0.6, 0.97), ['orange', 'yellow', 'green', 'red', 'pancake', 'brown'][k],
        parent=C, bevel=0.01, ol=0.002)
mb = group('C_Menu', (2.2, D - 0.01, 2.2), 0, C)
box('C_Menu_board', (2.6, 0.04, 0.9), (0, -0.02, 0), 'menu', parent=mb, bevel=0.01, ol=0.004)
text('C_Menu_t', "TODAY: PIZZA\nPUDDING CUP", (0, -0.045, 0.0), 0.16, mat='white', parent=mb)
for k in range(4):
    box('C_TrayStack%d' % k, (0.40, 0.28, 0.02), (-0.2, D - 0.6, 0.97 + 0.022 * k), 'orange', parent=C, bevel=0.008, ol=0.002)
# tables (long, with fixed benches). Finn's table front-centre
TABLES = [(-1.5, 2.2), (2.5, 2.2), (-1.5, 4.4), (2.5, 4.4)]
for k, (x, y) in enumerate(TABLES):
    tg = group('C_Table%d' % k, (x, y, 0), 0, C)
    box('C_Table%d_top' % k, (2.6, 0.8, 0.05), (0, 0, 0.72), 'white', parent=tg, bevel=0.012, ol=0.004)
    for sx in (-1, 1):
        box('C_Table%d_leg%d' % (k, sx), (0.06, 0.6, 0.70), (sx * 1.0, 0, 0.35), 'dgrey', parent=tg, bevel=0.005, ol=0.003)
    for sy in (-1, 1):
        box('C_Table%d_bench%d' % (k, sy), (2.6, 0.32, 0.05), (0, sy * 0.72, 0.43), 'orange', parent=tg, bevel=0.012, ol=0.004)
        for sx in (-1, 1):
            box('C_Table%d_bl%d%d' % (k, sx, sy), (0.05, 0.05, 0.42), (sx * 1.0, sy * 0.72, 0.21), 'dgrey', parent=tg, bevel=0.004, ol=0.002)
FX, FY = TABLES[0]
lunch_tray((FX - 0.25, FY + 0.17, 0.745), 180, C, name='C_FinnTray')
lunch_tray((FX + 0.0, FY - 0.17, 0.745), 0, C, name='C_LeoTray', pudding=False)
lunch_tray((FX + 0.30, FY + 0.17, 0.745), 180, C, name='C_IvyTray', pudding=False)
for k, (x, y) in enumerate(TABLES[1:]):
    for j in range(3):
        lunch_tray((x - 0.8 + 0.8 * j, y + (0.17 if j % 2 else -0.17), 0.745), 0 if j % 2 == 0 else 180, C,
                   name='C_Tray%d_%d' % (k, j), pudding=(j == 1))
phone((TABLES[1][0] + 0.9, TABLES[1][1] - 0.2, 0.745), 30, C, name='C_DroppedPhone')
for k in range(3):
    box('C_Light%d' % k, (1.5, 0.35, 0.04), (-3 + 3 * k, 3.2, H - 0.02), 'glow', parent=C, bevel=0, ol=0, shadow=False)
plant('C_Plant', (-W / 2 + 0.4, D - 0.4, 0), C)
mark('Caf_FinnSeat', (FX - 0.25, FY + 0.72, 0.45), 0, C)        # far bench (seat height), facing camera
mark('Caf_IvySeat', (FX + 0.30, FY + 0.72, 0.45), 0, C)
mark('Caf_LeoSeat', (FX + 0.0, FY - 0.72, 0.45), 180, C)    # across from Finn, back to camera
mark('Caf_JaceStand', (FX + 1.55, FY + 0.30, 0), 90, C)         # leaning on the table end
cam('CAM_Caf_Wide', (0.5, -5.5, 2.6), (0.5, 3.4, 0.8), 24, parent=C)
cam('CAM_Caf_FinnTable', (FX - 0.1, FY - 2.4, 1.25), (FX + 0.1, FY + 0.6, 1.1), 30, parent=C)    # Finn + Ivy facing us, over Leo
# reverse shots look at the open front: a front wall, hidden until you need it (unhide it for CAM_Caf_Reverse)
fw = wall('C_WallFront', W / 2 + WALL_T / 2, -W / 2 - WALL_T / 2, -WALL_T / 2, -WALL_T / 2, H, 'wall_blu', C)
for ob in [fw] + list(fw.children):
    ob.hide_render = True; ob.hide_viewport = True
cam('CAM_Caf_Reverse', (FX - 0.35, FY + 1.2, 1.45), (FX, FY - 0.72, 1.05), 28, parent=C)          # Leo's face over Finn (unhide C_WallFront)
cam('CAM_Caf_Jace', (FX - 1.0, FY - 1.6, 1.25), (FX + 1.3, FY + 0.4, 1.3), 32, parent=C)

room('Lights')
world()
sun()
save()
