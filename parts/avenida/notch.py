# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city drops every ground triangle whose centre lies in a hide outline of place.json, also where the triangle reaches out into a lane: a white hole there. This cuts a narrow notch into the outline up to the centre of each such triangle, so the ground stays; houses go by the middle of their footprint and stay hidden. After place.py: python notch.py <tiles> <index.json>"""
import sys, json, pathlib
HERE = pathlib.Path(__file__).parent; s = (HERE / 'cache/edgecity.py').read_text(); exec(s[:s.index('ring=reg.exterior')])
from shapely import LineString, Polygon
pl = json.loads((HERE / 'place.json').read_text()); old = [Polygon(r).buffer(0) for r in pl['hide'][:-1]]; FR = {}; [FR.setdefault(f['id'].rsplit('_', 1)[0], []).append(LineString([np.ravel(su(*f['a'])), np.ravel(su(*f['b']))]).buffer(10.9, cap_style='flat' if f.get('side') else 'square')) for f in json.loads((HERE / 'data/houses.json').read_text()) if not f.get('stub')]
BO = [Polygon(np.c_[su(*np.array(b['ring']).T)]).buffer(0) for b in json.loads((HERE / 'data/bodies.json').read_text())]      # of our own houses only what is built counts: place.py leaves out corners under 12 m2
HU = shapely.unary_union([g.intersection(shapely.unary_union(FR[k])) if k in FR else g for k, g in p['H'].items()] + BO); solid = shapely.unary_union([HU, reg]).buffer(.05)
C = X[..., :2].mean(1); S, U = su(X[..., 0], X[..., 1]); near = np.where((S.mean(1) > -260) & (S.mean(1) < 1180) & (np.abs(U.mean(1)) < 190))[0]; tri = {int(i): Polygon(np.c_[S[i], U[i]]) for i in near}; pts = shapely.points(C)
def lost(hide):
    """Triangles that leave a hole of more than .1 m2 outside our outline and every house."""
    h = shapely.unary_union(hide); shapely.prepare(h); gone = [i for i in tri if h.contains(pts[i])]; g = set(gone); rest = [tri[i] for i in tri if i not in g]; t = shapely.STRtree(rest); out = []
    for i in gone:
        o = tri[i].difference(solid)
        if o.area > .1:
            o = o.difference(shapely.unary_union([rest[k] for k in t.query(o, 'intersects')])).buffer(-.04).buffer(.04)
            if o.area > .1: out.append((i, o.area))
    return out
F = [f for f in json.loads((HERE / 'data/houses.json').read_text()) if not f.get('stub')]; walk = [Point(x, y) for x in np.arange(reg.bounds[0], reg.bounds[2], 3) for y in np.arange(reg.bounds[1], reg.bounds[3], 3) if reg.contains(Point(x, y))]; shapely.prepare(HU)
def floor_up(i):
    """Would this triangle stand up through a shop floor (5 m behind each front)?"""
    for f in F:
        m = LineString([f['a'], f['b']]).buffer(5, cap_style='flat').intersection(Polygon(X[i][:, :2]))
        if m.area > .5:
            w = np.array(m.exterior.coords if m.geom_type == 'Polygon' else m.convex_hull.exterior.coords); z = max(max(at(X[i:i + 1], shapely.STRtree([Polygon(X[i][:, :2])]), q * .98 + w.mean(0) * .02) or [0]) for q in w)
            if z > max(f['z']) + .1: return f['id'], round(float(z - max(f['z'])), 2)
def seen(i):
    """Can one see the hole from our floor, over 90 m at most, past the houses?"""
    o = tri[i].difference(solid); q = [g.representative_point() for g in shapely.get_parts(o) if g.area > .1]
    return any(w.distance(v) < 90 and not HU.intersects(LineString([w, v])) for v in q for w in walk)
mid = [(q.centroid, Point((q.bounds[0] + q.bounds[2]) / 2, (q.bounds[1] + q.bounds[3]) / 2)) for q in old]; new = list(old); L = lost(old); print('holes', len(L), 'm2', round(sum(a for _, a in L), 1)); left = []; skip = {}
for i, a in L:
    if (v := floor_up(i)) and not seen(i): skip[i] = v; continue
    if v: print('kept although above a shop floor, its hole is in sight:', v, np.round((S[i].mean(), U[i].mean()), 1), round(a, 1))
    for k in [k for k, q in enumerate(new) if q.contains(pts[i])]:
        c = pts[i]; e = new[k].exterior; b = e.interpolate(e.project(c)); d = np.array([b.x - c.x, b.y - c.y]); d /= max(np.hypot(*d), 1e-9); q = new[k].difference(LineString([(c.x - d[0] * .05, c.y - d[1] * .05), (b.x + d[0] * .2, b.y + d[1] * .2)]).buffer(.06, cap_style='flat')).buffer(0)
        if q.geom_type != 'Polygon' or q.interiors: q = max(shapely.get_parts(q), key=lambda g: g.area)
        if q.area < new[k].area * .97 or not all(q.contains(m) for m in mid[k] if old[k].contains(m)): left.append((i, round(a, 1), k)); continue
        new[k] = q
rest = lost(new); print('after', len(rest), 'm2', round(sum(a for _, a in rest), 1), 'not possible', left, [np.round((S[i].mean(), U[i].mean()), 1).tolist() + [round(a, 1)] for i, a in rest][:12])
print('left hidden, hole out of sight', list(skip.values()), 'of them in sight', sum(seen(i) for i, _ in rest))
pl['hide'] = [[[round(x, 3), round(y, 3)] for x, y in q.exterior.coords[:-1]] for q in new] + pl['hide'][-1:]
again = lost([Polygon(r).buffer(0) for r in pl['hide'][:-1]]); print('written', len(again), 'holes left, m2', round(sum(a for _, a in again), 1)); (HERE / 'place.json').write_text(json.dumps(pl))
