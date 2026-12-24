# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything that lies on or stands along the roads and the railway: lane lines, crossings, cycle way, lamps, masts and wires of the overhead line.     ./run.sh street.py checks itself."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
import study
import floors, kit
from floors import O, OUT, height, river
from kit import Model, beam, lathe
PAINT, GREY = (.62, .62, .60), (.40, .41, .41); LINE = lambda w: LineString(w['p'])
ROADS = [w for w in O['ways'] if w['tags'].get('highway') in ('primary', 'secondary', 'tertiary') and OUT.intersects(LINE(w))]; CYCLE = [w for w in O['ways'] if w['tags'].get('name', '').startswith('Ciclovia') and OUT.intersects(LINE(w))]
def drape(m, mat, poly, dz, col, only=None):
    """Flat shape laid exactly on the drawn triangles of the ground, dz above them."""
    T, K, tree = floors._up()
    for i in tree.query(poly, 'intersects'):
        if only and K[i] not in only: continue
        a, b, c = T[i]; n = np.cross(b - a, c - a); g = Polygon(T[i][:, :2]).intersection(poly)
        for t in kit.tri(g): m.tris(mat, [np.c_[t, a[2] - ((t - a[:2])@n[:2])/n[2] + dz]], col)
def dashes(l, on, off, r=.06):
    return [shapely.ops.substring(l, s, min(s + on, l.length)).buffer(r, cap_style='flat') for s in np.arange(off/2, l.length - on, on + off)]
def across(p, d, reach=14):      # how far the road goes to both sides of p, at right angles to d
    n = np.array([-d[1], d[0]]); out = []
    for k in (-1, 1):
        s = 0.
        while s < reach and (h := height(*(p + n*k*s))) and h[1] == 'road': s += .25
        out.append(k*s)
    return n, out
def marks(m):
    from shapely.ops import unary_union
    zebra = []
    for q in O['nodes']:
        p = np.array(q['p'])
        if q['tags'].get('highway') != 'crossing' or q['tags'].get('crossing') == 'unmarked' or not OUT.contains(Point(p)): continue
        w = min(ROADS, key=lambda w: LINE(w).distance(Point(p))); l = LINE(w)
        if l.distance(Point(p)) > 3: continue
        s = l.project(Point(p)); a, b = (np.array(l.interpolate(np.clip(s + e, 0, l.length)).coords[0]) for e in (-1, 1)); d = (b - a)/np.hypot(*(b - a)); n, (lo, hi) = across(p, d)
        if hi - lo < 4: continue
        zebra.append(Polygon([p + d*x + n*y for x, y in ((-3.4, lo), (3.4, lo), (3.4, hi), (-3.4, hi))]))
        for y in np.arange(lo + .4, hi - .5, 1.): drape(m, 'marking', Polygon([p + d*x + n*(y + e) for x, e in ((-2, 0), (2, 0), (2, .5), (-2, .5))]), .012, PAINT, ('road',))
    free = OUT.buffer(-.5).difference(unary_union(zebra)) if zebra else OUT
    for w in ROADS:
        for l in river.lines(LINE(w).intersection(free)):
            two = w['tags'].get('oneway') != 'yes'
            if l.length < 12: continue
            for g in dashes(l, 3, 5 if not two else 2.5): drape(m, 'marking', g, .012, PAINT, ('road',))
    for w in CYCLE:
        for l in river.lines(LINE(w).intersection(OUT.buffer(-.3))): drape(m, 'path', l.buffer(1.1, cap_style='flat'), .008, (.62, .34, .27), ('paving', 'square', 'yard', 'green')); [drape(m, 'marking', g, .014, PAINT, ('paving', 'square', 'yard', 'green')) for g in dashes(l, 1, 2, .05)]
def lamp(m, x, y, z, d, high=8.5, arm=1.5):      # steel street lamp, arm towards d
    lathe(m, 'plain', [(.12, 0), (.12, .5), (.075, .55), (.05, high)], (x, y, z), 8, GREY); t = np.array((x, y, z + high)); e = t + (*np.array(d)*arm, .18); beam(m, 'plain', t - (0, 0, .05), e, .03, GREY)
    u = np.array((*d, .08)); beam(m, 'plain', e - u*.1, e + u*.62, .085, (.52, .53, .52)); 
