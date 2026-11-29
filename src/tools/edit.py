"""
Cut an episode together: shot frames (in shots.json order) + voice-over + burned-in subtitles.
  python src/tools/edit.py episode1 [--preview] [--from s001 --to s016] [--out name]
Subtitles: reference style - 2..3 words at a time, Montserrat ExtraBold, white with a thick dark outline,
centred in the lower third, timed to the words (audio/timeline.json).
A shot with no finished render yet is filled with its preview / still (or black) so timing stays right.
Edit-only effects (shot.py renders nothing for these):
  {'fx': 'rewind', 'rewind': [ta, tb]}  plays the part's footage from tb back to ta, speeding up, black & white, VHS look
  {'fade_in': sec}                       the shot fades up from black
  {'fade_out': sec}                      the shot's last seconds fade down to black
Output: <episode>/edit/<name>.mp4
"""
import json, os, sys, subprocess, shutil, re
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sysutil import video_codec, audio_codec   # VideoToolbox/aac_at on macOS, NVENC or libx264 + aac elsewhere

EP = sys.argv[1]
PREVIEW = '--preview' in sys.argv
DRAFT = '--draft' in sys.argv
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def project_dir(name):
    """a project name (folder in projects/) or a path"""
    p = os.path.join(ROOT, 'projects', name)
    return p if os.path.isdir(p) else os.path.abspath(name)
EPD = project_dir(EP)
# a part folder (projects/<project>/partN) uses its project's audio
AUD = os.path.join(EPD, 'audio') if os.path.isdir(os.path.join(EPD, 'audio')) else os.path.join(os.path.dirname(EPD), 'audio')
FPS = 24
RES = arg('--res')                     # frames rendered with render_queue.py --res WxH (own folders, own output size)
W, H = (1280, 720) if DRAFT else (960, 540) if PREVIEW else (1920, 1080)
if RES:
    W, H = [int(v) for v in RES.lower().split('x')]
    W, H = W + W % 2, H + H % 2       # h264 needs even sizes
shots = json.load(open(os.path.join(EPD, 'shots.json'), encoding='utf-8'))
ALL = list(shots)
names = [s['name'] for s in shots]
a, b = names.index(arg('--from', names[0])), names.index(arg('--to', names[-1]))
shots = shots[a:b + 1]
if arg('--seconds'):                   # only the shots that start within the first N seconds of this part
    lim = shots[0]['t0'] + float(arg('--seconds'))
    shots = [s for s in shots if s['t0'] < lim]
tl = json.load(open(os.path.join(AUD, 'timeline.json'), encoding='utf-8'))
T0, T1 = shots[0]['t0'], shots[-1]['t1']

# ---- subtitle chunks -------------------------------------------------------------------------------
words = [w for l in tl if l['spk'] != 'SFX' for w in l['words']]          # sound effects get no subtitles
chunks, cur = [], []
for w, s, e in words:
    cur.append((w, s, e))
    txt = ' '.join(x[0] for x in cur)
    if len(cur) >= 3 or len(txt) > 16 or re.search(r'[.,!?…]["”]?$', w):
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)
subs = []
for i, c in enumerate(chunks):
    s, e = c[0][1], c[-1][2]
    nxt = chunks[i + 1][0][1] if i + 1 < len(chunks) else e + 0.6
    subs.append((s, min(nxt, e + 0.5), ' '.join(x[0] for x in c)))
# show dialogue quotes like the reference
spk_of = {}
for l in tl:
    for w in l['words']:
        spk_of[(w[1], w[0])] = l['spk']

FONT = ImageFont.truetype(os.path.join(ROOT, 'assets', 'fonts', 'Montserrat-VF.ttf'), int(H * 0.058))
FONT.set_variation_by_name('ExtraBold')
def sub_at(t):
    for s, e, txt in subs:
        if s <= t < e:
            return txt
    return None

