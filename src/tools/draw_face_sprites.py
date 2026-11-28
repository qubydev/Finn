"""
Draw the 2D face-feature sprite atlases (reference style: navy outlines, dark eye ovals with big highlights,
lid strokes, drawn mouths with tongue / teeth, hatch blush, dread lines, sweat drops).
  python src/tools/draw_face_sprites.py          -> assets/faces/{eyes_m,eyes_f,brows,mouth,fx}.png + atlas.json
Each atlas is a grid of 256 px cells (8 columns). Cell index = row * 8 + col. Index names are in atlas.json and
are what shots use (e.g. expr eye='happy', mouth='grin'). Sprites are drawn as the character's LEFT side; the
right-side decal mirrors them. To add a shape: add a function + its name to the lists below, rerun, rebuild characters.
"""
import json, math, os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'assets', 'faces'); os.makedirs(OUT, exist_ok=True)
SS, CELL, COLS = 4, 256, 8            # supersampling, final cell px, columns
C = CELL * SS
LINE = (30, 26, 58, 255)              # navy outline (matches character outlines)
IRIS = (42, 30, 64, 255)
WHITE = (255, 255, 255, 255)
MOUTH = (88, 20, 36, 255)
TONGUE = (232, 103, 111, 255)
BLUSH = (255, 105, 135, 255)
SWEAT = (154, 216, 255, 255)
DREAD = (90, 110, 214, 255)
TEAR = (150, 210, 255, 230)

def P(x, y):
    return (x * C, y * C)

def stroke(d, pts, w, col=LINE):
    """round-capped polyline (w in cell units)"""
    pts = [P(*p) for p in pts]
    r = w * C / 2
    d.line(pts, fill=col, width=int(w * C), joint='curve')
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

def curve(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / (n - 1) for i in range(n)]]

def ellipse(d, cx, cy, rx, ry, fill=None, outline=None, w=0.0):
    box = [P(cx - rx, cy - ry), P(cx + rx, cy + ry)]
    box = [box[0][0], box[0][1], box[1][0], box[1][1]]
    if outline:
        o = w * C / 2
        d.ellipse([box[0] - o, box[1] - o, box[2] + o, box[3] + o], fill=outline)
    if fill:
        d.ellipse(box, fill=fill)

def poly(d, pts, fill, outline=None, w=0.0):
    if outline:
        stroke(d, pts + [pts[0]], w, outline)
    d.polygon([P(*p) for p in pts], fill=fill)

# ------------------------------------------------------------------ eyes (character's LEFT eye; outer side = +x)
EX, EY, RX, RY = 0.50, 0.56, 0.135, 0.205
def lid(d, fem, y=None, tilt=0.0, w=0.045):
    y = EY - RY - 0.035 if y is None else y
    stroke(d, curve((0.27, y + 0.06 - tilt), (0.50, y - 0.03), (0.75, y + 0.05 + tilt)), w)
    if fem:   # lash flicks at the outer end
        stroke(d, [(0.73, y + 0.05 + tilt), (0.85, y - 0.02 + tilt)], 0.032)
        stroke(d, [(0.69, y + 0.02 + tilt), (0.79, y - 0.06 + tilt)], 0.028)
def iris(d, rx=RX, ry=RY, cx=EX, cy=EY, hl=True):
    ellipse(d, cx, cy, rx, ry, fill=IRIS)
    if hl:
        ellipse(d, cx + rx * 0.30, cy - ry * 0.38, rx * 0.42, ry * 0.30, fill=WHITE)
        ellipse(d, cx - rx * 0.35, cy + ry * 0.45, rx * 0.16, ry * 0.11, fill=WHITE)
def e_normal(d, f): iris(d); lid(d, f)
def e_half(d, f):                      # smug / unimpressed: lid cuts across the top
    iris(d)
    d.rectangle([P(0, 0)[0], P(0, 0)[1], P(1, EY - 0.02)[0], P(1, EY - 0.02)[1]], fill=(0, 0, 0, 0))
    stroke(d, [(0.30, EY - 0.02), (0.72, EY - 0.04)], 0.05)
    if f:
        stroke(d, [(0.71, EY - 0.04), (0.83, EY - 0.10)], 0.03)
