# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What one sees from the street, the hills and the lift: roofs of the Casa do Alentejo, dome and stage house of the Coliseu, church Sao Luis dos Franceses; and the passage to the Patio do Tronco with its yard, and the Coliseu's foyer behind its closed doors.
Heights from the laser (measure.py, plan.py). Each building in its own frame."""
import json, os, math
import numpy as np, shapely
from shapely import box as rect
from shapely.geometry import LineString, Polygon
import house, measure as Q, plan
from base import ROOT, Frame, Soup, lin
CO = Frame(*plan.CO); CH = Frame(*plan.CHURCH); PA = Frame(*plan.PASSAGE); TILE, WALL, WALL2, LEAD, DECK = lin('a2614a'), lin('d8cdb4'), lin('cbbfa6'), lin('8b9290'), lin('8a857c'); RED, CREAM, CLAD, BLACK = lin('7e3b3f'), lin('e2dcc6'), lin('b9bdbf'), lin('17130f')
def local(F, i): return Polygon(F.local(Q.WAYS[i]['p'])).buffer(0)
def solid(s, poly, z0, top, wall=WALL, roof=TILE, skip=None, mat='sa_wall'):
    """Walls along a polygon from z0 up to top(x, y), and the roof on it. skip(middle of an edge): no wall there. A folded roof: one call for each flat piece."""
    for g in getattr(poly, 'geoms', [poly]):
        if g.geom_type != 'Polygon' or g.area < .05: continue
        g = shapely.geometry.polygon.orient(g); s.plate('sa_roof', g, lambda x, y: (x, y, top(x, y)), roof, (0, 0, 1))
        for c in [g.exterior, *g.interiors]:
            for a, b in zip(c.coords[:-1], c.coords[1:]):
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if math.dist(a, b) < .02 or skip and skip(*m): continue
                e = [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], top(*b[:2])), (a[0], a[1], top(*a[:2]))]; s.faces(mat, [e], wall, (b[1] - a[1], a[0] - b[0], 0))
def gable(s, poly, base, axis, ridge, eave0, peak, eave1, wall=WALL, mat='sa_wall'):
    """Gable roof on a polygon: axis 0 = ridge runs along u at v = ridge, 1 = along v at u = ridge."""
    x0, y0, x1, y1 = poly.bounds; lo, hi = (y0, y1) if axis == 0 else (x0, x1)
    for a, b, za, zb in ((lo, ridge, eave0, peak), (ridge, hi, peak, eave1)):
        cut = rect(x0 - 1, a, x1 + 1, b) if axis == 0 else rect(a, y0 - 1, b, y1 + 1); solid(s, poly.intersection(cut), base, lambda x, y, a=a, b=b, za=za, zb=zb: za + (zb - za) * ((y if axis == 0 else x) - a) / (b - a), wall, skip=lambda x, y: abs((y if axis == 0 else x) - ridge) < .01, mat=mat)
ROOFS = [r for r in json.loads((ROOT / 'parts/roofs/data/santo_antao_bodies.json').read_text()) if r['id'].startswith('santo_antao_')]      # tile roofs of the roofs session; its two front roofs of the Coliseu are left out, sao_domingos has them
def under(s, F, z0, kind):
    """Plain walls from a flat deck up to the foot of the tile roofs."""
    for r in ROOFS:
        if kind in r['id']: solid(s, Polygon(F.local(np.array(r['ring']))).buffer(-.02, join_style=2), z0, lambda x, y, z=r['foot'] + .1: z, mat='sa_side', roof=DECK)
def alentejo():
    s = Soup(); o = local(house.F, Q.ALENTEJO); d = 15.8; c, v = house.CU, house.CV; h = house.H; court = rect(c - h - .3, v - h - .3, c + h + .3, v + h + .3)
    solid(s, o, -1., lambda x, y: d, roof=DECK, skip=lambda x, y: abs(y) < .05, mat='sa_side'); s.t['sa_roof'] = []; s.plate('sa_roof', o.difference(court), lambda x, y: (x, y, d), DECK, (0, 0, 1)); under(s, house.F, d, 'alentejo')
    solid(s, o.intersection(rect(-9, .3, 50, 6.05)), d, lambda x, y: 16.55, roof=DECK, mat='sa_side')      # up to where sao_domingos' front roof begins (16.5), or one looks in under it at both ends
    for t in house.TURN: q = Soup(); z = d - house.Z0; g = house.GLASS_Z - house.Z0; q.faces('sa_wall', [[(-h - .3, h + .3, z), (h + .3, h + .3, z), (h + .3, h + .3, g), (-h - .3, h + .3, g)]], WALL2, (0, 1, 0)); q.faces('sa_wall', [[(-h, h, g), (h, h, g), (h + .3, h + .3, g), (-h - .3, h + .3, g)]], WALL2, (0, 0, 1)); s.take(q, house.side(t))
    return s
VIEW = (-330., 280.)      # terrace of Sao Pedro de Alcantara
def stripes(s, prof, u, v, n=18, k=4):
    """Dome in 18 broad stripes, dark red and cream in turn (photo of July 2014 from Sao Pedro de Alcantara: 20 degrees each; seen from there, red begins right of the middle)."""
    w0 = math.atan2(*(CO.local(VIEW) - np.array([u, v]))[::-1])
    for i in range(n):
        a = [w0 + math.tau * (i + j / k) / n for j in range(k + 1)]; P = np.array([[(u + r * math.cos(w), v + r * math.sin(w), z) for w in a] for r, z in prof])
        for A, B in zip(P, P[1:]): s.add('sa_lead', np.concatenate([np.stack([A[:-1], A[1:], B[1:]], 1), np.stack([A[:-1], B[1:], B[:-1]], 1)]), CREAM if i % 2 else RED)
def shut():
    """Behind windows and open doors. Black stands always behind the other windows of both fronts; the three shut pieces fill the doors as long as the inside is not drawn (near.js)."""
    g, y = house.GATE, 1.5; w = lambda s, poly, v: s.plate('sa_black', poly, lambda x, z: (x, v, z), BLACK, (0, -1, 0)); a, c, i, p, f = (Soup() for _ in range(5))
    w(a, rect(.1, -.9, house.F.L - .1, 16.4).difference(rect(g - .86, -2, g + .86, 3.4)), y); w(c, rect(.1, -.9, CO.L - .1, 22.9).difference(rect(*FOYER[:1], FOYER[2], FOYER[1], FOYER[3])), .62)
    w(i, rect(g - .86, -.9, g + .86, 3.4), y); q = house.H + .3; i.plate('sa_black', rect(house.CU - q, house.CV - q, house.CU + q, house.CV + q), lambda x, y: (x, y, 9.), BLACK, (0, 0, 1)); p.faces('sa_black', [[(.4, -HALF, 2.6), (.4, HALF, 2.6), (.4, HALF, 7.), (.4, -HALF, 7.)]], BLACK, (-1, 0, 0)); w(f, rect(FOYER[0], FOYER[2], FOYER[1], FOYER[3]), .62)
    return dict(alentejo=a, coliseu=c, shutinside=i, shutpassage=p, shutfoyer=f)
def coliseu():
    s = Soup(); o = local(CO, Q.COLISEU); body = o.intersection(rect(-20, 26, 100, 100)); u, v = (float(q) for q in CO.local(plan.DOME)); solid(s, body, -1., lambda x, y: 21., WALL, TILE)
    solid(s, Polygon(CO.local(np.array(plan.STAGE))), 21., lambda x, y: 30.05, CLAD, DECK, mat='sa_clad'); under(s, CO, 21., 'coliseu_west')
    for q, z in ((rect(47, 36.2, 87, 41.6), 24.5), (rect(-7, 40.8, 6.5, 61), 23.4)): solid(s, body.intersection(q), 21., lambda x, y, z=z: z, WALL2, DECK)
    n = 72; prof = [(plan.DRUM_R, 20.9)] + [(r_, z) for r_, z in ((24.3, 22.2), *plan.DOME_Z[1:11])]; stripes(s, prof, u, v); R = plan.LANTERN_R
    s.lathe('sa_lead', [(R, 32.2), (R, 32.6)], (u, v, 0), LEAD * .8, 24); s.lathe('sa_dark', [(R - .1, 32.6), (R - .1, 34.2)], (u, v, 0), lin('4c5355'), 24); s.lathe('sa_lead', [(R - .1, 34.2), (R + .35, 34.3), (R + .35, 34.5), (2.2, 35.5), (.3, 36.), (.16, 36.1), (.12, 37.2), (.01, 37.3)], (u, v, 0), CREAM, 24)
    for i in range(24):
        w = math.tau * i / 24; c = np.array([math.cos(w), math.sin(w)]); s.bar('sa_lead', (u + c[0] * R, v + c[1] * R, 32.5), (u + c[0] * R, v + c[1] * R, 34.3), .07, CREAM)
    for i in range(24):      # small windows in the drum, where it stands free above the roofs
        w = math.tau * (i + .5) / 24; c, e = np.array([math.cos(w), math.sin(w)]), np.array([-math.sin(w), math.cos(w)]); m = np.array([u, v]) + c * (plan.DRUM_R * math.cos(math.pi / n) + .02); s.faces('sa_dark', [[(*(m + e * a), z) for a, z in ((-.7, 21.2), (.7, 21.2), (.7, 22.), (-.7, 22.))]], lin('4c5355'), (*c, 0))
    return s
def opening(s, m, w, z0, z1, cols=2, rows=3, leaves=None):
    """Window with a stone frame that stands out .13, glass behind white bars; leaves = colour: a door with two panelled leaves."""
    st, white = lin('b7ad98'), lin('d8d4c8'); b = .17
    for x0, x1, a, c, out in ((m - w - b, m - w, z0, z1 + b, .13), (m + w, m + w + b, z0, z1 + b, .13), (m - w, m + w, z1, z1 + b, .13), (m - w - b - .05, m + w + b + .05, z0 - .14, z0, .19)): s.box('sa_wall', x0, x1, -out, .02, a, c, st, 'V')
    if leaves is not None:
        s.box('sa_wood', m - w, m + w, -.03, .0, z0, z1, leaves, 'V'); s.box('sa_wood', m - .035, m + .035, -.07, -.03, z0, z1, leaves * .8, 'V'); h = (z1 - z0 - .2) / 3
        for g in (-1, 1):
            for i in range(3): s.box('sa_wood', *sorted((m + g * .1, m + g * (w - .08))), -.055, -.03, z0 + .1 + i * h + .05, z0 + .1 + (i + 1) * h - .05, leaves * 1.35, 'V')
        return
    s.faces('sa_dark', [[(m - w, -.015, z0), (m + w, -.015, z0), (m + w, -.015, z1), (m - w, -.015, z1)]], lin('252b30'), (0, -1, 0)); t = .022
    for i in range(cols + 1): x = m - w + 2 * w * i / cols; q = t * (1 if 0 < i < cols else 2); s.box('sa_wall', x - q, x + q, -.06, -.015, z0, z1, white, 'VzZ')
    for i in range(rows + 1): z = z0 + (z1 - z0) * i / rows; q = t * (1 if 0 < i < rows else 2); s.box('sa_wall', m - w, m + w, -.055, -.015, max(z - q, z0), min(z + q, z1), white, 'VuU')
def church():
    """Sao Luis dos Franceses, plain: gabled front with one door and a round window (no photo; shape after the laser, the rest a stand-in)."""
    s = Soup(); o = local(CH, Q.CHURCH); L = CH.L; far = o.bounds[3]; gable(s, o, 1., 1, L / 2, 19.6, 23., 19.6, lin('e3dccb'), 'sa_church'); st = lin('b7ad98')
    for x in (.0, L - .7): s.box('sa_wall', x, x + .7, -.10, .02, 1., 19.4, st, 'V')
    s.box('sa_wall', -.1, L + .1, -.25, .02, 13.2, 13.6, st, 'V'); m = L / 2; opening(s, m, 1.05, 3.66, 7.0, leaves=lin('4a2f22')); s.box('sa_wall', m - 1.5, m + 1.5, -.42, .02, 7.17, 7.45, st, 'V'); s.box('sa_wall', m - 1.35, m + 1.35, -.30, .02, 3.0, 3.66, st, 'V')      # the lane climbs from 3.23 to 3.6 past the door: a level threshold, its low end one step high
    c = lambda r: [(m + r * math.cos(a), 16.2 + r * math.sin(a)) for a in np.linspace(0, math.tau, 25)[:-1]]; s.plate('sa_wall', Polygon(c(1.25), [c(.95)]), lambda x, z: (x, -.13, z), st, (0, -1, 0)); s.plate('sa_dark', Polygon(c(.95)), lambda x, z: (x, -.015, z), lin('252b30'), (0, -1, 0))
    for r, way in ((.95, -1), (1.25, 1)): e = c(r); s.t.setdefault('sa_wall', []); [s.faces('sa_wall', [[(a[0], -.13, a[1]), (b[0], -.13, b[1]), (b[0], .02, b[1]), (a[0], .02, a[1])]], st, (way * (a[0] - m), 0, way * (a[1] - 16.2))) for a, b in zip(e, e[1:] + e[:1])]
    for a in np.arange(4) * math.pi / 4: d = .95 * np.array([math.cos(a), math.sin(a)]); s.bar('sa_wall', (m - d[0], -.04, 16.2 - d[1]), (m + d[0], -.04, 16.2 + d[1]), .022, lin('d8d4c8'), (0, 1, 0))
    for x in (m - 4, m, m + 4): opening(s, x, .6, 8.7, 11.3, 3, 5)
    return s
FOYER = 9.5, 41.5, 2.0, 7.2      # along the front from, to, z from, to
HALF, ZP, SPRING = plan.PASSAGE_HALF, (2.7, 3.0), 2.45; LONG = PA.L
def zfloor(x): return ZP[0] + (ZP[1] - ZP[0]) * min(max(x, 0), LONG) / LONG
def yard(): return Polygon(PA.local(plan.YARD))
def tronco():
    """Passage (x from the street inwards, y to its left) under house 96192098, and the yard. Tile fields of our own: no words, no faces."""
    s = Soup(); setts, pave, stone = lin('5d5a55'), lin('97907f'), lin('a49a83'); h = HALF - .02; arc = [(h * math.cos(w), SPRING + h * math.sin(w) * .92) for w in np.linspace(0, math.pi, 15)]; end = lambda y: _reach(y); K = 11
    X = np.linspace(-1.2, 1, 2)
    for y0, y1, c in ((-HALF, -1.05, pave), (-1.05, 1.05, setts), (1.05, HALF, pave)): s.faces('sa_floor', [[(0, y0, ZP[0]), (0, y1, ZP[0]), (end(y1), y1, zfloor(end(y1))), (end(y0), y0, zfloor(end(y0)))]], c, (0, 0, 1))
    B = [(0, 1.2, stone, 0), (1.2, 2.42, (1, 1, 1), 1), (2.42, SPRING, lin('d9d8cf'), 0)]
    for g in (-1, 1):
        e = end(g * h); [s.faces('sa_fields' if t else 'sa_wall', [[(0, g * h, zfloor(0) + a), (e, g * h, zfloor(e) + a), (e, g * h, zfloor(e) + b), (0, g * h, zfloor(0) + b)]], c, (0, -g, 0)) for a, b, c, t in B]      # sa_fields: tile fields from parts/walls (near.js, DRESS)
    for i, (a, b) in enumerate(zip(arc, arc[1:])): s.faces('sa_vault', [[(0, a[0], ZP[0] + a[1]), (end(a[0]), a[0], zfloor(end(a[0])) + a[1]), (end(b[0]), b[0], zfloor(end(b[0])) + b[1]), (0, b[0], ZP[0] + b[1])]], (1, 1, 1), (0, -(a[0] + b[0]), SPRING * 2 - a[1] - b[1] - .01))
    for g in (-1, 1): s.faces('sa_wall', [[(.01, g * h, 2.), (.01, g * (HALF + .24), 2.), (.01, g * (HALF + .24), ZP[0] + SPRING), (.01, g * h, ZP[0] + SPRING)]], WALL2, (-1, 0, 0))      # closes the joint behind sao_domingos' stone arch
    for a, b in zip(arc, arc[1:]):      # wall round the vault, at both ends
        for x, d in ((lambda y: 0., -1), (end, 1)): z = zfloor(x(0)); s.faces('sa_wall', [[(x(a[0]), a[0], z + a[1]), (x(b[0]), b[0], z + b[1]), (x(b[0]), b[0], 2.85 + SPRING + HALF), (x(a[0]), a[0], 2.85 + SPRING + HALF)]], WALL2, (d, 0, 0))
    return s
APRON = [t for *_, t in json.loads((ROOT / 'parts/santo_antao/data/apron.json').read_text()) if abs((t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])) > 1e-3]      # without the faces of the kerbs: to walk on
def patio():
    """The yard: always drawn, or there would be a hole in the city's ground."""
    s = Soup(); setts, stone = lin('5d5a55'), lin('a49a83'); g = yard(); s.plate('sa_roof', g, lambda x, y: (x, y, zfloor(LONG)), setts, (0, 0, 1))
    for a, b in zip(g.exterior.coords[:-1], g.exterior.coords[1:]):      # yard wall, open where the passage comes in
        for q in _cut(a, b): n = shapely.geometry.polygon.orient(g); s.faces('sa_yard', [[(*q[0], 2.6), (*q[1], 2.6), (*q[1], 6.2), (*q[0], 6.2)]], lin('cfc3a8'), (g.representative_point().x - q[0][0], g.representative_point().y - q[0][1], 0)); _back(s, q, g); s.faces('sa_wall', [[(*q[0], 6.2), (*q[1], 6.2), (*_off(q[1], q[0], q[1], g), 6.2), (*_off(q[0], q[0], q[1], g), 6.2)]], stone, (0, 0, 1))
    p, q = (PA.local(np.array(t)) for t in ((-74.2, 417.38), (-70.4, 417.38))); d = (q - p) / 12; inn = np.array([-d[1], d[0]]); inn *= np.sign(inn @ (np.array(g.representative_point().coords[0]) - p)) / np.linalg.norm(inn)      # square to the wall, or the boards outside sink into it
    for i in range(12): a, b = p + d * i + inn * .05, p + d * (i + .94) + inn * .05; s.faces('sa_wall', [[(*a, 3.05), (*b, 3.05), (*b, 5.7), (*a, 5.7)]], lin('3f5a52'), (*inn, 0)); a, b = a - inn * .4, b - inn * .4; s.faces('sa_wall', [[(*a, 3.05), (*b, 3.05), (*b, 5.7), (*a, 5.7)]], lin('3f5a52'), (*-inn, 0))      # the closed gate, from both sides
    return s
