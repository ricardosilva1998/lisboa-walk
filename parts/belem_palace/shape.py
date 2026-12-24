# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The shared shape kit (parts/terreiro_do_trigo/kit.py) with our folder and our materials, and a few shapes of our own."""
import math, pathlib, sys, types
import numpy as np, shapely
from shapely.geometry import Polygon, box
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; P = ROOT / 'parts'
_old = sys.modules.get('study'); sys.modules['study'] = types.SimpleNamespace(HERE=HERE, ROOT=ROOT); sys.path.append(str(P / 'terreiro_do_trigo'))      # the kit asks a module `study` for its folder; ours imports another `study`
from kit import MATS, Front, Model, arch, beam, lathe, tri, write      # noqa
sys.modules.pop('study') if _old is None else sys.modules.update(study=_old)
ONE, CG = (1, 1, 1), (.76, .75, .69); PL, ST, CO = MATS['plaster'][1:], MATS['stone'][1:], (.9, P / 'alcantara/tex/concrete_b.webp', P / 'alcantara/tex/concrete_n.webp', 5)      # not docas/concrete_c: its dark blobs repeat every 4 m on large walls
ROSE = (1.41, 1.52, 2.0)      # takes the plaster picture's own beige out, so that PINK is the pink one sees (photos 7, 13)
MATS.update(pinkwall=(ROSE, *PL), gardenwall=(ROSE, *PL), whitewall=((1.42, 1.56, 2.06), *PL), museum=((1.7, 1.87, 2.5), .7, None, None, 1), concrete=(CG, *CO), pinkbox=(CG, *CO), rooftile=(ONE, *MATS['clay'][1:]), slate=(ONE, .6, None, None, 1), lioz=(ONE, *ST), statue=(ONE, .8, None, None, 1), bronze=(ONE, .45, None, None, 1), hedge=(ONE, .95, P / 'belem_river/tex/lawn_c.webp', P / 'belem_river/tex/lawn_n.webp', 1.6), crown=(ONE, .95, P / 'belem_river/tex/lawn_c.webp', P / 'belem_river/tex/lawn_n.webp', 2.2), steel=(ONE, .35, None, None, 1), darkbox=(ONE, .5, None, None, 1), shopglass_museum=MATS['glass'], shopglass_hall=MATS['glass'], glass_palace=MATS['glass'],
    floor_gravel=((.84, .80, 1), .95, P / 'castle/tex/gravel.webp', P / 'castle/tex/gravel_n.webp', 3), sett_dark=(ONE, .7, P / 'ground/tex/basalt_b.webp', P / 'ground/tex/basalt_n.webp', 3), sett=(ONE, .7, P / 'ground/tex/worn_c.webp', P / 'ground/tex/worn_n.webp', 3), calcada=(ONE, .75, P / 'ground/tex/pale_c.webp', P / 'ground/tex/pale_n.webp', 3), asphalt=(ONE, .92, P / 'chiado/tex/asphalt_color.webp', P / 'chiado/tex/asphalt_normal.webp', 3), lawn=(ONE, .95, P / 'belem_river/tex/lawn_c.webp', P / 'belem_river/tex/lawn_n.webp', 5), deck=(CG, *CO))