def lamps(m, posts):
    from shapely.ops import linemerge
    done = []
    for name, step, both in (('Avenida de Brasília', 27, True), ('Rua da Cintura do Porto de Lisboa', 27, False), ('Avenida 24 de Julho', 30, False), ('Avenida Dom Carlos I', 28, False)):
        for w in ROADS:
            if w['tags'].get('name') != name: continue
            for l in river.lines(LINE(w).intersection(OUT.buffer(-2))):
                for i, s in enumerate(np.arange(step*.4, l.length, step/(2 if both else 1))):
                    p, q = (np.array(l.interpolate(e).coords[0]) for e in (s, min(s + .5, l.length))); d = (q - p)/max(1e-6, np.hypot(*(q - p))); n, (lo, hi) = across(p, d); k = hi if (i % 2 or not both) else lo; e = p + n*(k + math.copysign(.7, k)); h = height(*e)
                    if abs(k) > 12 or abs(k) < 1.5 or not h or h[1] not in ('paving', 'square', 'yard', 'green', 'path') or any(np.hypot(*(e - f)) < 15 for f in done): continue
                    done.append(e); lamp(m, *e, h[0], -n*math.copysign(1, k)); posts.append((*e, .13, h[0] - .3, h[0] + 4))
    return len(done)
def wires(m, posts):
    """Masts every 45 m on both sides of all tracks, a beam across, and over every track a contact wire with its carrier."""
    T = [LINE(w) for w in floors.RAIL]; last = None; iron = (.36, .37, .37); count = 0; P = np.array(floors.WAY[478296898]['p']); P = P[np.argsort(P[:, 0])]
    for c in np.arange(-1590, -1000, 42.):      # further east the station's own masts take over
        y0, y1 = np.interp((c, c + 4), P[:, 0], P[:, 1]); n = np.array([y0 - y1, 4.])/np.hypot(4, y1 - y0); cut = LineString([(c, y0) - n*3, (c, y0) + n*26]); i = [l.intersection(cut) for l in T]; i = [np.array(g.coords[0]) for q in i for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Point']
        i = sorted((p for p in i if OUT.buffer(-1).contains(Point(p))), key=lambda p: p[1])
        if not i or i[-1][1] - i[0][1] > 30: last = None; continue
        g = float(floors.H(*i[0])[0]) + .1; a, b = i[0], i[-1]; d = np.array((0., 1.)) if np.allclose(a, b) else (b - a)/np.hypot(*(b - a)); a, b = a - d*3.0, b + d*3.0; span = np.hypot(*(b - a)); count += 1
        for p in (a, b): beam(m, 'steel', (*p, g - .4), (*p, g + 7.4), .1, iron, 4); posts.append((*p, .15, g - .4, g + 4))
        beam(m, 'steel', (*a, g + 7.1), (*b, g + 7.1), .06, iron); beam(m, 'steel', (*a, g + 6.7), (*b, g + 6.7), .04, iron); k = max(2, int(span/1.1)); z = [np.r_[a + (b - a)*t/k, g + (7.1 if t % 2 else 6.7)] for t in range(k + 1)]; [beam(m, 'steel', p, q, .02, iron, 3) for p, q in zip(z, z[1:])]
        for p in i: beam(m, 'steel', (*p, g + 6.7), (*p, g + 5.5), .025, iron, 3)
        if last and len(last[0]) == len(i):
            for p, q in zip(last[0], i):
                s = np.linspace(0, 1, 7); w = p + (q - p)*s[:, None]; h = last[1] + (g - last[1])*s; hang = np.c_[w, h + 6.6 - 3.2*s*(1 - s)]; con = np.c_[w, h + 5.55]
                for r, e in ((.011, con), (.011, hang)): [beam(m, 'steel', u, v, r, (.12, .10, .08), 3) for u, v in zip(e, e[1:])]
                for u, v in zip(hang[1:-1], con[1:-1]): beam(m, 'steel', u, v, .006, (.12, .10, .08), 3)
        last = (i, g)
    return count
def build(m, posts): marks(m); a = lamps(m, posts); b = wires(m, posts); print(a, 'lamps', b, 'mast pairs')
if __name__ == '__main__':
    m = Model(); p = []; build(m, p); c = np.concatenate([t for t, *_ in m.p['marking']]); r = c.mean(1); z = [height(x, y) for x, y in r[::40, :2]]; d = [h - q[0] for h, q in zip(r[::40, 2], z) if q]; assert .008 < min(d) and max(d) < .02, (min(d), max(d)); print('street fine', m.count(), {k: sum(len(t) for t, *_ in v) for k, v in m.p.items()})