def e_closed(d, f): stroke(d, curve((0.30, 0.52), (0.50, 0.64), (0.72, 0.52)), 0.05)       # calm closed (︶)
def e_happy(d, f):  stroke(d, curve((0.30, 0.62), (0.50, 0.44), (0.72, 0.62)), 0.055)      # ^
def e_squeeze(d, f):                                                                           # > (left eye)
    stroke(d, [(0.33, 0.42), (0.68, 0.56), (0.33, 0.70)], 0.055)
def e_shock(d, f):
    ellipse(d, EX, EY, 0.17, 0.20, fill=WHITE, outline=LINE, w=0.045)
    ellipse(d, EX, EY + 0.01, 0.035, 0.040, fill=IRIS)
def e_wide(d, f): iris(d, RX * 1.18, RY * 1.12); lid(d, f, y=EY - RY * 1.12 - 0.05)
def e_angry(d, f):
    iris(d)
    poly(d, [(0.20, 0.20), (0.85, 0.20), (0.85, 0.42), (0.25, 0.53)], (0, 0, 0, 0))
    stroke(d, [(0.27, 0.53), (0.76, 0.40)], 0.055)
def e_sad(d, f):
    iris(d)
    stroke(d, [(0.28, 0.40), (0.74, 0.50)], 0.045)
    if f:
        stroke(d, [(0.73, 0.50), (0.82, 0.46)], 0.03)
def e_teary(d, f):
    iris(d); lid(d, f)
    poly(d, [(0.36, 0.73), (0.64, 0.73), (0.66, 0.80), (0.34, 0.80)], TEAR)
    stroke(d, [(0.35, 0.73), (0.65, 0.73)], 0.02, (90, 150, 220, 255))
def e_dot(d, f): ellipse(d, EX, EY, 0.045, 0.06, fill=IRIS)
def e_line(d, f): stroke(d, [(0.30, 0.57), (0.70, 0.57)], 0.05)                               # wink / blank
def e_look_side(d, f): iris(d, cx=EX + 0.06); lid(d, f)
def e_look_up(d, f): iris(d, cy=EY - 0.04); lid(d, f, y=EY - RY - 0.08)
def e_heart(d, f):
    pts = [(0.5 + 0.17 * 16 * math.sin(t) ** 3 / 16, 0.56 - 0.17 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16)
           for t in [2 * math.pi * i / 60 for i in range(60)]]
    poly(d, pts, (235, 60, 90, 255), LINE, 0.03)
def e_spiral(d, f):
    pts = [(EX + 0.012 * t * math.cos(t), EY + 0.012 * t * math.sin(t)) for t in [i * 0.25 for i in range(56)]]
    stroke(d, pts, 0.03)
EYES = [('normal', e_normal), ('half', e_half), ('closed', e_closed), ('happy', e_happy), ('squeeze', e_squeeze),
        ('shock', e_shock), ('wide', e_wide), ('angry', e_angry), ('sad', e_sad), ('teary', e_teary), ('dot', e_dot),
        ('line', e_line), ('side', e_look_side), ('up', e_look_up), ('heart', e_heart), ('spiral', e_spiral)]

# ------------------------------------------------------------------ brows (left brow; inner = -x)
def b_normal(d): stroke(d, curve((0.25, 0.56), (0.50, 0.46), (0.75, 0.52)), 0.05)
def b_raise(d):  stroke(d, curve((0.25, 0.48), (0.50, 0.32), (0.75, 0.42)), 0.05)
def b_angry(d):  stroke(d, [(0.25, 0.66), (0.75, 0.44)], 0.06)
def b_sad(d):    stroke(d, [(0.25, 0.42), (0.75, 0.60)], 0.05)
def b_flat(d):   stroke(d, [(0.26, 0.54), (0.74, 0.54)], 0.05)
def b_none(d):   pass
BROWS = [('normal', b_normal), ('raise', b_raise), ('angry', b_angry), ('sad', b_sad), ('flat', b_flat), ('none', b_none)]

