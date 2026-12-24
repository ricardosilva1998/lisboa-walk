# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where closed houses stand and how high, one byte a square metre: app/solid.bin, for app/behind.js. Run again after far/make.sh:
uv run --with numpy --with pillow python parts/sky/solid.py [--look out.png] [--root <package>/site] [--drawn <folder>/map.json,<folder>/cuts.json]
--root: the houses of that package, and the map goes into it. --drawn: what behind.mjs --map found missing there, and what --carve looked through, is open, so that the map holds only what really stands. Every package gets its own that way.
From the roofs of the simple city, also of houses that detailed parts replace: these stand in the same place. Careful on purpose: every house 1 m smaller all round and 1.5 m lower than its lowest edge, ways through are left open."""
import gzip, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[2]; BOX = (-1200, 1100, -950, 1500); FINE = 2      # west, east, south, north; FINE: pixels a metre while drawing
place = lambda n: json.loads((ROOT / f'parts/{n}/place.json').read_text())['outline']
box = lambda x0, x1, y0, y1: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d; FROM = Path(arg('--root', ROOT)).resolve()
OPEN = [box(-5.2, 6.4, -128, -100), box(20, 32, -648, -622), place('carmo'), place('lift'), place('comercio'), box(-7, 7, -7, 7), *json.loads((ROOT / 'parts/sapateiros/place.json').read_text())['hide']]      # Arco do Bandeira, the big arch, the church without a roof, the lift, Praça do Comércio (you look through its arcades), the column, both sides of Rua dos Sapateiros (an empty plot until that place has loaded)
DEEP = [(box(-140, 190, -900, -610), 7), (box(-38, 38, 90, 126), 7)]      # arcades and porches: here only what lies this many metres behind the front counts (Praça do Comércio, the theatre)
w, h = (BOX[1] - BOX[0]) * FINE, (BOX[3] - BOX[2]) * FINE; px = lambda p: [((x - BOX[0]) * FINE, (y - BOX[2]) * FINE) for x, y in p]
S = json.loads((FROM / 'far/data/index.json').read_text())['tile']; tris, ways = [], []
for n, x, y, *_ in json.loads((FROM / 'far/data/index.json').read_text())['tiles']:
    f = FROM / f'far/tiles/{n}.house'
    if not f.exists() or not (BOX[0] - S < x < BOX[1] and BOX[2] - S < y < BOX[3]): continue
    raw = gzip.decompress(f.read_bytes()); k = struct.unpack('<I', raw[:4])[0]; head = json.loads(raw[4:4 + k]); o = 4 + k; n, m, trees = head['n'], head['m'], head['trees']
    p = np.frombuffer(raw, '<u2', 4 * n, o).reshape(n, 4); o += 8 * n + 2 * n + 10 * trees; o += 2 if o % 4 else 0
    c = np.frombuffer(raw, 'u1', n, o); o += 2 * n + (2 if n % 2 else 0); idx = np.frombuffer(raw, '<u4' if n > 65535 else '<u2', m, o).reshape(-1, 3)
    X, Y, Z = p[:, 0] / 125 - S / 2 + x, p[:, 1] / 125 - S / 2 + y, p[:, 2] * .004 - 20
    for t in idx:
        part = c[t[0]]
        if part < 32 or part >= 128: continue
        q = list(zip(X[t], Y[t])); (ways if part >= 96 else tris).append((float(Z[t].min()), q))
im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); tris.sort(key=lambda t: t[0])
for z, q in tris: d.polygon(px(q), fill=max(0, min(255, int((z - 1.5 + 20) * 2))))      # half metres above -20; the highest last
for _, q in ways: d.polygon(px(q), fill=0)
for q in OPEN: d.polygon(px(q), fill=0)
small = lambda im, metres: im.filter(ImageFilter.MinFilter(2 * metres * FINE + 1)); out = small(im, 1)
for q, metres in DEEP: mask = Image.new('L', (w, h)); ImageDraw.Draw(mask).polygon(px(q), fill=255); out.paste(small(im, metres), mask=mask)
a = np.asarray(out).reshape(h // FINE, FINE, w // FINE, FINE).min((1, 3)).copy(); drawn = [q for f in (arg('--drawn') or '').split(',') if f for q in json.loads(Path(f).read_text())]
for x, y, *_ in drawn: a[y - BOX[2], x - BOX[0]] = 0
assert .15 < (a > 0).mean() < .6, (a > 0).mean()
at = lambda x, y: int(a[y - BOX[2], x - BOX[0]]); shut, free = [(-52, -40), (55, -50), (20, -200), (50, -300)], [(0, 0), (36, -112), (35, -200), (10, -150), (130, -50), (25, -700), (26, -636)]; print({q: at(*q) for q in shut + free}); wrong = [q for q in shut if not at(*q)] + [q for q in free if at(*q)]
if arg('--look'): Image.fromarray(a[::-1]).crop((900, 1200, 1900, 2450)).save(arg('--look'))
assert not wrong, wrong
(FROM / 'app/solid.bin').write_bytes(gzip.compress(struct.pack('<4i', *BOX) + a.tobytes(), 9, mtime=0)); print(len(tris), 'roof triangles,', f'{(a > 0).mean():.0%} closed,', len(drawn), 'm2 opened because nothing is drawn there,', (FROM / 'app/solid.bin').stat().st_size // 1000, 'kB')
