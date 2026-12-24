# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# The pictures of shots.mjs on one sheet: uv run --with pillow python parts/metro_trial/sheet.py out.jpg name name ...
import sys
from PIL import Image, ImageDraw
out, names = sys.argv[1], sys.argv[2:]
W, H = 640, 400
sheet = Image.new('RGB', (W * 2, H * ((len(names) + 1) // 2))); d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    x, y = i % 2 * W, i // 2 * H
    sheet.paste(Image.open(f'parts/metro_trial/cache/pics/{n}.jpg').resize((W, H)), (x, y))
    d.rectangle([x, y, x + 180, y + 20], fill=(0, 0, 0)); d.text((x + 6, y + 4), n, fill=(255, 255, 255))
sheet.save(out, quality=88)
