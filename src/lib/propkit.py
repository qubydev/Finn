"""
Prop builders (exec'd after lib/setkit.py). Every function builds one prop around a root empty
named after it and returns that empty, so the prop moves / parents as one piece:
    clip = hair_clip(loc=(0, 0, 0.9), rz=30, parent=desk)
Sizes are real-world metres matched to the characters (Finn is ~1.55 m tall).
"""
V = Vector

def _r(seed):
    return (math.sin(seed * 12.9898 + 78.233) * 43758.5453) % 1.0

# ---- motifs ---------------------------------------------------------------------------------
def hair_clip(loc=(0, 0, 0), rz=0, parent=None, name='HairClip', lying=True, mat='gold'):
    """double-bar hair clip (same shape as the one in the girls' hair; gold = Ivy, pink = Rosie). lying = flat on a surface"""
    g = group(name, loc, rz, parent)
    z = 0.0108 if lying else 0
    for i, dy in enumerate((-0.0125, 0.0125)):
        pts = [(-0.033 + 0.066 * k / 7, dy, z + 0.004 * (1 - (2 * k / 7 - 1) ** 2)) for k in range(8)]
        tube(name + '_bar%d' % i, pts, 0.0108, mat, parent=g, ol=0.0018, nu=12)
    return g

def clip_jar(loc=(0, 0, 0), rz=0, parent=None, n=43, name='ClipJar'):
    """glass jar of gold clips on Finn's desk (n=43 by the end of the story)"""
    g = group(name, loc, rz, parent)
    cyl(name + '_glass', 0.055, 0.13, (0, 0, 0.065), 'glass', parent=g, ol=0.003, bevel=0.01)
    cyl(name + '_lid', 0.058, 0.022, (0, 0, 0.141), 'wood_lt', parent=g, ol=0.003)
    for i in range(n):                    # pile: fill from the bottom in layers
        layer = i // 7; k = i % 7
        a = k / 7 * 2 * math.pi + layer * 0.9 + _r(i) * 0.6
        rad = 0.030 * (0.4 + 0.6 * _r(i + 50)) if k else 0.0
        c = hair_clip((rad * math.cos(a), rad * math.sin(a), 0.004 + layer * 0.016), rz=math.degrees(a) + _r(i + 9) * 90,
                      parent=g, name='%s_clip%02d' % (name, i))
        c.rotation_euler.x = (_r(i + 3) - 0.5) * 0.9
        c.rotation_euler.y = (_r(i + 4) - 0.5) * 0.9
        c.scale = (0.75, 0.75, 0.75)
    return g

def air_vent(loc=(0, 0, 0), rz=0, parent=None, name='AirVent', w=0.46, h=0.26):
    """metal wall grate; loc = centre on the wall surface, faces -Y (rotate with rz)"""
    g = group(name, loc, rz, parent)
    box(name + '_frame', (w, 0.02, h), (0, -0.010, 0), 'metal', parent=g, bevel=0.004, ol=0.003)
    box(name + '_hole', (w - 0.05, 0.006, h - 0.05), (0, -0.021, 0), 'black', parent=g, bevel=0, ol=0)
    ns = 7
    for i in range(ns):
        z = -(h - 0.07) / 2 + (h - 0.07) * i / (ns - 1)
        box('%s_slat%d' % (name, i), (w - 0.05, 0.012, 0.010), (0, -0.026, z), 'metal',
            rot=(-30, 0, 0), parent=g, bevel=0.002, ol=0.0015)
    for sx in (-1, 1):
        cyl(name + '_screw%d' % sx, 0.006, 0.006, (sx * (w / 2 - 0.012), -0.022, 0), 'dgrey',
            rot=(90, 0, 0), parent=g, ol=0)
    return g

def sketchbook(loc=(0, 0, 0), rz=0, parent=None, name='Sketchbook', open_=False):
    """Finn's sketchbook (A4-ish, spiral bound). open_=True: open on an Ivy drawing"""
    g = group(name, loc, rz, parent)
    W, D = 0.22, 0.29
    if not open_:
        box(name + '_cover', (W, D, 0.018), (0, 0, 0.009), 'navy', parent=g, bevel=0.003, ol=0.003)
        box(name + '_pages', (W - 0.006, D - 0.008, 0.012), (0.004, 0, 0.009), 'paper', parent=g, bevel=0.001, ol=0)
        box(name + '_label', (0.10, 0.05, 0.001), (0.01, 0.06, 0.0185), 'paper', parent=g, bevel=0, ol=0.0015)
        text(name + '_title', 'SKETCHES\nKEEP OUT', (0.01, 0.06, 0.0192), 0.013, rot=(0, 0, 0), parent=g)
        for i in range(12):
            y = -D / 2 + 0.02 + (D - 0.04) * i / 11
            tube('%s_ring%d' % (name, i), [(-W / 2 - 0.004, y, 0.0), (-W / 2 - 0.012, y, 0.009), (-W / 2 - 0.004, y, 0.019)],
                 0.0018, 'metal', parent=g, ol=0, nu=8)
        return g
    for s in (-1, 1):            # two pages, slight V
        box('%s_page%d' % (name, s), (W, D, 0.006), (s * (W / 2 + 0.004), 0, 0.006), 'paper',
            rot=(0, -s * 4, 0), parent=g, bevel=0.002, ol=0.002)
        box('%s_back%d' % (name, s), (W + 0.004, D + 0.006, 0.003), (s * (W / 2 + 0.004), 0, 0.0015), 'navy',
            rot=(0, -s * 4, 0), parent=g, bevel=0.001, ol=0.002)
    # pencil sketch of Ivy on the right page: head, hair waves, clip, smile
    cx, cy, z = W / 2 + 0.004, 0.02, 0.0105
    circ = [(cx + 0.045 * math.cos(2 * math.pi * k / 24), cy + 0.050 * math.sin(2 * math.pi * k / 24), z) for k in range(25)]
    tube(name + '_d_head', circ, 0.0012, 'ink', parent=g, ol=0, nu=6, caps=('flat', 'flat'))
    for sx in (-1, 1):
        wave = [(cx + sx * (0.040 + 0.012 * math.sin(k * 1.3)), cy + 0.05 - 0.15 * k / 10, z) for k in range(11)]
        tube('%s_d_hair%d' % (name, sx), wave, 0.0016, 'red', parent=g, ol=0, nu=6)
    tube(name + '_d_smile', [(cx - 0.015, cy - 0.020, z), (cx, cy - 0.028, z), (cx + 0.015, cy - 0.020, z)], 0.0012,
         'ink', parent=g, ol=0, nu=6)
    for sx in (-1, 1):
        ball('%s_d_eye%d' % (name, sx), (0.004, 0.006, 0.001), (cx + sx * 0.016, cy + 0.005, z), 'ink', parent=g, ol=0)
    box(name + '_d_clip', (0.020, 0.008, 0.002), (cx + 0.028, cy + 0.040, z), 'gold', parent=g, bevel=0, ol=0)
    # small doodles on the left page
    for i in range(4):
        hx, hy = -W / 2 + 0.05 + 0.08 * (i % 2), 0.08 - 0.12 * (i // 2)
        tube('%s_d_heart%d' % (name, i), [(hx, hy, z), (hx - 0.012, hy + 0.012, z), (hx, hy + 0.006, z),
                                          (hx + 0.012, hy + 0.012, z), (hx, hy, z)], 0.0011, 'pink', parent=g, ol=0, nu=6)
    return g

def comic(loc=(0, 0, 0), rz=0, parent=None, name='Comic', last_page=True, answered=False):
    """Finn's 8-page comic; shows page 8: a boy and a girl with empty speech bubbles.
    answered=True: Ivy's stick figures, heart and the two filled bubbles"""
    g = group(name, loc, rz, parent)
    W, D = 0.21, 0.29
    for i in range(3):          # stack of pages
        box('%s_sheet%d' % (name, i), (W, D, 0.002), (0.002 * i, -0.002 * i, 0.001 + 0.002 * i), 'paper',
            rot=(0, 0, i * 1.5), parent=g, bevel=0, ol=0.0015)
    z = 0.0075
    # panel borders: 2 small panels top, 1 big bottom
    def frame(x0, y0, x1, y1, nm):
        tube(name + nm, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)], 0.0011, 'ink',
             parent=g, ol=0, nu=6, caps=('flat', 'flat'))
    frame(-0.095, 0.03, -0.005, 0.135, '_p1'); frame(0.005, 0.03, 0.095, 0.135, '_p2'); frame(-0.095, -0.135, 0.095, 0.02, '_p3')
    text(name + '_num', '8', (0.088, 0.138, z), 0.012, rot=(0, 0, 0), parent=g)
    # boy (left, blonde scribble) and girl (right, red scribble), big panel
    for sx, hc in ((-1, 'yellow'), (1, 'red')):
        hx = sx * 0.035
        circ = [(hx + 0.016 * math.cos(2 * math.pi * k / 16), -0.040 + 0.018 * math.sin(2 * math.pi * k / 16), z) for k in range(17)]
        tube('%s_head%d' % (name, sx), circ, 0.0010, 'ink', parent=g, ol=0, nu=6, caps=('flat', 'flat'))
        tube('%s_hair%d' % (name, sx), [(hx - 0.017, -0.034, z), (hx, -0.020, z), (hx + 0.017, -0.034, z)], 0.0022, hc,
             parent=g, ol=0, nu=6)
        tube('%s_body%d' % (name, sx), [(hx, -0.058, z), (hx, -0.100, z)], 0.0010, 'ink', parent=g, ol=0, nu=6)
        # speech bubble above each head
        bx, by = sx * 0.050, 0.000
        bub = [(bx + 0.036 * math.cos(2 * math.pi * k / 20), by + 0.013 * math.sin(2 * math.pi * k / 20), z) for k in range(21)]
        tube('%s_bubble%d' % (name, sx), bub, 0.0010, 'ink', parent=g, ol=0, nu=6, caps=('flat', 'flat'))
        if answered:
            text('%s_says%d' % (name, sx), 'I like you.' if sx < 0 else 'Took you\nlong enough.', (bx, by, z),
                 0.0085, rot=(0, 0, 0), parent=g)
    if answered:   # holding hands + heart
        tube(name + '_hands', [(-0.035, -0.075, z), (0.0, -0.082, z), (0.035, -0.075, z)], 0.0010, 'ink', parent=g, ol=0, nu=6)
        tube(name + '_heart', [(0, -0.024, z), (-0.008, -0.016, z), (0, -0.019, z), (0.008, -0.016, z), (0, -0.024, z)],
             0.0012, 'red', parent=g, ol=0, nu=6)
    return g