# ------------------------------------------------------------------ mouths (centred)
def m_smile(d):   stroke(d, curve((0.36, 0.46), (0.50, 0.58), (0.64, 0.46)), 0.04)
def m_line(d):    stroke(d, [(0.40, 0.52), (0.60, 0.52)], 0.04)
def m_frown(d):   stroke(d, curve((0.37, 0.58), (0.50, 0.46), (0.63, 0.58)), 0.04)
def openm(d, w, h, top=0.44, teeth=False, tongue=True, cx=0.5):
    """open mouth: dark interior, tongue / teeth clipped inside, navy outline on top"""
    pts = curve((cx - w, top), (cx, top - 0.02), (cx + w, top), 12) + \
          [(cx + w * math.cos(math.pi * t), top + h * math.sin(math.pi * t)) for t in [i / 30 for i in range(31)]]
    img = d._image
    mask = Image.new('L', img.size, 0); ImageDraw.Draw(mask).polygon([P(*p) for p in pts], fill=255)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    ld.polygon([P(*p) for p in pts], fill=MOUTH)
    if tongue:
        ellipse(ld, cx, top + h * 0.92, w * 0.70, h * 0.42, fill=TONGUE)
    if teeth:
        ld.rectangle([P(cx - w, top - 0.03)[0], P(cx - w, top - 0.03)[1], P(cx + w, top + h * 0.30)[0], P(cx + w, top + h * 0.30)[1]], fill=WHITE)
    img.paste(layer, (0, 0), Image.composite(layer.getchannel('A'), Image.new('L', img.size, 0), mask))
    stroke(d, pts + [pts[0]], 0.035)
def m_talk1(d): openm(d, 0.07, 0.06)
def m_talk2(d): openm(d, 0.085, 0.10)
def m_talk3(d): openm(d, 0.11, 0.15)
def m_grin(d):  openm(d, 0.13, 0.15, top=0.42, teeth=True)
def m_o(d):     ellipse(d, 0.5, 0.52, 0.045, 0.055, fill=MOUTH, outline=LINE, w=0.035)
def m_O(d):     ellipse(d, 0.5, 0.54, 0.075, 0.10, fill=MOUTH, outline=LINE, w=0.04); ellipse(d, 0.5, 0.60, 0.045, 0.03, fill=TONGUE)
def m_wavy(d):
    pts = [(0.34 + 0.32 * i / 40, 0.52 + 0.025 * math.sin(i / 40 * math.pi * 5)) for i in range(41)]
    stroke(d, pts, 0.035)
def m_smirk(d): stroke(d, curve((0.38, 0.54), (0.52, 0.56), (0.65, 0.45)), 0.04)
def m_tongue(d):
    stroke(d, curve((0.36, 0.48), (0.50, 0.56), (0.64, 0.48)), 0.04)
    poly(d, curve((0.50, 0.535), (0.56, 0.66), (0.62, 0.50), 16), TONGUE, LINE, 0.025)
def m_cat(d):
    stroke(d, curve((0.36, 0.49), (0.43, 0.58), (0.50, 0.49)), 0.035); stroke(d, curve((0.50, 0.49), (0.57, 0.58), (0.64, 0.49)), 0.035)
def m_grit(d):
    poly(d, [(0.36, 0.45), (0.64, 0.45), (0.62, 0.60), (0.38, 0.60)], WHITE, LINE, 0.035)
    stroke(d, [(0.37, 0.525), (0.63, 0.525)], 0.02)
    for x in (0.43, 0.50, 0.57):
        stroke(d, [(x, 0.46), (x, 0.59)], 0.018)
def m_sadopen(d):
    pts = [(0.5 + 0.09 * math.cos(math.pi * t), 0.58 - 0.09 * math.sin(math.pi * t)) for t in [i / 30 for i in range(31)]]
    poly(d, pts, MOUTH, LINE, 0.035)
def m_w(d):     stroke(d, [(0.38, 0.48), (0.44, 0.56), (0.50, 0.50), (0.56, 0.56), (0.62, 0.48)], 0.035)
def m_ee(d):    openm(d, 0.12, 0.06, tongue=False, teeth=True)
def m_bigsmile(d): stroke(d, curve((0.32, 0.44), (0.50, 0.64), (0.68, 0.44)), 0.045)
def m_small(d): stroke(d, curve((0.45, 0.50), (0.50, 0.53), (0.55, 0.50)), 0.035)
MOUTHS = [('smile', m_smile), ('line', m_line), ('frown', m_frown), ('talk1', m_talk1), ('talk2', m_talk2), ('talk3', m_talk3),
          ('grin', m_grin), ('o', m_o), ('O', m_O), ('wavy', m_wavy), ('smirk', m_smirk), ('tongue', m_tongue), ('cat', m_cat),
          ('grit', m_grit), ('sadopen', m_sadopen), ('w', m_w), ('ee', m_ee), ('bigsmile', m_bigsmile), ('small', m_small)]