def _back(s, q, g):      # the yard wall from the road behind it; not at the passage, which comes in through it
    a, b = (np.array(_off(p, q[0], q[1], g)) for p in q); m = (a + b) / 2
    if m[0] > LONG + 3: s.faces('sa_yard', [[(*a, 2.6), (*b, 2.6), (*b, 6.2), (*a, 6.2)]], lin('cfc3a8'), (*(m - (np.array(q[0]) + q[1]) / 2), 0))
def _off(p, a, b, g):
    n = np.array([-(b[1] - a[1]), b[0] - a[0]]) / math.dist(a, b); c = np.array(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)); n = -n if g.contains(shapely.Point(*(c + n * .1))) else n; return tuple(np.array(p) + n * .3)
def _reach(y):      # how far the passage runs at this y before it is in the yard
    c = LineString([(3, y), (40, y)]).intersection(yard().exterior); return min(p.x for p in getattr(c, 'geoms', [c])) if not c.is_empty else LONG
def _cut(a, b):
    l = LineString([a[:2], b[:2]]).difference(rect(3, -HALF, LONG + 1.5, HALF)); return [(q.coords[0], q.coords[-1]) for q in getattr(l, 'geoms', [l]) if not q.is_empty and q.length > .02]
LAVRA = os.environ['LAVRA'] == '1' if 'LAVRA' in os.environ else 'lavra' in json.loads((ROOT / 'app/places.json').read_text())      # its rows bring this front. Until then a plain one of ours, or one looks through the house into the yard. Build again when lavra goes into the list
def house_over():
    """The house over the passage: only what sao_domingos' front does not show. Its body in their data/gone.json has to go, it would fill the vault."""
    s = Soup(); o = local(PA, Q.HOUSE); front = lambda x, y: x < 1.2 and (LAVRA or y > -2.1); ring = o.difference(rect(-5, -HALF, 40, HALF)); gable(s, o, 2.8 + SPRING + HALF, 1, (o.bounds[0] + o.bounds[2]) / 2, 15.6, 17.6, 15.6, WALL2, 'sa_side'); solid(s, ring, 1., lambda x, y: 2.8 + SPRING + HALF, WALL2, DECK, lambda x, y: front(x, y) or abs(abs(y) - HALF) < .01, 'sa_side'); LAVRA or plain(s)
    if LAVRA: q, r = (PA.local(np.array(t)) for t in ((-50.7, 401.2), (-51.05, 402.66))); s.faces('sa_side', [[(*q, 1.), (*r, 1.), (*r, 2.8 + SPRING + HALF), (*q, 2.8 + SPRING + HALF)]], WALL2, (-1, 0, 0)); s.faces('sa_side', [[(*q, 1.), (*r, 1.), (*r, 2.8 + SPRING + HALF), (*q, 2.8 + SPRING + HALF)]], WALL2, (1, 0, 0))      # their front begins 1.3 m further on: closed from both sides
    return s, o
