# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Wear of the carriageway that must show from far: tyre lines, repair patches, marks round covers and drains -> tex/wear.webp; wear of the pavements -> tex/pave.webp. near.js lays it over the setts of both floors by the place in the street, so it costs no triangles.
uv run -q --with numpy --with pillow --with shapely --with scipy python parts/carmo_streets/wear.py
Picture: across the street off -4..4 m (column), up the street s 8..200 m (row). Linear data: R tone factor / 2, G asphalt, B sandy dust, A polish. Photos 63, 147, 149: the middle is dark and patched; where the patches lie is invented."""
import json, pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from ground import HERE, LANE, AXIS, sp, L as STREET
from setts import PATCH
W, H, S0, S1, OFF = 512, 8192, 8., 200., 4.
off = ((np.arange(W) + .5) / W * 2 * OFF - OFF)[None].astype('f4'); s = (S0 + (np.arange(H) + .5) / H * (S1 - S0))[:, None].astype('f4'); r = np.random.default_rng(31)
def cloud(ms, mo, seed):      # soft noise about ms metres long and mo metres wide, spread 1
    v = gaussian_filter(np.random.default_rng(seed).normal(size=(H, W)).astype('f4'), (ms * H / (S1 - S0), mo * W / (2 * OFF)), mode='wrap'); return (v - v.mean()) / v.std()
up = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
jag, fine = .05 * cloud(.12, .08, 1) + .025 * cloud(.05, .04, 2), cloud(.05, .04, 3)
tone = np.ones((H, W), 'f4') * (1 + .09 * cloud(2.5, .7, 4) + .06 * cloud(.5, .3, 5) + .07 * cloud(9, 2, 6)); tar = np.zeros_like(tone); dust = .22 * up(cloud(3, .5, 7), .6, 2.2); polish = np.zeros_like(tone)
# ---------- tyres: two dark polished lines, oil dripped between them, dust where no wheel goes
wander = .16 * np.sin(s / 17) + .10 * np.sin(s / 6.3 + 1); o = off - wander
for e in (-1, 1):
    line = np.exp(-(np.abs(o - e * .78) / .25) ** 4) * np.clip(.85 + .22 * cloud(4, .2, 8 + e), .35, 1.1); tone *= 1 - .40 * line; polish = np.maximum(polish, line); dust *= 1 - line
    for k in (-1, 1): tone *= 1 + .13 * np.exp(-((o - e * .78 - k * .40) / .09) ** 2)      # pale edge of each line: it carries the eye far
drip = np.exp(-(o / .30) ** 2) * up(cloud(.9, .12, 12) + .5 * cloud(.15, .08, 13), .3, 2.4); tone *= 1 - .45 * drip
edge = up(np.abs(off), 1.6, 2.5); dust = np.maximum(dust, edge * np.clip(.30 + .2 * cloud(1.5, .25, 14), 0, .7))
def box(sc, oc, hs, ho, soft=.02, ragged=1.):      # coverage of a ragged rectangle
    d = np.maximum(np.abs(s - sc) - hs, np.abs(off - oc) - ho) + jag * ragged; return np.clip(.5 - d / (2 * soft), 0, 1)
def disc(sc, oc, rad, soft=.025): return np.clip(.5 - (np.hypot(s - sc, off - oc) - rad + jag * .5) / (2 * soft), 0, 1)
_id = np.load(HERE / 'cache/sett_ident.npz')['id']; _n = len(_id); _u, _v = off / 5.6, s / 5.6      # the setts of the picture (setts.py): 5.6 m, row 0 on top
_, stone = np.unique(_id[((1 - _v % 1) * _n).astype(int) % _n, ((_u % 1) * _n).astype(int) % _n].astype(np.int64) + 1000000 * (np.floor(_v).astype(int) * 4 + np.floor(_u).astype(int) + 2), return_inverse=True); stone = stone.reshape(H, W); _area = np.bincount(stone.ravel())
def whole(cov):      # only whole setts: those that lie mostly inside
    return gaussian_filter((np.bincount(stone.ravel(), cov.ravel()) / _area > .5)[stone].astype('f4'), .5)
def put(cov, t, a, d=0.):
    global tone, tar, dust, polish
    tone = tone * (1 - cov) + cov * t; tar = tar * (1 - cov) + cov * a; dust = dust * (1 - cov) + cov * d; polish *= 1 - cov
# ---------- repairs end at whole setts and show by their joints and laying, hardly by their tone (REVIEW3, 12): fillings, setts laid again with sandy joints, trenches across the street
ident = np.random.default_rng(5).normal(0, .09, stone.max() + 1)[stone].astype('f4'); edges = np.zeros((H, W), 'f4'); edges[1:] = stone[1:] != stone[:-1]; edges[:, 1:] = np.maximum(edges[:, 1:], stone[:, 1:] != stone[:, :-1]); edges = np.clip(gaussian_filter(edges, .8) * 1.5, 0, 1)
def laid(cov, t, d): put(whole(cov), t + ident, 0., d * edges)
for sc, oc, l, w in PATCH: put(box(sc, oc, l / 2 + .05, w / 2 + .05, ragged=.3), 1., 0., .35); put(box(sc, oc, l / 2 - .02, w / 2 - .02, ragged=.3), 1.07, 0.)
for sc, oc, l, w in ((49., .5, 1.2, 1.5), (88.5, -1.1, 1.6, 1.4), (134., 1.3, 2.2, 1.0), (158., -1.4, 1.8, 1.2)): put(whole(box(sc, oc, l / 2, w / 2)), 1. + .10 * fine, .85)
for sc, t in ((33., 1.08), (101., .93), (147., 1.05)): laid(box(sc + .06 * off, 0, .30, 2.75, ragged=.4), t, .6)
for _ in range(16): sc, oc = r.uniform(14, 196), r.uniform(-2.2, 2.2); a = float(r.random() < .5); cov = box(sc, oc, r.uniform(.10, .30), r.uniform(.10, .28)); put(whole(cov), r.uniform(.92, 1.08), .8) if a else laid(cov, r.uniform(.88, 1.12), .7)
# ---------- round the covers and drains of walk.json: asphalt collar, pale rim; the iron itself so that the light floor shows it too
for x, y, ux, uy, *_, kind in json.loads((HERE / 'data/walk.json').read_text())['iron']:
    sc, oc = sp([(x, y)])[0]
    if kind == 'cover':
        put(whole(disc(sc, oc, .56)), 1. + .10 * fine, .75); put(disc(sc, oc, .37), 1.15, .6, .3); put(disc(sc, oc, .31), .45, 1.); put(disc(sc, oc, .10), .9, 1.)
    elif kind == 'drain':
        put(whole(box(sc, oc, .50, .32, ragged=.35)), 1., .8); put(box(sc, oc, .38, .22, .01, ragged=.1), .25, 1.)
        e = np.sign(oc); run = np.exp(-((off - e * (LANE - .17)) / .16) ** 2) * up(s - sc, .2, .7) * np.exp(-np.clip(s - sc, 0, None) / 2.5); tone *= 1 - .45 * run; dust *= 1 - run      # silt and wet marks on the uphill side
inside = up(2.95 + .12 * up(s, 185, 196) * 10 - np.abs(off), 0, .12) * up(s, 13.2, 16) * up(199 - s, 0, 2)
img = np.stack([(1 + (tone - 1) * inside) / 2, tar * inside, dust * inside, polish * inside], -1)
Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(HERE / 'tex/wear.webp', quality=90, alpha_quality=80, exact=True, method=5)
assert np.allclose(AXIS[:2], [[-54.4, -96.2], [-56.4, -102.0]]) and len(AXIS) == 8, 'near.js has its own copy of the axis (AXIS): change both'
# ---------- the pavements -> tex/pave.webp (REVIEW3, 13): grey, tone factor / 2. Left half off -6.6..-2.6 m, right half 2.6..6.6 m. Walking line, chewing gum, dirt along the walls, run-off from the pipes, places laid again (photos 46, 75)
def side(e):
    q = np.random.default_rng(70 + e); o = (2.6 + (np.arange(256) + .5) / 64)[None].astype('f4'); o = o if e > 0 else o[:, ::-1]; X = np.random.default_rng(80 + e); S = s
    def cl(ms, mo, wrap='wrap'): v = gaussian_filter(X.normal(size=(H, 256)).astype('f4'), (ms * H / 192, mo * 64), mode=wrap); return (v - v.mean()) / v.std()
    f = np.abs(np.concatenate([sp([h['front'][0], *([h['via']] if 'via' in h else []), h['front'][-1]]) for h in STREET['east' if e > 0 else 'west']])); f = f[f[:, 0].argsort()]; half = np.interp(S[:, 0], *f.T)[:, None].astype('f4'); wall = half - o      # metres to the houses
    t = 1 + .05 * cl(3, .5) + .05 * cl(.5, .25) + .03 * cl(.08, .06); t *= 1 - .20 * np.exp(-(((o - 2.95 - (half - 2.95) * .42 - .12 * np.sin(S / 11 + e)) / .42) ** 2)) * np.clip(.8 + .3 * cl(4, .3), .3, 1.2); t *= 1 - (.30 + .08 * cl(.6, .1)) * np.exp(-np.clip(wall, 0, 9) / .13); t *= 1 - .12 * np.exp(-(o - 2.9) / .12)
    for a in np.arange(9 + 4 * q.random(), 199, 9.):      # under pipes, doors and corners
        a += q.uniform(-3, 3); w = q.uniform(.12, .35); t *= 1 - q.uniform(.12, .32) * np.exp(-((S - a) / w) ** 2) * np.exp(-np.clip(wall, 0, 9) / q.uniform(.3, 1.1))
    for _ in range(9): a, b = q.uniform(14, 196), q.uniform(3.2, 4.6); d = np.maximum(np.abs(S - a) - q.uniform(.3, 1.1), np.abs(o - b) - q.uniform(.25, .6)) + .05 * cl(.12, .12); c = np.clip(.5 - d / .06, 0, 1); t = t * (1 - c) + c * q.uniform(1.03, 1.10) * (1 - .14 * np.exp(-(d / .035) ** 2))      # laid again: cleaner stones
    k = 480
    for a, b, m, f in zip(q.uniform(13, 198, k), 3.0 + q.beta(2, 2.4, k) * 2.2, q.uniform(.016, .032, k), q.uniform(.55, .85, k)):      # gum
        i0 = int((a - S0) / 192 * H); I = slice(max(0, i0 - 3), i0 + 4); d = np.hypot(S[I] - a, o - b); t[I] *= 1 - (1 - f) * np.clip((m + .012 - d) / .016, 0, 1)
    return np.clip(t * up(S, 13, 15) + (1 - up(S, 13, 15)), .3, 1.4)
pave = np.concatenate([side(-1), side(1)], 1); assert .55 < pave.mean() < 1.; Image.fromarray((np.clip(pave / pave.mean() * .97 / 2, 0, 1) * 255 + .5).astype('u1')).convert('RGB').save(HERE / 'tex/pave.webp', quality=80, method=5); print('pave.webp', (HERE / 'tex/pave.webp').stat().st_size // 1000, 'kB')
print('wear.webp', (HERE / 'tex/wear.webp').stat().st_size // 1000, 'kB')
if __name__ == '__main__':      # preview at eye height, numpy only: walker at s 120 looking downhill, on a flat road
    n, m = 960, 420; f = 800.; Y, X = np.mgrid[:m, :n].astype('f4'); d = 1.6 * f / (Y + 4); ss = 120 - d; oo = (X - n / 2) * d / f
    base = np.asarray(Image.open(HERE / 'tex/sett2_color.webp').convert('RGB').resize((1024, 1024)), 'f4') / 255; base = base ** 2.2
    mean = base.mean((0, 1)); k = np.clip((d - 8) / 20, 0, 1)[..., None]; c = base[((ss % 5.6) / 5.6 * 1024).astype(int) % 1024, ((oo % 5.6) / 5.6 * 1024).astype(int) % 1024] * (1 - k) + mean * k
    q = img[np.clip(((ss - S0) / (S1 - S0) * H).astype(int), 0, H - 1), np.clip(((oo + OFF) / (2 * OFF) * W).astype(int), 0, W - 1)]; c = c * .8; a, b = q[..., 1:2], q[..., 2:3]
    c = c * (1 - a) + np.array((.092, .092, .094)) * a; c = c * (1 - b) + np.array((.22, .21, .19)) * b; c = c * (q[..., :1] * 2); c[np.abs(oo) > 2.7] = .4
    Image.fromarray((np.clip(c * 1.3, 0, 1) ** (1 / 2.2) * 255).astype('u1')).save(HERE / 'cache/wear_look.jpg', quality=90)
