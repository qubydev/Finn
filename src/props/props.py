"""
Props library: every story prop and motif in its own collection (PROP_*), laid out on a grid.
Build:  blender -b --factory-startup -P src/props/props.py
Output: props/props.blend
Use in a shot: File > Link (or Append) > props.blend > Collection > PROP_<name>.
Each collection's instance offset is the prop's own origin, so a linked instance lands at the 3D cursor.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Quaternion

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # .../video1/src
ROOT = os.path.dirname(SRC)                                             # .../video1

def use(rel):
    exec(open(os.path.join(SRC, rel), encoding='utf-8').read(), globals())

NAME = 'Props'
OUT = os.path.join(ROOT, 'props', 'props.blend')
SET_LOOK = 'day_in'
use('lib/setkit.py')
use('lib/propkit.py')

# (collection name, builder, kwargs) ; grid spacing per row
ITEMS = [
    # motifs
    ('HairClip', hair_clip, {}),
    ('HairClip_Pink', hair_clip, dict(mat='pink')),          # Rosie's clip (crush_roommate)
    ('ClipJar_Few', clip_jar, dict(n=8)),
    ('ClipJar_Full', clip_jar, dict(n=43)),
    ('AirVent', air_vent, {}),
    ('Sketchbook_Closed', sketchbook, {}),
    ('Sketchbook_Open', sketchbook, dict(open_=True)),
    ('Comic_Blank', comic, {}),
    ('Comic_Answered', comic, dict(answered=True)),
    ('Mug_OkayestArtist', mug, {}),
    ('Phone', phone, {}),
    ('Phone_Call', phone_call, {}),
    ('Phone_Text', phone_text, {}),
    ('Gamepad', gamepad, {}),
    ('GamingPC', gaming_pc, {}),
    ('Pillow', pillow, {}),
    ('Keys', keys, {}),
    ('FryingPan', frying_pan, {}),
    ('Fries', fries, {}),
    ('Phone_Call_Landlord', phone_call, dict(caller='Landlord')),
    ('Phone_Call_LeoRing', phone_call, dict(caller='Leo')),
    ('Phone_Emoji', phone_emoji, {}),
    ('Phone_Blocked', phone_blocked, {}),
    ('DecoPillows', deco_pillows, {}),
    ('HotSauce', hot_sauce, {}),
    ('RedCup', red_cup, {}),
    ('MovingBox_Rosie', moving_box, dict(label='ROSIE')),
    ('Sketch_Window', sketch_page, dict(img='window')),
    ('Sketch_Laugh', sketch_page, dict(img='laugh')),
    ('Sketch_Hoodie', sketch_page, dict(img='hoodie')),
    ('Sketch_Dance', sketch_page, dict(img='dance')),
    ('Sketch_Sleep', sketch_page, dict(img='sleep', caption="I wish she'd stay.")),
    # kitchen
    ('CerealBowl', cereal_bowl, {}),
    ('CerealBox', cereal_box, {}),
    ('Spoon', spoon, {}),
    ('Pancakes', pancake_plate, {}),
    ('Fork', fork, {}),
    ('FlourBag', flour_bag, {}),
    ('FlourBag_Spilled', flour_bag, dict(spilled=True)),
    ('MixingBowl', mixing_bowl, {}),
    ('Egg', egg, {}),
    ('PizzaBox', pizza_box, {}),
    ('Suitcase_Purple', suitcase, dict(color='purple')),
    ('Suitcase_Teal', suitcase, dict(color='teal')),
    # school
    ('LunchTray', lunch_tray, {}),
    ('PuddingCup', pudding_cup, {}),
    ('Backpack', backpack, {}),
    ('Markers', markers, {}),
    ('PencilCase', pencil_case, {}),
    ('Pen', pen, {}),
    ('PromposalPoster', promposal_poster, {}),
    ('ChipsBag', chips_bag, {}),
    ('ChipsBag_Crushed', chips_bag, dict(crushed=True)),
    # storm night
    ('BoardGame', board_game, {}),
    ('Candle', candle, {}),
    ('Flashlight', flashlight, {}),
    ('Blanket', blanket, {}),
    ('Duvet', duvet, {}),
    # moving / outside
    ('MovingBox', moving_box, {}),
    ('InflatableGuitar', inflatable_guitar, {}),
    ('Car', car, {}),
    ('Tree', tree, {}),
    # character accessories (character space)
    ('Acc_FaceMask', None, {}),
    ('Acc_ClayStripe', None, {}),
    ('Acc_TowelTurban', None, {}),
    ('Acc_Headphones', None, {}),
]
BIG = {'Car': 5.0, 'Tree': 3.0, 'Blanket': 1.5, 'Duvet': 1.5, 'PromposalPoster': 1.2, 'Acc_FaceMask': 0.8,
       'Acc_ClayStripe': 0.8, 'Acc_TowelTurban': 0.8, 'Acc_Headphones': 0.8, 'DecoPillows': 2.0, 'GamingPC': 1.4}

x, y, row_h = 0.0, 0.0, 0.0
for nm, fn, kw in ITEMS:
    w = BIG.get(nm, 0.6)
    if x + w > 6.0:
        x = 0.0; y += row_h; row_h = 0.0
    c = room('PROP_' + nm)
    loc = Vector((x + w / 2, y + w / 2, 0))
    if fn is None:
        g = {'Acc_FaceMask': face_mask, 'Acc_ClayStripe': clay_stripe, 'Acc_TowelTurban': towel_turban,
             'Acc_Headphones': headphones}[nm](name=nm)
        g.location = loc
    else:
        g = fn(loc=tuple(loc), name=nm, **kw)
    if nm == 'PromposalPoster':
        g.location.z = 0.31
    c.instance_offset = loc
    x += w; row_h = max(row_h, w)

room('Lights')
world()
sun()
cam('CAM_Overview', (3.0, -6.5, 6.5), (3.0, 3.0, 0.0), lens=30)
save()