def plain(s):
    """Windows and doors of that front, flat, after the simple city's houses."""
    F = Frame((-50.7, 401.2), (-54.8, 418.3)); q = Soup(); stone, door = lin('b7ad98'), lin('3f3a30')
    for i in range(6): m = F.L * (i + .5) / 6; opening(q, m, .62, 3.3, 5.7, 2, 4, door if i % 2 else None); [opening(q, m, .52, z, z + 1.75) for z in (7.3, 10.2, 13.)]
    q.box('sa_wall', 0, F.L, -.10, .02, 6.55, 6.8, stone, 'V'); q.box('sa_wall', 0, F.L, -.22, .02, 15.35, 15.62, stone, 'V'); s.take(q, lambda T: np.concatenate([PA.local(F.world(T)[..., :2]), T[..., 2:]], -1))
def foyer():
    """Behind the Coliseu's three closed glass doors: a plain room 5 m deep, three inner doors, lamps."""
    s = Soup(); (L0, L1, z, h), a, b = FOYER, .64, 5.7; mar, w = lin('b8a98e'), lin('d9c9a8'); s.faces('sa_floor', [[(L0, a, z), (L1, a, z), (L1, b, z), (L0, b, z)]], mar, (0, 0, 1)); s.faces('sa_wall', [[(L0, a, h), (L1, a, h), (L1, b, h), (L0, b, h)]], w, (0, 0, -1)); s.faces('sa_wall', [[(L0, b, z), (L1, b, z), (L1, b, h), (L0, b, h)]], w, (0, -1, 0)); [s.faces('sa_wall', [[(x, a, z), (x, b, z), (x, b, h), (x, a, h)]], w, (g, 0, 0)) for x, g in ((L0, 1), (L1, -1))]
    for x in (13.05, 25.45, 37.85): s.box('sa_wall', x - 1.5, x + 1.5, b - .08, b, z, 5.4, lin('8d7a5c'), 'V'); s.box('sa_wood', x - 1.25, x + 1.25, b - .11, b - .08, z, 5.1, lin('5a1f1c'), 'V'); s.lathe('sa_lamp', [(.05, 0), (.30, .1), (.30, .3), (.05, .4)], (x, 3.1, 6.2), lin('ffcf8a'), 12)
    for x in (19.2, 31.7): s.box('sa_wall', x - .35, x + .35, 2.8, 3.5, z, h, mar, 'zZ')
    return s
