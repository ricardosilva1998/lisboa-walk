# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carved stone of parts/carved (sao_bento.py) as shapes of the page -> data/carved.glb. Pieces that repeat, near (0) and further off (1, 2), placed by palace.js: axis_tri, axis_arc, axis_round (the three windows of one axis with their stone), rail (balustrade of one axis), column. 2 is for beyond 80 m.
What stands once is one mesh in the palace's own axes: front (portico, near form) and rest (cornices, the closed sides in the plainest form).
uv run -q --with numpy --with trimesh python parts/sao_bento/stone.py"""
import pathlib, sys
import numpy as np, trimesh
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'carved')); sys.path.insert(0, str(HERE))
import carved as C, sao_bento as B
B.STONE.update(tint=(.76, .73, .66))      # TRIM of palace.js
FOOT = dict(main=31.9, low=23.45, small=28.); EAVE, FLOOR, BEAM, AXIS = 38.6, 31.4, 40.3, 4.5      # as in palace.js
def model(p):      # page axes: x to the right along the wall, y up, z out of it; smooth faces share their normals, the others keep a hard edge
    v = np.array(p.v)[:, [1, 2, 0]]; n = np.zeros_like(v); soft = {}; tri, own = [], []
    for f, s in zip(p.f, p.s):
        for i in range(1, len(f) - 1):
            t = (f[0], f[i], f[i + 1]); k = np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])
            if np.linalg.norm(k) < 1e-9: continue
            tri.append(t); own.append(None if s else k / np.linalg.norm(k))
            if s: n[list(t)] += k
    P, N, K = [], [], []
    seen = {}; F = []
    for t, k in zip(tri, own):
        face = []
        for i in t: m = k if k is not None else n[i] / (np.linalg.norm(n[i]) + 1e-12); key = (i, *np.round(m, 2)); key in seen or (seen.__setitem__(key, len(P)), P.append(v[i]), N.append(m), K.append(p.t[i])); face.append(seen[key])
        F.append(face)
    return trimesh.Trimesh(np.array(P), np.array(F), vertex_normals=np.array(N), vertex_colors=np.clip(np.c_[np.array(K), np.ones(len(K))] * 255, 0, 255).astype(np.uint8), process=False)
def new(): return C.Piece(**B.STONE)
def scaled(p, o=1., y=1., z=1.): p.v = [(a * o, b * y, c * z) for a, b, c in p.v]; return p
def main_round(lod): m = new(); m.join(C.frame(C.arched(1.75, 3.525), .27, .11, lod=lod, **B.STONE)); m.join(C.balustrade(1.85, .80, .20, .20, (), lod=1, **B.STONE), (.13, -.925, 0)) if lod < 2 else C.block(m, .06, .2, -.92, .92, 0, .8, .75); return m
def axis(arc, lod): m = new(); m.join(main_round(lod) if arc == 'round' else B.main_window(lod, arc), (0, 0, FOOT['main'])); m.join(B.low_window(lod), (0, 0, FOOT['low'])); return m.join(B.small_window(lod), (0, 0, FOOT['small']))
OUT = {f'{n}_{l}': f(l) for l in (0, 1, 2) for n, f in dict(axis_tri=lambda l: axis(False, l), axis_arc=lambda l: axis(True, l), axis_round=lambda l: axis('round', l), rail=lambda l: B.eave_rail(l, AXIS), column=lambda l: scaled(B.column(l), .8, .8, 7.95 / 8.9)).items() if (n, l) != ('axis_round', 0)}
# the portico; o = -v (out of the front), y = u
m = new(); at = lambda p, u, z, o=0.: m.join(p, (o, u, z))
for u in (-10.75, -4.85, 0, 4.85, 10.75): at(B.arch_console(0), u, 29.4)
for u in (-13.8, -7.8, 7.8, 13.8): at(scaled(B.drops(0), 1, .75, .8), u, 29.0)
for u in (-2.42, 2.42): at(B.roundel(.38, 0), u, 28.7); at(B.cartouche(0), u, 26.2)
for u in (-14.2, -13.1, -8.35, -7.25, -2.4, 2.4, 7.25, 8.35, 13.1, 14.2): at(B.roundel(.22, 1), u, 41.15, .1)
feet = ((-14.9, -12.4), (-9.05, -6.55), (-3.0, -1.8), (1.8, 3.0), (6.55, 9.05), (12.4, 14.9))
for a, b in feet: at(scaled(B.pedestal(b - a > 2, 0), .7, (b - a) / (3.66 if b - a > 2 else 2.06), .95 / 1.3), (a + b) / 2, FLOOR, -.75)
for (_, a), (b, _) in zip(feet, feet[1:]): at(B.loggia_rail(b - a, 1), a, FLOOR, -.75)
for u in (-14.65, -13.1, -7.8, -2.4, 2.4, 7.8, 13.1, 14.95): at(scaled(B.pillar_capital(lod=1), 1, .8, 1), u, BEAM - 1.08, -4.6)
m.join(B.eave([(-5.2, -15), (0, -15), (0, 15.3), (-5.2, 15.3)], 0, big=True), (0, 0, 42.9)); OUT['front'] = m
# cornices of the long body, and the closed sides (terrace garden, court), which nobody comes near to
r = new(); r.join(B.eave([(-5.2, 15.3), (-5.2, 65.1), (-117.3, 64.8), (-117.3, 53.6), (-69.8, 53.7), (-69.7, -64.9), (-5.2, -64.7), (-5.2, -15)], 1), (0, 0, EAVE)); OUT['rest'] = r
S = trimesh.Scene()
for k, p in OUT.items(): S.add_geometry(model(p), node_name=k, geom_name=k)
f = HERE / 'data/carved.glb'; f.write_bytes(S.export(file_type='glb', include_normals=True)); print({k: len(g.faces) for k, g in S.geometry.items()}, f.stat().st_size // 1000, 'kB')
