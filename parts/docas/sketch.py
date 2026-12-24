# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The near version in seconds, without Blender and without the queue: the same shapes and pictures written straight to cache/sketch.glb, for view.mjs --file cache/sketch.glb. No lettering, no furniture of parts/props (both need Blender).
uv run -q --with numpy python parts/docas/sketch.py"""
import json, pathlib, struct, sys
from unittest.mock import MagicMock
for k in ('bpy', 'mathutils', 'mathutils.geometry', 'mathutils.bvhtree'): sys.modules[k] = MagicMock()
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'buildings')]
import kit, near, build as B
kit.selfcheck(); parts = near.shapes(); R = np.array([[-B.V[0], B.U[0], 0], [-B.V[1], B.U[1], 0], [0, 0, 1]]); blob, views, acc, meshes, nodes, mats, images = b'', [], [], [], [], [], []
def buf(a, kind=None, comp=5126):
    global blob
    raw = a.tobytes(); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(raw))); blob += raw + b'\0'*(-len(raw) % 4)
    if kind: acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=kind, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if kind == 'VEC3' else {}), **(dict(normalized=True) if comp == 5121 else {}))); return len(acc) - 1
def pic(name, s): f = kit.TEX/f'{name}_{s}.webp'; return dict(index=image(f)) if f.exists() else None
seen = {}
def image(f):
    if f not in seen: buf(np.frombuffer(f.read_bytes(), np.uint8)); images.append(dict(bufferView=len(views) - 1, mimeType='image/webp')); seen[f] = len(images) - 1
    return seen[f]
index = {}
def material(n):
    if n in index: return index[n]
    k = kit.MATS.get(n); p = kit.PLAIN.get(n, {}); pbr = dict(baseColorFactor=[*((1, 1, 1) if p.get('tint') else p.get('c', (1, 1, 1))), p.get('alpha', 1)], roughnessFactor=1 if k is not None and pic(n, 'r') else p.get('rough', .85), metallicFactor=0); m = dict(name='docas_' + n, pbrMetallicRoughness=pbr, doubleSided=(k or p).get('both', False))
    if k is not None:
        pbr['baseColorTexture'] = pic(n, 'c')
        if pic(n, 'n'): m['normalTexture'] = dict(**pic(n, 'n'), scale=k.get('nrm', 1))
        if pic(n, 'r'): pbr['metallicRoughnessTexture'] = pic(n, 'r')
        if k.get('emit'): m['emissiveTexture'] = pic(n, 'c'); m['emissiveFactor'] = [k['emit']]*3
        if k.get('cut'): m['alphaMode'] = {'BLEND': 'BLEND', 'CLIP': 'MASK'}[k['cut']]
    if p.get('alpha', 1) < 1: m['alphaMode'] = 'BLEND'
    if p.get('emit'): m['emissiveFactor'] = list(p['c']); m['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=p['emit']))
    mats.append(m); index[n] = len(mats) - 1; return index[n]
def mesh(name, m, world=True):
    v = np.array(m.v, float).reshape(-1, 3); t = np.clip(np.array(m.t, float).reshape(-1, 3), 0, 1); prims = []; vn = np.zeros_like(v); fn = []
    for i, f in enumerate(m.f):
        p = v[f]; n = sum((np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(f) - 1)), np.zeros(3)); fn.append(n)
        if m.s[i]: vn[f] += n
    fn = np.array(fn).reshape(-1, 3); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12
    for mat in dict.fromkeys(m.m):
        idx, nor, uvs = [], [], []; uvf = kit.autouv(mat)
        for i, f in enumerate(m.f):
            if m.m[i] != mat: continue
            u = m.uv.get(i) or uvf(v[f], np.repeat(fn[i:i + 1], len(f), 0))
            for k in range(1, len(f) - 1): c = (0, k, k + 1); idx += [f[j] for j in c]; nor += [vn[f[j]] if m.s[i] else fn[i] for j in c]; uvs += [u[j] for j in c]
        P, N, U = v[idx], np.array(nor), np.array(uvs, np.float32); U[:, 1] = 1 - U[:, 1]
        if world: P = P @ R.T + (B.O[0], B.O[1], 0); N = N @ R.T
        ax = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype(np.float32); C = np.c_[np.round(t[idx]*255), np.full(len(idx), 255)].astype(np.uint8)
        # colours are linear in a glb; 8 bits are enough to look at
        at = dict(POSITION=buf(ax(P), 'VEC3'), NORMAL=buf(ax(N), 'VEC3'), TEXCOORD_0=buf(U, 'VEC2')); (kit.PLAIN.get(mat, {}).get('tint', True)) and at.update(COLOR_0=buf(C, 'VEC4', 5121)); prims.append(dict(attributes=at, material=material(mat)))
    meshes.append(dict(name=name, primitives=prims)); return len(meshes) - 1
total = 0
for n, m in parts.items():
    if m.f: nodes.append(dict(name=n if n.startswith('brand_') else 'docas_' + n, mesh=mesh(n, m))); total += kit.triangles(m); print(n, kit.triangles(m), end=' | ')
kinds, places = near.kinds(); near.walk()
for n, m in kinds.items():
    i = mesh(n, m, False); total += kit.triangles(m); print('kind', n, kit.triangles(m), end=' | ')
    nodes.append(dict(name=f'docas_i_{n}_000', mesh=i))                 # the mould, as in near.py
    for k, (x, y, z, a, roll) in enumerate(places.get(n, []), 1):          # project metres, turn about the upright, lean
        ca, sa = np.cos(a/2), np.sin(a/2); cr, sr = np.cos(roll/2), np.sin(roll/2)
        # quaternion of Z(a) then Y(roll), written for y up: (x, z, -y)
        w, qx, qy, qz = ca*cr, -sa*sr, ca*sr, sa*cr; nodes.append(dict(name=f'docas_i_{n}_{k:03d}', mesh=i, translation=[float(x), float(z), float(-y)], rotation=[float(qx), float(qz), float(-qy), float(w)]))
doc = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, textures=[dict(extensions=dict(EXT_texture_webp=dict(source=i))) for i in range(len(images))], images=images, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))], extensionsUsed=['EXT_texture_webp', 'KHR_materials_emissive_strength'])
j = json.dumps(doc).encode(); j += b' '*(-len(j) % 4); (HERE/'cache').mkdir(exist_ok=True); (HERE/'cache/sketch.glb').write_bytes(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob); print('\nall', total, 'triangles, objects standing', len(nodes))
