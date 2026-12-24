# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of reference photos: python parts/alfama/sheet.py out.jpg n n n ... (looking only)"""
import sys, pathlib
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parents[2] / 'reference/refs/alfama'; n = [f for f in sys.argv[2:] if (R / f'alfama-castle-{f}.jpg').exists()]; H = 620; ims = []
for k in n: i = Image.open(R / f'alfama-castle-{k}.jpg').convert('RGB'); i = i.resize((round(i.width*H/i.height), H)); ImageDraw.Draw(i).text((6, 4), k, fill=(255, 0, 0), font_size=30); ims.append(i)
rows, row, w = [], [], 0
for i in ims:
    if w + i.width > 2000 and row: rows.append(row); row, w = [], 0
    row.append(i); w += i.width
rows.append(row); S = Image.new('RGB', (max(sum(i.width for i in r) for r in rows), H*len(rows)))
for y, r in enumerate(rows):
    x = 0
    for i in r: S.paste(i, (x, y*H)); x += i.width
S.save(sys.argv[1], quality=85); print(S.size, 'missing', set(sys.argv[2:]) - set(n))
