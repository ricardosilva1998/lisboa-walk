# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The navy's blocks round the two docks (photos p701, p731): the simple city's house stays; its walls get a skin 6 cm in front with plaster, stone bands, corner pilasters, framed windows and green arched doors."""
import json
from base import *
import tiles
BLUE, PINK, WHITE, GREEN = (.50, .66, .84), (1.0, .68, .54), (.86, .84, .78), (.014, .085, .050)
TILE = (1., .92, .86)
CORNER, EAVE = 'w96315948', 9.55                                        # the block between the two blue wings: hidden (place.json, plan.py), built here as high as they are (photo p701)
WALLS = [(-117.8, -751.4, -123.8, -751.3, -8., 9.), (-118.1, -762.1, -117.8, -751.4, -8., 9.)]
SEAMS = ((-123.8, -751.3), (-118.1, -762.1))                         # there one house runs on into the next: no pilaster
HOUSES = {'w249076538': BLUE, 'w96315931': BLUE, 'w96315915': PINK}
def quad(f, o, y0, y1, z0, z1, mat, tint=(1, 1, 1)): f.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat, tint=tint)
def band(f, o, y0, y1, z0, z1, tint=WHITE):
    if FAR: quad(f, o, y0, y1, z0, z1, 'stone', tint); return
    box(f, .02, o, y0, y1, z0, z1, 'stone', tint=tint)
def arch(f, o, c, w, z0, spring, mat, tint): f.add([(o, c - w / 2, z0), (o, c + w / 2, z0)] + [(o, c + w / 2 * math.cos(t), spring + w / 2 * math.sin(t)) for t in np.linspace(0, math.pi, L(9, 3))], [list(range(L(9, 3) + 2))], mat, tint=tint)
def window(f, c, w, z0, h, hood=False, bars=False):
    if FAR: quad(f, .16, c - w / 2, c + w / 2, z0, z0 + h, 'glass'); return
    a, e, t = c - w / 2, c + w / 2, z0 + h                             # layers 4 to 6 cm apart: at 1 cm they flicker from 60 m on
    for q in ((a - .18, a, z0 - .18, t + .18), (e, e + .18, z0 - .18, t + .18), (a, e, z0 - .18, z0), (a, e, t, t + .18)): quad(f, .12, *q, 'stone', WHITE)
    quad(f, .12, a, e, z0, t, 'glass')
    for y in (-w / 2 + .03, 0, w / 2 - .03): quad(f, .16, c + y - .035, c + y + .035, z0, t, 'white')
    for k in (1, 2): quad(f, .16, a, e, z0 + h * k / 3 - .03, z0 + h * k / 3 + .03, 'white')
    band(f, .19, c - w / 2 - .22, c + w / 2 + .22, z0 - .30, z0 - .18)
    if hood: band(f, .26, c - w / 2 - .26, c + w / 2 + .26, z0 + h + .38, z0 + h + .52)
    if bars: [quad(f, .21, c + y - .012, c + y + .012, z0, z0 + h, 'iron') for y in np.arange(-w / 2 + .18, w / 2, .22)]
def door(f, c, g):
    w, spring = 2.1, g + 2.7
    FAR or arch(f, .12, c, w + .5, g - .4, spring, 'stone', WHITE); arch(f, .17, c, w, g - .4, spring, 'paint', GREEN)
    if FAR: return
    quad(f, .22, c - .03, c + .03, g, spring, 'dark'); quad(f, .22, c - w / 2, c + w / 2, spring - .05, spring + .05, 'paint', WHITE); [quad(f, .22, c + s * .5 - .36, c + s * .5 + .36, g + z0, g + z0 + .9, 'paint', (.02, .11, .065)) for s in (-1, 1) for z0 in (.25, 1.35)]
