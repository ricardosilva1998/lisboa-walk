# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Special tops of the east row, on top of the plain houses of data/houses.json (houses.py ends those walls at `top`; everything above is here): pink house r1389359, blue w96390009, blue-white w96390024, brown w96390012,
cream w96390025, white corner house w96390031 with its bay windows and dome.
python3 tools/slot.py blender -b --factory-startup -P parts/restauradores/east.py               -> east/part.blend, east.glb and test pictures; then python3 parts/restauradores/slim.py east
python3 tools/slot.py blender -b --factory-startup -P parts/restauradores/east.py -- --far      -> east_far.glb
Sizes: camera of photo 118 solved from seven house corners of the map (2 to 3 px); heights at those corners agree with the laser to .3 m. Blue house: photo 119 and the laser. Not seen in any photo: the fronts in Travessa de Santo Antao, Rua do Jardim do
Regedor and Rua dos Condes; they go on like the square's. Drawn in city metres, x east, y north: every front is stood on its line with stand()."""
import json, math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import paint, work, eden_paint as EP, foz_paint as FP          # noqa: F401
from shapes import *          # noqa: F403
from shapes import FAR, L, Mesh
from kit import skirt, plate, stand
from foz import PANE, WHITE, STONE, SLATE, rect, pane_uv, bars
import mesh as K
WALL, IRON, DIM, METAL, FLAT = 'eden_cream', 'foz_iron', 'foz_dim', 'east_zinc', 'east_paint'
work.FARCOL.update(eden_cream=(.72, .71, .56), east_zinc=(1, 1, 1), east_paint=(1, 1, 1), foz_dim=(.045, .05, .055))
RNG = np.random.default_rng(118); PALE = (1.02, 1.0, 1.0); DARK = (.035, .04, .042); HOUSES = {h['id']: h for h in json.loads((HERE / 'data/houses.json').read_text())}; RINGS = {k: v['ring'][:-1] for k, v in json.loads((HERE / 'data/map.json').read_text())['areas'].items() if f'{k}_0' in HOUSES}
def paint_(c, mean=(.718, .712, .559)): return tuple((int(c[i:i + 2], 16) / 255) ** 2 * .68 / k for i, k in zip((0, 2, 4), mean))      # the plain rows' plaster is the square of its colour, and dirt takes a tenth: the same light on our wall
class Front:
    """One front of a plain house: a = left end seen from the street, L long, E = where its wall ends. r, l: how far our wall goes on round a corner."""
    def __init__(s, key): h = HOUSES[key]; s.a, s.b, s.E = h['a'], h['b'], h['top']; s.L = math.dist(s.a, s.b); s.d = ((s.b[0] - s.a[0]) / s.L, (s.b[1] - s.a[1]) / s.L)
    def draw(s, m, f): t = Mesh(); f(t); stand(m, t, s.a, s.b)
    def at(s, y, o=0.): return (s.a[0] + s.d[0] * y + s.d[1] * o, s.a[1] + s.d[1] * y - s.d[0] * o)
OUT = .14                                                                # our walls stand this far before the plain wall below: its flat top, urns and roof disappear inside
def head(c, w, z0, zs, rise, kind, n=7):
    """Opening, counterclockwise from its lower right corner. flat, arch (segment or half circle) or tip (a round arch with a small point)."""
    if FAR or kind == 'flat': zs += rise; return [(c + w, z0), (c + w, zs), (c - w, zs), (c - w, z0)]
    if kind == 'arch': R = (w * w + rise * rise) / (2 * rise); a = math.asin(min(1, w / R)); return [(c + w, z0)] + [(c + R * math.sin(t), zs + rise - R + R * math.cos(t)) for t in np.linspace(a, -a, n + 1)] + [(c - w, z0)]
    side = [(1., 0.), (.96, .24), (.83, .47), (.62, .67), (.36, .81), (.13, .89), (0., 1.)]
    return [(c + w, z0)] + [(c + w * u, zs + rise * v) for u, v in side] + [(c - w * u, zs + rise * v) for u, v in side[-2::-1]] + [(c - w, z0)]
