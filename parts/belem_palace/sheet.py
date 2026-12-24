# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of downloaded photos.   uv run --with pillow python sheet.py <out.jpg> <columns> <n> [<n>...]"""
import pathlib, sys
from PIL import Image, ImageDraw
M = pathlib.Path(__file__).resolve().parent / 'cache/m'; out, c, ns = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; w = 1800//c; ims = []
for n in ns: m = Image.open(M / f'belem-{n}.jpg').convert('RGB'); m.thumbnail((w, w)); ImageDraw.Draw(m).text((6, 6), n, fill='red', font_size=26, stroke_width=2, stroke_fill='white'); ims.append(m)
rows = [ims[i:i + c] for i in range(0, len(ims), c)]; W = Image.new('RGB', (w*c, sum(max(m.height for m in r) for r in rows))); y = 0
for r in rows: [W.paste(m, (i*w, y)) for i, m in enumerate(r)]; y += max(m.height for m in r)
W.save(out, quality=88)
