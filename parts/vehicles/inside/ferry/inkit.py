# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the insides of ferry and trains share: a picture sheet that packs itself, light baked into the corner colours, and the file. Shapes come from ferry.py (Mesh, tube, bx, plate, lathe).
Own frame while building: x right, s forward, h up. In the file: x, h, -s."""
import json, math, pathlib, sys
import numpy as np
V = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(V), str(V.parents[1] / 'tools')]

class Sheet:
    """Fields {name: (width, height)} in pixels and plain colours {name: (linear colour, roughness, metallic)} on one picture. The names W, H, REG, CELL, cell are the ones ferry.py asks for"""
    def __init__(s, fields, cells, size=2048, pad=4):
        s.W = s.H = size; s.REG, s.CELL, s.pad = {}, cells, pad; x = y = row = 0; n = math.ceil(len(cells) / 32); fields = dict(fields, cells=(32 * 32, n * 32))
        for k, (w, h) in sorted(fields.items(), key=lambda q: (-q[1][1], -q[1][0], q[0])):
            if x + w + 2 * pad > size: x, y, row = 0, y + row, 0
            assert y + h + 2 * pad <= size, f'no room on the sheet for {k}'
            s.REG[k] = (x + pad, y + pad, w, h); x += w + 2 * pad; row = max(row, h + 2 * pad)
        s.used = (y + row) / size
    def cell(s, n): i = list(s.CELL).index(n); x, y, _, _ = s.REG['cells']; return (x + i % 32 * 32 + 16) / s.W, 1 - (y + i // 32 * 32 + 16) / s.H
    def start(s): s.C, s.R, s.M, s.N = np.zeros((s.H, s.W, 3), np.float32), np.full((s.H, s.W), .6, np.float32), np.zeros((s.H, s.W), np.float32), np.zeros((s.H, s.W), np.float32)
    def put(s, n, c, r=.5, m=0., h=0.):
        """colour (linear), roughness, metal, relief in millimetres; the edge runs on for a few pixels"""
        x, y, w, k = s.REG[n]; p = s.pad
        for A, v in ((s.C, c), (s.R, r), (s.M, m), (s.N, h)): v = np.broadcast_to(np.asarray(v, np.float32), (k, w, 3) if A is s.C else (k, w)); A[y - p:y + k + p, x - p:x + w + p] = np.pad(v, ((p, p), (p, p)) + ((0, 0),) * (A is s.C), mode='edge')
    def save(s, folder, name, px=400, slope=.12):
        """px: pixels to a metre, for the relief. slope: the steepest tilt the normal picture can hold, goes into the file as its strength"""
        import tex as T; from PIL import Image
        for i, (c, r, m) in enumerate(s.CELL.values()): x, y, _, _ = s.REG['cells']; q = np.s_[y + i // 32 * 32:y + i // 32 * 32 + 32, x + i % 32 * 32:x + i % 32 * 32 + 32]; s.C[q], s.R[q], s.M[q] = c, r, m
        T.T = folder; folder.mkdir(exist_ok=True); T.save(name + '_c', T.lin(np.clip(s.C, 0, 1)), 88); half = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4; T.save(name + '_orm', half(np.stack([np.ones_like(s.R), np.clip(s.R, .05, 1), s.M], -1)), 80)
        dy, dx = np.gradient(s.N / 1000 * px); T.save(name + '_n', half(np.stack([.5 - np.clip(dx / slope / 2, -.48, .48), .5 + np.clip(dy / slope / 2, -.48, .48), np.ones_like(dx)], -1)), 80); Image.fromarray(np.tile(np.arange(256, dtype='u1')[None, :, None], (8, 1, 3))).save(folder / 'ramp.webp', lossless=True)

def bake(v, f, n, albedo, glass, lamps, sky, rays=96, hops=5, seed=3, lamp=4.5):
    """Light that reaches each corner: the sky through panes and openings, lamps, and what the room throws back, in colour. v corners, f triangles, n normals, albedo per triangle (linear), glass and lamps: masks of triangles, sky(directions) -> light. -> (corners, 3)"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    on = ~glass; R = RayMeshIntersector(trimesh.Trimesh(v, f[on], process=False)); F, A, L = f[on], albedo[on], lamps[on]; g = np.random.default_rng(seed); d = g.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    mid, cnt = np.zeros((len(v), 3)), np.zeros(len(v))
    for j in range(3): np.add.at(mid, f[:, j], v[f].mean(1)); np.add.at(cnt, f[:, j], 1)
    t = mid / np.maximum(cnt, 1)[:, None] - v; l = np.linalg.norm(t, axis=1, keepdims=True); o = (v + t * np.minimum(.02 / np.maximum(l, 1e-9), .25) + n * .012).astype(np.float32)      # a little into its own faces, so that a corner in a seam sees the room
    hits = np.empty((rays, len(v)), np.int32); first = np.zeros((len(v), 3), np.float32)
    for k, e in enumerate(d):
        w = n + e * .985; w /= np.linalg.norm(w, axis=1)[:, None]; t = R.intersects_first(o, w); hits[k] = t; first += np.where((t < 0)[:, None], sky(w), 0)
        back = np.zeros(len(v), bool); q = t >= 0; fn = np.cross(v[F[t[q], 1]] - v[F[t[q], 0]], v[F[t[q], 2]] - v[F[t[q], 0]]); back[q] = (fn * w[q]).sum(1) > 0; hits[k][back] = -2      # behind a wall: no light
    E = first / rays
    for _ in range(hops):
        out = np.vstack([A * E[F].mean(1) + L[:, None] * lamp, np.zeros((2, 3))]).astype(np.float32); E = first / rays + sum(out[hits[k]] for k in range(rays)) / rays
    return E

