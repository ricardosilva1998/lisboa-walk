# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run --with shapely --with numpy python parts/sky/pack/stay36.py <site> <place> <holes.json> <holes.json with the old city> [x,y,radius: only the holes there]     (both from cache/r36/holes.mjs)
Keeps the city's ground where a new place has none of its own inside its outline: the pieces of the exact cut that lie over such a hole get the mark "stay" (far/cutlines.py). Heights and shapes stay as they are. Until the place's own floor reaches its outline."""
import gzip, json, pathlib, struct, sys
import numpy as np, shapely
from shapely import Polygon
S, place = pathlib.Path(sys.argv[1]), sys.argv[2]; now, was = (json.loads(pathlib.Path(f).read_text()) for f in sys.argv[3:5]); O = Polygon(json.loads((S / f'parts/{place}/place.json').read_text())['outline']).buffer(0)
H = np.array([list(map(float, k.split(','))) for k in now if now[k] is None and was.get(k) is not None])
if len(sys.argv) > 5: x, y, r = map(float, sys.argv[5].split(',')); H = H[np.hypot(H[:, 0] - x, H[:, 1] - y) < r]      # elsewhere a kept piece can hang over a roof (714,-423)
print(place, len(H), 'points without ground')
for t in json.loads((S / 'far/data/index.json').read_text())['tiles']:
    x0, y0 = t[1] - 128, t[2] - 128; here = H[(H[:, 0] > t[1]) & (H[:, 0] < t[1] + 256) & (H[:, 1] > t[2]) & (H[:, 1] < t[2] + 256)]      # the corners count from 128 m outside the tile
    if not len(here): continue
    f = S / f'far/tiles/{t[0]}.tile'; b = gzip.decompress(f.read_bytes()); h = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4 + h]); n, m, o = j['n'], j['m'], 4 + h
    p = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :2] / 100 + (x0, y0); idx = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3); T = shapely.polygons(p[idx])
    hit = np.unique(shapely.STRtree(T).query(shapely.points(here), 'dwithin', distance=.02)[1]); hit = hit[shapely.contains(O, shapely.points(p[idx[hit]].mean(1)))]; stay = {i for a, k in j.get('stay', []) for i in range(a, a + k)}; new = sorted(set(map(int, hit)) - stay)
    print(f.name, len(here), 'points,', len(new), 'pieces stay,', round(float(shapely.area(T[new]).sum()), 1), 'm2, the largest', round(float(max(shapely.area(T[new]), default=0)), 1)); s = np.array(sorted(stay | set(new)))
    j['stay'] = [[int(g[0]), len(g)] for g in np.split(s, np.flatnonzero(np.diff(s) > 1) + 1)]; head = json.dumps(j, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4); f.write_bytes(gzip.compress(struct.pack('<I', len(head)) + head + b[4 + h:], 9, mtime=0))
