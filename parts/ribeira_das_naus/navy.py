# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The navy's blocks round the two docks (photos p701, p731): the simple city's house stays; its walls get a skin 6 cm in front with plaster, stone bands, corner pilasters, framed windows and green arched doors."""
import json
from base import *
import ground, tiles
BLUE, PINK, OCHRE, WHITE, GREEN = (.34, .57, .73), (.92, .49, .36), (.80, .76, .58), (.97, .96, .92), (.014, .085, .050)      # blue and pink after photos p701, p737; ochre as parts/municipio paints the ministry
TRIM = (.80, .78, .72)
TILE = (1., .92, .86)
CORNER, EAVE = 'w96315948', 9.55                                        # the block between the two blue wings: hidden (place.json, plan.py), built here as high as they are (photo p701)
WALLS = [(-117.8, -751.4, -123.8, -751.3, -8., 9.), (-118.1, -762.1, -117.8, -751.4, -8., 9.)]
SEAMS = ((-123.8, -751.3), (-118.1, -762.1))                         # there one house runs on into the next: no pilaster
HOUSES = {'w249076538': BLUE, 'w96315931': BLUE, 'w96315915': PINK}
def quad(f, o, y0, y1, z0, z1, mat, tint=(1, 1, 1)): f.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat, tint=tint)
def band(f, o, y0, y1, z0, z1, tint=WHITE):
    mat, tint = ('paint', TRIM) if tint == WHITE else ('stone', tint)      # white stone: the picture of dressed stone is too yellow for it, the plaster's too rough (seen in the page, 23 December)
    if FAR: quad(f, o, y0, y1, z0, z1, mat, tint); return
    box(f, .02, o, y0, y1, z0, z1, mat, tint=tint)
def arch(f, o, c, w, z0, spring, mat, tint): f.add([(o, c - w / 2, z0), (o, c + w / 2, z0)] + [(o, c + w / 2 * math.cos(t), spring + w / 2 * math.sin(t)) for t in np.linspace(0, math.pi, L(9, 3))], [list(range(L(9, 3) + 2))], mat, tint=tint)
def window(f, c, w, z0, h, hood=False, bars=False):
    if FAR: quad(f, .16, c - w / 2, c + w / 2, z0, z0 + h, 'glass'); return
    a, e, t = c - w / 2, c + w / 2, z0 + h                             # layers 4 to 6 cm apart: at 1 cm they flicker from 60 m on
    for q in ((a - .18, a, z0 - .18, t + .18), (e, e + .18, z0 - .18, t + .18), (a, e, z0 - .18, z0), (a, e, t, t + .18)): quad(f, .12, *q, 'paint', TRIM)
    quad(f, .12, a, e, z0, t, 'glass')
    for y in (-w / 2 + .03, 0, w / 2 - .03): quad(f, .16, c + y - .035, c + y + .035, z0, t, 'white')
    for k in (1, 2): quad(f, .16, a, e, z0 + h * k / 3 - .03, z0 + h * k / 3 + .03, 'white')
    band(f, .19, c - w / 2 - .22, c + w / 2 + .22, z0 - .30, z0 - .18)
    if hood: band(f, .26, c - w / 2 - .26, c + w / 2 + .26, z0 + h + .38, z0 + h + .52)
    if bars: [quad(f, .21, c + y - .012, c + y + .012, z0, z0 + h, 'iron') for y in np.arange(-w / 2 + .18, w / 2, .22)]
def door(f, c, g):
    w, spring = 2.4, g + 3.2
    FAR or arch(f, .12, c, w + .5, g - .4, spring, 'paint', TRIM); arch(f, .17, c, w, g - .4, spring, 'paint', GREEN)
    if FAR: return
    quad(f, .22, c - .03, c + .03, g, spring, 'dark'); arch(f, .20, c, w - .22, spring + .06, spring + .06, 'glass', (1, 1, 1))      # a fan light over the leaves
    for t in (45, 90, 135): t = math.radians(t); d, n = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t))) * .025; p = np.array((c, spring + .06)); f.add([(.24, *(p + d * k + n * e)) for k, e in ((0, -1), (w / 2 - .11, -1), (w / 2 - .11, 1), (0, 1))], [[0, 1, 2, 3]], 'paint', tint=GREEN)
    quad(f, .22, c - w / 2, c + w / 2, spring - .05, spring + .05, 'paint', WHITE); [quad(f, .22, c + s * .5 - .36, c + s * .5 + .36, g + z0, g + z0 + 1.2, 'paint', (.02, .11, .065)) for s in (-1, 1) for z0 in (.3, 1.75)]
