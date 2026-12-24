# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Faces turned the wrong way are holes in the page. Looks round from places where people stand and lists what is first seen from behind, and rays that end nowhere below the horizon. No Blender, about 20 s:
uv run -q --with numpy python parts/cais_platforms/faces.check.py [modules] """
import importlib, sys
import numpy as np
import dry, build, frame as F
EYES = {'passage': (-5, -2), 'p3': (12, 3), 'p3 middle': (70, 2.), 'p1': (40, 23.2), 'p6': (60, -30), 'p45': (100, -9), 'end': (200, 5), 'well': (31, 5), 'concourse east': (-66, -14), 'concourse middle': (-52, -8.5), 'concourse well': (-49.5, -15), 'concourse west': (-16, -12), 'gate': (-12, -20), 'shops': (-40, -23), 'track': (30, -3.6, -6.2), 'above': (60, 40, 12), 'north street': (60, 40), 'vestibule': (-85.5, -5), 'vestibule door': (-93, -9)}
def scene(names):
    b = dry.Dry(); F.own(b); T, N, K = [], [], []
    def piece(name, *fns, **k):
        m = F.Mesh(); [f(m) for f in fns]; v = np.array(m.v, np.float32)
        for f, mat in zip(m.f, m.m):
            for i in range(1, len(f) - 1): T.append(v[[f[0], f[i], f[i + 1]]]); N.append(name); K.append(mat)
        return dry.MagicMock()
    def copies(name, fn, places, **k):
        m = F.Mesh(); fn(m); v = np.array(m.v, np.float32)
        for x, y, z, w, *q in places:
            c, s = np.cos(np.radians(w)), np.sin(np.radians(w)); u = v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], np.float32) * (q[0] if q else 1) + np.array([x, y, z], np.float32)
            for f, mat in zip(m.f, m.m):
                for i in range(1, len(f) - 1): T.append(u[[f[0], f[i], f[i + 1]]]); N.append(name); K.append(mat)
    b.piece, b.copies = piece, copies
    for n in names: importlib.import_module(n).pieces(b)
    if '--shell' in sys.argv: import station_open as st; [piece('SHELL_' + f.__name__, st.place(f)) for f in (st.middle, st.halls, st.wings, st.tops)]      # the station's own shell from parts/cais_do_sodre round our halls
    piece('pf_strip', build.strip); return np.array(T), np.array(N), np.array(K)
back = lambda p: (-(p[0] + 757) * .9425 + (p[1] + 662) * .334, (p[0] + 757) * .334 + (p[1] + 662) * .9425, p[2])
def cast(T, o, D, reach=70.):
    c = T.mean(1); r = np.linalg.norm(T - c[:, None], axis=2).max(1); q = np.flatnonzero(np.linalg.norm(c - o, axis=1) - r < reach); a, e1, e2 = T[q, 0], T[q, 1] - T[q, 0], T[q, 2] - T[q, 0]; s = o - a; Q = np.cross(s, e1); t2 = (e2 * Q).sum(1); n = np.cross(e1, e2); best, hit = np.full(len(D), np.inf), np.full(len(D), -1)
    for i in range(0, len(D), 16):
        d = D[i:i + 16]; det = -(d @ n.T); inv = 1 / np.where(np.abs(det) < 1e-9, np.inf, det); P = np.cross(d[:, None], e2[None]); u = (P * s).sum(2) * inv; v = (d @ Q.T) * inv; t = t2 * inv; ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .05); t = np.where(ok, t + .003 * (det < 0), np.inf); k = t.argmin(1); best[i:i + 16] = t[np.arange(len(d)), k]; hit[i:i + 16] = np.where(np.isfinite(best[i:i + 16]), q[k], -1)
    return best, hit
if __name__ == '__main__':
    names = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != '--shell' else [n for n in build.ALL if (F.HERE / f'{n}.py').exists()]; T, N, K = scene(names); r = np.random.default_rng(1); total = {}; M = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); clear = K == 'clearglass'; T, N, K, M = T[~clear], N[~clear], K[~clear], M[~clear]
    part = [int(q) for q in sys.argv[2].split('/')] if len(sys.argv) > 2 and '/' in sys.argv[2] else (0, 1)                      # 1/4: only that share of the places
    for name, (s, t, *z) in list(EYES.items())[part[0]::part[1]]:
        o = np.array([*F.W(s, t), z[0] if z else F.FLOOR + 1.62], np.float32); D = r.normal(size=(300, 3)); D[:, 2] *= .6; D = (D / np.linalg.norm(D, axis=1)[:, None]).astype(np.float32); d, h = cast(T, o, D); wrong = (h >= 0) & ((M[h] * D).sum(1) > 0); lost = (h < 0) & (D[:, 2] < -.12); print(f'{name:18} seen from behind {wrong.mean():.3f}  nothing below the horizon {lost.mean():.3f}')
        if '--shell' in sys.argv: q = np.array([h_ >= 0 and N[h_].startswith('SHELL') for h_ in h]); print('   shell seen', round(q.mean(), 3), [(N[h[i]], K[h[i]], *[round(float(x), 1) for x in back(o + D[i] * d[i])]) for i in np.flatnonzero(q & ~wrong)[:7]])
        for i in np.flatnonzero(wrong): p = o + D[i] * d[i]; k = (N[h[i]], K[h[i]]); total.setdefault(k, []).append((round(float(-(p[0] + 757) * .9425 + (p[1] + 662) * .334), 1), round(float((p[0] + 757) * .334 + (p[1] + 662) * .9425), 1), round(float(p[2]), 1)))
    for k, v in sorted(total.items(), key=lambda q: -len(q[1])): print(len(v), k, v[:4])
