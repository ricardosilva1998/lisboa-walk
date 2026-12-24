# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Checks the model on the photos. uv run --with numpy --with pillow python parts/east/east_overlay.py <photo> <render.png> <scratch folder>
render.png: preview.py --photo <photo> --clay --width <width of the photo, at most 3840>. For every window, dormer and piece of cornice the same patch of wall is cut
from render and photo through the solved camera, flat at 40 px per metre, and the shift that lays their edges on each other is the error (to the right, up; metres).
Patches hidden by trees, people or poles match badly and are left out (score). Roof lines were read by hand. The pictures hold photo pixels: refused inside the project."""
import pathlib, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.dont_write_bytecode = True
from east_cameras import CAMS, FILE, project, hit
from east_houses import *
PX, REACH, SCORE = 40, .6, .5
WRAPPED = {'208': ('N', 10, 21), '1058': ('S', 1, 27)}              # bays behind scaffold sheet or trees in that photo
LN, UP = FRONTS['N'].len, np.array([0, 0, FIRE_UP]); T = lambda name, d, k=0: (-UNITS[name]['ridge'][k][0], d, UNITS[name]['ridge'][k][1])      # point of the ridge
# roof points read by hand: name, block, point of the model, pixel in the photo
PICKS = {'208': [('ridge N22-24', 'N', T('N22', 68), (1350, 1550)), ('ridge N25-27', 'N', T('N25', 78), (1700, 1553.5)), ('ridge S1-3, its top', 'S', T('S01', RIDGE['S01'][0]), (2402, 1552.5)), ('ridge S4-6, hipped end', 'S', T('S04', 11.85 + NOTCH), (2729, 1553)),
                 ('ridge S7-9, hipped end', 'S', T('S07', 29.07 - NOTCH), (2975, 1559.6)), ('ridge S10-12, hipped end', 'S', T('S10', 29.07 + NOTCH), (3266.7, 1558.3)), ('fire wall 6/7, top', 'S', T('S04', 20.28) + UP, (2835, 1539)), ('fire wall 6/7, bend', 'S', (-1.42, 20.28, 18.55), (2902, 1595))],
         '1091': [('ridge N1-9', 'N', T('N07', 22), (1537.5, 805.6)), ('ridge N10-12', 'N', T('N10', 36), (1850, 805.6)), ('ridge N22-24', 'N', T('N22', 72), (2625, 820)), ('ridge N25-27, its end', 'N', T('N25', LN - RIDGE['N25'][0]), (2850, 835.6))],
         '1058': [('ridge N1-9', 'N', T('N07', 20), (2258, 878)), ('ridge N10-12', 'N', T('N10', 35), (2375, 885.8)), ('ridge N22-24', 'N', T('N22', 71), (2666.7, 910)), ('ridge N25-27, its end', 'N', T('N25', LN - RIDGE['N25'][0]), (2757, 922.5))],
         '1054': [('ridge N1-9', 'N', T('N04', 16), (622, 211)), ('ridge N10-12', 'N', T('N10', 35), (800, 231)), ('ridge N22-24', 'N', T('N22', 70), (1200, 291)), ('ridge N25-27, its end', 'N', T('N25', LN - RIDGE['N25'][0]), (1322, 316.7))]}

def patch(im, cam, F, o, d, z):
    """Piece of the plane o in front of the wall, seen straight on; d and z are ranges."""
    D, Z = np.meshgrid(np.arange(d[0], d[1], 1 / PX), np.arange(z[1], z[0], -1 / PX)); P = F.a[0] + F.u[0] * D + F.n[0] * o, F.a[1] + F.u[1] * D + F.n[1] * o, Z
    q = project(cam, np.stack(P, -1)) * (im.shape[1] / cam[6]); x, y = q[..., 0], q[..., 1]
    if not np.isfinite(q).all() or x.min() < 1 or y.min() < 1 or x.max() > im.shape[1] - 2 or y.max() > im.shape[0] - 2: return None
    i, j = y.astype(int), x.astype(int); a, b = y - i, x - j; return (im[i, j] * (1 - a) + im[i + 1, j] * a) * (1 - b) + (im[i, j + 1] * (1 - a) + im[i + 1, j + 1] * a) * b

def match(photo, render, skip, flat=False):
    """Shift (right, up) of the photo against the render, and how well they fit then. skip: the glass and its bars, which step 1 has not. flat: only up and down."""
    def G(p):
        for ax in (0, 1):
            for _ in range(3): p = (np.roll(p, 1, ax) + 2 * p + np.roll(p, -1, ax)) / 4      # soften to about 3 cm
        return np.stack(np.gradient(p))[:, 3:-3, 3:-3]
    r = int(REACH * PX); a, b = G(photo), G(render)[:, r:-r, r:-r]; b = b * ~skip[3:-3, 3:-3][r:-r, r:-r]; best = []; keep = b.any(0)
    for i in range(0, 2 * r + 1):
        for j in ([r] if flat else range(0, 2 * r + 1)): c = a[:, i:i + b.shape[1], j:j + b.shape[2]] * keep; best.append(((b * c).sum() / np.sqrt((b * b).sum() * (c * c).sum()), (j - r) / PX, (r - i) / PX))
    return max(best)

def spots():
    """Name, front, plane, middle, half width, z range, half width and z range of the opening, only up and down."""
    for name, u in UNITS.items():
        F = FRONTS[u['front']]
        for k, (y, bal, dor) in enumerate(zip(u['bays'], u['balcony'], u['dormers'])):
            bay = f"{name[:-2]}{int(name[-2:]) + k}" if u['front'] in 'NS' else f'{name}.{k + 1}'
            for row, (z0, z1, *_) in ROWS.items(): yield f'{bay} floor {row}', F, 0, y, .95, (z0 + (.3 if row == 1 and bal != '-' else -.3), z1 + .3), (WIDE / 2, z0, z1), False
            yield f'{bay} cornice', F, .3, y, 1.0, (15.05, 15.95), (0, 0, 0), True
            if dor != '-': s = BIG if dor == 'b' else SMALL; yield f'{bay} dormer', F, -s['back'], y, s['w'] / 2 + .1, (16.35, 18.1), (s['win'][0] / 2, *s['win'][1:]), False

if __name__ == '__main__':
    key, render, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]).resolve(); assert ROOT not in [out, *out.parents], 'photo pixels stay out of the project'
    cam = CAMS[key]; pic = Image.open(ROOT / 'reference/refs' / FILE[key]).convert('RGB'); ren = Image.open(render).convert('RGB').resize(pic.size, 3); A, B = (np.asarray(p.convert('L'), np.float32) for p in (pic, ren)); rows = []; m = REACH
    for name, F, o, y, w, z, (hw, h0, h1), flat in spots():
        h = WRAPPED.get(key); bay = name.split()[0][1:]
        if h and F.block == h[0] and (bay.isdigit() and h[1] <= int(bay) <= h[2]): continue
        if (F.world(0, y, 0) - cam[0])[:2] @ F.n > 0: continue                                       # the camera is behind this wall
        P = [patch(p, cam, F, o, (y - w - m, y + w + m), (z[0] - m, z[1] + m)) for p in (A, B)]
        if P[0] is None: continue
        scale = np.linalg.norm(np.diff(project(cam, [F.world(o, y, 10), F.world(o, y + 1, 10)]), axis=0))
        if scale < 6: continue                                                                        # less than 6 px per metre of wall says nothing
        D, Z = np.meshgrid(np.arange(P[0].shape[1]) / PX - w - m, z[1] + m - np.arange(P[0].shape[0]) / PX)
        s, dx, dz = match(*P, (abs(D) < hw - .07) & (Z > h0 + .07) & (Z < h1 - .07 - .19 * ('floor 3' in name)), flat); rows.append((name, s, dx, dz))
    good = [r for r in rows if r[1] > SCORE and max(abs(r[2]), abs(r[3])) < REACH - .03]
    for r in good: print(f'{r[0]:18} right {r[2]:+.2f} up {r[3]:+.2f}  score {r[1]:.2f}')
    for kind in ('floor', 'cornice', 'dormer'):
        k = [r for r in good if kind in r[0]]
        if not k: continue
        e = np.array([[r[2], r[3]] for r in k]); size = np.hypot(*e.T); mid = np.median(e, 0); worst = k[int(size.argmax())]
        print(f'{key} {kind}: {len(k)} of {sum(kind in r[0] for r in rows)}, median {np.median(size):.2f}, 90% under {np.quantile(size, .9):.2f}, common shift right {mid[0]:+.2f} up {mid[1]:+.2f}, median without it {np.median(np.hypot(*(e - mid).T)):.2f}, worst {worst[0]} ({worst[2]:+.2f}, {worst[3]:+.2f})')
    for name, f, p, px in PICKS.get(key, []):
        F = FRONTS[f]; P = hit(cam, px, F.world(*p), (*F.n, 0)); print(f'{key} {name}: up {P[2] - p[2]:+.2f}' + (f', right {(P[:2] - F.a) @ F.u - p[1]:+.2f}' if 'end' in name or 'top' in name or 'bend' in name else ''))
    edge = np.asarray(ren.convert('L').filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES), float); mask = Image.fromarray((np.clip(edge * 6, 0, 255)).astype('uint8')); red = Image.new('RGB', pic.size, (255, 0, 0))
    Image.composite(red, pic, mask).save(out / f'over{key}.jpg', quality=90)
