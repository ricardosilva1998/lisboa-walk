# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the bridge stands in the way of a walker: every pillar and anchor block of part.glb cut 1 m above the ground, as walls in the city's metres -> walk.json, read by near.js.
python3 tools/slot.py uv run -q --with numpy --with shapely python parts/bridge/feet.py"""
import json, math, pathlib, struct, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1]/'tools'))
import guard  # noqa: F401
import numpy as np, shapely
from height import height
raw = (HERE/'part.glb').read_bytes(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); B = raw[28 + n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0)
    return np.ndarray((a['count'], k), t, B, o, (s or k*np.dtype(t).itemsize, np.dtype(t).itemsize)).copy()
def turned(q, v): x, y, z, w = q; u = np.array((x, y, z)); return v + 2*np.cross(u, np.cross(u, v) + w*v)
C, S = 0.98962, 0.14370
def place(p):  # file: x, up, -north. City: NOTES.md, "Placing"
    x, y = p[:, 0], -p[:, 2]; return np.c_[-3951.1 + C*x + S*y, -1545.7 - S*x + C*y, p[:, 1] - 10]
T = []
for d in J['nodes']:
    if 'mesh' not in d or not d['name'].startswith(('pier', 'viaduct', 'ends')) or 'bolts' in d['name'] or 'rails' in d['name']: continue
    for p in J['meshes'][d['mesh']]['primitives']:
        v = acc(p['attributes']['POSITION']).astype(float)*d.get('scale', [1, 1, 1]); v = place(turned(d.get('rotation', [0, 0, 0, 1]), v) + d.get('translation', [0, 0, 0])); T.append(v[acc(p['indices'])[:, 0]].reshape(-1, 3, 3))
T = np.concatenate(T); T = T[T[:, :, 1].mean(1) > -700]
walls = []; tiles = {}
for t, m in zip(T, T[:, :, :2].mean(1)): tiles.setdefault((int(m[0]//40), int(m[1]//40)), []).append(t)
for k, ts in tiles.items():
    ts = np.array(ts); mid = ts[:, :, :2].mean((0, 1)); g = height(ts[:, :, 0].mean(1), ts[:, :, 1].mean(1))[0]; ok = np.isfinite(g); lines = []
    for t, h in zip(ts[ok], g[ok] + 1):  # the ground under each triangle: the viaduct climbs a slope
        s = t[:, 2] - h; q = [t[i, :2] + (t[(i + 1) % 3, :2] - t[i, :2])*s[i]/(s[i] - s[(i + 1) % 3]) for i in range(3) if s[i]*s[(i + 1) % 3] < 0]
        if len(q) == 2 and math.dist(*q) > .02: lines.append(shapely.LineString(q))
    if not lines: continue
    for hull in getattr(u := shapely.union_all(lines).buffer(.15), 'geoms', [u]):
        c = np.array(shapely.simplify(hull.convex_hull, .1).exterior.coords); c = c if shapely.LinearRing(c).is_ccw else c[::-1]; low = float(height(*[np.array([w]) for w in c.mean(0)])[0][0])
        walls += [[round(float(v), 2) for v in (*b, *a, low - 3, low + 9)] for a, b in zip(c, c[1:])]  # the free side on the left, from a to b
(HERE/'walk.json').write_text(json.dumps({'walls': walls}, separators=(',', ':'))); P = np.array(walls)
print(len(walls), 'walls, x', P[:, 0].min(), P[:, 0].max(), 'y', P[:, 1].min(), P[:, 1].max(), 'z', P[:, 4].min(), P[:, 5].max())
