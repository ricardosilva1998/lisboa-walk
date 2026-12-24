# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our outline against the simple city, like tools/zonecheck.py's outline line, but the neighbours that load with us (quay, cebolas, comercio) count as ground.
uv run --with numpy --with 'shapely>=2.1' python parts/sul_sueste/outline_check.py [far folder]"""
import gzip, json, struct, sys, numpy as np, shapely
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; FAR = ROOT / (sys.argv[1] if len(sys.argv) > 1 else 'far')
def ring(z): p = json.loads((ROOT / 'parts' / z / 'place.json').read_text()); return shapely.Polygon(p.get('ground', p['outline'])).buffer(0)
own = ring('sul_sueste'); others = {z: ring(z) for z in ('quay', 'cebolas', 'comercio')}
x0, y0, x1, y1 = own.bounds; index = json.loads((FAR / 'data/index.json').read_text()); size = index['tile']; tri = []; z = []
for name, x, y in (t[:3] for t in index['tiles']):
    if not (x0 - 50 <= x + size and x <= x1 + 50 and y0 - 50 <= y + size and y <= y1 + 50): continue
    b = gzip.decompress((FAR / f'tiles/{name}.tile').read_bytes()); h = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4 + h]); n, m = j['n'], j['m']; o = 4 + h
    p = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :3].astype(float); i = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3); q = p[i]
    tri.append(np.stack([q[..., 0] / 100 - 128 + x, q[..., 1] / 100 - 128 + y], -1))
g = shapely.polygons(np.concatenate(tri)); g = g[shapely.area(g) > 1e-4]; c = shapely.centroid(g); mine = shapely.contains(own, c)
theirs = np.zeros(len(g), bool)
for k in others.values(): theirs |= shapely.contains(k, c) & ~mine
left = shapely.union_all(g[~mine & ~theirs]); around = shapely.union_all(list(others.values()))
def show(t, a):
    s = sorted(getattr(a, 'geoms', [a]), key=lambda k: -k.area)[:5]; print(t, round(a.area, 1), 'm2', [(round(k.area, 1), [round(v, 1) for v in k.bounds]) for k in s if k.area > .5])
hole = shapely.union_all(g[mine]).difference(own); show('cut away outside us', hole); show('  of that not under a neighbour or other simple ground', hole.difference(around).difference(left))
twice = left.intersection(own); show('simple city left inside us', twice)
