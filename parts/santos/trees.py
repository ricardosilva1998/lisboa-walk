# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the trees stand: the promenade's own rows (things.py), the rest where the laser sees a crown; kinds of parts/cais_do_sodre/trees_*.glb -> data/trees.json {kind: [[x, y, z, degrees, scale]]}.   ./run.sh trees.py"""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from study import HERE, X0, Y0, at, scan
import floors, look_glb, things
from floors import L, OUT, WAY, height
GATES = (-1538, -304), (-1500, -328), (-1443, -302), (-1487, -281)      # of the Jardim de Santos, from OpenStreetMap: no trunk in them
def tops():
    from scipy.ndimage import gaussian_filter, maximum_filter
    h = gaussian_filter(np.clip(scan('top') - floors.field(), 0, 30), 1.1); peak = (h == maximum_filter(h, 7)) & (h > 2.6) & (h < 21); y, x = np.nonzero(peak); return np.c_[x + X0, y + Y0, h[y, x]*1.08]
def main():
    r = np.random.default_rng(6); tall = look_glb.heights(); out = {}; garden = shapely.Polygon(WAY[159992191]['p'] if WAY[159992191]['closed'] else WAY[159992191]['p'] + WAY[159992191]['p'][:1]).buffer(3)
    no = unary_union([p.buffer(2.) for p in floors.HOUSE.values()] + [p.buffer(1.5) for p in floors.PLATFORM.values()] + [LineString(w['p']).buffer(4.5) for w in floors.RAIL] + [LineString(w['p']).buffer(1.9) for w in floors.TRAM] + [floors.quayland()])
    def add(kind, x, y, h):
        for g in GATES:
            if math.dist(g, (x, y)) < 3.2: d = np.array((-1476., -305.)) - g; d /= np.hypot(*d); x, y = np.array(g) + 3*d + 3.4*np.array((-d[1], d[0]))      # beside the path, inside the fence
        if floors.FENCE.exterior.distance(Point(x, y)) < .8: c = np.array(floors.FENCE.centroid.coords[0]); d = c - (x, y); x, y = np.array((x, y)) + 1.2*d/np.hypot(*d)      # not in the monument's fence
        z = height(x, y)
        if z and z[1] not in ('road', 'house', 'ballast', 'sett'): out.setdefault(kind, []).append([round(float(x), 2), round(float(y), 2), round(z[0], 2), round(r.uniform(0, 360)), round(h/tall[kind], 3)])
    for x, y, h in tops():
        p = Point(x, y)
        if not OUT.buffer(-1.5).contains(p) or no.contains(p): continue
        kind = r.choice(['nettle', 'tipuana', 'plane'], p=[.5, .25, .25]) if garden.contains(p) or floors.Polygon(WAY[40444538]['p']).contains(p) else 'washingtonia' if -1165 < x < -1040 and y < -540 else r.choice(['plane', 'jacaranda', 'tipuana'], p=[.5, .35, .15]) if h > 4.5 else 'young'; add(kind, x, y, max(h, 3.2))
    for x, y, z, h, a in things.furnish(floors.quay.Model(), L, 2, 330, masts=False): k = 'nettle' if r.random() < .15 else 'young'; out.setdefault(k, []).append([round(x, 2), round(y, 2), round(z, 2), round(math.degrees(a)), round(h/tall[k], 3)])
    (HERE / 'data/trees.json').write_text(json.dumps(out)); print({k: len(v) for k, v in out.items()}); assert sum(map(len, out.values())) > 150; assert all(math.dist(g, t[:2]) > 3.2 for v in out.values() for t in v for g in GATES), 'no tree in a gate'; return out
if __name__ == '__main__': main()