def walking():
    """Floor, walls and posts of passage and yard, in the passage's frame, as house.walking()."""
    e = LONG + 1.2; A = [('sett', [(-.25, -HALF, ZP[0]), (0, -HALF, ZP[0]), (0, HALF, ZP[0]), (-.25, HALF, ZP[0])]), ('sett', [(0, -HALF, ZP[0]), (LONG, -HALF, ZP[1]), (LONG, HALF, ZP[1]), (0, HALF, ZP[0])]), ('sett', [(LONG, -HALF, ZP[1]), (e, -HALF, ZP[1]), (e, HALF, ZP[1]), (LONG, HALF, ZP[1])])]
    A += [('sett', [(*q[:2], ZP[1]) for q in t.exterior.coords[:3]]) for t in shapely.constrained_delaunay_triangles(yard()).geoms]; W = [((0, g * HALF), (_reach(g * HALF), g * HALF), (3, 0), 2.6, 6.) for g in (-1, 1)]; c = yard().representative_point(); g = yard()
    for a, b in zip(g.exterior.coords[:-1], g.exterior.coords[1:]):
        for p, q in _cut(a, b): n = np.array([-(q[1] - p[1]), q[0] - p[0]]) / math.dist(p, q); m = np.add(p, q) / 2; m = m + n * .1 if g.contains(shapely.Point(*(m + n * .1))) else m - n * .1; W.append((p, q, tuple(m), 2.6, 6.2))
    return A, W, []
