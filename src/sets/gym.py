"""
Spring dance night.
  GymSteps     (0, 0)    outside the gym at night: steps, doors glowing, streetlight (THE kiss scene)
  GymInterior  (0, 20)   the dance: string lights, snack table, photo booth, DJ table
Night lighting: dim blue moon sun + practical lights.
Build:  blender -b --factory-startup -P src/sets/gym.py      Output: sets/gym/gym.blend
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SRC)

def use(rel):
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME = 'Gym'
OUT = os.path.join(ROOT, 'sets', 'gym', 'gym.blend')
EXTRA_PAL = {'gymfloor': ('#E0B07A', '#B98552'), 'court': ('#F4F1EA', '#D2CFC8'), 'curtain': ('#7A3FA8', '#562A7A'),
             'banner': ('#F08A9A', '#C25E70'), 'nightgrass': ('#4F7F54', '#36593A'), 'nightbrick': ('#9A4B3A', '#6E3326')}
SET_LOOK = 'night_out'
use('lib/setkit.py')
use('lib/propkit.py')
use('lib/roomkit.py')

def string_lights(name, p0, p1, parent, n=14, sag=0.25, cols=('glow',)):
    pts = []
    for k in range(n + 1):
        t = k / n
        p = Vector(p0).lerp(Vector(p1), t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        pts.append(p)
    tube(name + '_wire', pts, 0.004, 'black', parent=parent, ol=0, nu=6, shadow=False)
    for k, p in enumerate(pts[1:-1]):
        ball('%s_bulb%d' % (name, k), (0.03, 0.03, 0.04), tuple(p - Vector((0, 0, 0.04))), cols[k % len(cols)], parent=parent, ol=0, nu=10, nv=6,
             shadow=False)

# =============================================================================================
room('GymSteps')
G = group('GymSteps', (0, 0, 0))
# ground: sidewalk + lawn
box('GS_Sidewalk', (14, 3.0, 0.1), (0, -1.6, -0.05), 'concrete', parent=G, bevel=0, ol=0.004)
box('GS_Lawn', (14, 6, 0.1), (0, -6.1, -0.07), 'nightgrass', parent=G, bevel=0, ol=0)
# building facade (brick) at the top of the steps
STEP_N, STEP_H, STEP_D = 4, 0.16, 0.40
TOP_Z = STEP_N * STEP_H
TOP_Y = STEP_N * STEP_D
box('GS_Landing', (6.0, 1.6, TOP_Z), (0, TOP_Y + 0.8, TOP_Z / 2), 'concrete', parent=G, bevel=0.01, ol=0.005)
for k in range(STEP_N):
    box('GS_Step%d' % k, (4.2, STEP_D, STEP_H * (k + 1)), (0, STEP_D * k + STEP_D / 2, STEP_H * (k + 1) / 2), 'concrete',
        parent=G, bevel=0.01, ol=0.005)
wall('GS_Facade', -7, 7, TOP_Y + 1.66, TOP_Y + 1.66, 6.0, 'nightbrick', G, openings=[(7.0, 2.0, 2.5, 0)], z0=TOP_Z)
for k in range(9):         # brick courses
    box('GS_Course%d' % k, (14, 0.01, 0.025), (0, TOP_Y + 1.59, TOP_Z + 0.3 + 0.6 * k), 'brown', parent=G, bevel=0, ol=0, shadow=False)
# double doors, light spilling out
box('GS_DoorGlow', (2.0, 0.05, 2.5), (0, TOP_Y + 1.75, TOP_Z + 1.25), 'glow', parent=G, bevel=0, ol=0, shadow=False)
for sx in (-1, 1):
    hg = group('GS_Door%d_Hinge' % sx, (sx * 1.0, TOP_Y + 1.62, TOP_Z), sx * 25, G)
    box('GS_Door%d' % sx, (0.95, 0.05, 2.45), (-sx * 0.48, 0, 1.225), 'locker' if 'locker' in MATS else 'blue', parent=hg, bevel=0.01, ol=0.004)
    box('GS_DoorWin%d' % sx, (0.35, 0.02, 0.8), (-sx * 0.48, -0.03, 1.6), 'glow', parent=hg, bevel=0.01, ol=0.002)
    tube('GS_Bar%d' % sx, [(-sx * 0.85, -0.06, 1.05), (-sx * 0.15, -0.06, 1.05)], 0.018, 'metal', parent=hg, ol=0.002, nu=8)
text('GS_Sign', 'GYMNASIUM', (0, TOP_Y + 1.58, TOP_Z + 3.1), 0.42, mat='gold', parent=G, extrude=0.02)
# banner over the doors
box('GS_Banner', (3.4, 0.03, 0.55), (0, TOP_Y + 1.57, TOP_Z + 2.7), 'banner', parent=G, bevel=0.01, ol=0.003)
text('GS_Banner_t', 'SPRING DANCE', (0, TOP_Y + 1.55, TOP_Z + 2.7), 0.22, mat='white', parent=G)
# handrails
for sx in (-1, 1):
    x = sx * 1.9
    tube('GS_Rail%d' % sx, [(x, -0.15, 0.95), (x, TOP_Y + 0.1, TOP_Z + 0.95), (x, TOP_Y + 0.6, TOP_Z + 0.95)], 0.025, 'metal', parent=G, ol=0.003, nu=10)
    for k in range(3):
        y = -0.1 + (TOP_Y + 0.2) * k / 2
        z0 = min(max(0, y) / STEP_D, STEP_N) * STEP_H
        tube('GS_Post%d_%d' % (sx, k), [(x, y, z0 // STEP_H * STEP_H), (x, y, z0 + 0.95)], 0.02, 'metal', parent=G, ol=0.002, nu=8)
# streetlight (key light of the scene)
SLX = -3.6
cyl('GS_LampPole', 0.07, 4.2, (SLX, -1.2, 2.1), 'dgrey', parent=G, ol=0.004)
tube('GS_LampArm', [(SLX, -1.2, 4.1), (SLX + 0.6, -1.2, 4.35), (SLX + 1.1, -1.2, 4.3)], 0.05, 'dgrey', parent=G, ol=0.004, nu=10)
cyl('GS_LampHead', 0.22, 0.18, (SLX + 1.1, -1.2, 4.2), 'dgrey', r2=0.10, parent=G, ol=0.004)
cyl('GS_LampBulb', 0.18, 0.04, (SLX + 1.1, -1.2, 4.1), 'glow', parent=G, ol=0, shadow=False)
point('GS_StreetLight', (SLX + 1.1, -1.2, 3.95), energy=900, color='#FFD08A', radius=0.15, parent=G)
point('GS_DoorSpill', (0, TOP_Y + 1.2, TOP_Z + 1.6), energy=250, color='#FFE8B0', radius=0.5, parent=G)
# bushes + a bench
for k, x in enumerate((-5.5, -4.6, 4.6, 5.5)):
    ball('GS_Bush%d' % k, (0.6, 0.5, 0.5), (x, TOP_Y + 1.2, 0.4), 'dgreen', parent=G, ol=0.006)
tree((5.8, -4.0, 0), 0, G, name='GS_Tree', h=4.5)
# Ivy's dance props: the comic + pen
comic((0.35, 0.45, STEP_H * 2 + 0.001), -15, G, name='GS_Comic', answered=False)
mark('Steps_IvySit', (0.30, STEP_D * 2.5, STEP_H * 3), 0, G)        # sitting on step 3, feet on step 1
mark('Steps_FinnSit', (-0.35, STEP_D * 2.5, STEP_H * 3), 0, G)
mark('Steps_DoorsOut', (0, TOP_Y + 1.1, TOP_Z), 0, G)               # Finn bursting out of the doors
cam('CAM_Steps_Wide', (0.0, -7.5, 2.0), (0.0, 1.2, 1.2), 26, parent=G)
cam('CAM_Steps_TwoShot', (0.0, -1.6, 1.0), (0.0, STEP_D * 2.5, 0.95), 32, parent=G)
cam('CAM_Steps_Close', (0.9, -0.6, 1.0), (0.0, STEP_D * 2.5, 1.0), 45, parent=G)
cam('CAM_Steps_Doors', (1.2, 0.0, 1.6), (0.0, TOP_Y + 1.7, 1.8), 28, parent=G)

# =============================================================================================
room('GymInterior')
I = group('GymInterior', (0, 20, 0))
W, D, H = 14.0, 10.0, 5.0
shell('GI', W, D, H, 'wall_sch', 'gymfloor', I)
cyl('GI_CentreCircle', 1.8, 0.004, (0, 4.5, 0.002), 'court', parent=I, ol=0, n=64)
cyl('GI_CentreIn', 1.72, 0.006, (0, 4.5, 0.003), 'gymfloor', parent=I, ol=0, n=64)
box('GI_HalfLine', (0.08, 9.0, 0.004), (0, 5.0, 0.002), 'court', parent=I, bevel=0, ol=0)
box('GI_Banner', (5.0, 0.04, 0.9), (0, D - 0.04, 3.6), 'banner', parent=I, bevel=0.01, ol=0.004)
text('GI_Banner_t', 'SPRING DANCE', (0, D - 0.07, 3.6), 0.45, mat='white', parent=I)
for k in range(5):
    string_lights('GI_Lights%d' % k, (-W / 2, 1.5 + 2 * k, 4.2), (W / 2, 1.5 + 2 * k, 4.2), I, n=18, sag=0.5,
                  cols=('glow', 'pink', 'sky_win', 'yellow'))
for k, (x, c) in enumerate(((-4, '#FF6FB0'), (0, '#8F7BFF'), (4, '#5AD8FF'))):
    point('GI_Party%d' % k, (x, 4.5, 3.8), energy=350, color=c, radius=0.5, parent=I)
point('GI_Fill', (0, 2.0, 3.0), energy=120, color='#FFE6C8', radius=1.0, parent=I)
# snack table
table_rect('GI_SnackTable', (-4.8, D - 0.8, 0), 0, I, w=2.2, d=0.8, h=0.75, mat='white')
cyl('GI_PunchBowl', 0.18, 0.15, (-5.2, D - 0.8, 0.83), 'glass', r2=0.24, parent=I, ol=0.003)
cyl('GI_Punch', 0.20, 0.08, (-5.2, D - 0.8, 0.82), 'red', parent=I, ol=0)
chips_bag((-4.5, D - 0.8, 0.75), 10, I, name='GI_Chips')
for k in range(5):
    cyl('GI_Cup%d' % k, 0.035, 0.10, (-4.0 + 0.09 * k, D - 0.95, 0.80), 'red', r2=0.045, parent=I, ol=0.0015)
# photo booth: frame + curtain + starry backdrop; Leo's inflatable guitar
PB = group('GI_PhotoBooth', (4.6, D - 1.3, 0), 0, I)
for sx in (-1, 1):
    box('GI_PB_post%d' % sx, (0.10, 0.10, 2.4), (sx * 1.1, 0, 1.2), 'gold', parent=PB, bevel=0.01, ol=0.003)
    box('GI_PB_curtain%d' % sx, (0.35, 0.08, 2.2), (sx * 0.9, -0.05, 1.15), 'curtain', parent=PB, bevel=0.04, ol=0.004)
box('GI_PB_top', (2.4, 0.12, 0.25), (0, 0, 2.45), 'gold', parent=PB, bevel=0.01, ol=0.003)
text('GI_PB_t', 'PHOTO BOOTH', (0, -0.07, 2.45), 0.14, mat='curtain', parent=PB)
box('GI_PB_backdrop', (2.2, 0.05, 2.3), (0, 0.9, 1.15), 'navy', parent=PB, bevel=0, ol=0.003)
for k in range(10):
    ball('GI_PB_star%d' % k, (0.06, 0.01, 0.06), (-0.9 + 1.8 * _r(k), 0.86, 0.4 + 1.8 * _r(k + 40)), 'yellow', parent=PB, ol=0, nu=5, nv=4)
inflatable_guitar((0.9, 0.3, 0.9), 0, PB, name='GI_Guitar')
# DJ table
DJ = group('GI_DJ', (0, D - 1.0, 0), 0, I)
box('GI_DJ_table', (2.0, 0.8, 0.95), (0, 0, 0.475), 'black', parent=DJ, bevel=0.02, ol=0.005)
for sx in (-1, 1):
    box('GI_DJ_spk%d' % sx, (0.55, 0.5, 1.2), (sx * 1.6, 0.1, 0.6), 'black', parent=DJ, bevel=0.03, ol=0.005)
    cyl('GI_DJ_cone%d' % sx, 0.18, 0.04, (sx * 1.6, -0.16, 0.45), 'dgrey', rot=(90, 0, 0), parent=DJ, ol=0.003)
    cyl('GI_DJ_deck%d' % sx, 0.16, 0.03, (sx * 0.45, 0, 0.965), 'dgrey', parent=DJ, ol=0.002)
mark('GymIn_PhotoBooth', (4.6, D - 1.6, 0), 0, I)
mark('GymIn_DanceFloor', (0, 4.5, 0), 0, I)
mark('GymIn_Snacks', (-4.8, D - 1.6, 0), 0, I)
mark('GymIn_DJ', (0, D - 0.4, 0), 0, I)
mark('GymIn_ExitDoors', (-W / 2 + 0.8, 2.0, 0), -90, I)
cam('CAM_GymIn_Wide', (0, -5.0, 3.0), (0, 5.0, 1.2), 22, parent=I)
cam('CAM_GymIn_Booth', (2.4, D - 6.0, 1.5), (4.6, D - 1.3, 1.1), 30, parent=I)

room('Lights')
sky('#0E1433', '#2B3570', stars=120)
world('#1B2140', 0.35)
sun(0.55, rot=(55, 0, 30), color='#9FB4FF', name='Moon')
save()