# ------------------------------------------------------------------ fx (cheek / forehead decals) + nose
def fx_blush(d):
    for i in range(4):
        x = 0.30 + i * 0.12
        stroke(d, [(x + 0.06, 0.40), (x - 0.02, 0.62)], 0.035, BLUSH)
def fx_dread(d):
    for i, x in enumerate((0.35, 0.47, 0.59)):
        stroke(d, [(x, 0.22 + 0.04 * (i % 2)), (x, 0.62 - 0.04 * (i % 2))], 0.035, DREAD)
def fx_sweat(d):
    pts = [(0.5 + 0.13 * math.sin(t) * (1 - 0.55 * math.cos(t)) * 0.9, 0.56 - 0.20 * math.cos(t)) for t in [2 * math.pi * i / 50 for i in range(50)]]
    poly(d, pts, SWEAT, LINE, 0.035)
    ellipse(d, 0.47, 0.60, 0.025, 0.04, fill=WHITE)
def fx_tear(d):
    poly(d, [(0.44, 0.15), (0.56, 0.15), (0.60, 0.85), (0.40, 0.85)], TEAR, (90, 150, 220, 255), 0.02)
def fx_vein(d):
    for a in range(4):
        t = math.radians(45 + 90 * a)
        stroke(d, curve((0.5 + 0.06 * math.cos(t), 0.5 + 0.06 * math.sin(t)), (0.5 + 0.16 * math.cos(t + 0.5), 0.5 + 0.16 * math.sin(t + 0.5)),
                        (0.5 + 0.24 * math.cos(t), 0.5 + 0.24 * math.sin(t))), 0.04, (220, 50, 60, 255))
def fx_nose(d):  stroke(d, [(0.50, 0.40), (0.47, 0.58), (0.53, 0.60)], 0.028)
def fx_sparkle(d):
    for (x, y, s) in ((0.4, 0.4, 0.12), (0.62, 0.6, 0.08)):
        poly(d, [(x, y - s), (x + s * 0.25, y - s * 0.25), (x + s, y), (x + s * 0.25, y + s * 0.25), (x, y + s), (x - s * 0.25, y + s * 0.25),
                 (x - s, y), (x - s * 0.25, y - s * 0.25)], (255, 240, 170, 255), LINE, 0.02)
FX = [('blush', fx_blush), ('dread', fx_dread), ('sweat', fx_sweat), ('tear', fx_tear), ('vein', fx_vein), ('nose', fx_nose),
      ('sparkle', fx_sparkle), ('empty', lambda d: None)]

def atlas(name, items, draw_arg=None):
    rows = (len(items) + COLS - 1) // COLS
    img = Image.new('RGBA', (COLS * CELL, rows * CELL), (0, 0, 0, 0))
    for i, (nm, fn) in enumerate(items):
        cell = Image.new('RGBA', (C, C), (0, 0, 0, 0))
        d = ImageDraw.Draw(cell)
        fn(d, draw_arg) if draw_arg is not None else fn(d)
        cell = cell.resize((CELL, CELL), Image.LANCZOS)
        img.paste(cell, ((i % COLS) * CELL, (i // COLS) * CELL))
    img.save(os.path.join(OUT, name + '.png'))
    return {'file': name + '.png', 'cols': COLS, 'rows': rows, 'names': [n for n, _ in items]}

meta = {'eyes_m': atlas('eyes_m', EYES, False), 'eyes_f': atlas('eyes_f', EYES, True), 'brows': atlas('brows', BROWS),
        'mouth': atlas('mouth', MOUTHS), 'fx': atlas('fx', FX)}
json.dump(meta, open(os.path.join(OUT, 'atlas.json'), 'w', encoding='utf-8'), indent=1)
# preview sheet on skin colour
prev = []
for k in ('eyes_f', 'eyes_m', 'brows', 'mouth', 'fx'):
    im = Image.open(os.path.join(OUT, meta[k]['file']))
    bg = Image.new('RGBA', im.size, (243, 238, 228, 255)); bg.alpha_composite(im); prev.append(bg)
W = max(p.width for p in prev); Hh = sum(p.height for p in prev)
sheet = Image.new('RGB', (W, Hh), (243, 238, 228))
y = 0
for p in prev:
    sheet.paste(p.convert('RGB'), (0, y)); y += p.height
sheet.save(os.path.join(OUT, 'preview.jpg'), quality=90)
print('wrote', OUT, {k: len(v['names']) for k, v in meta.items()})
