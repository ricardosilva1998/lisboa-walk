# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Faces turned the wrong way are holes in the page. Looks round from places where people stand: what is first seen from behind, and rays that end nowhere below the horizon. No Blender:
uv run -q --with numpy python parts/cais_ferry/faces.check.py [--far] [modules]"""
import sys
import numpy as np
import dry, fframe as F
F.pf.own = F.own; sys.modules['dry'] = dry.station; import build
look = dry.other('station_faces', 'faces.check.py')                                                      # its ray caster
EYES = {'canopy': (18, 40, -5), 'road': (6, 66, -5), 'forecourt': (3, 40, -5.3), 'promenade': (-6, 12, -5.5), 'east quay': (-8, -1, -5.6), 'north street': (60, 40, -5), 'north west': (140, 40, -5), 'entrance': (21, 23), 'corridor east': (14, 14), 'corridor': (60, 14), 'before the gates': (86, 15), 'wide gate': (84.7, 10.4), 'hall': (88, 6), 'hall end': (97.5, 8), 'passage': (104, 4), 'gallery': (104, -4), 'gallery side': (106.5, -10), 'gangway': (103.2, -26, -5.9), 'pontoon': (103.5, -43.2, -7.2), 'pontoon middle': (113.7, -44, -7.2), 'pontoon east': (125, -47.2, -7.2), 'pontoon west': (92.5, -47.2, -7.2), 'pontoon end': (134, -47.2, -7.2), 'river': (110, -70, -7.5), 'river west': (165, -60, -7.5), 'river high': (60, -60, 4), 'above': (90, 60, 30)}
names = [q for q in sys.argv[1:] if not q.startswith('--')]; names = names[0].split(',') if names else build.ALL; T, N, K = look.scene(names)
M = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); keep = ~np.isin(K, ['clearglass', 'cf_pane', 'cf_decal']); T, N, K, M = T[keep], N[keep], K[keep], M[keep]; r = np.random.default_rng(1); total, none = {}, {}
for name, (s, t, *z) in EYES.items():
    o = np.array([*F.W(s, t), z[0] if z else F.FLOOR + 1.62], np.float32); D = r.normal(size=(500, 3)); D[:, 2] *= .6; D = (D / np.linalg.norm(D, axis=1)[:, None]).astype(np.float32); d, h = look.cast(T, o, D, 170.); wrong = (h >= 0) & ((M[h] * D).sum(1) > 0); inside = 0 < s < 145 and 2 < t < 27.5 and o[2] < -1
    lost = (h < 0) & ((D[:, 2] < -.12) | inside); at = lambda i, l: tuple(round(float(q), 1) for q in (*F.back(*(o + D[i] * l)[:2]), (o + D[i] * l)[2])); print(f'{name:18} from behind {wrong.mean():.3f}  nothing {lost.mean():.3f}', [at(i, (F.WATER - o[2]) / D[i, 2] if D[i, 2] < 0 else 20) for i in np.flatnonzero(lost)[:4]] if inside or 'pontoon' in name else '')
    for i in np.flatnonzero(wrong): total.setdefault((N[h[i]], K[h[i]]), []).append((name, at(i, d[i])))
for k, v in sorted(total.items(), key=lambda q: -len(q[1])): print(len(v), k, v[:5])
