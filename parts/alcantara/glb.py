# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small glTF writer. Glb, noise: from parts/bica/glb.py (23 December), with pictures from our own tex/, copies of one mesh in one draw (EXT_mesh_gpu_instancing) and see-through mesh (alphaMode MASK)."""
import json, pathlib, struct
import numpy as np
TEX = pathlib.Path(__file__).resolve().parent/'tex'
def noise(p, s, seed): r = np.random.default_rng(seed); k = r.normal(size=(7, 2)); k *= (2*np.pi/s*r.uniform(.6, 1.8, 7)/np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 7)).sum(1)/2.6
turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)
class Glb:
    def __init__(s): s.J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[], extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization']); s.bin = bytearray(); s.pic, s.mats = {}, {}; s.drawn = 0
    def view(s, b, **k): s.bin += b'\0'*(-len(s.bin) % 4); s.J['bufferViews'].append(dict(buffer=0, byteOffset=len(s.bin), byteLength=len(b), **k)); s.bin += b; return len(s.J['bufferViews']) - 1
    def acc(s, a, kind, comp, stride=None, **k): s.J['accessors'].append(dict(bufferView=s.view(a.tobytes(), **(dict(byteStride=stride) if stride else {})), componentType=comp, count=len(a), type=kind, **k)); return len(s.J['accessors']) - 1
    def need(s, e): [s.J[k].append(e) for k in ('extensionsUsed', 'extensionsRequired') if e not in s.J[k]]
    def picture(s, f):
        if f not in s.pic: J = s.J; s.need('EXT_texture_webp'); J.setdefault('images', []).append(dict(bufferView=s.view((TEX/f'{f}.webp').read_bytes()), mimeType='image/webp')); J.setdefault('samplers', [dict(wrapS=10497, wrapT=10497, magFilter=9729, minFilter=9987)]); J.setdefault('textures', []).append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); s.pic[f] = len(J['textures']) - 1
        return s.pic[f]
    def material(s, name, rough, tex=None, metal=0., mask=False, double=False, veil=False):
        if name not in s.mats:
            p = dict(roughnessFactor=rough, metallicFactor=metal); m = dict(name=name, pbrMetallicRoughness=p)
            if tex:
                p['baseColorTexture'] = dict(index=s.picture(tex + '_b'))
                if (TEX/f'{tex}_n.webp').exists(): m['normalTexture'] = dict(index=s.picture(tex + '_n'))
            if mask: m.update(alphaMode='MASK', alphaCutoff=.35)
            if veil: m.update(alphaMode='BLEND')          # thin wire: the page thickens MASK pictures at a distance (made for leaves, app/shaders.js), a fence became a wall
            if double or mask or veil: m['doubleSided'] = True
            s.J['materials'].append(m); s.mats[name] = len(s.J['materials']) - 1
        return s.mats[name]
    def mesh(s, name, T, col, mat, uv=None, smooth=False, at=None):
        """T (n, 3, 3) metres of the project, col linear (one, a triangle or a corner), mat from material(); at: (k, 4) x, y, z, heading of copies, or (k, 5) with a size."""
        T = np.asarray(T, float); col = np.asarray(col, float); col = col[:, None] if col.ndim == 2 else col; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-7; col = np.broadcast_to(col, T.shape)[ok]; T, n = T[ok], np.repeat(n[ok][:, None], 3, 1)
        if smooth: q, i = np.unique(np.round(T.reshape(-1, 3), 2), axis=0, return_inverse=True); a = np.zeros((len(q), 3)); np.add.at(a, i.ravel(), n.reshape(-1, 3)); unit = lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True); n = unit(n)*(1 - smooth) + unit(a[i.ravel()].reshape(-1, 3, 3))*smooth          # smooth .7: soft edges, not a ball
        n = n/np.linalg.norm(n, axis=2, keepdims=True); rows = [turn(T).reshape(-1, 3).astype('f4'), np.round(turn(n), 2).reshape(-1, 3).astype('f4'), np.c_[np.round(np.clip(col, 0, 1).reshape(-1, 3)*255), np.full(T.size//3, 255)].astype('f4')] + ([np.asarray(uv)[ok].reshape(-1, 2).astype('f4')] if uv is not None else [])
        V, ix = np.unique(np.concatenate(rows, 1), axis=0, return_inverse=True); a = dict(POSITION=s.acc(V[:, :3], 'VEC3', 5126, min=V[:, :3].min(0).tolist(), max=V[:, :3].max(0).tolist()), NORMAL=s.acc(np.c_[np.round(V[:, 3:6]*127), np.zeros(len(V))].astype('i1'), 'VEC3', 5120, 4, normalized=True), COLOR_0=s.acc(V[:, 6:10].astype('u1'), 'VEC4', 5121, normalized=True))
        if uv is not None: a['TEXCOORD_0'] = s.acc(V[:, 10:12], 'VEC2', 5126)
        big = len(V) > 65535; s.J['meshes'].append(dict(name=name, primitives=[dict(attributes=a, indices=s.acc(ix.reshape(-1).astype('u4' if big else 'u2'), 'SCALAR', 5125 if big else 5123), material=mat)])); node = dict(name=name, mesh=len(s.J['meshes']) - 1); k = 1
        if at is not None:
            at = np.asarray(at, float); k = len(at); s.need('EXT_mesh_gpu_instancing'); h = at[:, 3]/2; size = at[:, 4] if at.shape[1] > 4 else np.ones(k)
            node['extensions'] = dict(EXT_mesh_gpu_instancing=dict(attributes=dict(TRANSLATION=s.acc(turn(at[:, :3]).astype('f4'), 'VEC3', 5126), ROTATION=s.acc(np.c_[0*h, np.sin(h), 0*h, np.cos(h)].astype('f4'), 'VEC4', 5126), SCALE=s.acc(np.repeat(size[:, None], 3, 1).astype('f4'), 'VEC3', 5126))))
        s.J['nodes'].append(node); s.J['scenes'][0]['nodes'].append(len(s.J['nodes']) - 1); s.drawn += len(T)*k; return len(T)*k
    def save(s, path): s.bin += b'\0'*(-len(s.bin) % 4); s.J['buffers'] = [dict(byteLength=len(s.bin))]; h = json.dumps(s.J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); path.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(h) + len(s.bin), len(h), 0x4E4F534A) + h + struct.pack('<II', len(s.bin), 0x004E4942) + s.bin); print(path.parent.name, path.name, f'{path.stat().st_size/1e6:.2f} MB, {s.drawn} triangles drawn, {len(s.J["meshes"])} draws')
