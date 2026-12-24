# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The MAAT: tiled skin, lip, opening, roof. Measures from curves.json (photos) and heights.json (laser)."""
from common import *
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
_l = np.array([p for p in CUR['lip'] if p[0] > 92] ); _l = np.r_[[(79.5, -4.6, -4.1), (86, -3.2, -3.6)], _l[::4], [(251, 36.5, -6.2)]]
lip = table(np.c_[_l[:, 0], _l])                                              # roof edge over u
FOOT_Z = -4.9
foot = table([(79.5, 79.5, -4.5, -4.2), (84, 84, -3.3, -4.45), (90, 90, -1.9, -4.6), (100, 100, .7, -4.6), (110, 110, 2.2, -4.6), (120, 120, 4.1, -4.6), (128, 128, 5.6, -4.6), (135, 135, 7.2, -4.6), (142, 142.6, 9.1, -4.6), (148, 153, 11.8, -4.6),       # over the lip's u
              (152, 157.5, 12.5, -4.6), (160, 165, 14.7, -4.6), (170, 174, 18.9, -4.6), (180, 180.5, 22, -4.6), (190, 188, 25.8, -4.6), (200, 194.5, 29, -4.6), (210, 199.5, 31.6, -4.6)])
rim = table([(148, 152, 12.1, -2.4), (152, 156, 12.1, -1.4), (156, 160.3, 12.1, -.55), (160, 164, 12.2, 0), (164, 168, 12.4, .35), (169, 172.5, 12.9, .62), (174, 177.5, 14.2, .72), (179, 182, 16.2, .7), (184, 185.8, 18.3, .55), (189, 189, 20.4, .3), (193, 192, 22.4, 0),
             (197, 195, 24.5, -.6), (201, 198.3, 26.2, -1.3), (204, 201.2, 27.3, -2), (206.5, 204, 28.3, -2.85), (208.5, 206.9, 28.9, -3.75), (210, 209.5, 29.4, -4.61)])
east = table([(210, 209.5, 29.4, -4.61), (213, 212.4, 30, -4.62), (216, 215.5, 30.8, -4.65), (220, 219.6, 31.7, -4.70), (224, 223.7, 32.45, -4.81), (228, 227.8, 33.1, -4.96), (232, 231.9, 33.75, -5.2), (236, 236, 34.5, -5.45), (244, 244, 35.7, -5.95), (251, 251, 36.6, -6.33)])       # leans out 22 degrees next to the opening, 12 at u 229 (tile lines in photos 043 and 092)
sill = table([(148, 152, 12.1, -2.4), (152, 156, 12.5, -2.35), (160, 165, 14.3, -2.3), (170, 174.5, 18.6, -2.2), (180, 181, 21.8, -2.2), (190, 188.5, 25.5, -2.25), (200, 195, 28.8, -2.9), (210, 200, 31.9, -3.8)])
def elbow(a, b, k=.5):
    """Middle point of the curve from the lip a to b: first inwards, then down, as the photos 060 and 092 show."""
    o = np.linalg.norm((b - a)[..., :2], axis=-1); c = (a + b) / 2; corner = np.concatenate([b[..., :2], a[..., 2:]], -1); return c + (corner - c) * (k * np.clip(o / 8, 0, 1))[..., None]
