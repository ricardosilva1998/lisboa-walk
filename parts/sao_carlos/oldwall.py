# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Garden walls on the streets as old walls: stone foot, coping, piers every 5 to 6 m, each stretch its own shade -> oldwall.glb, one mesh with colours at the corners, 2 cm before the smooth plaster of floor.glb. The rules are those of parts/bairro_alto/oldwall.py; estimated: no photo shows these walls, so no gates.
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/sao_carlos/oldwall.py      data/oldwalls.json: every wall a street sees, [x, y, ground, top] left to right from outside (measured 27 December from floor.glb). After a new floor.glb: measure again"""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'bairro_alto'))
import glb, oldwall
PIER, OUT, BEFORE = .5, .11, .02      # metres: width of a pier, how far it stands out, all of it before the plaster
def pieces(w):
    p = np.array(w, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; L = s[-1]; at = lambda t: np.array([np.interp(t, s, p[:, k]) for k in range(4)])
    def way(t): i = min(max(int(np.searchsorted(s, t)), 1), len(s) - 1); d = p[i, :2] - p[i - 1, :2]; d /= np.hypot(*d); return np.array([d[1], -d[0]])
    n = max(2, round(L / 5.6)) if L > 6 else 0; mid = [L * (i + .5) / n for i in range(n)]; stop = []      # a pier never on a bend: it would twist
    for m in mid:
        near = [t for t in s[1:-1] if abs(t - m) < PIER / 2 + .05]; m = m if not near else near[0] + PIER / 2 + .06; stop += [(m - PIER / 2, 0), (m - PIER / 2, 1), (m + PIER / 2, 1), (m + PIER / 2, 0)]
    pts = sorted([(t, i, o) for i, (t, o) in enumerate(stop)] + [(t, -1, 0) for t in s]); q = []
    for t, i, o in pts:
        n_ = way(t if i < 0 else stop[i // 4 * 4 + 1][0] + .01); x = at(t); q.append(np.r_[x[:2] + n_ * (BEFORE + OUT * o), x[2:]])
    foot, top = (lambda v: np.r_[v[:2], v[2]]), (lambda v: np.r_[v[:2], v[3]]); return [[foot(a), foot(b), top(a), top(b)] for a, b in zip(q, q[1:]) if np.hypot(*(b - a)[:2]) > .01]
W = json.loads((HERE / 'data/oldwalls.json').read_text()); T, C = [], []; cream, pale, _, _, ochre, _ = oldwall.PAINT; paints = [ochre, pale, cream]      # the greys looked like wet concrete beside these houses
for i, w in enumerate(W):
    oldwall.PAINT = [ochre if i == len(W) - 2 else paints[i % 3]]; Q = pieces(w); oldwall.pieces = lambda: Q
    for t, c in oldwall.walls().values():
        if len(t): T.append(t); C.append(c)
T, C = np.concatenate(T), np.concatenate(C); g = glb.Glb(); n = g.mesh('oldwall', T, C, 'sc_oldwall', .94); g.save(HERE / 'oldwall.glb'); print(len(W), 'walls,', n, 'triangles,', round((HERE / 'oldwall.glb').stat().st_size / 1e6, 2), 'MB'); assert n < 12000