_cache = {}
def burn(img, txt):
    if not txt:
        return img
    if txt not in _cache:
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        sw = max(2, int(H * 0.0065))
        bb = d.textbbox((0, 0), txt, font=FONT, stroke_width=sw)
        x = (W - (bb[2] - bb[0])) // 2
        y = int(H * 0.80) - (bb[3] - bb[1]) // 2
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x + 3, y + 4), txt, font=FONT, fill=(0, 0, 0, 140), stroke_width=sw, stroke_fill=(0, 0, 0, 140))
        layer = Image.alpha_composite(sh, layer)
        d = ImageDraw.Draw(layer)
        d.text((x, y), txt, font=FONT, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(12, 12, 22, 255))
        _cache[txt] = layer
    return Image.alpha_composite(img.convert('RGBA'), _cache[txt]).convert('RGB')

# ---- frames ---------------------------------------------------------------------------------------
tmp = os.path.join(EPD, 'edit', '_frames'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
n = 0
NTOT = sum(max(1, int(round((s['t1'] - s['t0']) * FPS))) for s in shots)
PROG = os.path.join(EPD, 'renders', 'progress.txt')
def prog(txt):
    open(PROG, 'w', encoding='utf-8').write(txt + '\n')
def src_dir(s):
    nf = max(1, int(round((s['t1'] - s['t0']) * FPS)))
    cands = ([os.path.join(EPD, 'renders', s['name'] + ('_draft' if DRAFT else '_preview' if PREVIEW else '') + '_' + RES)] if RES else []) + [os.path.join(EPD, 'renders', s['name'] + ('_draft' if DRAFT else '_preview' if PREVIEW else '')), os.path.join(EPD, 'renders', s['name']),
             os.path.join(EPD, 'renders', s['name'] + '_draft'), os.path.join(EPD, 'renders', s['name'] + '_preview')]
    for c in cands:
        # complete = the last frame exists (draft renders are every other frame: 0001, 0003, ...)
        if os.path.isdir(c) and (os.path.exists(os.path.join(c, '%04d.png' % nf)) or os.path.exists(os.path.join(c, '%04d.png' % (nf - 1)))):
            return c
    return None

def frame_at(t):
    """the rendered frame of the part at time t (any shot, not only the ones being cut), or None"""
    for x in ALL:
        if x['t0'] <= t < x['t1'] and not x.get('fx'):
            d = src_dir(x)
            if not d:
                return None
            i = int((t - x['t0']) * FPS) + 1
            for k in (i, i - 1, i + 1):
                fp = os.path.join(d, '%04d.png' % k)
                if os.path.exists(fp):
                    return Image.open(fp).convert('RGB')
            return None
    return None

from PIL import ImageOps, ImageEnhance, ImageFilter
import random as _rnd
def rewind_frame(s, i, nf):
    """frame i of a rewind shot: footage from tb back to ta, accelerating, black & white, VHS tracking lines + a ◀◀ badge"""
    ta, tb = s['rewind']
    u = i / max(1, nf - 1)
    t = tb - (tb - ta) * (u ** 1.6)                      # starts slow, then flies back
    img = frame_at(min(max(t, ta), tb - 1e-3)) or Image.new('RGB', (W, H), (0, 0, 0))
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    g = ImageEnhance.Contrast(ImageOps.grayscale(img)).enhance(1.35)
    g = ImageEnhance.Brightness(g).enhance(0.92)
    r = _rnd.Random(i * 7919)
    px = g.load()
    for _ in range(2):                                   # tracking bands: a few rows shifted and brightened
        y0 = r.randrange(0, H); hh = r.randrange(max(2, H // 90), max(4, H // 30)); sh = r.randrange(-W // 25, W // 25)
        band = g.crop((0, y0, W, min(H, y0 + hh)))
        band = ImageEnhance.Brightness(band).enhance(1.5)
        g.paste(band, (sh, y0))
    noise = Image.effect_noise((W, H), 38).convert('L')
    g = Image.blend(g, noise, 0.10)
    out = g.convert('RGB')
    d = ImageDraw.Draw(out)
    sz = int(H * 0.06); x0, y0 = int(W * 0.05), int(H * 0.07)
    if (i // 6) % 2 == 0:                                # blinking ◀◀ REWIND
        for k in range(2):
            ox = x0 + k * int(sz * 0.75)
            d.polygon([(ox + sz * 0.75, y0), (ox + sz * 0.75, y0 + sz), (ox, y0 + sz / 2)], fill=(255, 255, 255))
        f2 = ImageFont.truetype(os.path.join(ROOT, 'assets', 'fonts', 'Montserrat-VF.ttf'), int(sz * 0.8))
        f2.set_variation_by_name('ExtraBold')
        d.text((x0 + int(sz * 1.75), y0 + int(sz * 0.05)), 'REWIND', font=f2, fill=(255, 255, 255))
    if nf - i <= 3:                                      # last frames dip to black (the next shot fades in)
        out = ImageEnhance.Brightness(out).enhance((nf - i - 1) / 3.0)
    return out

for s in shots:
    nf = max(1, int(round((s['t1'] - s['t0']) * FPS)))
    if s.get('fx') == 'rewind':
        for i in range(nf):
            rewind_frame(s, i, nf).save(os.path.join(tmp, '%05d.jpg' % n), quality=93)
            n += 1
        print(s['name'], 'rewind', s['rewind'], nf)
        continue
    src = src_dir(s)
    still = os.path.join(EPD, 'renders', s['name'] + '_still.png')
    last = None
    for i in range(nf):
        if src:
            fp = os.path.join(src, '%04d.png' % (i + 1))
            if os.path.exists(fp):
                last = Image.open(fp).convert('RGB')
            img = last.copy() if last else Image.new('RGB', (W, H), (0, 0, 0))   # skipped draft frame: hold the previous one
        elif os.path.exists(still):
            img = Image.open(still).convert('RGB')
        else:
            img = Image.new('RGB', (W, H), (0, 0, 0))
        if img.size != (W, H):
            img = img.resize((W, H), Image.LANCZOS)
        t = s['t0'] + i / FPS
        if s.get('fade_in') and i / FPS < s['fade_in']:
            img = ImageEnhance.Brightness(img).enhance((i / FPS / s['fade_in']) ** 1.5)
        if s.get('fade_out') and (nf - 1 - i) / FPS < s['fade_out']:
            img = ImageEnhance.Brightness(img).enhance(max(0.0, (nf - 1 - i) / FPS / s['fade_out']) ** 1.5)
        img = burn(img, sub_at(t))
        img.save(os.path.join(tmp, '%05d.jpg' % n), quality=93)
        n += 1
        if n % 12 == 0:
            prog('EDIT step 1/2: subtitles + frames  %d/%d (%.0f%%)' % (n, NTOT, 100.0 * n / NTOT))
    print(s['name'], 'from', src or ('still' if os.path.exists(still) else 'black'), nf)

out = os.path.join(EPD, 'edit', arg('--out', '%s_%s_%s%s' % (os.path.basename(EPD), shots[0]['name'], shots[-1]['name'], '_draft' if DRAFT else '_preview' if PREVIEW else '')) + '.mp4')
cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-progress', 'pipe:1', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.jpg'),
       '-t', '%.3f' % (n / FPS), '-ss', '%.3f' % T0, '-i', os.path.join(AUD, 'vo.wav'),
       '-map', '0:v', '-map', '1:a'] + video_codec('6M' if DRAFT else '14M') + ['-pix_fmt', 'yuv420p'] + audio_codec('192k') + ['-shortest', out]
pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True)
for line in pr.stdout:
    if line.startswith('frame='):
        f = int(line.split('=')[1])
        prog('EDIT step 2/2: encoding video  %d/%d frames (%.0f%%)' % (f, n, 100.0 * f / max(1, n)))
if pr.wait() != 0:
    raise SystemExit('ffmpeg failed')
prog('EDIT DONE -> %s' % out)
shutil.rmtree(tmp, ignore_errors=True)
print('WROTE', out, '%.1fs' % (n / FPS))
