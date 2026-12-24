# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""How well both floors meet the simple city's ground along the outline (5 cm allowed, parts/sky/NOTES.md): uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/martim_moniz/edge.py"""
import sys, pathlib; sys.argv = ['edge', 'light']; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, shapely
import ground as g
s = np.arange(0, g.EDGE.length, .5); q = shapely.line_interpolate_point(g.OUT.buffer(-.06).exterior, s/g.EDGE.length, normalized=True); xy = shapely.get_coordinates(q)
C = g.city(*xy.T); K = {k: v for k, v in g.kind.items() if k != 'block'}; kinds = np.array([next((k for k, v in K.items() if v.contains(p)), 'block') for p in q])
for f in ('ground', 'floor'):
    d = np.load(g.HERE / f'cache/{f}.npz'); t = d['V'][d['F']]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); k = n[:, 2] > .3*np.linalg.norm(n, axis=1); t, n = t[k], n[k]
    i, j = shapely.STRtree(shapely.polygons(t[:, :, :2])).query(q, 'intersects'); z = t[j, 0, 2] - ((xy[i] - t[j, 0, :2])*n[j, :2]).sum(1)/n[j, 2]; Z = np.full(len(s), -np.inf); np.maximum.at(Z, i, z); e = Z - C; ok = np.isfinite(e); w = ok & (kinds != 'block')
    print(f, 'measured', ok.sum(), 'of', len(s), '| all: median, 90 %, worst', np.percentile(abs(e[ok]), [50, 90, 100]).round(3), '| streets:', np.percentile(abs(e[w]), [50, 90, 100]).round(3), 'over 5 cm:', (abs(e[w]) > .05).sum(), 'of', w.sum())
    for a in np.flatnonzero(w & (abs(np.where(ok, e, 0)) > .05))[::6][:14]: print('  ', xy[a].round(1), kinds[a], round(e[a], 2))
