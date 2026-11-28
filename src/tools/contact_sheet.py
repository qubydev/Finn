"""Tile PNG renders into one labelled sheet:  python src/tools/contact_sheet.py <indir> <out.jpg> [cols] [tile_w]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
ind, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
tw = int(sys.argv[4]) if len(sys.argv) > 4 else 320
files = sorted(f for f in os.listdir(ind) if f.endswith('.png'))
ims = [Image.open(os.path.join(ind, f)).convert('RGB') for f in files]
th = int(tw * ims[0].height / ims[0].width)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tw, rows * (th + 26)), (40, 42, 50))
dr = ImageDraw.Draw(sheet)
font = None
for fp in ('/System/Library/Fonts/Helvetica.ttc', 'C:/Windows/Fonts/arial.ttf',
           os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-VF.ttf')):
    try:
        font = ImageFont.truetype(fp, 16); break
    except Exception:
        pass
font = font or ImageFont.load_default()
for i, (f, im) in enumerate(zip(files, ims)):
    x, y = (i % cols) * tw, (i // cols) * (th + 26)
    sheet.paste(im.resize((tw, th)), (x, y + 26))
    dr.text((x + 6, y + 4), os.path.splitext(f)[0], fill=(235, 235, 240), font=font)
sheet.save(out, quality=90)
print('wrote', out)
