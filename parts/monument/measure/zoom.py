# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""zoom.py photo x0 y0 x1 y1 out [step]: crop in photo pixels, enlarged, with a labelled pixel grid."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys
from PIL import Image, ImageDraw
p, x0, y0, x1, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
im = Image.open(p if '/' in p else f'reference/refs/{p}.jpg').convert('RGB').crop((x0, y0, x1, y1))
k = max(1, min(8, 1500 // max(x1 - x0, y1 - y0)))
im = im.resize((im.width * k, im.height * k), Image.LANCZOS); d = ImageDraw.Draw(im)
step = int(sys.argv[7]) if len(sys.argv) > 7 else max(10, (x1 - x0) // 10 // 10 * 10 or 10)
for x in range(-(-x0 // step) * step, x1, step):
    d.line([((x - x0) * k, 0), ((x - x0) * k, im.height)], fill=(255, 0, 0), width=1); d.text(((x - x0) * k + 2, 2), str(x), fill=(255, 255, 0))
for y in range(-(-y0 // step) * step, y1, step):
    d.line([(0, (y - y0) * k), (im.width, (y - y0) * k)], fill=(255, 0, 0), width=1); d.text((2, (y - y0) * k + 2), str(y), fill=(255, 255, 0))
im.save(out, quality=90)