def mug(loc=(0, 0, 0), rz=0, parent=None, name='Mug_OkayestArtist'):
    """Finn's mug: WORLD'S OKAYEST ARTIST (text faces -Y at rz=0)"""
    g = group(name, loc, rz, parent)
    cyl(name + '_body', 0.042, 0.10, (0, 0, 0.05), 'white', parent=g, ol=0.003)
    cyl(name + '_coffee', 0.036, 0.004, (0, 0, 0.1005), 'brown', parent=g, ol=0)
    tube(name + '_handle', [(0.040, 0, 0.078), (0.068, 0, 0.070), (0.068, 0, 0.032), (0.040, 0, 0.026)], 0.007, 'white',
         parent=g, ol=0.003, nu=10)
    text(name + '_text', "WORLD'S\nOKAYEST\nARTIST", (0, -0.0425, 0.052), 0.0108, mat='teal', parent=g, wrap_r=0.0425)
    return g

def phone(loc=(0, 0, 0), rz=0, parent=None, name='Phone', lit=True):
    g = group(name, loc, rz, parent)
    box(name + '_body', (0.072, 0.148, 0.009), (0, 0, 0.0045), 'black', parent=g, bevel=0.006, ol=0.002)
    box(name + '_screen', (0.064, 0.136, 0.001), (0, 0, 0.0092), 'screen' if lit else 'dgrey', parent=g, bevel=0, ol=0)
    return g

def phone_call(loc=(0, 0, 0), rz=0, parent=None, name='Phone_Call', caller='Leo'):
    """phone lying flat, screen up, showing an incoming call (caller name, avatar, accept / decline)"""
    g = phone(loc, rz, parent, name)
    z = 0.0098
    cyl(name + '_avatar', 0.016, 0.0006, (0, 0.028, z), 'orange', parent=g, ol=0, bevel=0)
    text(name + '_initial', caller[0], (0, 0.028, z + 0.0006), 0.018, mat='white', rot=(0, 0, 0), parent=g)
    text(name + '_name', caller, (0, -0.004, z), 0.014, mat='ink', rot=(0, 0, 0), parent=g)
    text(name + '_sub', 'incoming call', (0, -0.018, z), 0.006, mat='ink', rot=(0, 0, 0), parent=g)
    cyl(name + '_decline', 0.008, 0.0006, (-0.018, -0.050, z), 'red', parent=g, ol=0, bevel=0)
    cyl(name + '_accept', 0.008, 0.0006, (0.018, -0.050, z), 'green', parent=g, ol=0, bevel=0)
    return g

def phone_text(loc=(0, 0, 0), rz=0, parent=None, name='Phone_Text', sender='Leo', msg="You're welcome, bro."):
    """phone lying flat, screen up, showing one text message"""
    g = phone(loc, rz, parent, name)
    z = 0.0098
    cyl(name + '_avatar', 0.009, 0.0006, (-0.018, 0.052, z), 'orange', parent=g, ol=0, bevel=0)
    text(name + '_from', sender, (0.006, 0.052, z), 0.013, mat='ink', rot=(0, 0, 0), parent=g)
    box(name + '_bubble', (0.058, 0.036, 0.0006), (0.0, 0.016, z), 'white', parent=g, bevel=0.006, ol=0)
    text(name + '_msg', msg.replace(' bro', '\nbro'), (0.0, 0.016, z + 0.0006), 0.0085, mat='ink', rot=(0, 0, 0), parent=g)
    return g

def gamepad(loc=(0, 0, 0), rz=0, parent=None, name='Gamepad'):
    """game controller, front edge toward -Y"""
    g = group(name, loc, rz, parent)
    box(name + '_body', (0.13, 0.065, 0.028), (0, 0, 0.014), 'dgrey', parent=g, bevel=0.012, ol=0.002)
    for sx in (-1, 1):
        cyl('%s_grip%d' % (name, sx), 0.022, 0.026, (sx * 0.055, -0.03, 0.012), 'dgrey', rot=(0, 0, 0), parent=g, ol=0.002)
        cyl('%s_stick%d' % (name, sx), 0.009, 0.012, (sx * 0.025, -0.008, 0.032), 'black', parent=g, ol=0.001)
    for k, (dx, dy, m) in enumerate(((0.045, 0.012, 'green'), (0.055, 0.002, 'red'), (0.035, 0.002, 'blue'), (0.045, -0.008, 'yellow'))):
        cyl('%s_btn%d' % (name, k), 0.004, 0.004, (dx, dy, 0.029), m, parent=g, ol=0)
    return g

