# Contact sheet: labelled thumbnails of several screenshots on one image (for side-by-side review vs references).
# usage: python contact_sheet.py out.jpg <cols> img1 img2 ...   (env FONT=/path/to/a.ttf for labels; THUMB=480x270)
import os, sys
from PIL import Image, ImageDraw, ImageFont
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
W, H = map(int, os.environ.get('THUMB', '480x270').split('x'))
try: f = ImageFont.truetype(os.environ['FONT'], 18)
except Exception: f = ImageFont.load_default()
rows = (len(files) + cols - 1) // cols; S = Image.new('RGB', (cols * W, rows * (H + 26)), '#1d2436'); d = ImageDraw.Draw(S)
for i, p in enumerate(files):
    im = Image.open(p).convert('RGB'); im.thumbnail((W, H)); x = (i % cols) * W; y = (i // cols) * (H + 26)
    S.paste(im, (x + (W - im.width) // 2, y + 26 + (H - im.height) // 2)); d.text((x + 6, y + 3), os.path.basename(p), fill='#f4f1ea', font=f)
S.save(out, quality=88); print(out, S.size)
