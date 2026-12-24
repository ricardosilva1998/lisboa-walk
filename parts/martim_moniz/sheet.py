# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of reference photos, for looking: uv run -q --with pillow python parts/martim_moniz/sheet.py out.jpg cols width n n n ..."""
import pathlib, sys
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parents[2] / 'reference/refs/moniz'; out, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ims = []
for n in sys.argv[4:]:
    f = R / f'martim-moniz-{n}.jpg'
    if f.exists(): i = Image.open(f).convert('RGB'); i.thumbnail((w, w)); ImageDraw.Draw(i).text((6, 6), n, fill=(255, 0, 0), font_size=28); ims.append(i)
rows = [ims[i:i+c] for i in range(0, len(ims), c)]; hs = [max(i.height for i in r) for r in rows]; W = Image.new('RGB', (w*c, sum(hs))); y = 0
for r, h in zip(rows, hs):
    for k, i in enumerate(r): W.paste(i, (k*w, y))
    y += h
W.save(out, quality=88)