def curve(a, c, b): return lambda t: (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
def whole(o):
    """The wall as if it had no opening at lip place o: lip, middle point, foot. In the east it runs on straight from the wall behind the entrance."""
    d = np.array([.99, .321, -.03]); g = (.5 + .5 * np.tanh((o - 190) / 4))[:, None]; b = foot(o) * (1 - g) + (east(210.) + (o - 210)[:, None] * d) * g; a = lip(o); return a, elbow(a, b), b
_o = np.linspace(148, 210, 249); _A, _E, _B = whole(_o); _t = np.linspace(0, 1, 801)[:, None]
def _at(z): return np.array([np.interp(-h, -curve(a, c, b)(_t)[:, 2], _t[:, 0]) for a, c, b, h in zip(_A, _E, _B, z)])[:, None]
def _edge(f, w): r = f(_o); t = _at(r[:, 2]); return r * (1 - w) + curve(_A, _E, _B)(t) * w, t       # next to both ends of the opening its edge lies on the whole wall, so the skin runs on without a crease
_w, _x = np.exp(-((_o - 148) / 6) ** 2)[:, None], np.exp(-((210 - _o) / 6) ** 2)[:, None]
_R, _CUT = _edge(rim, _w + _x); _S, _low = _edge(sill, _w); _S[0] = _R[0]; SPLIT = _CUT[0, 0]
def _rows(T): c = elbow(_A, _R) * (1 - _w - _x) + (_A + _CUT * (_E - _A)) * (_w + _x); return np.stack([curve(_A, c, _R)(q) for q in T])
def _wall(T): f = foot(_o); c = (_S + f) / 2 * (1 - _w) + (_E + _low * (_B - _E)) * _w; return np.stack([curve(_S, c, f)(q) for q in T])
def _pick(P, o): return np.stack([np.stack([np.interp(o, _o, r[:, i]) for i in range(3)], -1) for r in P])
def rim(o, f=None): return _pick([_R], np.atleast_1d(o))[0]
def sill(o): return _pick([_S], np.atleast_1d(o))[0]
def skin(m):
    """Four sheets, each a rows x columns grid of points: west (lip to foot), over the opening (lip to rim), sill wall, east (lip to foot). They share their border points."""
    n = L(16, 6); du = L(.5, 3.); w, o, e = (np.linspace(a, b, max(2, round((b - a) / du) + 1)) for a, b in ((79.5, 148), (148, 210), (210, 251))); T, S = np.linspace(0, 1, n + 1), {}; low = np.linspace(0, 1, L(9, 3))
    f = curve(lip(w), elbow(lip(w), foot(w)), foot(w)); S['west'] = np.stack([f(q) for q in np.r_[T * SPLIT, (SPLIT + (1 - SPLIT) * low)[1:]]]); S['over'] = _pick(_rows(T), o); S['sill'] = _pick(_wall(low), o); S['east'] = np.stack([curve(lip(e), elbow(lip(e), east(e)), east(e))(q) for q in T])
    for k in ('west', 'over', 'east'):                                          # where the front overhangs, the tiles stay 24 cm under the roof (they came through its slabs)
        for q in S[k].reshape(-1, 3): q[2] = min(q[2], roof(*q[:2]) - .24 * min(1, np.hypot(*(LIPLINE[:, :2] - q[:2]).T).min() / .3))
    if m is not None:
        for p in S.values(): grid(m, p, 'tiles', L((1, 1, 1), COL['tiles']), flip=True)
        for p in (S['west'][-1], S['sill'][-1], S['east'][-1]): q = np.c_[p[:, :2] + left(p) * .1, p[:, 2]]; grid(m, np.stack([q + (0, 0, .1), q - (0, 0, .75)]), 'dark', L((1, 1, 1), COL['dark']), False, True)       # shadow gap under the tiles
    return S
def opening(m):
    o = np.linspace(148, 210, L(125, 22)); R = rim(o); n = left(R); d = 4.0 * np.clip((o - 148) / 9, 0, 1) ** .6 * np.clip((212.5 - o) / 6, .7, 1); I = R + np.c_[n * d[:, None], .25 * np.sin(np.clip((o - 148) / 62, 0, 1) * math.pi)]
    I[:, 2] = np.maximum(I[:, 2], -4.4); mid = (R + I) / 2 + np.c_[np.zeros((len(o), 2)), .22 * np.clip(d / 4, 0, 1)]; k = np.searchsorted(o, 157.); grid(m, np.stack([R, mid, I])[:, k:], 'reveal', L((1, 1, 1), tuple(.9 * c for c in COL['tiles'])), flip=True)
    s = sill(o); ns = left(s); g = np.c_[s[:, :2] + ns * 4.6, np.full(len(o), -3.45)]; top = np.minimum(I[:, 2] - .45, -.1); G = g.copy(); G[:, 2] = np.maximum(top, -3.4)                    # glass front behind the sill wall
    grid(m, np.stack([I, (I + G) / 2 + (0, 0, .25), G])[:, k:], 'plaster', L((1, 1, 1), tuple(.55 * c for c in COL['plaster'])), flip=True)
    grid(m, np.stack([G, g])[:, k:], 'glass', L((1, 1, 1), COL['glass']), flip=True); fl = np.c_[s[:, :2] + ns * .9, np.full(len(o), -3.45)]; grid(m, np.stack([fl, g]), 'floor', L((1, 1, 1), COL['slabs'])); grid(m, np.stack([s + (0, 0, .0), np.c_[s[:, :2] + ns * .25, s[:, 2]], fl]), 'lip', L((1, 1, 1), COL['lip']), False, True)
    b = np.array([foot(210.), foot(210.) + (3.5, 6.5, 0), foot(210.) + (9, 8, 0)]); b[:, 2] = -4.45; c = b.copy(); c[:, 2] = -1.; grid(m, np.stack([c, b]), 'glass', L((1, 1, 1), COL['glass']), flip=True)                                # way in, in the dark
LAWN = [(99.5, 27), (94, 36), (86, 42.5), (80, 46), (85.5, 54), (91, 58), (105, 59.6), (120, 61.1), (150, 63.1), (175, 62.6), (190, 61.1), (199, 59.2), (204, 57), (185, 56), (165, 54.5), (145, 52), (128, 49.5), (117, 47), (108.5, 42), (104, 34), (102, 28)]
PIT = [(121.5, 12.2), (144.5, 11.0), (144.5, 16.6), (121.5, 17.0)]              # sunken way in on the roof
_H = np.array([[np.nan if a is None else a for a in r] for r in HGT['roof']], float); _n = np.isnan(_H)
for _ in range(12):                                                           # carry the edge outwards, so that a look-up near it always finds a height
    q = np.pad(_H, 1, constant_values=np.nan); k = np.stack([q[1:-1, 2:], q[1:-1, :-2], q[2:, 1:-1], q[:-2, 1:-1]]); a = np.nansum(k, 0) / np.maximum((~np.isnan(k)).sum(0), 1); _H = np.where(np.isnan(_H) & (~np.isnan(k)).any(0), a, _H)
_H = np.nan_to_num(_H, nan=-6.5); LIPLINE = lip(np.arange(79.5, 251.1, .5))
def roof(u, v):
    """Height of the roof's walking surface; near the river side it runs into the lip."""
    x, y = np.clip((u - HGT['u0']) / 2, 0, _H.shape[1] - 1.001), np.clip((v - HGT['v0']) / 2, 0, _H.shape[0] - 1.001); i, j = int(x), int(y); a, b = x - i, y - j; z = (_H[j, i] * (1 - a) + _H[j, i + 1] * a) * (1 - b) + (_H[j + 1, i] * (1 - a) + _H[j + 1, i + 1] * a) * b
    k = min(max(int(np.argmin(np.hypot(LIPLINE[:, 0] - u, LIPLINE[:, 1] - v))), 1), len(LIPLINE) - 2); best = (9e9, 0)
    for p, q in ((LIPLINE[k - 1], LIPLINE[k]), (LIPLINE[k], LIPLINE[k + 1])):  # between the points of the line, not at the nearest one: that made steps of 7 cm in the slabs
        e = q - p; f = min(1, max(0, ((u - p[0]) * e[0] + (v - p[1]) * e[1]) / (e[0] ** 2 + e[1] ** 2))); w = p + e * f; best = min(best, (math.hypot(w[0] - u, w[1] - v), w[2]))
    t = min(1, best[0] / 5.); t = t * t * (3 - 2 * t); return best[1] * (1 - t) + z * t
def inside(p, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(p, [*p[1:], p[0]]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c = not c
    return c
NORTH = [(79.5, -4.6), *HGT['north']]
def end(m):
    """The roof runs out flush with the ground in the east (laser: -5.1 at u 248, -6.4 at u 256)."""
    V = np.linspace(36.4, 45, L(9, 3)); P = np.array([[(250.9 + 5.9 * s, 40.7 + (v - 40.7) * (1 - .12 * s), (roof(250.9, v) + .012) * (1 - s) - 6.655 * s) for v in V] for s in np.linspace(0, 1, L(5, 2))]); grid(m, P, 'slabs', smooth=False, flip=True)
    for i, k in ((0, 1), (-1, -1)): e = P[:, i]; grid(m, np.stack([e, e * (1, 1, 0) + (0, 0, -6.8)])[::-k], 'lip', smooth=False)
def outline(): return [tuple(p[:2]) for p in along(lip(np.linspace(79.5, 251, 200)), L(1., 4.))] + [tuple(p) for p in along(NORTH, L(1., 4.))][::-1][1:-1]
def border():
    p = lip(np.linspace(88, 250, L(162, 42))); n = left(p); w = 3.8 * np.clip((p[:, 0] - 84) / 10, .3, 1) * np.clip((252 - p[:, 0]) / 24, .05, 1); return [tuple(q[:2] + a * b) for q, a, b in zip(p, n, w)]
def roof_mesh(m):
    out, lawn, br = outline(), [tuple(p) for p in along(LAWN + LAWN[:1], L(1., 4.))][:-1], border(); step = L(1.5, 4.); pts = list(out); E = [(i, (i + 1) % len(out)) for i in range(len(out))]
    for ring, closed in ((lawn, True), (br, False), (PIT, True)): k = len(pts); pts += ring; E += [(k + i, k + (i + 1) % len(ring)) for i in range(len(ring) - (not closed))]
    P = np.array(pts); g = [(a, b) for a in np.arange(80, 251, step) for b in np.arange(-6, 66, step) if inside(out, a, b) and np.min(np.hypot(P[:, 0] - a, P[:, 1] - b)) > step * .55]
    v, _, F, *_ = delaunay_2d_cdt([Vector(p) for p in pts + g], E, [], 0, 1e-4); V = [(q.x, q.y, roof(q.x, q.y)) for q in v]; idx = {'slabs': [], 'grass': [], 'border': []}; band = br + [tuple(p[:2]) for p in lip(np.linspace(250, 88, 82))]
    for f in F:
        c = np.mean([V[i][:2] for i in f], 0)
        if not inside(out, *c) or inside(PIT, *c): continue
        a, b, d = (np.array(V[i]) for i in f); f = f if np.cross(b - a, d - a)[2] > 0 else f[::-1]; idx['grass' if inside(lawn, *c) else 'border' if inside(band, *c) else 'slabs'].append(list(f))
    for k, f in idx.items(): used = sorted({i for q in f for i in q}); at = {i: n for n, i in enumerate(used)}; m.add([V[i] for i in used], [[at[i] for i in q] for q in f], k, True, L((1, 1, 1), COL[k]))
def edges(m):
    """The round white moulding along the lip, the wall and its white band on the city side, the sunken entrance."""
    p = lip(np.linspace(82, 250.5, L(500, 60))); n = left(p); r = .2; k = L(7, 3); P = np.stack([np.c_[p[:, :2] - n * (r * math.sin(a) - .02), p[:, 2] - r + r * math.cos(a) + .03] for a in np.linspace(-.6, math.pi, k)]); grid(m, P[::-1], 'lip', L((1, 1, 1), COL['lip']))
    q = along(NORTH, L(1., 4.)); z = np.array([roof(a, b) for a, b in q]); nn = left(q); low = np.where(q[:, 1] > 48, -7.0, -6.45); T = np.c_[q, z + .12]; O = lambda d, h: np.c_[q + nn * d, h]                    # nn looks out: the line runs with the roof on its right
    grid(m, np.stack([O(-.45, z - .1), O(-.45, z + .16), O(.12, z + .16), O(.12, z - .55), O(0, z - .55)]), 'lip', L((1, 1, 1), COL['lip']), False); grid(m, np.stack([O(0, np.maximum(z - .55, low)), O(0, low)]), 'panel', L((1, 1, 1), COL['panel']), False)
    k = len(PIT); zt = [roof(*c) for c in PIT]; m.add([(*c, h) for c, h in zip(PIT, zt)] + [(*c, -1.95) for c in PIT], [[i, k + i, k + (i + 1) % k, (i + 1) % k][::-1] for i in range(k)], 'plaster', tint=L((1, 1, 1), COL['slabs'])); m.add([(*c, -1.95) for c in PIT], [list(range(k))], 'slabs', tint=L((1, 1, 1), COL['slabs']))
def all_(m):
    if FAR: skin(m); opening(m); roof_mesh(m); edges(m); end(m)
    else: import maat_near; maat_near.all_(m)