def french(f, c, g, low):
    """Narrow door with a light over it (photo p701)."""
    w, h = 1.35, 4.4
    if FAR: quad(f, .16, c - w / 2, c + w / 2, g, g + h, 'glass'); return
    a, e, t = c - w / 2, c + w / 2, g + h
    for q in ((a - .2, a, low - .4, t + .2), (e, e + .2, low - .4, t + .2), (a, e, t, t + .2)): quad(f, .16, *q, 'paint', TRIM)
    quad(f, .16, a, e, low - .4, g + 2.7, 'paint', GREEN); quad(f, .16, a, e, g + 2.7, t, 'glass'); quad(f, .20, a, e, g + 2.67, g + 2.75, 'paint', TRIM); quad(f, .20, c - .02, c + .02, g, g + 2.67, 'dark'); quad(f, .20, c - .025, c + .025, g + 2.75, t, 'white'); band(f, .24, a - .24, e + .24, t + .2, t + .32)
def fan(f, c, g, low):
    """Tall white window with a half-round fan (photo p737, west end of the north front)."""
    w, spring = 2.5, g + 4.7
    if FAR: arch(f, .16, c, w, g + .9, spring, 'glass', (1, 1, 1)); return
    arch(f, .12, c, w + .5, low - .4, spring, 'paint', TRIM); arch(f, .16, c, w, g + .9, spring, 'glass', (1, 1, 1)); quad(f, .20, c - w / 2, c + w / 2, spring - .06, spring + .06, 'white')
    for y in np.linspace(-w / 2 + .04, w / 2 - .04, 6): quad(f, .20, c + y - .03, c + y + .03, g + .9, spring, 'white')
    for z in (g + .93, g + 1.7, g + 2.45, g + 3.2, g + 3.95): quad(f, .20, c - w / 2, c + w / 2, z - .03, z + .03, 'white')
    for t in range(20, 180, 20): t = math.radians(t); d, n = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t))) * .025; p = np.array((c, spring)); f.add([(.20, *(p + d * k + n * e)) for k, e in ((.3, -1), (w / 2, -1), (w / 2, 1), (.3, 1))], [[0, 1, 2, 3]], 'white')
def gate(f, c, g, top):
    """High archway up to the band (photos p728, p737: the third bay from the west and the corner of the two blue wings)."""
    w = 2.5; spring = top - .25 - w / 2 - .25
    FAR or arch(f, .12, c, w + .6, g - .4, spring, 'paint', TRIM); arch(f, .16, c, w, g - .4, spring, 'paint', (.012, .05, .035))
    if FAR: return
    arch(f, .20, c, w - .3, spring + .1, spring + .1, 'glass', (1, 1, 1)); quad(f, .22, c - w / 2, c + w / 2, spring - .08, spring + .08, 'paint', TRIM); quad(f, .22, c - .03, c + .03, g, spring, 'dark')
BAND = 7.05                                                          # the stone band, in fifteenths of the wall (photos p701, p728, p737: .44 to .50 of its height)
WEST = 'TTBWAFFWA'                                                   # the first bays of the north front (photo p737)
ORDER = 'WAFWAWFWA'                                                  # ground floor from the left: window, arched door, narrow door (photo p701, north front)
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
        band(f, .14, 0, l, low - .5, low + .95, (.90, .87, .79)); band(f, .22, 0, l, low + BAND * u, low + (BAND + .3) * u); band(f, .24, 0, l, eave - .55, eave - .35); band(f, .45, -.1, l + .1, eave - .35, eave)
        for y in () if FAR else [y for p, y in ((a, (.0, .85)), (b, (l - .85, l))) if min(math.dist(p, q) for q in SEAMS) > .5]: band(f, .18, *y, low - .5, eave - .55)
        for i in range(k):
            c = (i + .5) * step; g = float(gs[i]) if np.isfinite(gs[i]) else low
            if step < 2.6: continue
            north = l > 70 and n[1] < -.9 and colour == BLUE; west = north and i < 9; what = 'W' if g >= low + 1.2 else WEST[i] if west else ORDER[i % 9]
            if west and i in (2, 3) and not FAR: band(f, .18, i * step - .42, i * step + .42, low - .5, eave - .55)
            if l < 7 and n[1] < -.9 and colour == BLUE: what = 'B'      # the archway in the corner of the two wings
            if west and i < 2: quad(f, .08, i * step, (i + 1) * step, low - .5, low + BAND * u, 'paint', TRIM)      # the ground floor is white stone there
            if what == 'A': door(f, c, g)
            elif what == 'B': gate(f, c, g, low + BAND * u)
            elif what == 'F': french(f, c, g, low)
            elif what == 'T': fan(f, c, g, low)
            elif g + 4.8 < low + BAND * u: window(f, c, 1.3, max(g + 1.7, low + 1.7), 2.7, bars=True)
            window(f, c, 1.45, low + 8.2 * u, 2.7 * u, hood=True); window(f, c, 1.3, low + 12.3 * u, 1.4 * u)
        stand(m, f, tuple(a), tuple(b))