def pillow(loc=(0, 0, 0), rz=0, parent=None, name='Pillow'):
    g = group(name, loc, rz, parent)
    box(name + '_body', (0.58, 0.36, 0.14), (0, 0, 0.07), 'white', parent=g, bevel=0.06, ol=0.004)
    return g


def keys(loc=(0, 0, 0), rz=0, parent=None, name='Keys'):
    """Rosie's key ring lying flat: ring, two keys, a little strawberry charm"""
    g = group(name, loc, rz, parent)
    ring = [(0.018 * math.cos(2 * math.pi * k / 24), 0.018 * math.sin(2 * math.pi * k / 24), 0.004) for k in range(25)]
    tube(name + '_ring', ring, 0.0022, 'metal', parent=g, ol=0.0008, nu=8)
    for k, (ang, mat) in enumerate(((-25, 'gold'), (20, 'metal'))):
        kg = group('%s_key%d' % (name, k), (0, 0, 0), ang, g)
        cyl('%s_key%d_head' % (name, k), 0.013, 0.004, (0.0, -0.030, 0.004), mat, parent=kg, ol=0.0008)
        box('%s_key%d_blade' % (name, k), (0.009, 0.040, 0.003), (0.0, -0.062, 0.004), mat, parent=kg, bevel=0.001, ol=0.0008)
        for j in range(3):
            box('%s_key%d_tooth%d' % (name, k, j), (0.004, 0.005, 0.003), (0.006, -0.052 - 0.010 * j, 0.004), mat, parent=kg,
                bevel=0, ol=0)
    ball(name + '_charm', (0.011, 0.011, 0.013), (0.016, 0.026, 0.009), 'red', rot=(90, 0, 0), parent=g, ol=0.0008)
    for j in range(3):
        a = math.radians(-30 + 30 * j)
        ball('%s_leaf%d' % (name, j), (0.005, 0.003, 0.002), (0.016 + 0.006 * math.sin(a), 0.037 + 0.002 * math.cos(a), 0.010),
             'green', parent=g, ol=0)
    return g


def frying_pan(loc=(0, 0, 0), rz=0, parent=None, name='FryingPan'):
    """black pan with two fried eggs, handle toward +X"""
    g = group(name, loc, rz, parent)
    cyl(name + '_body', 0.14, 0.045, (0, 0, 0.0225), 'black', r2=0.12, parent=g, ol=0.003)
    cyl(name + '_in', 0.125, 0.004, (0, 0, 0.044), 'dgrey', parent=g, ol=0)
    for k, (dx, dy) in enumerate(((-0.04, 0.02), (0.05, -0.03))):
        ball('%s_white%d' % (name, k), (0.055, 0.05, 0.008), (dx, dy, 0.048), 'white', parent=g, ol=0.0015)
        ball('%s_yolk%d' % (name, k), (0.02, 0.02, 0.012), (dx, dy, 0.056), 'yellow', parent=g, ol=0.001)
    tube(name + '_handle', [(0.13, 0, 0.035), (0.33, 0, 0.06)], 0.014, 'black', parent=g, ol=0.002, nu=10)
    return g

def fries(loc=(0, 0, 0), rz=0, parent=None, name='Fries'):
    """red fries carton"""
    g = group(name, loc, rz, parent)
    cyl(name + '_box', 0.05, 0.11, (0, 0, 0.055), 'red', r2=0.065, n=4, rot=(0, 0, 45), parent=g, ol=0.002)
    for k in range(11):
        a = 2.4 * k
        box('%s_fry%d' % (name, k), (0.011, 0.011, 0.11), (0.028 * math.cos(a) * (k % 3) / 2, 0.022 * math.sin(a) * (k % 3) / 2, 0.12),
            'yellow', rot=(8 * math.sin(a * 3), 8 * math.cos(a * 2), 0), parent=g, bevel=0.002, ol=0.001)
    return g

def phone_emoji(loc=(0, 0, 0), rz=0, parent=None, name='Phone_Emoji', sender='Rosie'):
    """phone lying flat, screen up: one message from Rosie that is just a flashlight emoji"""
    g = phone(loc, rz, parent, name)
    z = 0.0098
    cyl(name + '_avatar', 0.009, 0.0006, (-0.018, 0.052, z), 'pink', parent=g, ol=0, bevel=0)
    text(name + '_from', sender, (0.006, 0.052, z), 0.013, mat='ink', rot=(0, 0, 0), parent=g)
    box(name + '_bubble', (0.040, 0.040, 0.0006), (0.0, 0.014, z), 'white', parent=g, bevel=0.008, ol=0)
    fg = group(name + '_icon', (0.0, 0.014, z + 0.001), 35, g)
    box(name + '_ib', (0.020, 0.007, 0.002), (-0.003, 0, 0.001), 'red', parent=fg, bevel=0.001, ol=0)
    box(name + '_ih', (0.007, 0.011, 0.002), (0.010, 0, 0.001), 'black', parent=fg, bevel=0.001, ol=0)
    box(name + '_ibeam', (0.010, 0.016, 0.0015), (0.019, 0, 0.0008), 'yellow', parent=fg, bevel=0.001, ol=0)
    return g

def phone_blocked(loc=(0, 0, 0), rz=0, parent=None, name='Phone_Blocked', who='Rosie'):
    """phone lying flat, screen up: contact page with a red BLOCKED label"""
    g = phone(loc, rz, parent, name)
    z = 0.0098
    cyl(name + '_avatar', 0.016, 0.0006, (0, 0.034, z), 'pink', parent=g, ol=0, bevel=0)
    text(name + '_initial', who[0], (0, 0.034, z + 0.0006), 0.018, mat='white', rot=(0, 0, 0), parent=g)
    text(name + '_name', who, (0, 0.004, z), 0.013, mat='ink', rot=(0, 0, 0), parent=g)
    box(name + '_btn', (0.050, 0.016, 0.0006), (0, -0.028, z), 'red', parent=g, bevel=0.004, ol=0)
    text(name + '_blk', 'BLOCKED', (0, -0.028, z + 0.0006), 0.008, mat='white', rot=(0, 0, 0), parent=g)
    return g

def deco_pillows(loc=(0, 0, 0), rz=0, parent=None, name='DecoPillows'):
    """six small decorative cushions in a row (lean them against a headboard)"""
    g = group(name, loc, rz, parent)
    cols = ['pink', 'yellow', 'purple', 'teal', 'orange', 'pink']
    for k in range(6):
        x = -0.75 + 0.3 * k
        box('%s_%d' % (name, k), (0.30, 0.10, 0.30), (x, 0.03 * (k % 2), 0.15), cols[k], rot=(-12, 0, (k - 2.5) * 5), parent=g, bevel=0.05, ol=0.003)
        ball('%s_btn%d' % (name, k), (0.02, 0.01, 0.02), (x, -0.05 + 0.03 * (k % 2), 0.16), 'white', parent=g, ol=0)
    return g