def walls(T):
    """The upright faces of a house, gathered per wall plane -> [(a, b, normal, triangles)], a at the left seen from outside."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); q = (l > 1e-4) & (np.abs(n[:, 2]) < .5 * l); steep = np.abs(n[:, 2]) < .02 * l; T, n, steep, l = T[q], n[q, :2] / l[q, None], steep[q], l[q]; planes = []
    for i in np.argsort(-l):                                           # big ones first; a long thin sliver has no exact normal of its own (left out, it showed the city's wall as a striped rod)
        t, m = T[i], n[i]
        for p in planes:
            if p[0] @ m > .8 and np.abs((t[:, :2] - p[1]) @ p[0]).max() < .15: p[2].append(t); break
        else:
            if steep[i]: planes.append([m, t[:, :2].mean(0), [t]])
    out = []
    for m, o, ts in planes:
        r = np.array((-m[1], m[0])); spans = sorted([float(((t[:, :2] - o) @ r).min()), float(((t[:, :2] - o) @ r).max())] for t in ts); runs = [spans[0]]
        for a, b in spans[1:]:
            if a <= runs[-1][1] + .1: runs[-1][1] = max(runs[-1][1], b)
            else: runs.append([a, b])
        out += [(o + r * a, o + r * b, m, [t for t in ts if a - .1 <= ((t[:, :2].mean(0) - o) @ r) <= b + .1]) for a, b in runs]
    return out
def block(m, T, colour, eave, ground, others):
    for a, b, n, ts in walls(T):
        l = float(np.hypot(*(b - a))); r = (b - a) / max(l, 1e-6)
        if l < 2.5 or np.isin(1, others(np.array([a + (b - a) * s + n * .7 for s in (.2, .5, .8)]))) : continue
        for t in ts:                                                   # above the eave the city's wall is roof or gable: tiles
            for s, mat, tint in ((1, 'plaster', colour), (-1, 'tile', (1, 1, 1))):
                v = []
                for p, q in zip(t, np.roll(t, -1, 0)):
                    dp, dq = s * (eave - p[2]), s * (eave - q[2])
                    if dp >= 0: v.append(p)
                    if dp * dq < 0: v.append(p + (q - p) * dp / (dp - dq))
                if len(v) > 2 and max(s * (eave - p[2]) for p in v) > .01: m.add([(p[0] + n[0] * .06, p[1] + n[1] * .06, p[2]) for p in v], [list(range(len(v)))], mat, tint=tint)
        k = max(1, int(l // 3.6)); step = l / k; gs = ground([a + r * (i + .5) * step + n * 1. for i in range(k)]); low = float(np.nanmin(gs)) if np.isfinite(gs).any() else eave - 15; H = eave - low
        if H < 9: continue
        f = Mesh(); u = H / 15
        band(f, .14, 0, l, low - .5, low + .7, (.66, .63, .57)); band(f, .22, 0, l, low + 5.0 * u, low + 5.3 * u); band(f, .24, 0, l, eave - .55, eave - .35); band(f, .45, -.1, l + .1, eave - .35, eave)
        for y in () if FAR else [y for p, y in ((a, (.0, .55)), (b, (l - .55, l))) if min(math.dist(p, q) for q in SEAMS) > .5]: band(f, .18, *y, low - .5, eave - .55)
        for i in range(k):
            c = (i + .5) * step; g = float(gs[i]) if np.isfinite(gs[i]) else low
            if step < 2.6: continue
            if i % 3 == 1 and g < low + 1.2: door(f, c, g)
            elif g + 2.9 < low + 5.0 * u: window(f, c, 1.15, max(g + 1.0, low + 1.3), 1.8, bars=True)
            window(f, c, 1.45, low + 6.2 * u, 2.6 * u, hood=True); window(f, c, 1.25, low + 11.1 * u, 1.45 * u)
        stand(m, f, tuple(a), tuple(b))
def roof(m, v, up=.07):
    """A tiled slope, its rows level whatever way it looks."""
    v = np.array(v, float); n = np.cross(v[1] - v[0], v[2] - v[0]); n /= np.linalg.norm(n)
    if n[2] < 0: v, n = v[::-1], -n
    r = np.array((-n[1], n[0], 0)) / math.hypot(*n[:2]); m.add((v + n * up).tolist(), [list(range(len(v)))], 'tile', tint=TILE, uv=(np.c_[v @ r, v @ np.cross(n, r)] / carmo.SIZE['tile']).tolist())
def roofs(m, H):
    for k in ('w249076538', 'w96315931'):                              # the city's own roofs are pale there
        n = np.cross(H[k][:, 1] - H[k][:, 0], H[k][:, 2] - H[k][:, 0]); l = np.linalg.norm(n, axis=1); [roof(m, t) for t, z, a in zip(H[k], n[:, 2] / np.maximum(l, 1e-9), l / 2) if .3 < z < .995 and a > 1]
    top, end, w, s = (-108.6, -742.4, 13.6), (-108.6, -772, 13.6), (-131.9, -742.7, 14.1), (-117.8, -751.4, EAVE)      # both wings run on to one corner with a valley
    for v in ([(-118.1, -762.1, EAVE), end, top, s], [end, (-102.4, -765.8, 11), (-102.4, -742.4, 11), top], [(-123.8, -751.3, EAVE), s, top, w], [w, top, (-116.3, -733.4, 9.6), (-123.4, -733.4, 9.6)], [top, (-102.4, -742.4, 11), (-109.9, -735, 15.2)], [top, (-109.9, -735, 15.2), (-116.3, -733.4, 9.6)],
              [(-169.1, -750.2, 9.5), (-168.8, -736.5, 16.7), (-178.6, -732.5, 16.7)], [(-168.8, -736.5, 16.7), (-168.7, -730.2, 13.6), (-178.6, -732.5, 16.7)],
              [(-123.4, -733.4, 9.6), (-116.3, -733.4, 9.6), (-116.3, -730.2, 13.0)], [(-123.4, -733.4, 9.6), (-116.3, -730.2, 13.0), (-123.4, -730.0, 9.5)], [(-116.3, -733.4, 9.6), (-109.9, -735, 15.2), (-116.3, -730.2, 13.0)]): roof(m, v)      # the last two close a step in the west roof
    for a, e, d in (((-118.3, -764, EAVE), (-108.6, -764, 13.6), (0, .22, 0)), ((-134, -751.3, EAVE), (-134, -742.7, 13.9), (.22, 0, 0))):      # white fire walls across the roofs
        a, e, d = map(np.array, (a, e, d)); q = [a - d, e - d, e + d, a + d]; v = [(*p[:2], p[2] + h) for h in (-.3, .75) for p in q]; f = [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]; m.add(v, f if np.cross(q[1] - q[0], q[3] - q[0])[2] > 0 else [r[::-1] for r in f], 'plaster', tint=WHITE)
def gable(m):
    """The simple city's house w96315896 lacks the top of its west wall between two roofs: one saw the sky through it."""
    q = [(-195.0, -675.8, 12.4), (-195.1, -681.0, 9.4), (-195.2, -687.5, 9.4), (-195.2, -687.5, 11.1), (-195.0, -675.8, 16.1)]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[4], q[0])); m.add([(x - .02, y, z) for x, y, z in q], [list(range(5))[::1 if n[0] < 0 else -1]], 'plaster', tint=(.86, .84, .80))
