"""
Outside Finn's house (moving day + the promposal porch from outside).
  Street (0, 0): Finn's house front (red door = same door as the Entry set), porch, driveway with the
  Harts' packed car, lawn, sidewalk, road, neighbour's house with a lawn mower, trees, mailbox.
Build:  blender -b --factory-startup -P src/sets/street.py      Output: sets/street/street.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SRC)

def use(rel):
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME = 'Street'
OUT = os.path.join(ROOT, 'sets', 'street', 'street.blend')
EXTRA_PAL = {'siding': ('#BFD9EA', '#8FB4CF'), 'siding2': ('#F3D9A4', '#CCAE72'), 'roof': ('#5A6378', '#3C4355'),
             'roof2': ('#A9533F', '#7C3726'), 'mower': ('#D9453A', '#A02E25')}
SET_LOOK = 'golden'
use('lib/setkit.py')
use('lib/propkit.py')
use('lib/roomkit.py')

def roof(name, loc, w, d, h, mat, parent, over=0.35):
    """gable roof, ridge along X"""
    b = MeshBuf()
    x0, x1 = -w / 2 - over, w / 2 + over
    y0, y1 = -d / 2 - over, d / 2 + over
    t = 0.12
    v = [Vector(p) for p in ((x0, y0, 0), (x1, y0, 0), (x1, 0, h), (x0, 0, h), (x0, y1, 0), (x1, y1, 0),
                             (x0, y0, -t), (x1, y0, -t), (x1, y1, -t), (x0, y1, -t), (x1, 0, h - t * 1.6), (x0, 0, h - t * 1.6))]
    f = [(0, 1, 2, 3), (3, 2, 5, 4), (6, 11, 10, 7), (11, 9, 8, 10), (0, 6, 7, 1), (4, 5, 8, 9),
         (0, 3, 11, 6), (3, 4, 9, 11), (1, 7, 10, 2), (2, 10, 8, 5)]
    ob = build_obj(name, v, f, [mat], [0] * len(f), smooth=False)
    _finish(ob, [mat], loc, (0, 0, 0), parent, 0, 0.008, True)
    # gable ends
    b = MeshBuf()
    for sx in (-1, 1):
        g = [Vector((sx * w / 2, -d / 2, 0)), Vector((sx * w / 2, d / 2, 0)), Vector((sx * w / 2, 0, h - 0.1))]
        nb = len(b.v); b.v += g + [p + Vector((-sx * 0.1, 0, 0)) for p in g]
        b.f += [(nb, nb + 1, nb + 2), (nb + 5, nb + 4, nb + 3), (nb, nb + 3, nb + 4, nb + 1), (nb + 1, nb + 4, nb + 5, nb + 2),
                (nb + 2, nb + 5, nb + 3, nb)]
        b.fm += [0] * 5
    ob2 = build_obj(name + '_gables', b.v, b.f, ['siding'], b.fm, smooth=False)
    _finish(ob2, ['siding'], loc, (0, 0, 0), parent, 0, 0.006, True)

def house(name, loc, parent, w=8.0, d=6.0, h=5.6, siding='siding', roofm='roof', door_mat='red', porch=True):
    """two-storey house, front faces -Y; returns (group, door hinge)"""
    g = group(name, loc, 0, parent)
    box(name + '_body', (w, d, h), (0, d / 2, h / 2), siding, parent=g, bevel=0.02, ol=0.008)
    for k in range(int(h / 0.25)):
        box('%s_lap%d' % (name, k), (w + 0.01, 0.01, 0.02), (0, -0.003, 0.2 + 0.25 * k), siding, parent=g, bevel=0, ol=0, shadow=False)
    roof(name + '_roof', (loc[0], loc[1] + d / 2, loc[2] + h), w, d, 2.0, roofm, parent)
    box(name + '_found', (w + 0.1, d + 0.1, 0.3), (0, d / 2, 0.15), 'concrete', parent=g, bevel=0.01, ol=0.004)
    hinge = door(name + '_Door', (-0.4, 0.0, 0.3), 0, g, w=0.95, h=2.05, mat=door_mat)
    for k, (x, z) in enumerate(((-2.6, 1.55), (1.7, 1.55), (-2.6, 4.2), (0.0, 4.2), (2.6, 4.2))):
        window('%s_Win%d' % (name, k), (x, -0.01, z), 0, g, w=1.1, h=1.15)
        for sx in (-1, 1):
            box('%s_Shutter%d_%d' % (name, k, sx), (0.32, 0.04, 1.2), (x + sx * 0.78, -0.03, z), 'navy' if siding == 'siding2' else 'white',
                parent=g, bevel=0.01, ol=0.003)
    if porch:
        box(name + '_Porch', (2.6, 1.6, 0.3), (-0.4, -0.8, 0.15), 'concrete', parent=g, bevel=0.01, ol=0.004)
        for k in range(2):
            box('%s_PorchStep%d' % (name, k), (1.6, 0.3, 0.15 * (k + 1)), (-0.4, -1.75 + 0.3 * k + 0.0, 0.075 * (k + 1)), 'concrete',
                parent=g, bevel=0.01, ol=0.004)
        for sx in (-1, 1):
            cyl('%s_PorchPost%d' % (name, sx), 0.06, 2.4, (-0.4 + sx * 1.2, -1.5, 1.5), 'white', parent=g, ol=0.004)
        box(name + '_PorchRoof', (2.8, 1.9, 0.12), (-0.4, -0.75, 2.75), roofm, rot=(-8, 0, 0), parent=g, bevel=0.01, ol=0.005)
        box(name + '_Mat', (0.9, 0.5, 0.015), (-0.4, -0.35, 0.307), 'brown', parent=g, bevel=0.003, ol=0.002)
        ceiling_lamp(name + '_PorchLamp', (-0.4, -0.7, 2.62), g)
    return g, hinge

# =============================================================================================
room('Outside')
ST = group('Street', (0, 0, 0))
# ground
box('ST_Road', (60, 7, 0.1), (0, -14.5, -0.05), 'road', parent=ST, bevel=0, ol=0)
for k in range(12):
    box('ST_Dash%d' % k, (1.5, 0.15, 0.01), (-27 + 5 * k, -14.5, 0.005), 'yellow', parent=ST, bevel=0, ol=0)
box('ST_Curb', (60, 0.25, 0.18), (0, -10.9, 0.0), 'concrete', parent=ST, bevel=0.02, ol=0.004)
box('ST_Sidewalk', (60, 1.8, 0.1), (0, -9.9, 0.0), 'concrete', parent=ST, bevel=0, ol=0.004)
box('ST_Lawn', (60, 22, 0.1), (0, 2.0, -0.02), 'grass', parent=ST, bevel=0, ol=0)
# Finn's house
fh, fdoor = house('ST_FinnHouse', (0, 0, 0), ST)
box('ST_Path', (1.3, 7.2, 0.03), (-0.4, -5.4, 0.035), 'concrete', parent=ST, bevel=0, ol=0.003)
# driveway + garage
box('ST_Driveway', (3.6, 9.8, 0.04), (6.0, -4.0, 0.04), 'concrete', parent=ST, bevel=0, ol=0.003)
box('ST_Garage', (4.0, 6.0, 3.0), (6.0, 3.0, 1.5), 'siding', parent=ST, bevel=0.02, ol=0.008)
box('ST_GarageDoor', (3.0, 0.05, 2.3), (6.0, -0.02, 1.15), 'white', parent=ST, bevel=0.01, ol=0.004)
for k in range(4):
    box('ST_GarageLine%d' % k, (3.0, 0.01, 0.02), (6.0, -0.05, 0.5 + 0.5 * k), 'grey', parent=ST, bevel=0, ol=0)
box('ST_GarageRoof', (4.4, 6.4, 0.2), (6.0, 3.0, 3.1), 'roof', parent=ST, bevel=0.02, ol=0.006)
car((6.0, -4.6, 0.04), 90, ST, name='ST_HartCar', color='blue', packed=True)        # nose toward the street
for k in range(3):
    moving_box((4.0 + 0.1 * k, -1.6 - 0.55 * k, 0.04), 15 * k, ST, name='ST_Box%d' % k)
# mailbox, trees, bushes, fence
cyl('ST_MailPost', 0.05, 1.1, (8.4, -8.6, 0.55), 'wood_dk', parent=ST, ol=0.003)
box('ST_Mailbox', (0.25, 0.5, 0.28), (8.4, -8.6, 1.2), 'red', parent=ST, bevel=0.1, ol=0.004)
text('ST_HouseNum', '42', (8.4, -8.86, 1.2), 0.12, mat='white', parent=ST)
tree((-6.0, -6.5, 0), 0, ST, name='ST_Tree1', h=5.5)
tree((12.5, -6.0, 0), 0, ST, name='ST_Tree2', h=4.8)
for k, x in enumerate((-3.6, -2.6, 1.8, 2.8)):
    ball('ST_Bush%d' % k, (0.55, 0.45, 0.45), (x, -0.5, 0.35), 'dgreen', parent=ST, ol=0.006)
for k in range(10):
    box('ST_Fence%d' % k, (0.12, 0.06, 1.0), (-14 + 0.6 * k, -0.5, 0.5), 'white', parent=ST, bevel=0.01, ol=0.003)
box('ST_FenceRail', (6.0, 0.05, 0.08), (-11.3, -0.53, 0.7), 'white', parent=ST, bevel=0.005, ol=0.002)
# neighbour's house + lawn mower (the man who stops mowing)
house('ST_Neighbour', (-17.0, 0, 0), ST, siding='siding2', roofm='roof2', door_mat='green')
MW = group('ST_Mower', (-13.5, -5.5, 0.04), 30, ST)
box('ST_Mower_body', (0.55, 0.45, 0.25), (0, 0, 0.22), 'mower', parent=MW, bevel=0.06, ol=0.004)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl('ST_Mower_w%d%d' % (sx, sy), 0.09, 0.05, (sx * 0.22, sy * 0.24, 0.09), 'black', rot=(90, 0, 0), parent=MW, ol=0.002)
tube('ST_Mower_handle', [(-0.15, 0.2, 0.3), (-0.15, 0.75, 0.95), (0.15, 0.75, 0.95), (0.15, 0.2, 0.3)], 0.015, 'dgrey', parent=MW, ol=0.002, nu=8)
# streetlights
for k, x in enumerate((-9.0, 10.0)):
    cyl('ST_LampPole%d' % k, 0.07, 4.2, (x, -10.6, 2.1), 'dgrey', parent=ST, ol=0.004)
    cyl('ST_LampHead%d' % k, 0.22, 0.18, (x, -10.2, 4.2), 'dgrey', r2=0.10, parent=ST, ol=0.004)
    tube('ST_LampArm%d' % k, [(x, -10.6, 4.1), (x, -10.2, 4.3)], 0.05, 'dgrey', parent=ST, ol=0.003, nu=8)
# --- dressing: houses across the back, parked cars, more trees and lamps (life + depth)
for k, (x, sd, rf) in enumerate(((-30, 'siding2', 'roof'), (14.5, 'siding2', 'roof2'), (26, 'siding', 'roof'))):
    house('ST_BackHouse%d' % k, (x, 0, 0), ST, w=7.0, d=6.0, h=5.2, siding=sd, roofm=rf, door_mat=['blue', 'green', 'yellow'][k], porch=k != 1)
for k, x in enumerate((-24, -8, 2, 20, 32)):
    house('ST_FarHouse%d' % k, (x, 22, 0), ST, w=8.0, d=6.0, h=6.0 if k % 2 else 5.0, siding=['siding', 'siding2'][k % 2],
          roofm=['roof2', 'roof'][k % 2], door_mat='red', porch=False)
for k, (x, c) in enumerate(((-20, 'red'), (-6.5, 'teal'), (16, 'white'), (24, 'yellow'))):
    car((x, -12.4, 0.0), 0 if k % 2 else 180, ST, name='ST_Parked%d' % k, color=c, packed=False)
for k, (x, y, h) in enumerate(((-22, -7, 5.0), (-11, 6, 6.0), (9.5, 7, 5.5), (20, -6.5, 4.6), (30, -7, 5.2), (-3, 12, 6.5))):
    tree((x, y, 0), k * 40, ST, name='ST_TreeX%d' % k, h=h)
for k, x in enumerate((-18, -3, 22)):
    cyl('ST_LampPoleX%d' % k, 0.06, 3.6, (x, -10.6, 1.8), 'black', parent=ST, ol=0.004)
    ball('ST_LampGlobeX%d' % k, (0.22, 0.22, 0.22), (x, -10.6, 3.75), 'glow', parent=ST, ol=0, shadow=False)
for k in range(14):
    ball('ST_Flower%d' % k, (0.14, 0.14, 0.10), ((-3.9 + 0.5 * (k % 7)) if k < 7 else (0.9 + 0.45 * (k - 7)), -0.15, 0.25), ['pink', 'yellow', 'red'][k % 3], parent=ST, ol=0.003)
mark('Drive_Ivy', (4.6, -6.6, 0.04), 30, ST)              # Ivy by the car (gives Finn the clip)
mark('Drive_Finn', (3.8, -7.4, 0.04), -150, ST)
mark('Drive_Moms', (2.4, -5.0, 0.04), 0, ST)              # Mom hugging Ivy, Mrs. Hart prying her off
mark('Car_PassengerWindow', (6.85, -4.0, 0.95), -90, ST)  # Ivy leaning out yelling FRIDAY! SEVEN!
mark('Porch_Door', (-0.4, -0.6, 0.3), 0, ST)              # Jace with the poster (facing the door: rotate 180)
mark('Neighbour_Mowing', (-13.5, -6.3, 0.04), 30, ST)
cam('CAM_Street_Wide', (2.0, -21.0, 3.2), (2.0, -2.0, 2.0), 24, parent=ST)
cam('CAM_Drive_TwoShot', (2.4, -10.5, 1.4), (4.3, -6.9, 1.05), 32, parent=ST)
cam('CAM_Drive_CarLeaving', (-2.0, -13.0, 1.6), (6.0, -6.0, 1.0), 26, parent=ST)
cam('CAM_Porch', (1.8, -4.5, 1.5), (-0.4, -0.5, 1.3), 28, parent=ST)

room('Lights')
sky()
world('#9FC8EE', 0.35)
sun()
save()
