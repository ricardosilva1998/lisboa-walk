# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline against the ground the page really loads (far/tiles/*.tile) and against far/cache/mesh.npz: area of triangles hidden by their middle that reach out, and area left standing inside (both a few m2 at most).
far/cache/mesh.npz can be newer than the tiles (23 December: tiles 09:27, mesh 11:24): an outline fitted to the mesh alone was up to 62 m2 off on the page.
uv run -q --with numpy --with "shapely>=2.1" python parts/martim_moniz/live.py [place ...]"""
import gzip, json, pathlib, struct, sys, numpy as np, shapely
from shapely import Polygon
R = pathlib.Path('.'); D = json.loads((R/'far/data/index.json').read_text()); S = D['tile']; T = []
for t in D['tiles']:
    if not (0 <= t[1] + S and t[1] <= 800 and -100 <= t[2] + S and t[2] <= 400): continue
    b = gzip.decompress((R/f'far/tiles/{t[0]}.tile').read_bytes()); h = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4+h]); n, m = j['n'], j['m']; o = 4 + h
    p = np.frombuffer(b, '<u2', 4*n, o).reshape(-1, 4)[:, :3].astype(float); i = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12*n).reshape(-1, 3)
    q = p[i]; T.append(np.stack([q[..., 0]/100 - 128 + t[1], q[..., 1]/100 - 128 + t[2], q[..., 2]/250 - 20], -1))
live = np.concatenate(T); X = np.load(R/'far/cache/mesh.npz')['X'].astype(float); c = X[:, :, :2].mean(1); X = X[(c[:, 0] > 0) & (c[:, 0] < 800) & (c[:, 1] > -100) & (c[:, 1] < 400)]
J = {k: json.loads((R/f'parts/{k}/place.json').read_text()) for k in sys.argv[1:] or ['martim_moniz']}
for tn, tri in (('tiles', live), ('mesh', X)):
    g = shapely.polygons(tri[:, :, :2]); ok = shapely.area(g) > 1e-4; g = g[ok]; c = shapely.points(tri[ok][:, :, :2].mean(1))
    for on, o in ((k, v.get('ground', v['outline'])) for k, v in J.items()):
        O = Polygon(o); a = shapely.contains(O, c); hid, stay = shapely.union_all(g[a]), shapely.union_all(g[~a]); hole, twice = hid.difference(O), stay.intersection(O)
        big = lambda d: [(round(k.area, 1), round(k.centroid.x), round(k.centroid.y)) for k in sorted(getattr(d, 'geoms', [d]), key=lambda k: -k.area)[:5]]
        print(tn, '|', on, '| hidden but not ours', round(hole.area, 1), big(hole), '| both drawn', round(twice.area, 1), big(twice))
