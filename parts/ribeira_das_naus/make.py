# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds Ribeira das Naus without Blender, in under a minute (main, 23 December): part.glb and data/walk.json;  --far: far.glb, floor.glb.   After seam.py, from the project folder:
uv run -q --with 'numpy<2.3' --with shapely python parts/ribeira_das_naus/make.py [--far]
The shapes are those of build.py (same modules); what Blender did there (triangles, texture layout, slow patches of tone, file) is done here."""
import math, pathlib, sys, types
from unittest.mock import MagicMock
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; R = HERE.parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True

# ---------- what the modules ask Blender for
class Vector(tuple):
    def __new__(c, q): return super().__new__(c, map(float, q))
    x, y, z = (property(lambda s, i=i: s[i]) for i in range(3))
def fill(P, loops):
    """Triangles (indices into P) of a flat polygon in space; loops: its outline, then its holes, as lists of indices."""
    a = P[loops[0]]; n = np.cross(a, np.roll(a, -1, 0)).sum(0); ax = int(np.abs(n).argmax()); uv = np.delete(P, ax, 1); g = shapely.Polygon(uv[loops[0]], [uv[l] for l in loops[1:]]); g = g if g.is_valid else None
    if g is None: l = loops[0]; return [(l[0], l[i], l[i + 1]) for i in range(1, len(l) - 1)]
    all_ = np.concatenate([np.asarray(l) for l in loops]); flip = (n[ax] > 0) == (ax != 1); out = []
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
        c = shapely.get_coordinates(t)[:3]; i = all_[np.hypot(*(uv[all_][:, None] - c).transpose(2, 0, 1)).argmin(0)]; ccw = (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1]) * (c[2, 0] - c[0, 0]) > 0; out.append(tuple(i if ccw == flip else i[::-1]))
    return out
def tessellate(loops): P = np.array([(*q, 0)[:3] if len(q) < 3 else tuple(q) for l in loops for q in l], float); e = np.r_[0, np.cumsum([len(l) for l in loops])]; return fill(P, [list(range(a, b)) for a, b in zip(e, e[1:])])
def cells(points, edges, faces, *_):
    """In place of delaunay_2d_cdt: the outline cut into squares of 4 m."""
    g = shapely.Polygon([points[i][:2] for i in faces[0]]); x0, y0, x1, y1 = g.bounds; at, V, F = {}, [], []
    for x in np.arange(math.floor(x0 / 4) * 4, x1, 4.):
        for y in np.arange(math.floor(y0 / 4) * 4, y1, 4.):
            for q in shapely.get_parts(g.intersection(shapely.box(x, y, x + 4, y + 4))):
                if q.geom_type != 'Polygon' or q.area < 1e-4: continue
                f = []
                for p in np.round(shapely.get_coordinates(shapely.orient_polygons(q.exterior and shapely.Polygon(q.exterior)))[:-1], 4).tolist():
                    k = tuple(p)
                    if k not in at: at[k] = len(V); V.append(Vector(k))
                    f.append(at[k])
                F.append(f)
    return V, [], F
mu, mg = types.ModuleType('mathutils'), types.ModuleType('mathutils.geometry'); mu.Vector, mu.Matrix, mu.noise, mu.geometry, mg.tessellate_polygon, mg.delaunay_2d_cdt = Vector, MagicMock(), MagicMock(), mg, tessellate, cells
sys.modules.update({'bpy': MagicMock(), 'bmesh': MagicMock(), 'mathutils': mu, 'mathutils.geometry': mg, 'mathutils.bvhtree': MagicMock()})
import base, build
from base import FAR, FLAT, PICTURES, TINTED, Mesh, carmo, kit, mats, simple
from glb import Glb

# ---------- Mesh -> triangles with corners: place, normal, texture, colour
def corners(m):
    v, t = np.array(m.v, float), np.array(m.t, float); face, tri = [], []
    for i, f in enumerate(m.f):
        q = [(f[0], f[1], f[2])] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])] if len(f) == 4 else fill(v, [f]); tri += q; face += [i] * len(q)
    tri, face = np.array(tri), np.array(face); P = v[tri]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); size = np.linalg.norm(n, axis=1); ok = size > 1e-8; tri, face, P, n = tri[ok], face[ok], P[ok], n[ok]
    whole = np.zeros((len(m.f), 3)); np.add.at(whole, face, n); whole /= np.maximum(np.linalg.norm(whole, axis=1), 1e-12)[:, None]; N = np.repeat((n / np.linalg.norm(n, axis=1)[:, None])[:, None], 3, 1)
    soft = np.array(m.s, bool)[face]
    if soft.any(): a = np.zeros_like(v); np.add.at(a, tri[soft], n[soft][:, None]); a /= np.maximum(np.linalg.norm(a, axis=1), 1e-12)[:, None]; N[soft] = a[tri[soft]]
    mat = np.array(m.m)[face]; N[mat == 'straw'] = (0, 0, 1)      # blades take their light like the ground they stand on; both sides are built, so nothing turns this round
    uv = np.zeros((len(tri), 3, 2))
    for k in np.unique(mat): q = mat == k; uv[q] = carmo.autouv(k)(P[q].reshape(-1, 3), np.repeat(whole[face[q]], 3, 0)).reshape(-1, 3, 2)
    own = {i: dict(zip(m.f[i], u)) for i, u in m.uv.items()}
    for j in np.flatnonzero(np.isin(face, list(own))): uv[j] = [own[face[j]][a] for a in tri[j]]
    return np.concatenate([P, N, uv, t[tri]], 2), mat
def finer(X, mat, most):
    """Every edge longer than most is halved, in both triangles that share it, so nothing gapes."""
    turn = lambda A, k: A[np.arange(len(A))[:, None], (np.arange(3) + k[:, None]) % 3]
    for _ in range(9):
        long_ = np.linalg.norm(X[:, [1, 2, 0], :3] - X[:, :, :3], axis=2) > most; n = long_.sum(1)
        if not n.any(): break
        a, M = X[n == 0], [mat[n == 0]]; out = [a]; half = lambda a, b: (a + b) / 2; tri = lambda *c: out.append(np.stack(c, 1))
        q = turn(X[n == 1], long_[n == 1].argmax(1)); A, B, C = q[:, 0], q[:, 1], q[:, 2]; m = half(A, B); tri(A, m, C); tri(m, B, C); M += [mat[n == 1]] * 2
        q = turn(X[n == 2], ((~long_[n == 2]).argmax(1) + 1) % 3); A, B, C = q[:, 0], q[:, 1], q[:, 2]; m, k = half(A, B), half(B, C); tri(m, B, k); tri(A, m, k); tri(A, k, C); M += [mat[n == 2]] * 3
        q = X[n == 3]; A, B, C = q[:, 0], q[:, 1], q[:, 2]; m, k, l = half(A, B), half(B, C), half(C, A); tri(A, m, l); tri(m, B, k); tri(l, k, C); tri(m, k, l); M += [mat[n == 3]] * 4
        X, mat = np.concatenate(out), np.concatenate(M)
    return X, mat
_r = np.random.default_rng(5); _k = _r.normal(size=(3, 9, 3)); _k *= (math.pi * _r.uniform(.6, 1.5, (3, 9)) / np.linalg.norm(_k, axis=2))[..., None]; _o = _r.uniform(0, math.tau, (3, 9))
noise = lambda p, i: np.sin(p @ _k[i].T + _o[i]).sum(-1) / 6.5
def weather(X):
    """Slow changes of tone, as parts/carmo/build.py weather()."""
    p = X[..., :3]; b = noise(p * .16, 0) + .5 * noise(p * .41, 1); d = noise(p * .9, 2); k = 1 + .20 * b + .08 * d - .6 * np.maximum(0, b * .7 + d * .5 - .22)
    for u, v, z, ru, rv, rz, t in kit.SOOTY: q = (((p - (u, v, z)) / (ru, rv, rz)) ** 2).sum(-1); k = np.where(q < 1, k * (1 - (1 - t) * (1 - q)), k)
    X[..., 8:11] *= np.stack([k, k * (1 + .012 * d), k * (1 - .03 * b)], -1)

# ---------- file
FLAT['straw'] = ((1., 1., 1.), .95); TINTED = {*TINTED, 'straw'}
class File(Glb):
    def __init__(s): super().__init__(); s.mat, s.tris = {}, {}; s.J['extensionsUsed'] = []; s.J['extensionsRequired'] = []
    def picture(s, f):
        if f not in s.pic:
            J = s.J; J.setdefault('images', []).append(dict(bufferView=s.view(f.read_bytes()), mimeType='image/webp')); J.setdefault('samplers', [dict(wrapS=10497, wrapT=10497, magFilter=9729, minFilter=9987)]); J.setdefault('textures', []).append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); s.pic[f] = dict(index=len(J['textures']) - 1)
            for k in ('extensionsUsed', 'extensionsRequired'): 'EXT_texture_webp' in J[k] or J[k].append('EXT_texture_webp')
        return s.pic[f]
    def material(s, n):
        if n in s.mat: return s.mat[n]
        p = dict(metallicFactor=0., roughnessFactor=.85 if n == 'plain' else .9); m = dict(name='cds_' + n, doubleSided=n != 'straw', pbrMetallicRoughness=p)
        if n in PICTURES:
            img, p['roughnessFactor'], _ = PICTURES[n]; folder = R / ('comercio' if n == 'beach' else 'cais_do_sodre') / 'tex'; find = lambda k: next((f for f in (folder / f'{img}_{k}.webp', mats.KIT / f'{img}_{k}.webp') if f.exists()), None); p['baseColorTexture'] = s.picture(find('c'))
            if f := find('n'): m['normalTexture'] = s.picture(f)
            if f := find('r'): p['metallicRoughnessTexture'] = s.picture(f); p['roughnessFactor'] = 1.
        elif n in FLAT: c, p['roughnessFactor'] = FLAT[n]; p['baseColorFactor'] = [*c, 1]
        elif n == 'clearglass': p.update(baseColorFactor=[.86, .93, .95, .12], roughnessFactor=.03); m['alphaMode'] = 'BLEND'
        s.J['materials'].append(m); s.mat[n] = len(s.J['materials']) - 1; return s.mat[n]
    def add(s, name, X, mat, places=None, bare=False):
        """places [(x, y, z, degrees[, size])]: copies of one mesh. bare: only the shape (what the feet read)."""
        turn = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); prims = []
        for n in dict.fromkeys(mat.tolist()):
            q = X[mat == n].reshape(-1, 11); col = 65535 * np.clip(q[:, 8:11], 0, 1) if n in TINTED or FAR else np.full((len(q), 3), 65535)
            V, ix = np.unique(np.c_[turn(q[:, :3]).round(4), np.zeros((len(q), 8)) if bare else np.c_[(turn(q[:, 3:6]) * 127).round(), q[:, 6].round(5), 1 - q[:, 7].round(5), col.round(), np.zeros(len(q))][:, :8]].astype('f4'), axis=0, return_inverse=True)
            at = dict(POSITION=s.acc(V[:, :3], 'VEC3', 5126, min=V[:, :3].min(0).tolist(), max=V[:, :3].max(0).tolist()))
            if not bare:
                at['NORMAL'] = s.acc(np.c_[V[:, 3:6], np.zeros(len(V))].astype('i1'), 'VEC3', 5120, normalized=True); s.J['bufferViews'][-1]['byteStride'] = 4
                if n in PICTURES: at['TEXCOORD_0'] = s.acc(V[:, 6:8], 'VEC2', 5126)
                if n in TINTED or FAR: at['COLOR_0'] = s.acc(np.c_[V[:, 8:11], np.full(len(V), 65535)].astype('u2'), 'VEC4', 5123, normalized=True)
            prims.append(dict(attributes=at, indices=s.acc(ix.reshape(-1).astype('u4'), 'SCALAR', 5125), material=s.material(n)))
        J = s.J; J['meshes'].append(dict(name='cds_' + name, primitives=prims))
        for i, (x, y, z, w, *k) in enumerate(places if places is not None else [(0, 0, 0, 0)]):
            J['nodes'].append(dict(name='cds_' + name + (f'_{i}' if i else ''), mesh=len(J['meshes']) - 1)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
            if places is not None: J['nodes'][-1].update(translation=[x, z, -y], rotation=[0, math.sin(math.radians(w) / 2), 0, math.cos(math.radians(w) / 2)], scale=[k[0] if k else 1] * 3)
        s.tris[name] = [len(X), len(places) if places is not None else 1]
    def out(s, f): s.J['extensionsUsed'] = [*s.J['extensionsUsed']]; s.save(f); n = sum(a * b for a, b in s.tris.values()); print('GLB', f.name, round(f.stat().st_size / 1e6, 2), 'MB, drawn', n, {k: v for k, v in sorted(s.tris.items(), key=lambda q: -q[1][0] * q[1][1])[:14]}); return n
class Build:
    def __init__(s): s.file, s.feet, s.tris, s.top = File(), File(), {}, MagicMock()
    def piece(s, name, *fns, cell=2.5, lightmap=True, weather=True, far='plain', places=None):
        m = Mesh(); [f(m) for f in fns]
        if not m.f: return None
        bad = set(m.m) - set(PICTURES) - set(FLAT) - {'clearglass'}; assert not bad, f'{name}: no such material {bad}'
        if FAR: simple(m, far)
        X, mat = corners(m); assert np.isfinite(X).all(), name
        if FAR and far == 'ground': s.feet.add(name, X, mat, bare=True)
        if weather and cell and not FAR: X, mat = finer(X, mat, 1.6 * cell)
        if weather: globals()['weather'](X)
        s.file.add(name, X, mat, places); s.tris[name] = s.file.tris[name]; return MagicMock()
    def copies(s, name, fn, places, cell=0, weather=True): s.piece(name, fn, cell=cell, weather=weather, places=places)
def test():
    P = np.array([(0, 0, 0), (4, 0, 0), (4, 4, 0), (2, 1, 0), (0, 4, 0)], float); t = fill(P, [[0, 1, 2, 3, 4]]); n = [np.cross(P[b] - P[a], P[c] - P[a])[2] / 2 for a, b, c in t]; assert len(t) == 3 and min(n) > 0 and abs(sum(n) - 10) < 1e-9, n
    for ax in range(3): Q = np.roll(P, ax, 1); w = np.roll((0, 0, 1), ax); assert all(np.cross(Q[b] - Q[a], Q[c] - Q[a]) @ w > 0 for a, b, c in fill(Q, [[0, 1, 2, 3, 4]])), ax
    X = np.zeros((2, 3, 11)); X[0, :, :2], X[1, :, :2] = ((0, 0), (9, 0), (9, 7)), ((0, 0), (9, 7), (0, 7)); Y, _ = finer(X, np.array(['a', 'a']), 2.); area = np.cross(Y[:, 1, :3] - Y[:, 0, :3], Y[:, 2, :3] - Y[:, 0, :3])[:, 2] / 2; assert abs(area.sum() - 63) < 1e-6 and area.min() > 0
    e = {}
    for q in Y[..., :2].round(6).tolist():
        for a, b in zip(q, q[1:] + q[:1]): k = tuple(sorted((tuple(a), tuple(b)))); e[k] = e.get(k, 0) + 1
    assert all(c == 2 or a[0] == b[0] in (0, 9) or a[1] == b[1] in (0, 7) for (a, b), c in e.items()), 'open edge inside'
if __name__ == '__main__':
    test(); b = Build(); mods = build.modules(); mods[0].HERE = HERE; mods[1].shared = lambda *a, **k: a[3] and sys.exit('ornate lamps need Blender'); mods[1]._mesh = lambda start: [start]
    if FAR: mods[0].bpy.ops.export_scene.gltf = lambda **k: None; (HERE / 'floor.glb').touch()      # ground.py measures the file Blender would have written there
    for m in mods: m.pieces(b)
    n = b.file.out(HERE / ('far.glb' if FAR else 'part.glb'))
    if FAR: b.feet.tris.pop('ground_stairs', None); b.feet.out(HERE / 'floor.glb'); assert n <= 30000, n
    else: assert n <= 1000000, n; w = build.module('walk', build.CDS); w.HERE = HERE; w.write(mods)
