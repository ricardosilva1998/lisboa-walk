# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of pictures for comparing.   ./run.sh sheet.py out.jpg columns cell_width file ..."""
import sys, pathlib
from PIL import Image, ImageDraw
out, c, w, *f = sys.argv[1:]; c, w = int(c), int(w); I = []
for p in f: i = Image.open(p).convert('RGB'); i = i.resize((w, round(w*i.height/i.width))); i = i.crop((0, 0, w, min(i.height, w))); ImageDraw.Draw(i).text((6, 4), pathlib.Path(p).stem.split('-')[-1], fill='yellow', stroke_fill='black', stroke_width=2, font_size=22); I.append(i)
rows = [I[k:k + c] for k in range(0, len(I), c)]; H = [max(i.height for i in r) for r in rows]; s = Image.new('RGB', (c*w, sum(H))); y = 0
for r, h in zip(rows, H):
    for k, i in enumerate(r): s.paste(i, (k*w, y))
    y += h
s.save(out, quality=85)
