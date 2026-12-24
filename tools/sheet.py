# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet: uv run --with pillow python tools/sheet.py out.jpg a.jpg b.jpg ..."""
import sys
from PIL import Image, ImageDraw
W, H, n = 760, 507, len(sys.argv) - 2
s = Image.new('RGB', (2 * W, (n + 1) // 2 * H)); d = ImageDraw.Draw(s)
for i, p in enumerate(sys.argv[2:]):
    im = Image.open(p).convert('RGB'); im.thumbnail((W, H)); x, y = i % 2 * W, i // 2 * H
    s.paste(im, (x, y)); d.rectangle((x, y, x + 8 * len(p[6:]), y + 13), fill='black'); d.text((x + 3, y + 1), p[6:], fill='yellow')
s.save(sys.argv[1], quality=88)
