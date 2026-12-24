# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small glTF writer, copied 23 Dec 13:00 from parts/bica/glb.py, so that work there does not stop us. Changed: pictures are given as files, a material used twice is written once, smooth shading keeps lying and upright faces apart, materials can be seen from both sides."""
import json, pathlib, struct
import numpy as np
def noise(p, s, seed): r = np.random.default_rng(seed); k = r.normal(size=(7, 2)); k *= (2*np.pi/s*r.uniform(.6, 1.8, 7)/np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 7)).sum(1)/2.6
class Glb:
    def __init__(s): s.J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); s.bin = bytearray(); s.pic = {}; s.mat = {}
    def view(s, b): s.bin += b'\0'*(-len(s.bin) % 4); s.J['bufferViews'].append(dict(buffer=0, byteOffset=len(s.bin), byteLength=len(b))); s.bin += b; return len(s.J['bufferViews']) - 1
    def acc(s, a, kind, comp, **k): s.J['accessors'].append(dict(bufferView=s.view(a.tobytes()), componentType=comp, count=len(a), type=kind, **k)); return len(s.J['accessors']) - 1
    def picture(s, f):
        if f not in s.pic: J = s.J; J.setdefault('images', []).append(dict(bufferView=s.view(pathlib.Path(f).read_bytes()), mimeType='image/webp')); J.setdefault('samplers', [dict(wrapS=10497, wrapT=10497, magFilter=9729, minFilter=9987)]); J.setdefault('textures', []).append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); J['extensionsUsed'], J['extensionsRequired'] = ['EXT_texture_webp'], ['EXT_texture_webp']; s.pic[f] = len(J['textures']) - 1
        return s.pic[f]
    def mesh(s, name, T, col, mat, rough, uv=None, tex=None, smooth=False, double=False):
        """T (n, 3, 3) in metres of the project, col linear, one a corner."""
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-7; T, n, col = T[ok], n[ok], np.broadcast_to(col, T.shape)[ok]; n = np.repeat(n[:, None], 3, 1)
        if smooth: q, i = np.unique(np.c_[np.round(T.reshape(-1, 3), 2), np.abs(n.reshape(-1, 3)[:, 2]) > .6*np.linalg.norm(n.reshape(-1, 3), axis=1)], axis=0, return_inverse=True); a = np.zeros((len(q), 3)); np.add.at(a, i.ravel(), n.reshape(-1, 3)); a = a[i.ravel()].reshape(-1, 3, 3); n = np.where(np.linalg.norm(a, axis=2, keepdims=True) > 1e-7, a, n)      # two faces back to back cancel out: each keeps its own
        n = n/np.linalg.norm(n, axis=2, keepdims=True); turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).reshape(-1, 3); rows = [turn(T).astype('f4'), np.round(turn(n), 2).astype('f4'), np.c_[np.round(np.clip(col, 0, 1).reshape(-1, 3)*255), np.full(T.size//3, 255)].astype('f4')] + ([uv[ok].reshape(-1, 2).astype('f4')] if uv is not None else [])
        V, ix = np.unique(np.concatenate(rows, 1), axis=0, return_inverse=True); at = dict(POSITION=s.acc(V[:, :3], 'VEC3', 5126, min=V[:, :3].min(0).tolist(), max=V[:, :3].max(0).tolist()), NORMAL=s.acc(np.c_[np.round(V[:, 3:6]*127), np.zeros(len(V))].astype('i1'), 'VEC3', 5120, normalized=True), COLOR_0=s.acc(V[:, 6:10].astype('u1'), 'VEC4', 5121, normalized=True))
        s.J['bufferViews'][at_view(s, at['NORMAL'])]['byteStride'] = 4
        if uv is not None: at['TEXCOORD_0'] = s.acc(V[:, 10:12], 'VEC2', 5126)
        if mat not in s.mat:
            p = dict(roughnessFactor=rough, metallicFactor=0.); m = dict(name=mat, pbrMetallicRoughness=p, **(dict(doubleSided=True) if double else {})); s.mat[mat] = len(s.J['materials']); s.J['materials'].append(m)
            if tex: p['baseColorTexture'] = dict(index=s.picture(tex[0])); m['normalTexture'] = dict(index=s.picture(tex[1]))
        s.J['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=s.acc(ix.reshape(-1).astype('u4'), 'SCALAR', 5125), material=s.mat[mat])])); s.J['nodes'].append(dict(name=name, mesh=len(s.J['meshes']) - 1)); s.J['scenes'][0]['nodes'].append(len(s.J['nodes']) - 1); return len(T)
    def save(s, path): s.J['extensionsUsed'] = [*s.J.get('extensionsUsed', []), 'KHR_mesh_quantization']; s.J['extensionsRequired'] = [*s.J.get('extensionsRequired', []), 'KHR_mesh_quantization']; s.bin += b'\0'*(-len(s.bin) % 4); s.J['buffers'] = [dict(byteLength=len(s.bin))]; h = json.dumps(s.J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); path.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(h) + len(s.bin), len(h), 0x4E4F534A) + h + struct.pack('<II', len(s.bin), 0x004E4942) + s.bin)
def at_view(g, a): return g.J['accessors'][a]['bufferView']
