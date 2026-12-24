# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Along our outline: where the simple city stands higher than our ground (or its house walls begin above it), or our ground higher than its, the upright face between the two -> data/skirt.json, face [ax, ay, bx, by, foot, top], a = left end seen from the lower side; parapet [ax, ay, bx, by, foot, top at a, top at b] along the outline, where the ground falls away behind it. big.py draws them.
parts/sao_carlos/run.sh skirt.py [folder of the city build, default far]      after a new city build, then big.py"""
import gzip, json, struct, sys
import numpy as np, shapely
from shapely.geometry import Point, Polygon
import field as V, see
from field import HERE, ROOT, OUT
FAR = ROOT/(sys.argv[1] if len(sys.argv) > 1 else 'far'); STEP = .5; B = OUT.bounds; BASE = json.loads((FAR/'data/houses.json').read_text())['houses']
def tiles():      # the city's ground triangles near us, as parts/bica/tiles.py reads them
    ix = json.loads((FAR/'data/index.json').read_text()); S = ix['tile']; T = []
    for t, x, y, *_ in ix['tiles']:
        if x + S < B[0] - 20 or x > B[2] + 20 or y + S < B[1] - 20 or y > B[3] + 20: continue
        raw = gzip.decompress((FAR/f'tiles/{t}.tile').read_bytes()); h, = struct.unpack('<I', raw[:4]); n = json.loads(raw[4:4 + h])['n']; o = 4 + h; p = np.frombuffer(raw, '<u2', 4*n, o).reshape(-1, 4); i = np.frombuffer(raw, '<u4' if n > 65535 else '<u2', offset=o + 12*n).reshape(-1, 3).astype(int)
        T.append(np.c_[p[:, 0]/100 - 128 + x, p[:, 1]/100 - 128 + y, p[:, 2]/250 - 20][i])
    return np.concatenate(T)
def top(T, q, near):      # height of the surface at q, the one nearest to `near`
    a = T[(T[:, :, 0].min(1) <= q[0]) & (T[:, :, 0].max(1) >= q[0]) & (T[:, :, 1].min(1) <= q[1]) & (T[:, :, 1].max(1) >= q[1])]; u, v, w = (a[:, k, :2] - q for k in range(3)); x = lambda s, t: s[:, 0]*t[:, 1] - s[:, 1]*t[:, 0]; l = np.c_[x(v, w), x(w, u), x(u, v)]; d = l.sum(1); ok = abs(d) > 1e-9; l = l[ok]/d[ok, None]; z = (l*a[ok][:, :, 2]).sum(1)[(l >= -1e-6).all(1)]
    return None if not len(z) else float(z[np.argmin(abs(z - near))])
def main():
    city = tiles(); T, _, M = see.load(HERE/'floor.glb'); ours = T[np.array([m.startswith(('sc_floor', 'sc_green', 'sc_yard', 'sc_stair')) for m in M])]
    beside = shapely.union_all([Polygon(json.loads((ROOT/f'parts/{n}/place.json').read_text())['outline']).buffer(0) for n in ('chiado', 'cais_do_sodre', 'municipio', 'alecrim')]); mine = shapely.union_all(list(V.MINE.values())); near = {k: g for k, g in V.HOUSE.items() if k not in V.MINE and g.distance(OUT) < 2}; shapely.prepare([beside, mine])
    roofs = np.concatenate([see.load(ROOT/f'parts/municipio/{n}.glb')[0] for n in ('far', 'floor')]); low = Polygon(json.loads((ROOT/'parts/municipio/place.json').read_text())['outline']).buffer(0)      # its house at the calçada has its roof 4 m below our footway
    gates = shapely.multilinestrings([shapely.linestrings([g[:2], g[2:4]]) for g in json.loads((HERE/'walk.json').read_text())['open']]).buffer(.4); c = np.array(shapely.orient_polygons(OUT).exterior.coords); out, rail = [], []
    crest = lambda p0, p1, o, z: [round((top(ours, p - o*.15, z) or z) + 1.05, 2) for p in (p0, p1)]      # its top at both ends, so that pieces meet on a slope
    for a, b in zip(c, c[1:]):      # counterclockwise: outside is to the right
        L = float(np.hypot(*(b - a)))
        if L < .02: continue
        d = (b - a)/L; o = np.array([d[1], -d[0]]); m = max(1, round(L/STEP)); run = []
        for k in range(m):
            p0, p1 = a + d*L*k/m, a + d*L*(k + 1)/m; p = (p0 + p1)/2; i, q = p - o*.15, p + o*.3; run.append(None)
            if mine.contains(Point(i)) or gates.contains(Point(p)): continue
            if low.contains(Point(q)):
                z = top(ours, i, float(V.Z(p[None])[0])); deep = top(roofs, p + o*.6, z or 0)
                if z is not None and deep is not None and deep < z - 1.: rail.append([*np.round(p0, 3).tolist(), *np.round(p1, 3).tolist(), round(max(deep, z - 6) - .3, 2), *crest(p0, p1, o, z)])
                continue
            if beside.contains(Point(q)): continue
            z = top(ours, i, float(V.Z(p[None])[0])); h = next((k for k, g in near.items() if g.contains(Point(q))), None)
            if z is None: continue
            if h: up = max(z + .7, BASE[h][2] + 1. if h in BASE else 0)      # the data has one foot per house, its walls follow the ground: always a plinth, 3 cm before the wall
            else: up = top(city, q, z)
            deep = None if h else top(city, p + o*1.5, z)
            if up is not None and up < z + .5 and deep is not None and deep < z - 1.: rail.append([*np.round(p0, 3).tolist(), *np.round(p1, 3).tolist(), round(min(up, z) - .35, 2), *crest(p0, p1, o, z)]); continue      # the ground falls away right behind our edge: a parapet
            if up is None or abs(up - z) < .12: continue
            run[-1] = (p0, p1, z, up)
        for r in run:
            if r: p0, p1, z, up = r; lift = up > z; e = -o*.03 if lift else o*.03; s, t = (p1, p0) if lift else (p0, p1); out.append([*np.round(s + e, 3).tolist(), *np.round(t + e, 3).tolist(), round(min(z, up) - .35, 2), round(max(z, up) + .02, 2)])
    (HERE/'data/skirt.json').write_text(json.dumps(dict(face=out, parapet=rail)).replace('], [', '],\n[')); print(len(rail), 'pieces of parapet at', sorted({(round(r[0], -1), round(r[1], -1)) for r in rail}), ';',len(out), 'pieces,', round(sum(np.hypot(r[2] - r[0], r[3] - r[1]) for r in out)), 'm, highest', round(max(r[5] - r[4] for r in out), 1))
if __name__ == '__main__': main()