def pieces(b):
    H = tiles.houses({*HOUSES, CORNER}, (-460, -820, -60, -600)); eaves = json.loads((HERE.parents[1] / 'far/data/houses.json').read_text())['houses']; X = tiles.read((-460, -820, -60, -600))[0]
    foot = {k: T[np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > .05] for k, T in H.items()}
    T = H[CORNER]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[(np.abs(n[:, 2]) < .02 * np.linalg.norm(n, axis=1)) & ((n[:, 1] < -.9 * np.linalg.norm(n, axis=1)) | (n[:, 0] < -.9 * np.linalg.norm(n, axis=1)) & (T[:, :, 1].max(1) < -751))]; T[:, :, 2] = np.minimum(T[:, :, 2], EAVE); H[CORNER] = T; eaves[CORNER] = [0, 0, 0, EAVE]      # its two walls to the water
    b.piece('navy_gable', gable, cell=0, weather=False, lightmap=False)
    b.piece('navy_roofs', lambda m: roofs(m, H), cell=0, weather=False, lightmap=False)
    for k, colour in {**HOUSES, CORNER: BLUE}.items():
        rest = np.concatenate([v for q, v in foot.items() if q != k])
        b.piece('navy_' + k, lambda m, k=k, colour=colour, rest=rest: block(m, H[k], colour, eaves[k][3], lambda p: tiles.heights(X, p), lambda p: np.isfinite(tiles.heights(rest, p)).astype(int)), cell=0, weather=False, lightmap=False)
