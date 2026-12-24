# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What tools/zonecheck.py calls "cut away outside the outline", without the ground our own houses stand on: real holes at the border. uv run -q --with numpy --with "shapely>=2.1" python parts/bairro_alto/edges.check.py"""
import gzip, json, math, pathlib, struct, numpy as np, shapely
ROOT = pathlib.Path(__file__).resolve().parents[2]; P = ROOT / 'parts'; own = shapely.Polygon(json.loads((P / 'bairro_alto/place.json').read_text())['outline']).buffer(0)
index = json.loads((ROOT / 'far/data/index.json').read_text()); size = index['tile']; x0, y0, x1, y1 = own.bounds; tri = []
for name, x, y in (t[:3] for t in index['tiles']):
    if not (x0 - 50 <= x + size and x <= x1 + 50 and y0 - 50 <= y + size and y <= y1 + 50): continue
    b = gzip.decompress((ROOT / f'far/tiles/{name}.tile').read_bytes()); h = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4 + h]); n, m = j['n'], j['m']; o = 4 + h
    p = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :3].astype(float); q = p[np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3)]; tri.append(np.stack([q[..., 0] / 100 - 128 + x, q[..., 1] / 100 - 128 + y], -1))
g = shapely.polygons(np.concatenate(tri)); g = g[shapely.area(g) > 1e-4]; mine = shapely.contains(own, shapely.centroid(g)); gone = shapely.union_all(g[mine]).difference(own); left = shapely.union_all(g[~mine])
W = json.loads((P / 'bairro_alto/data/osm.json').read_text())['ways']; ids = {}
for z in ('bairro_alto', 'chiado', 'bica', 'santa_catarina', 'sao_roque', 'alecrim'):
    for f in json.loads((P / z / 'data/houses.json').read_text()): ids[f['id'].split('_')[0].lstrip('w')] = z
def built(i): return ids.get(i) or ids.get(i.removeprefix('96'))
B = [(str(w['id']), shapely.Polygon(w['p']).buffer(0)) for w in W if w['tags'].get('building') and len(w['p']) > 3]
others = shapely.union_all([shapely.Polygon(json.loads((P / z / 'place.json').read_text())['outline']).buffer(0) for z in ('chiado', 'bica', 'santa_catarina', 'sao_roque', 'alecrim')])
hole = gone.difference(left.buffer(.05)).difference(others); print('gone', round(gone.area), 'm2; not covered by the simple city or a neighbour', round(hole.area))
for k in sorted(getattr(hole.buffer(-.15).buffer(.15), 'geoms', [hole]), key=lambda k: -k.area)[:12]:
    if k.area < 4: continue
    c = k.representative_point(); over = [(i, built(i) or 'NOBODY', round(b.intersection(k).area)) for i, b in B if b.intersects(k) and b.intersection(k).area > 1]; print(round(k.area), 'm2 at', round(c.x), round(c.y), 'houses:', over)