LOW = {'w678721767': -3.8, 'w678721768': -3.0}      # two low sheds between dry dock and avenue, height of their eaves; the simple houses stay behind, a way passes 3 m beside them. No photo: plain on purpose
def shed(m, T, eave, ground):
    if FAR: return
    for a, b, n, ts in walls(T):
        l = float(np.hypot(*(b - a))); r = (b - a) / max(l, 1e-6)
        if l < 1.5: continue
        for t in ts: m.add([(p[0] + n[0] * .06, p[1] + n[1] * .06, p[2]) for p in t], [[0, 1, 2]], 'plaster', tint=OCHRE)
        k = max(1, int(l // 4.2)); step = l / k; gs = ground([a + r * (i + .5) * step + n for i in range(k)]); ok = np.isfinite(gs)
        if not ok.any(): continue
        low = float(gs[ok].min()); f = Mesh(); band(f, .12, 0, l, low - .5, low + .35, (.90, .87, .79)); band(f, .14, 0, l, eave - .22, eave)
        for i, g in enumerate(gs):
            c, h = (i + .5) * step, eave - g - .32
            if not ok[i] or step < 2.4 or h < 1.7: continue
            if i % 3 == 1: quad(f, .15, c - .68, c + .68, g - .05, g + min(h, 2.3) + .12, 'paint', TRIM); quad(f, .19, c - .56, c + .56, g - .05, g + min(h, 2.3), 'paint', GREEN); quad(f, .23, c - .015, c + .015, g, g + min(h, 2.3), 'dark')
            else: window(f, c, 1.2, g + 1.0, min(h, 2.3) - 1.0)
        stand(m, f, tuple(a), tuple(b))
def roof(m, v, up=.07):
    """A tiled slope, its rows level whatever way it looks."""
    v = np.array(v, float); n = np.cross(v[1] - v[0], v[2] - v[0]); n /= np.linalg.norm(n)
    if n[2] < 0: v, n = v[::-1], -n
    r = np.array((-n[1], n[0], 0)) / math.hypot(*n[:2]); m.add((v + n * up).tolist(), [list(range(len(v)))], 'tile', tint=TILE, uv=(np.c_[v @ r, v @ np.cross(n, r)] / carmo.SIZE['tile']).tolist())
def roofs(m, H):
    for k in ('w249076538', 'w96315931', 'w96315915'):                              # the city's own roofs are pale there
        n = np.cross(H[k][:, 1] - H[k][:, 0], H[k][:, 2] - H[k][:, 0]); l = np.linalg.norm(n, axis=1); [roof(m, t) for t, z, a in zip(H[k], n[:, 2] / np.maximum(l, 1e-9), l / 2) if .3 < z < .995 and a > 1]
    top, end, w, s = (-108.6, -742.4, 13.6), (-108.6, -772, 13.6), (-131.9, -742.7, 14.1), (-117.8, -751.4, EAVE)      # both wings run on to one corner with a valley
    for v in ([(-118.1, -762.1, EAVE), end, top, s], [end, (-102.4, -765.8, 11), (-102.4, -742.4, 11), top], [(-123.8, -751.3, EAVE), s, top, w], [w, top, (-116.3, -733.4, 9.6), (-123.4, -733.4, 9.6)], [top, (-102.4, -742.4, 11), (-109.9, -735, 15.2)], [top, (-109.9, -735, 15.2), (-116.3, -733.4, 9.6)],
              [(-169.1, -750.2, 9.5), (-168.8, -736.5, 16.7), (-178.6, -732.5, 16.7)], [(-168.8, -736.5, 16.7), (-168.7, -730.2, 13.6), (-178.6, -732.5, 16.7)],
              [(-123.4, -733.4, 9.6), (-116.3, -733.4, 9.6), (-116.3, -730.2, 13.0)], [(-123.4, -733.4, 9.6), (-116.3, -730.2, 13.0), (-123.4, -730.0, 9.5)], [(-116.3, -733.4, 9.6), (-109.9, -735, 15.2), (-116.3, -730.2, 13.0)]): roof(m, v)      # the last two close a step in the west roof
    m.add([(-96, -782.4, 9.6), (-99, -782.4, 9.6), (-99, -800.7, 9.6), (-96, -800.7, 9.6)], [[0, 1, 2, 3]], 'plaster', tint=(.62, .58, .50))      # flat top beside Praça do Comércio: the simple house w96315931 is hidden (seam.py), its balconies stuck out of our wall
    for a, e, d in (((-118.3, -764, EAVE), (-108.6, -764, 13.6), (0, .22, 0)), ((-134, -751.3, EAVE), (-134, -742.7, 13.9), (.22, 0, 0))):      # white fire walls across the roofs
        a, e, d = map(np.array, (a, e, d)); q = [a - d, e - d, e + d, a + d]; v = [(*p[:2], p[2] + h) for h in (-.3, .75) for p in q]; f = [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]; m.add(v, f if np.cross(q[1] - q[0], q[3] - q[0])[2] > 0 else [r[::-1] for r in f], 'plaster', tint=WHITE)
MINISTRY = 'w96315896', (-254.0, -674.62), (-195.3, -675.94), 9.4      # its south wall as far as it shows, seen from outside; behind the blue wings nobody sees it. The simple house stays behind it
def ministry(m, ground):
    _, a, b, e = MINISTRY; g = -7.2
    for a, b in ((a, b), (b, (-195.45, -687.4))): T = np.array([[(*a, g), (*b, g), (*b, e)], [(*a, g), (*b, e), (*a, e)]]); block(m, T, OCHRE, e, ground, lambda p: np.zeros(len(p), int))      # the second: the short wall to the blue wing
MAST = (-148., -717., 12.5, 35.)      # red and white lattice mast on the blue block, from photos p701 and p731 together (two sight lines, both give the top at z 34 to 37)
def mast(m):
    x, y, z0, z1 = MAST; n = 9; h = (z1 - z0) / n; half = lambda i: .62 - .30 * i / n; c = lambda i: [(x + s * half(i), y + t * half(i), z0 + h * i) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(n):
        lo, hi = c(i), c(i + 1); tint = ((.52, .035, .025), (.80, .80, .78))[i % 2]
        if FAR: m.add(lo + hi, [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)], 'paint', tint=tuple(.6 * q for q in tint)); continue
        for k in range(4): j = (k + 1) % 4; [tube(m, [p, q], r, 'paint', 4, tint=tint) for p, q, r in ((lo[k], hi[k], .055), (lo[k], lo[j], .025), (lo[k], hi[j], .025), (lo[j], hi[k], .025))]
    if FAR: return
    tube(m, [(x, y, z1 - .1), (x, y, z1 + 2.2)], .03, 'paint', 4, tint=(.8, .8, .78)); [box(m, x + p - .12, x + p + .12, y + q - .12, y + q + .12, z, z + 1.7, 'white') for p, q, z in ((-.9, -.5, 24.6), (.9, -.5, 25.2), (.1, -1.0, 24.0), (-.8, .5, 31.0), (.8, -.4, 31.4))]
    for q, z in ((-.95, 21.2), (-.95, 27.6)): t = np.linspace(0, math.tau, 13)[:-1]; m.add([(x, y + q + .22, z)] + [(x + .75 * math.cos(a), y + q, z + .75 * math.sin(a)) for a in t], [[0, 1 + i, 1 + (i + 1) % 12] for i in range(12)], 'white')
def pieces(b):
    H = tiles.houses({*HOUSES, CORNER, *LOW}, (-460, -820, -60, -600)); eaves = json.loads((HERE.parents[1] / 'far/data/houses.json').read_text())['houses']; X = np.concatenate([ground.G['T0'].astype(float), tiles.read((-460, -820, -60, -600))[0] - (0, 0, .5)])      # our own ground; the simple city's (lower, so ours wins) only where ours ends
    foot = {k: T[np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > .05] for k, T in H.items()}
    T = H[CORNER]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[(np.abs(n[:, 2]) < .02 * np.linalg.norm(n, axis=1)) & ((n[:, 1] < -.9 * np.linalg.norm(n, axis=1)) | (n[:, 0] < -.9 * np.linalg.norm(n, axis=1)) & (T[:, :, 1].max(1) < -751))]; T[:, :, 2] = np.minimum(T[:, :, 2], EAVE); H[CORNER] = T; eaves[CORNER] = [0, 0, 0, EAVE]      # its two walls to the water
    b.piece('navy_roofs', lambda m: roofs(m, H), cell=0, weather=False, lightmap=False)
    for k, colour in {**HOUSES, CORNER: BLUE}.items():
        rest = np.concatenate([v for q, v in foot.items() if q != k])
        b.piece('navy_' + k, lambda m, k=k, colour=colour, rest=rest: block(m, H[k], colour, eaves[k][3], lambda p: tiles.heights(X, p), lambda p: np.isfinite(tiles.heights(rest, p)).astype(int)), cell=0, weather=False, lightmap=False)
    b.piece('navy_ministry', lambda m: ministry(m, lambda p: tiles.heights(X, p)), cell=0, weather=False, lightmap=False)
    for k, e in LOW.items(): b.piece('navy_' + k, lambda m, k=k, e=e: shed(m, H[k], e, lambda p: tiles.heights(X, p)), cell=0, weather=False, lightmap=False)
    b.piece('navy_mast', mast, cell=0, weather=False, lightmap=False)
