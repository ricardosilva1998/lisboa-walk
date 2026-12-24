# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""wear.webp: one picture over the whole square, so that no stain comes back every six metres. Red: the pale floor (poured strips along the bands, joints, stains, tyres; photos 142, 501, 618), on the river steps and the beach green growth instead (0 none, 1 full; photos 538, 653). Green: all other floors (stains, broad tone, wheel tracks), and damp sand. wear.js puts it on the floor.
uv run -q --with numpy --with scipy --with shapely --with pillow python wear.py          (floor.py first: the heights by the river come from it)"""
import math, pathlib, numpy as np, floor as F
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
HERE = pathlib.Path(__file__).parent; N = 2048; SIZE = 230.; X0, Y0 = -90., -640.          # the last three numbers stand in wear.js too
r = np.random.default_rng(7); M = SIZE / N; y, x = np.mgrid[0:N, 0:N].astype(np.float32); x = X0 + (x + .5) * M; y = Y0 - (y + .5) * M
def noise(s): q = gaussian_filter(r.standard_normal((N, N)), s / M); return q / q.std()
def sm(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
band = lambda d, w: np.exp(-(d / w) ** 2)
broad = 1 + .075 * noise(9) + .055 * noise(2.6) + .035 * noise(.5) + .03 * noise(.15)
# poured strips, 3.4 m wide, cut every 8 m, each strip shifted; every plate its own tone. wear.js draws the thin joints themselves with the same numbers, here is only the dirt beside them
AC, AL, WIDE, LONG = (.86777, .49697), (.49697, -.86777), 3.4, 8.
across = AC[0] * x + AC[1] * y; k = np.floor(across / WIDE).astype(int); along = AL[0] * x + AL[1] * y + (k * .618) % 1 * LONG; l = np.floor(along / LONG).astype(int); near = lambda v, p: (.5 - np.abs((v / p) % 1 - .5)) * p; e = np.minimum(near(across, WIDE), near(along, LONG) + .05); k -= k.min(); l -= l.min()
plates = r.normal(1, .085, k.max() + 1)[k] * r.normal(1, .075, (k.max() + 1, l.max() + 1))[k, l]; joint = 1 - np.clip(.55 + .5 * noise(3), 0, 1) * (.30 * sm(.26, .05, e) + .15 * sm(.9, .1, e))
# spills and gum, long side along the way the square was washed
spots = np.ones((N, N))
for _ in range(6500):
    cx, cy = r.integers(24, N - 24, 2); a = r.lognormal(-1.05, .6); b = a * r.uniform(.35, .9); h = r.normal(0, .5); R = min(int(3 * a / M) + 2, 23); v, u = np.mgrid[-R:R + 1, -R:R + 1] * M; p, q = u * math.cos(h) + v * math.sin(h), v * math.cos(h) - u * math.sin(h)
    s = spots[cy - R:cy + R + 1, cx - R:cx + R + 1]; g = np.clip(1.5 - 1.2 * np.hypot(p / a, q / b) + r.normal(0, .12, s.shape), 0, 1); s *= 1 - r.uniform(.10, .36) * g
# short dark marks where stands, shoes and barrows dragged, in loose groups (photo 142)
for _ in range(260):
    gx, gy = r.uniform(60, N - 60, 2); way = r.uniform(0, math.pi)
    for _ in range(r.integers(3, 16)):
        cx, cy = np.round((gx, gy) + r.normal(0, 22, 2)).astype(int); a, b, h = r.uniform(.2, .8), r.uniform(.09, .2), way + r.normal(0, .35)
        if min(cx, cy) < 9 or max(cx, cy) > N - 10: continue
        v, u = np.mgrid[-8:9, -8:9] * M; p, q = u * math.cos(h) + v * math.sin(h), v * math.cos(h) - u * math.sin(h); spots[cy - 8:cy + 9, cx - 8:cx + 9] *= 1 - r.uniform(.15, .45) * np.clip(1.6 - 1.2 * np.hypot(p / a, q / b), 0, 1)
# where people walk: from the arch round the king to the steps, across at the king, and to the lanes; dark ring of dirt at the king's foot
d = np.hypot(x - 23.9, y + 740.8); side = np.sign(x - 23.9 + .01); path = np.maximum.reduce([band(np.abs(x - 23.9 + 2.5 * noise(14)) - 12 * band(y + 741, 22), 4.0), .7 * band(y + 741 + 2 * noise(14), 3.5), .5 * band((x - 23.9) * .72 + (y + 741) * .69 + 3 * noise(14), 3.), .5 * band((x - 23.9) * -.72 + (y + 741) * .69 + 3 * noise(14), 3.)])
walk = 1 - .08 * path * np.clip(.7 + .4 * noise(6), 0, 1) - .10 * sm(13.5, 9.5, d) * np.clip(.7 + .4 * noise(1), 0, 1)
drain = 1 - .55 * np.maximum.reduce([band(x + 36, .13), band(x - 83.5, .13), band(y + 797, .13), band(y + 668, .13)]) - .12 * np.maximum.reduce([band(x + 36, .8), band(x - 83.5, .8), band(y + 797, .8), band(y + 668, .8)]) * np.clip(.6 + .5 * noise(1.5), 0, 1)
def tyres(lines, width):
    """Pairs of wheel marks, 1.5 m apart, along [(points, strength)...]."""
    out = np.zeros((N, N), np.float32)
    for pts, k in lines:
        p = np.array(pts, float); s = np.linspace(0, 1, 60)[:, None]; c = (1 - s) ** 2 * p[0] + 2 * s * (1 - s) * p[1] + s * s * p[2]; n = np.gradient(c, axis=0); n = np.c_[-n[:, 1], n[:, 0]] / np.linalg.norm(n, axis=1)[:, None]; im = Image.new('L', (N, N)); D = ImageDraw.Draw(im)
        for o in (-.75, .75): D.line([((a - X0) / M, (Y0 - b) / M) for a, b in c + n * o], fill=255, width=round(width / M))
        out = np.maximum(out, k * np.asarray(im, np.float32) / 255)
    return gaussian_filter(out, .7) * np.clip(.6 + .5 * noise(5), 0, 1)
def arc(): a, b = r.uniform((-36, -806), (84, -676), (2, 2)); return a, (a + b) / 2 + r.normal(0, 16, 2), b
service = 1 - tyres([(arc(), r.uniform(.22, .50)) for _ in range(34)] + [(((-36, -790), (-20, -770), (10, -806)), .4), (((84, -700), (60, -690), (55, -674)), .4)], .24)          # cleaning cars and stage lorries
lanes = 1 - tyres([(((c + q, -668), (c + q * 1.2, -740), (c + q, -812)), .30) for c in (-56, -47.5, 96, 105.5) for q in (-.5, .1, .5)] + [(((-90, c + q), (22, c + q - 1), (138, c + q - 2)), .30) for c in (-813.5, -818) for q in (-.4, .2)] + [(((-60, c + q), (22, c + q), (112, c + q)), .28) for c in (-653, -659) for q in (-.4, .3)], .45)
red, green = broad * plates * joint * spots * walk * drain * service, (.1 + .9 * broad) * (.15 + .85 * spots) * lanes
# the river: height of steps and sand at every point, green from the water at -10 up
zs = np.full((N, N), 0.); low = y < -823.9; sand = low & (x > -66.5) & (x < 9); zs[sand] = F.S(x[sand], y[sand])
steps = np.interp(-y, [842, *[-a for a, _ in F.STEPS]], [-7.42, *[b for _, b in F.STEPS]]); import shapely; cais = shapely.contains_xy(F.outer('w189781497').buffer(.5), x, y); on = cais & (y < -842); zs[on] = steps[on]
for x0, d_, ya in ((6.2, -1, -831.3), (38.7, 1, -831.8)): n = np.ceil((x - x0) * d_ / .62); f = (n > 0) & (n < 13) & (y > ya) & low; zs[f] = F.H(x0, -822.5) - .155 * n[f]
n1, n2, n3 = noise(1.6), noise(.45), noise(.16); mossy = sm(-8.35, -9.45, zs + .22 * n1 + .16 * n2 + .10 * n3); seam = band((-y - 842) % 1.02 - .06, .13) * sm(-7.7, -8.8, zs + .25 * n1) * on          # it creeps up along the foot of every riser first
grown = np.where(sand & ~cais, sm(-9.15, -9.85, zs + .14 * n1 + .12 * n2 + .08 * n3) * .2, np.maximum(mossy, .8 * seam)); grown = np.where(low & (zs < 0), grown, 0)
damp = sm(-8.15, -9.25, zs + .10 * n1 + .05 * n2); wrack = sum(band(zs - h - .06 * n1 - .03 * n2, .025) * np.clip(.2 + .5 * n3, 0, 1) for h in (-8.35, -8.62)); green = np.where(sand & ~cais, .95 * (1 - .52 * damp) * (1 - .5 * wrack), green)          # sand grows dark long before the water, and the tide leaves lines of weed
square = ~low; k = .56 / red[(x > -38) & (x < 86) & (y < -674) & (y > -809)].mean(); out = np.dstack([np.where(low, grown, np.clip(red * k, .3, 1)), np.clip(green * np.where(low, .74, .66), .3, 1)]); assert .61 < out[..., 1][square].mean() < .68 and grown[on].max() > .9 and grown[zs > -7.6].max() < .3
out = np.dstack([out, out[..., 1]]); Image.fromarray((out * 255).astype(np.uint8)).save(HERE / 'wear.webp', quality=80, method=6); print(round((HERE / 'wear.webp').stat().st_size / 1e3), 'KB', out[..., 1][square].mean().round(3), out[..., 0][~square].mean().round(3))