def gaming_pc(loc=(0, 0, 0), rz=0, parent=None, name='GamingPC'):
    """desk gaming setup, screen facing -Y: monitor showing a bright platformer game, RGB keyboard + mouse,
    tower with glowing fans, and a soft blue area light from the screen (lights the player's face at night)"""
    for k, hx, st in (('pc_sky', '#4FA8FF', 1.4), ('pc_ground', '#3FCB5A', 1.3), ('pc_hero', '#FF4E4E', 1.6),
                      ('pc_coin', '#FFD84A', 2.0), ('pc_enemy', '#A35BFF', 1.5), ('pc_plat', '#C9864A', 1.2),
                      ('pc_rgb_m', '#FF3FD2', 3.0), ('pc_rgb_c', '#3FF2FF', 3.0), ('pc_hud', '#FFFFFF', 1.8)):
        if k not in MATS:
            MATS[k] = _flat_mat('M_' + k, hx, st)
    g = group(name, loc, rz, parent)
    # monitor (screen centre z 0.42, 0.62 x 0.36)
    box(name + '_base', (0.24, 0.17, 0.016), (0, 0.13, 0.008), 'dgrey', parent=g, bevel=0.006, ol=0.002)
    box(name + '_neck', (0.045, 0.03, 0.24), (0, 0.15, 0.13), 'dgrey', parent=g, bevel=0.006, ol=0.002)
    box(name + '_bezel', (0.67, 0.035, 0.41), (0, 0.125, 0.42), 'dgrey', parent=g, bevel=0.01, ol=0.003)
    sy = 0.1065
    box(name + '_screen', (0.62, 0.002, 0.36), (0, sy, 0.42), 'pc_sky', parent=g, bevel=0, ol=0, shadow=False)
    gz = lambda z: 0.42 - 0.18 + z                     # screen-bottom relative heights
    box(name + '_ground', (0.62, 0.002, 0.06), (0, sy - 0.002, gz(0.03)), 'pc_ground', parent=g, bevel=0, ol=0, shadow=False)
    for i, (x, z, w) in enumerate(((-0.12, 0.16, 0.12), (0.12, 0.23, 0.14))):
        box('%s_plat%d' % (name, i), (w, 0.002, 0.025), (x, sy - 0.002, gz(z)), 'pc_plat', parent=g, bevel=0, ol=0, shadow=False)
    box(name + '_hero', (0.035, 0.002, 0.05), (-0.2, sy - 0.004, gz(0.085)), 'pc_hero', parent=g, bevel=0, ol=0, shadow=False)
    box(name + '_enemy', (0.04, 0.002, 0.035), (0.05, sy - 0.004, gz(0.078)), 'pc_enemy', parent=g, bevel=0, ol=0, shadow=False)
    for i, (x, z) in enumerate(((-0.14, 0.21), (-0.10, 0.21), (0.10, 0.28), (0.14, 0.28), (0.21, 0.1))):
        cyl('%s_coin%d' % (name, i), 0.011, 0.002, (x, sy - 0.004, gz(z)), 'pc_coin', rot=(90, 0, 0), parent=g, ol=0, bevel=0, n=12, shadow=False)
    text(name + '_hud', 'LV 3   x12', (-0.18, sy - 0.004, gz(0.33)), 0.022, mat='pc_hud', rot=(90, 0, 0), parent=g)
    # keyboard with RGB underglow, mouse on a pad
    box(name + '_kb', (0.44, 0.14, 0.022), (-0.04, -0.13, 0.013), 'dgrey', parent=g, bevel=0.006, ol=0.002)
    box(name + '_kbglow', (0.45, 0.15, 0.004), (-0.04, -0.13, 0.002), 'pc_rgb_m', parent=g, bevel=0, ol=0, shadow=False)
    for r in range(4):
        box('%s_keys%d' % (name, r), (0.40, 0.022, 0.004), (-0.04, -0.18 + r * 0.032, 0.026), 'pc_rgb_c' if r == 0 else 'ink', parent=g, bevel=0.002, ol=0)
    box(name + '_pad', (0.24, 0.2, 0.003), (0.31, -0.13, 0.0015), 'ink', parent=g, bevel=0, ol=0)
    ball(name + '_mouse', (0.032, 0.05, 0.02), (0.31, -0.13, 0.014), 'dgrey', parent=g, ol=0.002, nu=16, nv=8)
    # tower with two glowing fans
    box(name + '_tower', (0.2, 0.42, 0.46), (0.52, 0.08, 0.23), 'dgrey', parent=g, bevel=0.008, ol=0.003)
    for i, z in enumerate((0.33, 0.15)):
        cyl('%s_fan%d' % (name, i), 0.065, 0.006, (0.52, -0.133, z), 'pc_rgb_c' if i == 0 else 'pc_rgb_m', rot=(90, 0, 0), parent=g, ol=0, bevel=0, n=24, shadow=False)
    # the screen's light on the player
    ld = bpy.data.lights.new(name + '_light', 'AREA'); ld.energy = 18.0; ld.size = 0.6; ld.color = (0.55, 0.75, 1.0)
    lo = bpy.data.objects.new(name + '_light', ld); lo.location = (0, 0.06, 0.42); lo.rotation_euler = (math.radians(-90), 0, 0)
    lo.parent = g; COL.objects.link(lo)
    return g

def hot_sauce(loc=(0, 0, 0), rz=0, parent=None, name='HotSauce'):
    g = group(name, loc, rz, parent)
    cyl(name + '_body', 0.025, 0.12, (0, 0, 0.06), 'red', parent=g, ol=0.002)
    cyl(name + '_neck', 0.011, 0.05, (0, 0, 0.145), 'red', parent=g, ol=0.0015)
    cyl(name + '_cap', 0.013, 0.025, (0, 0, 0.18), 'green', parent=g, ol=0.0015)
    box(name + '_label', (0.04, 0.003, 0.05), (0, -0.025, 0.06), 'white', parent=g, bevel=0, ol=0)
    text(name + '_t', 'XXX', (0, -0.027, 0.06), 0.016, mat='red', parent=g)
    return g

def red_cup(loc=(0, 0, 0), rz=0, parent=None, name='RedCup'):
    g = group(name, loc, rz, parent)
    cyl(name + '_cup', 0.045, 0.12, (0, 0, 0.06), 'red', r2=0.033, parent=g, ol=0.002)
    cyl(name + '_rim', 0.046, 0.008, (0, 0, 0.118), 'white', parent=g, ol=0)
    return g

def _img_mat(key, path):
    """flat (emissive) image material for drawings / photos on props"""
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new('M_' + key); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(path, check_existing=True)
    em.inputs['Strength'].default_value = 0.92
    nt.links.new(tx.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs[0])
    MATS[key] = m
    return m

