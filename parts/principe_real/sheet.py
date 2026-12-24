# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of photos, only to look at: uv run -q --with pillow python parts/principe_real/sheet.py <out.jpg> <numbers...>   (3 a row, from cache/ref)"""
import pathlib, sys
from PIL import Image, ImageDraw
H = pathlib.Path(__file__).resolve().parent; W, T = 640, 480; ns = sys.argv[2:]; S = Image.new('RGB', (W * 3, T * -(-len(ns) // 3)))
for i, n in enumerate(ns):
    q = Image.open(H / f'cache/ref/principe-real-{n}.jpg').convert('RGB'); q.thumbnail((W, T)); x, y = i % 3 * W, i // 3 * T; S.paste(q, (x, y)); ImageDraw.Draw(S).text((x + 6, y + 6), n, fill='red', font_size=30)
S.save(sys.argv[1], quality=85)
