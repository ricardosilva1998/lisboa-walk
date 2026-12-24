# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Runs the modules without Blender, in seconds: finds mistakes, counts triangles and draw calls. uv run -q --with numpy python parts/cais_ferry/dry.py [--far] [module,module]"""
import importlib, importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
def other(name, file): s = importlib.util.spec_from_file_location(name, HERE.parent / 'cais_platforms' / file); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m
station = other('station_dry', 'dry.py'); Dry, MagicMock = station.Dry, station.MagicMock                # its stand-ins for bpy, and the counting
def ears(rings):
    """Stand-in for Blender's tessellate_polygon, one ring without holes: the flat roofs."""
    P = [q[:2] for q in rings[0]]; I = list(range(len(P))); cr = lambda a, b, c: (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0]); T = []; sg = 1 if sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in I) > 0 else -1; assert len(rings) == 1
    while len(I) > 3:
        k = next(k for k in range(len(I)) if sg * cr(a := I[k - 1], b := I[k], c := I[(k + 1) % len(I)]) > 0 and not any(sg * cr(a, b, q) >= 0 and sg * cr(b, c, q) >= 0 and sg * cr(c, a, q) >= 0 for q in I if q not in (a, b, c))); T.append((I[k - 1], I[k], I[(k + 1) % len(I)])); I.pop(k)
    return T + [tuple(I)]
sys.modules['mathutils.geometry'].tessellate_polygon = ears; sys.path.insert(0, str(HERE)); import fframe as F; import kit; kit.tessellate_polygon = ears
if __name__ == '__main__':
    import build; b = Dry(); F.own(b); a = [q for q in sys.argv[1:] if not q.startswith('--')]; names = a[0].split(',') if a else build.ALL; mats = set(); piece = b.piece
    def seen(name, *fns, **k): m = F.Mesh(); [f(m) for f in fns]; mats.update(m.m); return piece(name, *fns, **k)
    b.piece = seen
    for n in names: m = importlib.import_module(n); m.pieces(b); print(n, 'walls', len(m.WALLS), 'posts', len(m.POSTS))
    if not a: seen('ft_strip', build.strip)
    print('TRIS', sum(x * y for x, y in b.n.values()), {k: v for k, v in sorted(b.n.items(), key=lambda q: -q[1][0] * q[1][1])}); print('materials', len(mats), sorted(mats))
