# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes without Blender in seconds (painter's order, sun by angle only, no shadows): uv run -q --with numpy --with pillow --with mapbox-earcut python parts/sao_vicente/quick.py out.png a,b [--far] [--floor] [--width 900]
Cameras as in view.py. Prints triangles per piece."""
import math, pathlib, sys, types
import numpy as np, mapbox_earcut as cut
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
def tess(rings): p = [np.array([list(v)[:2] for v in r], np.float64) for r in rings]; return cut.triangulate_float64(np.vstack(p), np.cumsum([len(r) for r in p]).astype(np.uint32)).reshape(-1, 3).tolist()
g = types.ModuleType('mathutils.geometry'); g.tessellate_polygon = tess; m = types.ModuleType('mathutils'); m.Vector = lambda t: tuple(t); m.Matrix = m.noise = None; m.geometry = g; sys.modules.update({'bpy': types.ModuleType('bpy'), 'bmesh': types.ModuleType('bmesh'), 'mathutils': m, 'mathutils.geometry': g})
import re, shape
CAM = eval(re.search(r'^CAM = (dict\(.*\))$', (HERE / 'view.py').read_text(), re.M)[1])
COL = dict(red=(95, 25, 25), figure=(200, 192, 178), stone=(216, 208, 194), trim=(222, 215, 203), niche=(165, 158, 146), dome=(212, 200, 180), paving=(170, 165, 155), glass=(45, 48, 55), dark=(35, 35, 35), wood=(70, 45, 38), iron=(45, 45, 50), railing=(150, 150, 150), bronze=(75, 60, 52), plaster=(232, 229, 222), white=(240, 240, 240), tile=(150, 82, 58), roof=(170, 160, 145), roofdark=(120, 70, 55), terrace=(185, 175, 160))
M = shape.Mesh()
for name, fns in shape.PARTS.items():
    for f in fns: k = len(M.f); f(M); print(name, f.__name__, sum(len(q) - 2 for q in M.f[k:]))
if '--floor' in sys.argv:                                        # ground of floor.py, turned back into the building's frame
    x0, y0, t0 = shape.PLACE; c0, s0 = math.cos(math.radians(t0)), math.sin(math.radians(t0)); COL.update(white=(238, 235, 228), rubble=(150, 118, 84), step=(205, 198, 185), wall=(190, 180, 165), curb=(200, 195, 185), cubes=(175, 172, 165), yard=(150, 140, 115), road=(95, 95, 98))
    for n, t in np.load(HERE / 'cache/floor.npz').items(): d = t.reshape(-1, 3) - (x0, y0, 0); M.add(np.c_[d[:, 0] * c0 + d[:, 1] * s0, d[:, 1] * c0 - d[:, 0] * s0, d[:, 2]].tolist(), np.arange(len(d)).reshape(-1, 3).tolist(), n)
t = (HERE / 'build.py').read_text(); have = eval(re.search(r'^FLAT = (dict\(.*\))$', t, re.M)[1]) if shape.FAR else set(re.findall(r"m\('(\w+)'", t)) | {'tile', 'roof', 'roofdark'}; miss = set(M.m) - set(have) - {'white', 'rubble', 'step', 'wall', 'curb', 'cubes', 'yard', 'road', 'terrace'}; assert not miss, f'build.py has no material {miss}'
if shape.FAR: print('left in the far version', sum(len(f) - 2 for f in M.f if np.linalg.norm(np.cross(*[(np.array([M.v[i] for i in f]) - M.v[f[0]])[k] for k in (slice(1, -1), slice(2, None))]).sum(0)) / 2 > .015))
V = np.array(M.v); print('total', sum(len(q) - 2 for q in M.f), 'low', V.min(0).round(2), 'high', V.max(0).round(2)); assert np.isfinite(V).all()
C = np.array([V[f].mean(0) for f in M.f]); Nn = np.array([np.cross(V[f] - V[f[0]], np.roll(V[f], -1, 0) - V[f[0]]).sum(0) for f in M.f]); Nn /= np.linalg.norm(Nn, axis=1)[:, None] + 1e-12; T = np.array([M.t[f[0]] for f in M.f]); B = np.array([COL[a] for a in M.m], float) * T
a = math.radians(222 - 13); sun = np.array([math.cos(a) * math.cos(.5), math.sin(a) * math.cos(.5), math.sin(.5)]); W = int(sys.argv[sys.argv.index('--width') + 1]) if '--width' in sys.argv else 900; H = W * 2 // 3; tiles = []
shade = np.clip(.42 + .12 * Nn[:, 2] + .62 * np.clip(Nn @ sun, 0, 1), .2, 1.1)[:, None] * B
for k in sys.argv[2].split(','):
    (a, d, h), look, mm = CAM[k]; a = math.radians(a); e = np.array([d * math.cos(a), d * math.sin(a), h]); fw = np.array([0, 0, look]) - e; fw /= np.linalg.norm(fw); r = np.cross(fw, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, fw); f = W * mm / 36
    q = V - e; z = q @ fw; P = np.c_[W / 2 + f * (q @ r) / np.maximum(z, .1), H / 2 - f * (q @ u) / np.maximum(z, .1)]; im = Image.new('RGB', (W, H), (110, 150, 205)); dr = ImageDraw.Draw(im); face = ((C - e) * Nn).sum(1) < 0
    for i in np.argsort(-np.linalg.norm(C - e, axis=1)):
        if face[i] and z[M.f[i]].min() > .5: dr.polygon([tuple(P[j]) for j in M.f[i]], fill=tuple(int(min(255, c)) for c in shade[i]))
    tiles.append(im)
n = len(tiles); c = 2 if n > 1 else 1; S = Image.new('RGB', (W * c, H * math.ceil(n / c)))
for i, t in enumerate(tiles): S.paste(t, (W * (i % c), H * (i // c)))
S.save(sys.argv[1])
