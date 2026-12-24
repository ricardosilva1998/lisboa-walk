# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What of the simple city goes away for this place: hide() -> small areas for place.json.
The page takes houses, trees, lamps and ground triangles away by their middle. With whole house outlines 550 m2 of ground went too, in yards and streets behind our houses (found by the Coliseu session, 24 December).
So: one small area on the middle of every house and lamp that stood in our houses, and one on every ground triangle that would lie over our floor. Everything else stays. Run build.py again with a new city; cache/holes.py shows what is missing."""
import gzip, json, math, pathlib, struct
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; FAR = HERE.parents[1] / 'far'
poly = lambda l: shapely.union_all([shapely.Polygon(q).buffer(0) for q in l])
def ground(far, box):
    """Triangles of the simple city's ground, as groundOf() in far/tiles.js reads them (from parts/santo_antao/plan.py city())"""
    d = json.loads((far / 'data/index.json').read_text()); S, out = d['tile'], []
    for t in d['tiles']:
        if not (box[0] < t[1] + S and t[1] < box[2] and box[1] < t[2] + S and t[2] < box[3]): continue
        b = gzip.decompress((far / f'tiles/{t[0]}.tile').read_bytes()); h = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4 + h]); n, m, o = j['n'], j['m'], 4 + h
        p = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4).astype(float); I = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3)
        out.append(np.stack([p[I, 0] / 100 - 128 + t[1], p[I, 1] / 100 - 128 + t[2], p[I, 2] / 250 - 20], -1))
    return np.concatenate(out)
def spot(x, y, r=.05): return [[round(float(x + i * r), 2), round(float(y + j * r), 2)] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def hide(ring, rings, far=FAR):
    """ring: our outline; rings: the outlines of the houses we replace"""
    ours, old = shapely.Polygon(ring).buffer(0), poly(rings); city = json.loads((far / 'data/houses.json').read_text()); near = [q for q in [*city['houses'].values(), *city['lamps']] if old.contains(shapely.Point(q[:2])) and not ours.contains(shapely.Point(q[:2]))]
    T = ground(far, old.bounds); P, mid = shapely.polygons(T[:, :, :2]), shapely.points(T[:, :, :2].mean(1)); over = shapely.area(shapely.intersection(P, ours)); lost = shapely.area(P) - shapely.area(shapely.intersection(P, shapely.union_all([ours, old])))
    take = shapely.contains(old, mid) & ~shapely.contains(ours, mid) & (over > .01) & (lost < np.maximum(.05, over))
    print(len(near), 'houses and lamps away,', int(take.sum()), 'ground triangles over our floor'); return [spot(*q[:2]) for q in near] + [spot(x, y, .02) for x, y in T[take][:, :, :2].mean(1)]
def feet(gone, far=FAR):
    """Lowers the foot of every plain body to 30 cm under the ground round it: on the slope behind the lane three of them ended up to 2.8 m above it"""
    T = ground(far, poly([g['p'] for g in gone]).bounds); tree = shapely.STRtree(shapely.polygons(T[:, :, :2]))
    def z(x, y):
        h = []
        for t in T[tree.query(shapely.Point(x, y), 'intersects')]:
            n = np.cross(t[1] - t[0], t[2] - t[0])
            if abs(n[2]) > 1e-3: h.append(t[0, 2] - (n[0] * (x - t[0, 0]) + n[1] * (y - t[0, 1])) / n[2])
        return h
    for g in gone:
        if 'strip' in g: continue
        p = np.array(g.get('body') or g['p']); h = [v for a, b in zip(p, np.roll(p, -1, 0)) for s in np.linspace(0, .9, 10) for v in z(*(a + (b - a) * s))]; g['z'] = round(float(min([g['z'], *(v - .3 for v in h)])), 1)
    return gone
def backs(ring, gone):
    """Walking walls round our plain house bodies where they do not stand on our own floor: the ground goes on under them. [ax, ay, bx, by, z0, z1], free side on the left, so clockwise round the houses"""
    solid = [(g, shapely.Polygon(g.get('body') or g['p']).buffer(0)) for g in gone if 'strip' not in g and g.get('body', 1)]; whole = shapely.union_all([q for _, q in solid]).buffer(.2, join_style='mitre').buffer(-.2, join_style='mitre'); ours = shapely.Polygon(ring).buffer(.3); out = []
    for part in getattr(whole, 'geoms', [whole]):
        for hole, r in [(0, part.exterior), *((1, q) for q in part.interiors)]:
            c = shapely.get_coordinates(shapely.LinearRing(r.coords).simplify(.05)); inside_left = shapely.LinearRing(c).is_ccw != bool(hole); c = c[::-1] if inside_left else c
            for a, b in zip(c, c[1:]):
                left = shapely.LineString([a, b]).difference(ours)
                for g in getattr(left, 'geoms', [left]):
                    if g.length < .3: continue
                    p, q = np.array(g.coords[0]), np.array(g.coords[-1]); p, q = (p, q) if (q - p) @ (b - a) > 0 else (q, p); m = shapely.Point((p + q) / 2); h = min(solid, key=lambda s: s[1].distance(m))[0]; out.append([*p, *q, h['z'] - 6, h['top']])
    return out
if __name__ == '__main__':
    p = HERE / 'place.json'; d = json.loads(p.read_text()); d['hide'] = hide(d['outline'], [g['p'] for g in json.loads((HERE / 'data/gone.json').read_text()) if 'strip' not in g]); p.write_text(json.dumps(d, ensure_ascii=False)); print(len(d['hide']), 'areas')
