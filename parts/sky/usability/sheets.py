# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheets of a tour (visit.mjs): uv run -q --with pillow python parts/sky/usability/sheets.py <folder of the tour> [names of single pictures, for one big sheet]   -> <folder>/sheets/NN.jpg, nine pictures each, name and place on every one"""
import pathlib, sys
from PIL import Image, ImageDraw
d = pathlib.Path(sys.argv[1]); one = sys.argv[2:]; at = {}
for l in (d / 'log.txt').read_text().splitlines():
    q = [s.strip() for s in l.split('|')]
    if len(q) > 3: at[q[0]] = q[1]
f = [d / (n + '.jpg') for n in one] or sorted(d.glob('[0-9]*.jpg')); o = d / 'sheets'; o.mkdir(exist_ok=True)
if not one: [p.unlink() for p in o.glob('[0-9]*.jpg')]
C, W = (2, 900) if one else (3, 640); H = W * 9 // 16; N = len(f) if one else 9
for i in range(0, len(f), N):
    g = f[i:i + N]; s = Image.new('RGB', (C * W, -(-len(g) // C) * H)); w = ImageDraw.Draw(s)
    for k, p in enumerate(g):
        s.paste(Image.open(p).convert('RGB').resize((W, H)), (k % C * W, k // C * H)); t = f'{p.stem}  {at.get(p.stem, "")}'
        x, y = k % C * W + 6, k // C * H + H - 22; w.rectangle((x - 4, y - 2, x + w.textlength(t, font_size=16) + 4, y + 20), fill='black'); w.text((x, y), t, fill='white', font_size=16)
    n = o / ('one.jpg' if one else f'{i // N + 1:02}.jpg'); s.save(n, quality=80); print(n)