def _sketch_ink(img, w, h, feather=0.035):
    """the pencil drawing as ink on white: paper tint -> 1.0, lines -> graphite, edges fade softly into the page
    (packed into the blend; multiplied onto the page's own paper material, so it reads as drawn ON the page)"""
    key = 'sketchink_' + img
    if key in bpy.data.images:
        return bpy.data.images[key]
    import numpy as np
    src = bpy.data.images.load(os.path.join(ROOT, 'assets', 'sketches', img + '.png'), check_existing=True)
    W_, H_ = src.size
    px = np.array(src.pixels[:], dtype=np.float32).reshape(H_, W_, 4)[:, :, :3]
    lum = px @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    paper = max(0.5, float(np.percentile(lum, 85)))
    ink = np.clip(1.0 - lum / paper, 0, 1)
    ink = np.clip((ink - 0.05) / 0.55, 0, 1) ** 0.8         # strong, readable pencil on a bright page
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    u = (xx + 0.5) / W_; v = (yy + 0.5) / H_
    d = np.minimum(np.minimum(u, 1 - u) * w, np.minimum(v, 1 - v) * h)          # metres to the nearest edge
    rng = np.random.default_rng(len(img))
    wob = np.repeat(np.repeat(rng.uniform(-1, 1, (H_ // 40 + 1, W_ // 40 + 1)), 40, 0), 40, 1)[:H_, :W_]
    t = np.clip((d + 0.006 * wob) / feather, 0, 1)
    fade = t * t * (3 - 2 * t)
    a = ink * fade * 0.92
    out = np.ones((H_, W_, 4), dtype=np.float32)
    for c_, g_ in enumerate((0.10, 0.10, 0.13)):                                 # graphite, a touch cool
        out[:, :, c_] = 1.0 - a * (1.0 - g_)
    im = bpy.data.images.new(key, W_, H_, alpha=False)
    im.pixels.foreach_set(out.ravel())
    im.pack()
    bpy.data.images.remove(src)
    return im

def _sketch_mat(img, w, h):
    """a copy of the page paper material with the drawing multiplied into its colour"""
    key = 'sketchpage_' + img
    if key in MATS:
        return MATS[key]
    m = MATS['paper'].copy(); m.name = 'M_' + key
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type in ('BSDF_PRINCIPLED', 'BSDF_DIFFUSE', 'EMISSION'))
    sock = bs.inputs['Base Color'] if 'Base Color' in bs.inputs else bs.inputs['Color']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = _sketch_ink(img, w, h); tx.interpolation = 'Cubic'
    tx.extension = 'EXTEND'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    if sock.is_linked:
        nt.links.new(sock.links[0].from_socket, mx.inputs['A'])
    else:
        mx.inputs['A'].default_value = sock.default_value
    nt.links.new(tx.outputs['Color'], mx.inputs['B'])
    nt.links.new(mx.outputs['Result'], sock)
    MATS[key] = m
    return m

def sketch_page(loc=(0, 0, 0), rz=0, parent=None, name='SketchPage', img='window', caption=None):
    """Finn's sketchbook lying open: left page with faint lines, right page = a pencil drawing (assets/sketches/<img>.png)
    drawn ON the page: it lies on the tilted right page (same tilt, just above it), uses the page's paper shading with
    the pencil lines multiplied in, and fades out softly toward its edges (no pasted rectangle, nothing cut by the page)"""
    g = group(name, loc, rz, parent)
    box(name + '_cover', (0.62, 0.42, 0.012), (0, 0, 0.006), 'navy', parent=g, bevel=0.004, ol=0.002)
    box(name + '_left', (0.29, 0.40, 0.008), (-0.152, 0, 0.016), 'paper', rot=(0, 2, 0), parent=g, bevel=0.002, ol=0.001)
    box(name + '_right', (0.29, 0.40, 0.008), (0.152, 0, 0.016), 'paper', rot=(0, -2, 0), parent=g, bevel=0.002, ol=0.001)
    for k in range(6):
        box('%s_line%d' % (name, k), (0.2, 0.002, 0.0005), (-0.152, 0.12 - 0.05 * k, 0.0205), 'grey', parent=g, bevel=0, ol=0)
    w, h = 0.27, 0.2025                               # 4:3 like the drawings; the faded edges blend into the 0.29 x 0.40 page
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    pl = bpy.context.active_object; pl.name = name + '_drawing'
    lift = 0.0040 + 0.0006                            # page half-thickness + a hair above it (no z-fighting)
    a = math.radians(-2)
    pl.scale = (w, h, 1)
    pl.rotation_euler = (0, a, 0)
    pl.location = (0.152 + lift * math.sin(a), 0.03 if caption else 0.0, 0.016 + lift * math.cos(a))
    pl.data.materials.append(_sketch_mat(img, w, h)); pl.parent = g
    for c in list(pl.users_collection):
        c.objects.unlink(pl)
    COL.objects.link(pl)
    if caption:
        text(name + '_caption', caption, (0.152, -0.135, 0.0275), 0.022, mat='ink', rot=(0, 0, 0), parent=g)   # above the tilted page (at 0.0212 'stay.' sank under it)
    return g

# ---- kitchen / food ---------------------------------------------------------------------------
def cereal_bowl(loc=(0, 0, 0), rz=0, parent=None, name='CerealBowl', with_spoon=True):
    g = group(name, loc, rz, parent)
    cyl(name + '_bowl', 0.075, 0.06, (0, 0, 0.03), 'teal', r2=0.085, parent=g, ol=0.003)
    cyl(name + '_milk', 0.080, 0.004, (0, 0, 0.0605), 'white', parent=g, ol=0)
    for i in range(16):
        a = _r(i) * 2 * math.pi; rr = 0.06 * math.sqrt(_r(i + 20))
        cyl('%s_o%d' % (name, i), 0.010, 0.006, (rr * math.cos(a), rr * math.sin(a), 0.0645), 'cereal', parent=g, ol=0.001, n=12)
    if with_spoon:
        spoon((0.03, 0.01, 0.068), 35, parent=g, name=name + '_spoon')
    return g

def spoon(loc=(0, 0, 0), rz=0, parent=None, name='Spoon'):
    g = group(name, loc, rz, parent)
    tube(name + '_handle', [(0, 0, 0), (0.09, 0, 0.03), (0.13, 0, 0.05)], 0.004, 'metal', parent=g, ol=0.0015, nu=8)
    ball(name + '_head', (0.022, 0.014, 0.004), (-0.012, 0, -0.002), 'metal', parent=g, ol=0.0015, nu=16, nv=8)
    return g

def cereal_box(loc=(0, 0, 0), rz=0, parent=None, name='CerealBox'):
    g = group(name, loc, rz, parent)
    box(name + '_box', (0.20, 0.07, 0.29), (0, 0, 0.145), 'orange', parent=g, bevel=0.004, ol=0.004)
    text(name + '_logo', "CRUNCH\nO's", (0, -0.0355, 0.19), 0.036, mat='white', parent=g, extrude=0.001)
    for i in range(3):
        cyl('%s_o%d' % (name, i), 0.020, 0.004, (-0.05 + 0.05 * i, -0.036, 0.08), 'cereal', rot=(90, 0, 0), parent=g, ol=0.0015, n=16)
    return g

def pancake_plate(loc=(0, 0, 0), rz=0, parent=None, name='Pancakes'):
    g = group(name, loc, rz, parent)
    cyl(name + '_plate', 0.12, 0.014, (0, 0, 0.007), 'white', parent=g, ol=0.003)
    for i in range(4):
        cyl('%s_cake%d' % (name, i), 0.085, 0.016, (0.003 * _r(i), 0.003 * _r(i + 1), 0.022 + 0.016 * i), 'pancake',
            parent=g, ol=0.002, bevel=0.006)
    box(name + '_butter', (0.03, 0.03, 0.012), (0, 0, 0.092), 'yellow', parent=g, bevel=0.003, ol=0.0015)
    return g

def fork(loc=(0, 0, 0), rz=0, parent=None, name='Fork'):
    g = group(name, loc, rz, parent)
    box(name + '_handle', (0.13, 0.010, 0.004), (0.065, 0, 0.002), 'metal', parent=g, bevel=0.001, ol=0.001)
    for i in range(3):
        box('%s_tine%d' % (name, i), (0.04, 0.003, 0.003), (-0.02, -0.006 + 0.006 * i, 0.002), 'metal', parent=g, bevel=0, ol=0.0008)
    return g

def flour_bag(loc=(0, 0, 0), rz=0, parent=None, name='FlourBag', spilled=False):
    g = group(name, loc, rz, parent)
    box(name + '_bag', (0.16, 0.10, 0.24), (0, 0, 0.12), 'offwhite', parent=g, bevel=0.02, ol=0.004)
    text(name + '_label', 'FLOUR', (0, -0.051, 0.13), 0.035, mat='blue', parent=g, extrude=0.001)
    if spilled:
        for i in range(6):
            ball('%s_puff%d' % (name, i), (0.08 + 0.05 * _r(i), 0.06 + 0.04 * _r(i + 3), 0.012),
                 (0.12 * (_r(i + 7) - 0.5) * 3, 0.12 * (_r(i + 8) - 0.5) * 3, 0.004), 'white', parent=g, ol=0.002)
    return g

def mixing_bowl(loc=(0, 0, 0), rz=0, parent=None, name='MixingBowl'):
    g = group(name, loc, rz, parent)
    cyl(name + '_bowl', 0.09, 0.10, (0, 0, 0.05), 'sky_win', r2=0.13, parent=g, ol=0.003)
    ball(name + '_dough', (0.10, 0.10, 0.035), (0, 0, 0.09), 'offwhite', parent=g, ol=0.002)
    return g

def egg(loc=(0, 0, 0), rz=0, parent=None, name='Egg'):
    g = group(name, loc, rz, parent)
    ball(name + '_shell', (0.021, 0.021, 0.028), (0, 0, 0.028), 'offwhite', parent=g, ol=0.0015, nu=16, nv=10)
    return g

def pizza_box(loc=(0, 0, 0), rz=0, parent=None, name='PizzaBox'):
    g = group(name, loc, rz, parent)
    box(name + '_box', (0.36, 0.36, 0.045), (0, 0, 0.0225), 'cardboard', parent=g, bevel=0.004, ol=0.004)
    text(name + '_logo', 'PIZZA', (0, 0, 0.046), 0.07, mat='red', rot=(0, 0, 0), parent=g)
    return g

def suitcase(loc=(0, 0, 0), rz=0, parent=None, name='Suitcase', color='purple'):
    g = group(name, loc, rz, parent)
    box(name + '_shell', (0.42, 0.22, 0.60), (0, 0, 0.33), color, parent=g, bevel=0.04, ol=0.005)
    for i in range(3):
        box('%s_rib%d' % (name, i), (0.43, 0.225, 0.02), (0, 0, 0.16 + 0.17 * i), color, parent=g, bevel=0.008, ol=0.002)
    tube(name + '_handle', [(-0.08, 0, 0.63), (-0.08, 0, 0.75), (0.08, 0, 0.75), (0.08, 0, 0.63)], 0.010, 'black',
         parent=g, ol=0.002, nu=10)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('%s_wheel%d%d' % (name, sx, sy), 0.025, 0.02, (sx * 0.17, sy * 0.08, 0.025), 'black', rot=(0, 90, 0), parent=g, ol=0.002)
    return g

# ---- school ------------------------------------------------------------------------------------
def lunch_tray(loc=(0, 0, 0), rz=0, parent=None, name='LunchTray', pudding=True):
    g = group(name, loc, rz, parent)
    box(name + '_tray', (0.40, 0.28, 0.02), (0, 0, 0.01), 'orange', parent=g, bevel=0.01, ol=0.003)
    cyl(name + '_plate', 0.08, 0.012, (-0.08, 0, 0.026), 'white', parent=g, ol=0.002)
    ball(name + '_food', (0.06, 0.05, 0.02), (-0.08, 0, 0.035), 'pancake', parent=g, ol=0.002)
    box(name + '_milk', (0.05, 0.05, 0.09), (0.12, 0.07, 0.065), 'white', parent=g, bevel=0.003, ol=0.002)
    if pudding:
        pudding_cup((0.10, -0.05, 0.02), parent=g, name=name + '_pudding')
    return g

def pudding_cup(loc=(0, 0, 0), rz=0, parent=None, name='PuddingCup'):
    g = group(name, loc, rz, parent)
    cyl(name + '_cup', 0.032, 0.05, (0, 0, 0.025), 'white', r2=0.04, parent=g, ol=0.002)
    cyl(name + '_pud', 0.038, 0.004, (0, 0, 0.0505), 'brown', parent=g, ol=0)
    return g

def backpack(loc=(0, 0, 0), rz=0, parent=None, name='Backpack', color='blue'):
    g = group(name, loc, rz, parent)
    box(name + '_body', (0.30, 0.16, 0.40), (0, 0, 0.20), color, parent=g, bevel=0.06, ol=0.005)
    box(name + '_pocket', (0.22, 0.06, 0.16), (0, -0.09, 0.12), color, parent=g, bevel=0.03, ol=0.004)
    tube(name + '_loop', [(-0.04, 0.0, 0.40), (0, 0, 0.44), (0.04, 0, 0.40)], 0.008, 'black', parent=g, ol=0.002, nu=8)
    return g

def markers(loc=(0, 0, 0), rz=0, parent=None, name='Markers', n=6):
    g = group(name, loc, rz, parent)
    cols = ['red', 'blue', 'green', 'yellow', 'purple', 'orange', 'pink', 'teal']
    for i in range(n):
        y = -0.03 * (n - 1) / 2 + 0.03 * i
        cyl('%s_m%d' % (name, i), 0.008, 0.13, (0, y, 0.008), 'white', rot=(0, 90, 0), parent=g, ol=0.0015, n=12)
        cyl('%s_cap%d' % (name, i), 0.009, 0.04, (0.055, y, 0.008), cols[i % len(cols)], rot=(0, 90, 0), parent=g, ol=0.0015, n=12)
    return g

def pencil_case(loc=(0, 0, 0), rz=0, parent=None, name='PencilCase'):
    g = group(name, loc, rz, parent)
    box(name + '_body', (0.22, 0.07, 0.06), (0, 0, 0.03), 'teal', parent=g, bevel=0.025, ol=0.003)
    tube(name + '_zip', [(-0.10, -0.0, 0.061), (0.10, 0.0, 0.061)], 0.003, 'dgrey', parent=g, ol=0, nu=6)
    return g

def pen(loc=(0, 0, 0), rz=0, parent=None, name='Pen'):
    g = group(name, loc, rz, parent)
    cyl(name + '_body', 0.005, 0.14, (0, 0, 0.005), 'blue', rot=(0, 90, 0), parent=g, ol=0.001, n=10)
    cyl(name + '_tip', 0.005, 0.015, (-0.077, 0, 0.005), 'metal', r2=0.001, rot=(0, -90, 0), parent=g, ol=0.001, n=10)
    return g

def promposal_poster(loc=(0, 0, 0), rz=0, parent=None, name='PromposalPoster'):
    """Jace's poster: IVY + JACE = DANCE? with a potato of a soccer ball. Held vertical, faces -Y"""
    g = group(name, loc, rz, parent)
    box(name + '_board', (0.90, 0.008, 0.62), (0, 0, 0), 'white', parent=g, bevel=0.003, ol=0.004)
    text(name + '_t1', 'IVY + JACE', (0.08, -0.0045, 0.14), 0.12, mat='red', parent=g)
    text(name + '_t2', '= DANCE?', (0.08, -0.0045, -0.04), 0.12, mat='navy', parent=g)
    ball(name + '_ball', (0.11, 0.004, 0.085), (-0.30, -0.006, -0.17), 'offwhite', rot=(0, 18, 0), parent=g, ol=0.003)
    for i in range(4):
        ball('%s_spot%d' % (name, i), (0.022, 0.002, 0.018), (-0.30 + 0.05 * (_r(i) - 0.5) * 3, -0.010, -0.17 + 0.04 * (_r(i + 5) - 0.5) * 3),
             'black', parent=g, ol=0)
    for i in range(5):
        a = 2 * math.pi * i / 5
        ball('%s_heart%d' % (name, i), (0.02, 0.002, 0.018), (0.36 * math.cos(a) * 1.1, -0.006, 0.26 * math.sin(a)), 'pink', parent=g, ol=0.001)
    return g

def chips_bag(loc=(0, 0, 0), rz=0, parent=None, name='ChipsBag', crushed=False):
    g = group(name, loc, rz, parent)
    s = (0.20, 0.07, 0.24) if not crushed else (0.22, 0.05, 0.17)
    box(name + '_bag', s, (0, 0, s[2] / 2), 'yellow', parent=g, bevel=0.03, ol=0.004)
    text(name + '_logo', 'CHIPS', (0, -s[1] / 2 - 0.001, s[2] * 0.55), 0.04, mat='red', parent=g)
    return g

# ---- living room / storm ----------------------------------------------------------------------
def board_game(loc=(0, 0, 0), rz=0, parent=None, name='BoardGame'):
    """property board game (storm night): board, dog token, dice, money piles"""
    g = group(name, loc, rz, parent)
    S = 0.50
    box(name + '_board', (S, S, 0.012), (0, 0, 0.006), 'offwhite', parent=g, bevel=0.003, ol=0.003)
    box(name + '_centre', (S * 0.66, S * 0.66, 0.002), (0, 0, 0.0125), 'wall_grn', parent=g, bevel=0, ol=0)
    cols = ['red', 'yellow', 'green', 'blue', 'orange', 'pink', 'purple', 'teal']
    for side in range(4):
        for k in range(8):
            t = -S / 2 + S * 0.17 + (S * 0.66) * (k + 0.5) / 8 - S * 0.0
            x, y = (t, -S * 0.42) if side == 0 else (S * 0.42, t) if side == 1 else (-t, S * 0.42) if side == 2 else (-S * 0.42, -t)
            sz = (S * 0.075, S * 0.03, 0.002) if side % 2 == 0 else (S * 0.03, S * 0.075, 0.002)
            box('%s_prop%d_%d' % (name, side, k), sz, (x, y, 0.0125), cols[(side * 2 + k // 4) % 8], parent=g, bevel=0, ol=0)
    # dog token
    dg = group(name + '_dog', (0.12, -0.20, 0.012), 0, g)
    ball(name + '_dog_body', (0.014, 0.008, 0.008), (0, 0, 0.012), 'metal', parent=dg, ol=0.001)
    ball(name + '_dog_head', (0.007, 0.006, 0.007), (0.013, 0, 0.020), 'metal', parent=dg, ol=0.001)
    for i in range(2):
        box('%s_die%d' % (name, i), (0.025, 0.025, 0.025), (0.05 + 0.04 * i, 0.06, 0.025), 'white', rot=(0, 0, 20 * i),
            parent=g, bevel=0.005, ol=0.0015)
    for i in range(3):
        box('%s_cash%d' % (name, i), (0.09, 0.05, 0.008 + 0.006 * i), (-0.32 - 0.0 * i, -0.12 + 0.07 * i, 0.004 + 0.003 * i),
            ['pink', 'yellow', 'green'][i], parent=g, bevel=0.001, ol=0.0015)
    return g

def candle(loc=(0, 0, 0), rz=0, parent=None, name='Candle', h=0.12, light=True):
    g = group(name, loc, rz, parent)
    cyl(name + '_plate', 0.05, 0.01, (0, 0, 0.005), 'metal', parent=g, ol=0.002)
    cyl(name + '_wax', 0.022, h, (0, 0, 0.01 + h / 2), 'offwhite', parent=g, ol=0.002)
    ball(name + '_flame', (0.008, 0.008, 0.018), (0, 0, 0.01 + h + 0.018), 'flame', parent=g, ol=0, shadow=False)
    if light:
        point(name + '_light', (0, 0, 0.01 + h + 0.05), energy=8, color='#FFB45A', radius=0.02, parent=g)
    return g

def flashlight(loc=(0, 0, 0), rz=0, parent=None, name='Flashlight'):
    g = group(name, loc, rz, parent)
    cyl(name + '_body', 0.018, 0.16, (0, 0, 0.018), 'red', rot=(0, 90, 0), parent=g, ol=0.002)
    cyl(name + '_head', 0.028, 0.05, (0.10, 0, 0.028), 'black', r2=0.02, rot=(0, -90, 0), parent=g, ol=0.002)
    cyl(name + '_lens', 0.026, 0.004, (0.126, 0, 0.028), 'glow', rot=(0, 90, 0), parent=g, ol=0)
    return g

def duvet(loc=(0, 0, 0), rz=0, parent=None, name='Duvet'):
    """a puffy duvet lump lying over one person in bed (origin: bottom centre, long side along Y), pulled up over the face by moving it +Y"""
    g = group(name, loc, rz, parent)
    box(name + '_puff', (0.86, 1.1, 0.26), (0, 0, 0.13), 'pink', parent=g, bevel=0.12, ol=0.004)        # body top ~0.25 above the mattress: the face stays visible
    box(name + '_fold', (0.88, 0.16, 0.28), (0, 0.5, 0.14), 'white', parent=g, bevel=0.07, ol=0.003)   # turned-down cover edge at the head end
    return g

def blanket(loc=(0, 0, 0), rz=0, parent=None, name='Blanket'):
    g = group(name, loc, rz, parent)
    box(name + '_cloth', (1.2, 0.8, 0.04), (0, 0, 0.02), 'pink', parent=g, bevel=0.018, ol=0.004)
    return g

# ---- moving / outside -----------------------------------------------------------------------
def moving_box(loc=(0, 0, 0), rz=0, parent=None, name='MovingBox', size=(0.45, 0.35, 0.32), label='IVY'):
    g = group(name, loc, rz, parent)
    box(name + '_box', size, (0, 0, size[2] / 2), 'cardboard', parent=g, bevel=0.006, ol=0.004)
    box(name + '_tape', (size[0] + 0.002, 0.06, 0.003), (0, 0, size[2] + 0.001), 'cardboard', parent=g, bevel=0, ol=0.0015)
    if label:
        text(name + '_label', label, (0, -size[1] / 2 - 0.002, size[2] * 0.55), 0.06, parent=g)
    return g

def car(loc=(0, 0, 0), rz=0, parent=None, name='Car', color='blue', packed=True):
    """small hatchback, faces +X at rz=0"""
    g = group(name, loc, rz, parent)
    box(name + '_body', (3.6, 1.65, 0.62), (0, 0, 0.55), color, parent=g, bevel=0.14, ol=0.010)
    box(name + '_cabin', (2.1, 1.48, 0.62), (-0.25, 0, 1.12), color, parent=g, bevel=0.16, ol=0.010)
    for sx, w in ((-1, 0.9), (1, 0.9)):
        box('%s_win_side%d' % (name, sx), (1.85, 0.02, 0.42), (-0.25, sx * 0.745, 1.15), 'sky_win', parent=g, bevel=0.06, ol=0.004)
    box(name + '_win_front', (0.02, 1.30, 0.44), (0.80, 0, 1.12), 'sky_win', rot=(0, -28, 0), parent=g, bevel=0.05, ol=0.004)
    box(name + '_win_back', (0.02, 1.30, 0.40), (-1.30, 0, 1.12), 'sky_win', rot=(0, 18, 0), parent=g, bevel=0.05, ol=0.004)
    for sx in (-1, 1):
        for x in (-1.15, 1.15):
            cyl('%s_tyre%d%d' % (name, sx, int(x * 10)), 0.33, 0.24, (x, sx * 0.76, 0.33), 'black', rot=(90, 0, 0), parent=g, ol=0.006)
            cyl('%s_hub%d%d' % (name, sx, int(x * 10)), 0.16, 0.25, (x, sx * 0.76, 0.33), 'metal', rot=(90, 0, 0), parent=g, ol=0)
        ball('%s_lamp%d' % (name, sx), (0.06, 0.18, 0.08), (1.79, sx * 0.55, 0.66), 'yellow', parent=g, ol=0.003)
        box('%s_tail%d' % (name, sx), (0.04, 0.22, 0.10), (-1.80, sx * 0.60, 0.68), 'red', parent=g, bevel=0.02, ol=0.003)
    if packed:
        for i in range(3):
            moving_box((-0.6 + 0.45 * i, 0.0, 0.88), rz=10 * i, parent=g, name='%s_box%d' % (name, i), size=(0.40, 0.40, 0.30))
    return g

def inflatable_guitar(loc=(0, 0, 0), rz=0, parent=None, name='InflatableGuitar'):
    g = group(name, loc, rz, parent)
    ball(name + '_body', (0.22, 0.07, 0.17), (0, 0, 0), 'pink', parent=g, ol=0.004)
    ball(name + '_body2', (0.16, 0.065, 0.13), (0.24, 0, 0.02), 'pink', parent=g, ol=0.004)
    tube(name + '_neck', [(0.36, 0, 0.03), (0.95, 0, 0.10)], 0.035, 'purple', parent=g, ol=0.003, nu=12)
    ball(name + '_hole', (0.06, 0.02, 0.06), (0.10, -0.06, 0.01), 'black', parent=g, ol=0)
    return g

def tree(loc=(0, 0, 0), rz=0, parent=None, name='Tree', h=4.0):
    g = group(name, loc, rz, parent)
    cyl(name + '_trunk', 0.16, h * 0.45, (0, 0, h * 0.225), 'wood_dk', r2=0.12, parent=g, ol=0.008)
    for i in range(5):
        a = 2 * math.pi * i / 5
        ball('%s_leaf%d' % (name, i), (h * 0.22, h * 0.22, h * 0.18), (h * 0.16 * math.cos(a), h * 0.16 * math.sin(a), h * 0.62 + 0.15 * _r(i)),
             'green', parent=g, ol=0.010)
    ball(name + '_leaftop', (h * 0.24, h * 0.24, h * 0.2), (0, 0, h * 0.82), 'green', parent=g, ol=0.010)
    return g

# ---- face / wardrobe accessories (character space: parent to the rig's 'head' bone) ------------
def face_mask(name='Acc_FaceMask', parent=None):
    """green clay face mask for Ivy (2:30). Built on the shared head shape; parent to GirlLead_Rig
    bone 'head' (Object > Parent > Bone, keep transform)"""
    g = group(name, (0, 0, 0), 0, parent)
    b = MeshBuf()
    rings = []
    for i in range(14):
        el = -58 + 88 * i / 13
        ring = []
        for j in range(25):
            az = -72 + 144 * j / 24
            ring.append(surf(az, el, 0.0035)[0])
        rings.append(ring)
    b.add_grid(rings, closed=False)
    # drop faces over the eyes + mouth so they show through
    keep_f, keep_m = [], []
    for f, m in zip(b.f, b.fm):
        c = sum((b.v[k] for k in f), Vector()) / len(f)
        d = (c - HEAD_C).normalized()
        az = math.degrees(math.atan2(d.x, -d.y)); el = math.degrees(math.asin(d.z))
        if (abs(abs(az) - 17) < 10 and abs(el + 4) < 9) or (abs(az) < 13 and abs(el + 27) < 5):
            continue
        keep_f.append(f); keep_m.append(m)
    ob = build_obj(name + '_clay', b.v, keep_f, ['clay'], keep_m)
    ob.parent = g
    return g

def clay_stripe(name='Acc_ClayStripe', parent=None):
    """the clay stripe Ivy leaves down Finn's nose; parent to BlondeBoy_Rig bone 'head'"""
    g = group(name, (0, 0, 0), 0, parent)
    pts = [surf(0, 12 - 30 * k / 7, 0.004)[0] for k in range(8)]
    tube(name + '_clay', pts, [0.008] * 8, 'clay', parent=g, ol=0.0015, nu=10)
    return g

def towel_turban(name='Acc_TowelTurban', parent=None):
    """towel wrapped round Ivy's head; parent to GirlLead_Rig bone 'head'"""
    g = group(name, (0, 0, 0), 0, parent)
    c = HEAD_C + Vector((0, 0.02, 0.10))
    ball(name + '_wrap', (0.245, 0.240, 0.17), c, 'pink', rot=(-14, 0, 0), parent=g, ol=0.006)
    tube(name + '_twist', [c + Vector((-0.20, -0.08, 0.06)), c + Vector((0, -0.21, 0.10)), c + Vector((0.20, -0.08, 0.07))],
         0.05, 'pink', parent=g, ol=0.005, nu=16)
    ball(name + '_top', (0.12, 0.10, 0.08), c + Vector((0.02, 0.02, 0.15)), 'pink', parent=g, ol=0.005)
    return g

def headphones(name='Acc_Headphones', parent=None, r=0.238):
    """over-ear headphones in character space (head centre 0,0,1.335). shot.py "wear" parents them to the head bone"""
    g = group(name, (0, 0, 0), 0, parent)
    c = Vector((0, 0.01, 1.335))
    band = [c + Vector((r * math.cos(math.radians(a)), 0, r * 1.02 * math.sin(math.radians(a)))) for a in range(-8, 189, 6)]
    tube(name + '_band', band, 0.013, 'black', parent=g, ol=0.003, nu=12)
    pad = [c + Vector(((r - 0.012) * math.cos(math.radians(a)), 0, (r - 0.012) * math.sin(math.radians(a)))) for a in range(40, 141, 6)]
    tube(name + '_pad', pad, 0.012, 'dgrey', parent=g, ol=0.002, nu=12)
    for sx in (-1, 1):
        cyl('%s_cup%d' % (name, sx), 0.062, 0.050, c + Vector((sx * (r - 0.010), 0, -0.035)), 'black', rot=(0, 90, 0), parent=g,
            ol=0.003)
        cyl('%s_cushion%d' % (name, sx), 0.054, 0.022, c + Vector((sx * (r - 0.040), 0, -0.035)), 'dgrey', rot=(0, 90, 0),
            parent=g, ol=0.002)
        cyl('%s_logo%d' % (name, sx), 0.026, 0.004, c + Vector((sx * (r + 0.016), 0, -0.035)), 'teal', rot=(0, 90, 0), parent=g,
            ol=0.001)
    return g