def window(m, glass, i, c, w, z0, zs, rise, kind, o, frame=.15, thick=.07, tint=PALE, mat=STONE, door=True):
    """What fills an opening of our own walls: stone frame, white wood, panes."""
    p = head(c, w, z0, zs, rise, kind); top = zs + rise
    if FAR: pane(glass, p, [], o + .02, DIM); return
    sweep(m, p, [(0, o - .02), (frame, o - .02), (frame, o + thick), (0, o + thick)], mat, tint); q = o - .17
    bars(m, [(c - w, c - w + .06, z0, zs, .06), (c + w - .06, c + w, z0, zs, .06), (c - .05, c + .05, z0, zs, .07), (c - w, c + w, zs - .05, zs + .04, .08), (c - w, c + w, z0, z0 + (.30 if door else .07), .05)], q)
    for s in (-1, 1): a, b = sorted((c + s * .05, c + s * (w - .05))); pane_uv(glass, a, b, z0 + .05, zs, q + .005, ((i * 5 + i // 3) % 4, (i * 3 + 1) % 4), s > 0)
    if kind != 'flat': pane(glass, head(c, w - .01, zs, zs, rise, kind), [], q + .004, DIM); box(m, q - .03, q + .05, c - .025, c + .025, zs, top - .04, WHITE)
    if not door: box(m, o - .02, o + thick + .08, c - w - frame - .05, c + w + frame + .05, z0 - .13, z0, mat, .02, tint=tint)
def storey(m, glass, y0, y1, z0, z1, wins, skin, wall, o=OUT, **k):
    """Wall with windows (c, w, z0, zs, rise, kind)."""
    slab(m, rect(y0, y1, z0, z1), [] if FAR else [head(*q) for q in wins], o - .32, o, skin, wall, edge=STONE, back=False); [window(m, glass, i, *q, o, **k) for i, q in enumerate(wins)]
def rail(iron, y0, y1, z, o=.40, h=.95, step=.13):
    """Railing before a front: two rails, a row of bars, returns to the wall."""
    if FAR: return box(iron, o - .01, o + .01, y0, y1, z + .45, z + h, IRON)
    for a, r in ((.07, .012), (h - .14, .010), (h, .02)): tube(iron, [(0, y0, z + a), (o, y0, z + a), (o, y1, z + a), (0, y1, z + a)], r, IRON, 4)
    for y in np.linspace(y0, y1, max(2, round((y1 - y0) / step)))[1:-1]: tube(iron, [(o, y, z + .07), (o, y, z + h)], .009, IRON, 3)
    for y in np.arange(y0 + step * 1.5, y1 - .1, step * 2): iron.add([(o + .005, y - .05, z + h - .07), (o + .005, y, z + h - .13), (o + .005, y + .05, z + h - .07), (o + .005, y, z + h - .01)], [[0, 1, 2, 3]], IRON)
def posts(m, a, b, z0, z1, step=.27, r=.082, tint=PALE):
    """Turned stone posts from one plan point to another."""
    n = max(1, round(math.dist(a, b) / step)); h = z1 - z0
    if FAR: return
    for i in range(n): t = (i + .5) / n; lathe(m, [(r * .9, 0), (r * .5, h * .16), (r, h * .38), (r * .45, h * .78), (r * .9, h)], (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z0), STONE, 5, tint)
def sides(m, key, z1, tint):
    """The house's walls away from the street, from the ground up: the plain rows leave them open."""
    r = RINGS[key]; r = r if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) > 0 else r[::-1]; f = [(h['a'], h['b']) for k, h in HOUSES.items() if k.startswith(key + '_')]
    for a, b in zip(r, r[1:] + r[:1]):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if any(abs((q[0] - p[0]) * (mid[1] - p[1]) - (q[1] - p[1]) * (mid[0] - p[0])) / math.dist(p, q) < .5 and min(math.dist(mid, p), math.dist(mid, q)) < math.dist(p, q) for p, q in f): continue
        m.add([(*a, .5), (*b, .5), (*b, z1), (*a, z1)], [[0, 1, 2, 3]], WALL, tint=tint)
def cornice(m, path, z, h, d, tint=PALE, o=OUT): skirt(m, path, [(o, z), (o + d * .15, z + h * .1), (o + d * .3, z + h * .4), (o + d * .8, z + h * .55), (o + d, z + h * .8), (o + d, z + h), (-.4, z + h + .02)] if not FAR else [(o, z), (o + d, z + h * .7), (-.4, z + h + .02)], STONE, tint)
def spike(m, x, y, z, h, w=.58):
    loft(m, x, y, [(w * .72, 0), (w * .72, .10), (w * .52, .16), (w * .52, .34), (w * .74, .40), (w * .74, .50), (w * .30, .56), (w * .56, .66), (w * .06, h - .10), (w * .10, h - .06), (w * .04, h)] if not FAR else [(w * .7, 0), (w * .6, .6), (w * .05, h)], z, 4, turn=.25, mat=STONE, tint=PALE)
# ---------------------------------------------------------------- pink house: top floor, balustrade, spikes, round corner stone
def pink(m, iron, glass):
    A, B = Front('r1389359_1'), Front('r1389359_0'); E, col = A.E, paint_('e6bfa8'); path = [A.a, A.b, B.b]; T = 25.7
    for f, y0, y1 in ((A, 0, A.L + OUT), (B, -OUT, B.L)):
        n = round(f.L / 2.87); wins = [((i + .5) * f.L / n, .55, E + .85, E + 2.55, 0, 'flat') for i in range(n)]; t, g = Mesh(), Mesh(); storey(t, g, y0, y1, E - .02, T - .5, wins, WALL, col, door=False, frame=.17); stand(m, t, f.a, f.b); stand(glass, g, f.a, f.b)
        s = Mesh(); k = max(2, round((f.L - 1.4) / 2.87)); ys = np.linspace(.35 if f is A else 1.0, f.L - (1.0 if f is A else .35), k + 1)
        for a, b in zip(ys, ys[1:]): c = Mesh(); posts(c, (-.12, a + .30), (-.12, b - .30), T + .22, T + 1.40); s.join(c)
        FAR or [box(s, -.34, .06, y - .30, y + .30, T + .2, T + 1.42, STONE, .01, True, PALE) for y in ys]; FAR and box(s, -.16, -.10, 0, f.L, T + .3, T + 1.4, STONE, tint=(.6, .6, .6)); stand(m, s, f.a, f.b)
    cornice(m, path, T - .55, .55, .30); skirt(m, path, [(-.36, T), (.06, T), (.06, T + .22), (-.36, T + .22)], STONE, PALE); skirt(m, path, [(-.36, T + 1.40), (.08, T + 1.40), (.10, T + 1.46), (.10, T + 1.58), (.04, T + 1.63), (-.38, T + 1.63), (-.38, T + 1.40)], STONE, PALE)
    skirt(m, path, [(-.5, T + .02), (-1.2, T + .05), (-6, 29.6), (-11, 25.8)], SLATE, (3.2, 1.35, .8))                                 # tiles, hidden from the square, seen from the hills
    q = A.at(A.L - .38, -.38); r = .60; z0 = 3.4; ring = [(r + .10, z0), (r + .10, z0 + 1.7), (r, z0 + 1.8)]
    if not FAR: ring += [(r + e, z + d) for z in np.arange(z0 + 2.7, T - .7, .92) for e, d in ((0, -.02), (-.012, 0), (0, .02))]
    lathe(m, [(r, z0), (r, T - .4), (r + .32, T), (r + .1, T + 1.6), (0, T + 1.66)] if FAR else [*ring, (r, T - .55), (r + .14, T - .42), (r + .32, T - .10), (r + .32, T), (r + .04, T + .02), (r + .04, T + 1.36), (r + .12, T + 1.44), (r + .12, T + 1.60), (0, T + 1.66)], (*q, 0), STONE, L(16, 6), PALE)
    if not FAR:
        for z, h, d in ((9.45, .4, .14), (E - .5, .55, .50)): lathe(m, [(r - .02, z), (r + d * .3, z + h * .3), (r + d, z + h * .7), (r + d, z + h), (r - .02, z + h + .04)], (*q, 0), STONE, 16, PALE)
    [spike(m, *f.at(y, -.15), T + 1.6, 2.05) for f, y in ((A, .35), (A, A.L - 1.15), (B, 1.15), (B, B.L - .35))]; sides(m, 'r1389359', T, col)
# ---------------------------------------------------------------- blue house: slate floor with white dormer windows, zinc dormers above
def blue(m, iron, glass):
    A, B = Front('w96390009_0'), Front('w96390009_1'); E = A.E; path = [A.a, A.b, B.b]; T = 22.6; white = (1.18, 1.26, 1.40)
    for f, y0, y1 in ((A, 0, A.L + OUT), (B, -OUT, B.L)):
        n = round(f.L / 3.1); wins = [((i + .5) * f.L / n, .52, E + .04, E + 2.10, .28, 'arch') for i in range(n)]; t, g, r = Mesh(), Mesh(), Mesh(); storey(t, g, y0, y1, E - .02, T, wins, SLATE, (.42, .44, .47), frame=.34, thick=.20, tint=white)
        if not FAR:
            for c, w, z, zs, rise, _ in wins: sweep(t, head(c, w + .34, zs, zs, rise + .16, 'arch')[1:-1], [(-.02, OUT), (.10, OUT), (.14, OUT + .34), (-.02, OUT + .30)], STONE, white); [box(t, OUT, OUT + .28, *sorted((c + s * (w + .02), c + s * (w + .40))), E, E + .5, STONE, .03, tint=white) for s in (-1, 1)]
        rail(r, .06, f.L - .06, E + .04); rail(r, .1, f.L - .1, T + .52, -.1, .9, 1.2); [stand(u, v, f.a, f.b) for u, v in ((m, t), (glass, g), (iron, r))]
        t, g = Mesh(), Mesh()
        for c in (1.9, 5.3, 8.7) if f is A else (6., 10., 14.):       # zinc dormers with round roofs
            p = [(c + 1.25, T + .5), (c + 1.25, 24.9)] + [(c + 1.25 * math.cos(a), 24.9 + .55 * math.sin(a)) for a in np.linspace(0, math.pi, L(9, 3))[1:-1]] + [(c - 1.25, 24.9), (c - 1.25, T + .5)]; slab(t, p, [], -4.6, -1.0, METAL, (.10, .102, .11), back=False)
            if not FAR: sweep(t, p, [(-.02, -1.05), (.10, -1.05), (.10, -.88), (-.02, -.88)], METAL, (.13, .132, .14)); bars(t, [(c - .55, c - .48, T + 1., 24.7, .05), (c + .48, c + .55, T + 1., 24.7, .05), (c - .55, c + .55, 24.63, 24.7, .05)], -.99, METAL, (.05, .05, .055))
            pane(g, rect(c - .5, c + .5, T + 1., 24.65), [], -.985, DIM)
        stand(m, t, f.a, f.b); stand(glass, g, f.a, f.b)
    cornice(m, path, T, .5, .42, white); skirt(m, path, [(-.3, T + .52), (-1.6, T + .56), (-3.0, 24.5), (-4.6, 25.2), (-9., 25.4)], METAL, (.12, .122, .13)); sides(m, 'w96390009', T + .5, paint_('e6e2d8'))
# ---------------------------------------------------------------- blue-white house: red floor with four arched windows
def red(m, iron, glass):
    A = Front('w96390024_0'); E, T, N = A.E, 26.95, A.L; g, r, t = Mesh(), Mesh(), Mesh(); path = [A.a, A.b]; col = paint_('b0705f'); grey = (.24, .255, .30)
    wins = [(c, .56, E + .04, E + 2.15, .42, 'arch') for c in (1.55, 4.6, 7.75, 10.75)]; storey(t, g, 0, N, E - .02, T, wins, WALL, col, frame=.20, thick=.10, tint=grey)
    if not FAR:
        for c, w, z, zs, rise, _ in wins: sweep(t, head(c, w + .18, zs - .1, zs - .1, rise + .12, 'arch')[1:-1], [(-.02, OUT), (.12, OUT), (.16, OUT + .30), (-.02, OUT + .26)], STONE, grey)
        for z in np.arange(E + .4, T - .1, .38):      # the boards of the red floor
            e = [0.] + [v for c, w, *_ in wins if z < E + 2.75 for v in (c - w - .22, c + w + .22)] + [N]; [box(t, OUT - .01, OUT + .018, a, b, z, z + .03, WALL, tint=tuple(k * .72 for k in col)) for a, b in zip(e[::2], e[1::2]) if b - a > .1]
    white = (1.12, 1.18, 1.28); box(t, -.6, .34, 5.75, 6.62, E, 29.1, STONE, .02, True, white); box(t, -.68, .42, 5.67, 6.70, 28.75, 28.95, STONE, .03, True, white); box(t, -.7, .44, 5.65, 6.72, 29.1, 29.35, STONE, .05, True, white); box(t, -.5, .24, 0, .45, E, 27.6, STONE, .02, True, white)
    rail(r, .06, N - .06, E + .04); box(t, -.12, .20, 0, N, T, T + .10, STONE, .02, True, white); box(t, -.10, .16, 0, N, T + .60, T + .70, STONE, .02, True, white)
    if not FAR: [box(t, -.02, .07, y - .035, y + .035, T + .10, T + .60, STONE, 0, True, white) for y in np.arange(.55, N, .17) if not 5.7 < y < 6.7]
    stand(m, t, A.a, A.b); stand(glass, g, A.a, A.b); stand(iron, r, A.a, A.b); skirt(m, path, [(-.12, T), (-1.6, T + .05), (-5, 30.6), (-13, 30.9)], METAL, (.16, .16, .165)); sides(m, 'w96390024', T, paint_('d8d5cc'))
# ---------------------------------------------------------------- brown and cream house: pointed windows, dark roofs
def heads(m, f, key, floors, wall=None):
    """Round heads with a small point before the square windows of the plain floors: a plate in the wall's colour over the whole square frame, or a stone one inside it (wall=None, for tiled walls)."""
    h = HOUSES[key]
    if FAR: return
    for k in floors:
        z0 = h['base'] + h['floors'][k][0]; zs = z0 + 2.12
        for c in h['bays']:
            hole = head(c, .50, z0, zs, .62, 'tip'); slab(m, rect(c - .93, c + .93, z0, z0 + 3.12) if wall else rect(c - .66, c + .66, z0, z0 + 2.86), [hole], .02, .09, WALL if wall else STONE, wall or PALE, edge=STONE, back=False)
            sweep(m, hole, [(0, .06), (.05, .06), (.05, .12), (0, .12)], METAL, DARK); ball(m, (.11, c, zs + .74), (.05, .06, .10), METAL, 5, 4, DARK)
def brackets(m, y0, y1, z, step=1.45): FAR or [box(m, 0, .40, y - .09, y + .09, z - .58, z - .30, STONE, .05, tint=PALE) for y in np.linspace(y0, y1, round((y1 - y0) / step) + 1)]
def brown(m, iron, glass):
    key = 'w96390012_0'; A = Front(key); E, T, N = A.E, 19.9, A.L; g, r, t = Mesh(), Mesh(), Mesh(); path = [A.a, A.b]; col = paint_('a9835f')
    storey(t, g, 0, N, E - .02, T, [(c, .56, E + .04, E + 3.0, 0, 'flat') for c in HOUSES[key]['bays']], WALL, col, frame=.17); heads(t, A, key, (0,)); rail(r, .06, N - .06, E + .04); brackets(t, .3, N - .3, E)
    for y in () if FAR else (0, N - .45): box(t, 0, OUT + .04, y, y + .45, E, T, STONE, .01, True, PALE)
    e = np.linspace(.3, N - .3, 6); FAR or [box(t, -.30, .05, y - .3, y + .3, T + .45, T + 1.35, STONE, .01, True, PALE) for y in e]; box(t, -.34, .10, 0, N, T + 1.35, T + 1.5, STONE, .02, True, PALE)
    for i, (a, b) in enumerate(zip(e, e[1:])): c = Mesh(); posts(c, (-.12, a + .32), (-.12, b - .32), T + .5, T + 1.35, .24); t.join(c)
    FAR and box(t, -.16, -.10, 0, N, T + .45, T + 1.4, STONE, tint=(.6, .6, .6))
    for c in (3.0, 7.2, 11.4): box(t, -3.4, -1.7, c - .8, c + .8, T + .5, 22.6, METAL, .03, tint=(.30, .36, .26)); FAR or box(t, -3.6, -1.55, c - .95, c + .95, 22.6, 22.75, METAL, .03, True, (.10, .10, .10)); pane(g, rect(c - .5, c + .5, T + 1.4, 22.4), [], -1.69, DIM)
    cornice(t2 := Mesh(), path, T, .45, .40); m.join(t2); [stand(u, v, A.a, A.b) for u, v in ((m, t), (glass, g), (iron, r))]; skirt(m, path, [(-.3, T + .47), (-1.2, T + .5), (-6.2, 24.4), (-14, 23.6)], SLATE, (.55, .50, .52)); sides(m, 'w96390012', T + .4, paint_('d8d0c0'))
def cream(m, iron, glass):
    key = 'w96390025_0'; A = Front(key); E, T, N = A.E, 20.75, A.L; g, r, t = Mesh(), Mesh(), Mesh(); path = [A.a, A.b]; bays = HOUSES[key]['bays']; col = paint_('e9dfc2')
    storey(t, g, 0, N, E - .02, T, [(c, .50, E + .04, E + 2.42, .66, 'tip') for c in bays], WALL, col, frame=.05, thick=.05, tint=DARK, mat=METAL); heads(t, A, key, (0, 1), col); rail(r, .06, N - .06, E + .04); brackets(t, .3, N - .3, E); FAR or [ball(t, (OUT + .06, c, E + 3.22), (.05, .06, .11), METAL, 5, 4, DARK) for c in bays]
    for y in () if FAR else (0, N - .45): box(t, 0, OUT + .04, y, y + .45, E, T, STONE, .01, True, PALE)
    z0, z1 = T + .5, T + 1.5; e = [0.] + [v for c in bays for v in (c - 1.05, c + 1.05)] + [N]; box(t, -.3, .06, 0, N, z0, z1, FLAT, tint=(.36, .05, .045))       # white frames round five red panels
    [box(t, .05, .14, a, b, z0, z1, STONE, .01, tint=PALE) for a, b in zip(e[::2], e[1::2])]; [box(t, .05, .14, 0, N, a, b, STONE, .01, tint=PALE) for a, b in ((z0, z0 + .12), (z1 - .10, z1)) if not FAR]; box(t, -.36, .22, 0, N, z1, z1 + .12, STONE, .03, True, PALE)
    if not FAR:
        for c in bays:
            for j in range(3):
                for i in range(9): y, z = c - 1.05 + 2.1 * (i + .5 + .5 * (j % 2 - .5)) / 9, z0 + .25 + .25 * j; t.add([(.075, y - .07, z), (.075, y, z - .07), (.075, y + .07, z), (.075, y, z + .07)], [[0, 1, 2, 3]], STONE, tint=PALE)
    cornice(t2 := Mesh(), path, T, .5, .42); m.join(t2); [stand(u, v, A.a, A.b) for u, v in ((m, t), (glass, g), (iron, r))]; skirt(m, path, [(-.3, z1 + .1), (-.7, z1 + .12), (-7.4, 25.6), (-14.5, 24.2)], SLATE, (.92, .76, .88)); sides(m, 'w96390025', T + .5, paint_('d8d0c0'))
# ---------------------------------------------------------------- white corner house: stacked bay windows round the corner, parapet, dome
def white(m, iron, glass):
    A, B = Front('w96390031_0'), Front('w96390031_1'); E = B.E; W = (1.10, 1.17, 1.28); col = paint_('ebe8e0'); r = RINGS['w96390031']; i = min(range(len(r)), key=lambda i: math.dist(r[i], B.a)); round_ = [tuple(p) for p in r[i:i + 5]][::-1]; path = [A.a, *round_, B.b]      # round_: the rounded corner, five points
    skirt(m, round_, [(.02, 4.), (.02, E)], WALL, col); skirt(m, path, [(-.3, E), (.10, E), (.10, E + .08), (.03, E + .12), (.03, E + .62), (.12, E + .66), (.12, E + .78), (-.3, E + .80)], STONE, W)
    na, nb = (A.d[1], -A.d[0]), (B.d[1], -B.d[0]); shift = lambda p, n, o: (p[0] + n[0] * o, p[1] + n[1] * o)
    def plan(y, o, inner=0.): y -= inner; return [A.at(A.L - 1.6 + inner, 0), A.at(A.L - 1.6 + inner, o), shift(A.b, na, o), shift(B.a, nb, o), B.at(y, o), B.at(y, 0)]
    def deck(z0, z1, y, o, tint=W): p = plan(y, o); skirt(m, p, [(0, z0), (0, z1)], STONE, tint); plate(m, p, z1, STONE, tint); t = Mesh(); plate(t, p, z0, STONE, tint); m.add(t.v, [f[::-1] for f in t.f], STONE, tint=tint)
    def level(z, top, y, o, cols):
        """One storey of the bay: floor, parapet, posts, lintel."""
        if FAR: skirt(m, plan(y, o), [(0, z - .3), (0, z + 1.17), (-.5, z + 1.18)], STONE, W); return
        deck(z - .30, z, y, o + .10); p = plan(y, o); q = plan(y, o - .16, .16); skirt(m, p, [(0, z), (0, z + 1.05)], STONE, W); skirt(m, p, [(-.02, z + 1.05), (.06, z + 1.06), (.06, z + 1.17), (-.2, z + 1.18)], STONE, W)
        skirt(m, [q[k] for k in range(5, -1, -1)], [(0, z), (0, z + 1.1)], STONE, W); [skirt(m, p, [(0, h), (.05, h + .01), (.05, h + .08), (0, h + .09)], STONE, W) for h in (z + .10, z + .86)]
        for a, b, n in zip(p[1:4], p[2:5], cols):
            for k in range(n + 1): x = [a[j] + (b[j] - a[j]) * k / n for j in (0, 1)]; k and k < n and tube(m, [(*x, z + 1.15), (*x, top - .55)], [.10, .085], STONE, 7, tint=W)
        for x in p[1:5]: loft(m, *x, [(.21, 0), (.21, .10), (.16, .14), (.15, top - z - 1.90), (.22, top - z - 1.80), (.22, top - z - 1.70)], z + 1.15, 4, turn=.5 + math.degrees(math.atan2(*B.d[::-1])) / 90, mat=STONE, tint=W)
        skirt(m, p, [(-.14, top - .57), (.10, top - .57), (.10, top - .30), (-.14, top - .30)], STONE, W)
    Z = (9.45, 12.90, 16.55, 20.70); level(Z[0], Z[1], B.L - .25, 1.10, (1, 2, 5)); level(Z[1], Z[2], 3.6, 1.05, (1, 2, 2)); level(Z[2], Z[3], 3.6, 1.05, (1, 2, 2)); deck(Z[3] - .30, Z[3] + .12, 3.6, 1.25)
    p = plan(3.6, 1.05); skirt(m, p, [(.06, Z[3] + .1), (.02, Z[3] + .5), (-.22, Z[3] + .85), (-.55, Z[3] + 1.02), (-1.2, Z[3] + 1.1)], STONE, W)
    for z, zt in zip(Z, Z[1:]):                               # doors behind the open bays, in the rounded corner
        c = Mesh(); a, b = A.b, B.a; pane(c, rect(.35, math.dist(a, b) - .35, z, zt - .75), [], .42, DIM); stand(glass, c, a, b); c = Mesh()
        if not FAR: bars(c, [(.33, .43, z, zt - .7, .06), (math.dist(a, b) / 2 - .05, math.dist(a, b) / 2 + .05, z, zt - .7, .06), (math.dist(a, b) - .43, math.dist(a, b) - .33, z, zt - .7, .06), (.33, math.dist(a, b) - .33, zt - .85, zt - .7, .06)], .43); stand(m, c, a, b)
    if not FAR:
        for f, ys in ((B, (.5, 2., 3.4, 5., 6.7, 8.5)), (A, (A.L - .5, A.L - 1.4))): t = Mesh(); [levels(t, y, [(8.35, .22, .10), (8.55, .26, .45), (9.0, .30, .85), (9.16, .32, .95)], .04, STONE, W) for y in ys]; stand(m, t, f.a, f.b)
    t, g = Mesh(), Mesh(); c, z0, z1 = 7.6, E + .5, 24.2; slab(t, rect(c - 1.05, c + 1.05, z0, z1), [] if FAR else [rect(c + a - .36, c + a + .36, z0 + .25, z1 - .3) for a in (-.45, .45)], -.30, -.05, STONE, W, back=False); box(t, -1.6, -.28, c - 1.05, c + 1.05, z0, z1, STONE, 0, tint=W); box(t, -1.9, .22, c - 1.3, c + 1.3, z1, z1 + .16, METAL, .04, True, (.07, .07, .075))
    [pane(g, rect(c + a - .36, c + a + .36, z0 + .25, z1 - .3), [], L(-.2, -.03), DIM) for a in (-.45, .45)]; stand(m, t, B.a, B.b); stand(glass, g, B.a, B.b)
    skirt(m, path[:1] + [path[1], path[5]] + path[6:], [(-.42, E + .5), (-.85, 24.5), (-1.3, 25.9), (-6., 27.3)], METAL, (.13, .125, .13)); D = (-99.17, 343.9); n = L(24, 6)      # dome: 3 to 3.4 m wide (photo 118, laser), top from the laser, so far forward that it stands free of the plain attic
    lathe(m, [(1.60, E + .3), (1.60, 24.9)] if FAR else [(1.60, E + .3), (1.60, 24.5), (1.68, 24.55), (1.80, 24.68), (1.82, 24.82), (1.60, 24.9)], (*D, 0), STONE, n, W); prof = [(1.58, 24.88), (1.69, 25.3), (1.66, 25.75), (1.51, 26.25), (1.25, 26.75), (.90, 27.2), (.55, 27.6), (.24, 27.9), (.09, 28.05)]; prof = prof[::2] if FAR else prof
    lathe(m, prof, (*D, 0), METAL, n, (.15, .155, .18)); FAR or lathe(m, [(.09, 28.0), (.15, 28.12), (.05, 28.24), (.09, 28.34), (.0, 28.8)], (*D, 0), METAL, 7, (.20, .205, .22))
    if not FAR: [tube(m, [(D[0] + (q + .012) * math.cos(a), D[1] + (q + .012) * math.sin(a), z) for q, z in prof], .035, METAL, 4, tint=(.24, .245, .27)) for a in np.arange(12) * math.tau / 12]
    sides(m, 'w96390031', E + .7, col)
PIECES = dict(pink=(pink, 0), blue=(blue, 0), red=(red, 0), brown=(brown, 0), cream=(cream, 0), white=(white, 0))
def mats(m):      # slate and zinc rough: the evening sun behind the viewer shines straight back from an upright wall, at .55 the slate was as pale as plaster
    m(WALL, img=WALL, rough=.9, tint=True); m(STONE, img=STONE, rough=.85, tint=True); m(SLATE, img=SLATE, rough=.95, tint=True); m(PANE, img=PANE, rough=.06, ior=1.6); m(WHITE, col=(.80, .79, .76), rough=.45, tint=False); m(IRON, col=(.022, .023, .026), rough=.5)
    m(DIM, col=(.026, .030, .032), rough=.07, ior=1.6); m(METAL, rough=.8, tint=True); m(FLAT, rough=.8, tint=True)
HOUSE = work.House('east', PIECES, a=(0, 0), b=(0, 1), end=1, ground=lambda y: 4.6, ledges=(), mats=mats)      # a, b: front coordinates (o, y) are city x and y
if __name__ == '__main__': HOUSE.main('north,dome,red,pink,blue')