PAINT = (.74, .72, .68)      # white paint on plaster: cornices, corner strips and pillar at the gate (photos 7, 11, 30); WHITE is the dim one for the long walls
PINK, WHITE, LIOZ, TILE, GREEN = (.80, .48, .43), (.44, .40, .30), (.80, .77, .68), (.62, .42, .33), (.045, .10, .055)
def quad(a, b, deep):
    """Corners of a building with its front from a to b (street on the right), `deep` metres deep: front left, front right, back right, back left."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a)/np.hypot(*(b - a)); n = np.array((-d[1], d[0])); return [tuple(a), tuple(b), tuple(b + n*deep), tuple(a + n*deep)]
def hip(m, q, z0, z1, over=.45, col=TILE, mat='rooftile', gable=False, soffit=WHITE):
    """Hipped roof over four corners, ridge along the longer side; gable: ends upright."""
    q = np.array(q, float); L, W = math.dist(q[0], q[1]), math.dist(q[1], q[2])
    if W > L: q = np.roll(q, -1, 0); L, W = W, L
    d, n = (q[1] - q[0])/L, (q[2] - q[1])/W; a, b, c, e = q[0] - (d + n)*over, q[1] + (d - n)*over, q[2] + (d + n)*over, q[3] + (n - d)*over; r = 0 if gable else W/2 + over; k0, k1 = (a + e)/2 + d*r, (b + c)/2 - d*r; h = lambda p, z: (*p, z)
    if math.dist(q[0], q[1]) - W < .4 and not gable: k0 = k1 = (a + c)/2
    m.quad(mat, h(a, z0), h(b, z0), h(k1, z1), h(k0, z1), col); m.quad(mat, h(c, z0), h(e, z0), h(k0, z1), h(k1, z1), col); m.tris(mat, [[h(b, z0), h(c, z0), h(k1, z1)], [h(e, z0), h(a, z0), h(k0, z1)]], col); m.quad('plain', h(a, z0), h(e, z0), h(c, z0), h(b, z0), soffit)
def body(m, q, z0, z1, mat, col, rows=(), sides=(0,), pitch=3.3, corner=.5, band=True, frame=LIOZ, skip=(), without=(), paint=None):
    """Four walls with windows: rows [(sill, head, width, rise of the arch, balcony)] on the sides given, no wall on the sides `without`; white corner strips and cornice; paint: cornice painted on pink houses, corners too where the frames are not plain stone."""
    paint = mat == 'pinkwall' if paint is None else paint; top = ('whitewall', PAINT) if paint else ('lioz', frame); edge = ('whitewall', PAINT) if paint and frame != LIOZ else ('lioz', frame)
    for i in range(len(q)):
        if i in without: continue
        f = Front(m, q[i], q[(i + 1) % len(q)]); holes = []
        if i in sides and f.L > 2:
            n = max(1, round((f.L - 1.2)/pitch)); ys = [(k + .5)*(f.L - 1.2)/n + .6 for k in range(n)]
            for s, h, w, rise, bal in rows:
                for y in ys:
                    if any(a < y < b and i == side for side, a, b in skip): continue
                    o = arch(y - w/2, y + w/2, s, h, rise); holes.append(o); f.surround('lioz', o, .16, .05, frame)
                    if bal: rail(m, f, y - w/2 - .35, y + w/2 + .35, s - .05, .45)
        f.wall(mat, z0, z1, holes, col, deep=.2)
        if corner: f.box(edge[0], 0, corner, z0, z1 - .02, 0, .06, edge[1]); f.box(edge[0], f.L - corner, f.L, z0, z1 - .02, 0, .06, edge[1])
        if band: f.box(top[0], -.12, f.L + .12, z1 - .42, z1, 0, .22, top[1])
def rail(m, f, y0, y1, z, o1, h=.95):
    """Small iron balcony on front f."""
    f.box('lioz', y0, y1, z - .16, z, 0, o1, LIOZ)
    if m.light: return
    f.box('iron', y0, y1, z + h - .05, z + h, o1 - .06, o1 - .02); n = int((y1 - y0)/.13)
    for y in np.linspace(y0 + .03, y1 - .03, n): f.box('iron', y - .012, y + .012, z, z + h - .05, o1 - .05, o1 - .026, ends=False, under=False)
    for y in (y0, y1): f.box('iron', y - .015, y + .015, z + h - .05, z + h, 0, o1 - .02)
def fence(m, a, b, z, h=.95, gap=.14, mat='iron', col=ONE):
    """Upright bars between two points; z a number or two."""
    z0, z1 = (z, z) if np.isscalar(z) else z; L = math.dist(a, b); beam(m, mat, (*a, z0 + h), (*b, z1 + h), .03, col); beam(m, mat, (*a, z0 + .1), (*b, z1 + .1), .02, col)
    if m.light: return
    for t in np.arange(gap/2, L, gap)/L: x, y, w = a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t, z0 + (z1 - z0)*t; beam(m, mat, (x, y, w), (x, y, w + h), .013, col, 3)
def oval(y, z, w=.5, h=.5, n=16): return [(y + w*math.cos(t), z + h*math.sin(t)) for t in np.arange(n)*math.tau/n]
def thick(l, w): return shapely.LineString(l).buffer(w/2, cap_style='flat', join_style='mitre')
