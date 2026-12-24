# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""quad.py photo out zoom  x0 y0 x1 y1  [x0 y0 x1 y1 ...]: several gridded crops side by side."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys
from PIL import Image, ImageDraw
p, out, k = sys.argv[1], sys.argv[2], int(sys.argv[3]); a = list(map(int, sys.argv[4:])); ims = []
src = Image.open(f'reference/refs/{p}.jpg').convert('RGB')
for i in range(0, len(a), 4):
    x0, y0, x1, y1 = a[i:i + 4]; im = src.crop((x0, y0, x1, y1)); im = im.resize((im.width * k, im.height * k), Image.LANCZOS); d = ImageDraw.Draw(im); st = 10 if k >= 3 else 20
    for x in range(-(-x0 // st) * st, x1, st): d.line([((x - x0) * k, 0), ((x - x0) * k, im.height)], fill=(255, 0, 0)); d.text(((x - x0) * k + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(-(-y0 // st) * st, y1, st): d.line([(0, (y - y0) * k), (im.width, (y - y0) * k)], fill=(255, 0, 0)); d.text((2, (y - y0) * k + 2), str(y), fill=(255, 255, 0))
    ims.append(im)
s = Image.new('RGB', (sum(i.width for i in ims) + 6 * len(ims), max(i.height for i in ims)), (0, 0, 0)); x = 0
for i in ims: s.paste(i, (x, 0)); x += i.width + 6
s.save(out, quality=88); print(s.size)