def write(path, groups, sheet, tex, name, slope, glass, extra=None):
    """groups: [(node name, node extras, rotation or None, [(mesh name, Mesh, share of the sky light at each corner)])]. The share goes through the second uv and the picture `ramp` into the ambient occlusion: three.js then dims only sky light, not patches of sun. Materials by name: skin, *_glass, lamp_*"""
    import importlib.util; sp = importlib.util.spec_from_file_location('alcantara_glb', V.parent / 'alcantara/glb.py'); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A); A.TEX = tex; g = A.Glb(); J = g.J; J['nodes'], J['scenes'][0]['nodes'] = [], []; mats, tri, draws = {}, 0, 0
    def mat(n):
        if n in mats: return mats[n]
        if n == 'skin': d = dict(name=f'{name}_skin', pbrMetallicRoughness=dict(baseColorTexture=dict(index=g.picture(name + '_c')), metallicRoughnessTexture=dict(index=g.picture(name + '_orm'))), normalTexture=dict(index=g.picture(name + '_n'), scale=slope), occlusionTexture=dict(index=g.picture('ramp'), texCoord=1))
        elif 'glass' in n: d = dict(name=n, alphaMode='BLEND', doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=g.picture(glass)), roughnessFactor=.05, metallicFactor=0.))
        else: J['extensionsUsed'].append('KHR_materials_emissive_strength') if 'KHR_materials_emissive_strength' not in J['extensionsUsed'] else 0; d = dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[.70, .70, .66, 1], roughnessFactor=.3, metallicFactor=0.), emissiveFactor=[1, .97, .86], extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=0)), extras=dict(lit_strength=1.2))
        J['materials'].append(d); mats[n] = len(J['materials']) - 1; return mats[n]
    for gname, ex, rot, meshes in groups:
        kids = []
        for mname, m, col in meshes:
            v, f, mt, n, uv = m.out(); pr = []
            for t in sorted(set(mt)):
                F = f[mt == t]; i, inv = np.unique(F, return_inverse=True); q = np.c_[np.round(A.turn(v[i]), 4), np.round(A.turn(n[i]) * 127), np.round(np.c_[uv[i][:, 0], 1 - uv[i][:, 1]] * 65535), np.round((np.clip(col[i], 0, 1) * 255 + .5) / 256 * 65535)]; U, j = np.unique(q, axis=0, return_inverse=True); ix = j.ravel()[inv].reshape(-1, 3); ix = ix[(ix[:, 0] != ix[:, 1]) & (ix[:, 1] != ix[:, 2]) & (ix[:, 0] != ix[:, 2])]; big = len(U) > 65535; P = U[:, :3].astype('f4')
                a = dict(POSITION=g.acc(P, 'VEC3', 5126, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=g.acc(np.c_[U[:, 3:6], np.zeros(len(U))].astype('i1'), 'VEC3', 5120, 4, normalized=True))
                if not t.startswith('lamp'): a['TEXCOORD_0'] = g.acc(np.clip(U[:, 6:8], 0, 65535).astype('u2'), 'VEC2', 5123, normalized=True)
                if t == 'skin': a['TEXCOORD_1'] = g.acc(np.c_[U[:, 8], np.full(len(U), 32768)].astype('u2'), 'VEC2', 5123, normalized=True)
                pr.append(dict(attributes=a, indices=g.acc(ix.reshape(-1).astype('u4' if big else 'u2'), 'SCALAR', 5125 if big else 5123), material=mat(t))); tri += len(ix); draws += 1
            J['meshes'].append(dict(name=mname, primitives=pr)); J['nodes'].append(dict(name=mname, mesh=len(J['meshes']) - 1)); kids.append(len(J['nodes']) - 1)
        nd = dict(name=gname, children=kids, **(dict(extras=ex) if ex else {}), **(dict(rotation=rot) if rot else {})); J['nodes'].append(nd); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    g.drawn = tri; g.save(path); print(path.name, tri, 'triangles', draws, 'draw calls', round(path.stat().st_size / 1e6, 2), 'MB'); return tri, draws
