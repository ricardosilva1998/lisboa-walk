# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# Rua do Crucifixo's glb.py of 20:22, kept without its station arch line, which stops for other places
"""Ground, backs and roofs -> floor.glb (light, carries the walking) and part.glb (near), without Blender.   $U parts/crucifixo/glb.py      (place.py and houses.py first; $U: see place.py)
Pictures: the pavings of parts/figueira/tex_ground, painted by code; wear lies on the vertices."""
import io, json, struct
import numpy as np
from PIL import Image
import place
H = place.H; TEX = place.R / 'parts/figueira/tex_ground'
M = dict(asphalt=('asphalt', 'asphalt', .93, (3.4, 3.4)), sett=('sett', 'sett', .92, (7.5, 3.75)), cubes=('calcada', 'field', .86, (7.2, 7.2)), face=('calcada_face', 'slab', .85, (3.6, 3.6)), kerb=('calcada_kerb', 'stone', .8, None), white=('asphalt_white', None, .8, None), steel=('sett_steel', None, .38, None), groove=('sett_groove', None, .9, None), step=('steps', 'slab', .85, (3.6, 3.6)))
FLAT = dict(asphalt=(.066, .066, .066), sett=(.20, .21, .215), cubes=(.42, .40, .36), face=(.15, .155, .16), kerb=(.44, .42, .38), white=(.62, .61, .57), steel=(.33, .32, .31), groove=(.02, .02, .02), step=(.40, .38, .34))      # linear colours from far, as bright as the pictures on average (24 December: asphalt was nearly white in the sun), and of what has no picture
def stones(t):      # kerb triangles -> number of the stone, second half of it. A stone is a, b, c and a, c, d; the city's own ones come in any number and must not shift the rest (Áurea south, 24 December)
    pair = np.append((np.abs(t[:-1, 0] - t[1:, 0]) < 1e-3).all(1) & (np.abs(t[:-1, 2] - t[1:, 1]) < 1e-3).all(1), False); odd = np.zeros(len(t), bool)
    for j in np.flatnonzero(pair): odd[j + 1] = not odd[j]
    return np.cumsum(~odd) - 1, odd
def noise(p, s, seed): r = np.random.default_rng(seed); k = r.normal(size=(7, 2)); k *= (2*np.pi/s*r.uniform(.6, 1.8, 7)/np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 7)).sum(1)/2.6
class Glb:
    def __init__(s): s.J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); s.bin = bytearray(); s.pic = {}
    def view(s, b): s.bin += b'\0'*(-len(s.bin) % 4); s.J['bufferViews'].append(dict(buffer=0, byteOffset=len(s.bin), byteLength=len(b))); s.bin += b; return len(s.J['bufferViews']) - 1
    def acc(s, a, kind, comp, **k): s.J['accessors'].append(dict(bufferView=s.view(a.tobytes()), componentType=comp, count=len(a), type=kind, **k)); return len(s.J['accessors']) - 1
    def picture(s, f):
        if f not in s.pic: J = s.J; J.setdefault('images', []).append(dict(bufferView=s.view((TEX / f'{f}.webp').read_bytes()), mimeType='image/webp')); J.setdefault('samplers', [dict(wrapS=10497, wrapT=10497, magFilter=9729, minFilter=9987)]); J.setdefault('textures', []).append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); J['extensionsUsed'] = J['extensionsRequired'] = ['EXT_texture_webp']; s.pic[f] = len(J['textures']) - 1
        return s.pic[f]
    def mesh(s, name, T, col, mat, rough, uv=None, tex=None, smooth=False, normals=None):
        """T (n, 3, 3) in metres of the project, col linear, one a corner."""
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-7; T, n, col = T[ok], n[ok], np.broadcast_to(col, T.shape)[ok]; n = np.repeat(n[:, None], 3, 1)
        if smooth: q, i = np.unique(np.round(T.reshape(-1, 3), 2), axis=0, return_inverse=True); a = np.zeros((len(q), 3)); np.add.at(a, i.ravel(), n.reshape(-1, 3)); n = a[i.ravel()].reshape(-1, 3, 3)
        if normals is not None: n = normals[ok]
        n = n/np.linalg.norm(n, axis=2, keepdims=True); turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).reshape(-1, 3); rows = [turn(T).astype('f4'), np.round(turn(n), 2).astype('f4'), np.c_[np.round(np.clip(col, 0, 1).reshape(-1, 3)*255), np.full(T.size//3, 255)].astype('f4')] + ([uv[ok].reshape(-1, 2).astype('f4')] if uv is not None else [])
        V, ix = np.unique(np.concatenate(rows, 1), axis=0, return_inverse=True); at = dict(POSITION=s.acc(V[:, :3], 'VEC3', 5126, min=V[:, :3].min(0).tolist(), max=V[:, :3].max(0).tolist()), NORMAL=s.acc(np.c_[np.round(V[:, 3:6]*127), np.zeros(len(V))].astype('i1'), 'VEC3', 5120, normalized=True), COLOR_0=s.acc(V[:, 6:10].astype('u1'), 'VEC4', 5121, normalized=True))
        s.J['bufferViews'][at_view(s, at['NORMAL'])]['byteStride'] = 4
        if uv is not None: at['TEXCOORD_0'] = s.acc(V[:, 10:12], 'VEC2', 5126)
        p = dict(roughnessFactor=rough, metallicFactor=0.); m = dict(name=mat, pbrMetallicRoughness=p)
        if tex: p['baseColorTexture'] = dict(index=s.picture(tex + '_b')); m['normalTexture'] = dict(index=s.picture(tex + '_n'))
        s.J['materials'].append(m); s.J['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=s.acc(ix.reshape(-1).astype('u4'), 'SCALAR', 5125), material=len(s.J['materials']) - 1)])); s.J['nodes'].append(dict(name=name, mesh=len(s.J['meshes']) - 1)); s.J['scenes'][0]['nodes'].append(len(s.J['nodes']) - 1); return len(T)
    def save(s, path): s.bin += b'\0'*(-len(s.bin) % 4); s.J['buffers'] = [dict(byteLength=len(s.bin))]; h = json.dumps(s.J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); path.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(h) + len(s.bin), len(h), 0x4E4F534A) + h + struct.pack('<II', len(s.bin), 0x004E4942) + s.bin)
def at_view(g, a): return g.J['accessors'][a]['bufferView']
def main():
    F = np.load(H / 'cache/floors.npz'); T, K, U = F['T'].astype(float), F['M'].astype(object), F['uv'].astype(float);
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); K[(K == 'kerb') & (np.abs(n[:, 2]) < .5*np.linalg.norm(n, axis=1))] = 'face'; S = np.load(H / 'cache/shell.npz'); near, far, tri = Glb(), Glb(), {}
    road = T[np.isin(K, ['asphalt', 'sett'])].reshape(-1, 3)[:, :2]
    for k in M:
        m = K == k
        if not m.any(): continue
        t, (name, tex, rough, size) = T[m], M[k]; p = t[:, :, :2].reshape(-1, 2); w = 1 + .07*noise(p, 11, 3) + .06*noise(p, 3.1, 4) if k not in ('steel', 'groove') else np.ones(len(p)); w = np.clip(w*(.93 if tex else 1), .6, 1.05).reshape(-1, 3, 1)
        if k == 'kerb': i, odd = stones(t); c = (i*7) % 16; u = np.stack([np.where(odd[:, None], [[0, 1, 0]], [[0, 1, 1]]), np.where(odd[:, None], [[0, 1, 1]], [[0, 0, 1]])], -1)*.92 + .04; uv = np.stack([u[..., 0]/4 + (c % 4/4)[:, None], 1 - (.75 - c//4/4)[:, None] - u[..., 1]/4], -1)
        elif tex: uv = (t[:, :, :2] if k != 'face' else np.stack([t[:, :, 0] + t[:, :, 1], t[:, :, 2]], -1))/size
        if k == 'step': uv = U[m]*2.4/3.6
        if k in ('steel', 'groove', 'white'): uv = None
        tri[k] = near.mesh('crucifixo_' + name, t, w if tex else w*FLAT[k], 'crucifixo_floor_' + name, rough, uv, tex, k in ('asphalt', 'sett', 'cubes'))
        if k in ('asphalt', 'sett', 'cubes', 'face', 'step'): far.mesh('crucifixo_far_' + name, t, w*FLAT[k], 'crucifixo_floor_' + name, rough, smooth=k in ('asphalt', 'sett', 'cubes'))
    c = np.repeat(S['C'].astype(float)[:, None], 3, 1)
    for g in (near, far): tri['shell'] = g.mesh('crucifixo_shell', S['T'].astype(float), c, 'crucifixo_shell', .9)
    if (H / 'cache/metro.npz').exists():      # the station's arch: metro.py. The vault shines by itself, it is lit from inside
        Q = np.load(H / 'cache/metro.npz'); c = np.repeat(Q['C'].astype(float)[:, None], 3, 1)
        for g in (near, far):
            g.mesh('crucifixo_archwall', Q['W'].astype(float), (1., 1., 1.), 'crucifixo_archwall', .88, Q['WU'].astype(float)); g.J['materials'][-1]['pbrMetallicRoughness']['baseColorTexture'] = dict(index=g.picture(str(H / 'tex/arch_b')))
            g.mesh('crucifixo_arch', Q['T'].astype(float), c, 'crucifixo_arch', .85); g.mesh('crucifixo_vault', Q['V'].astype(float), (0., 0., 0.), 'crucifixo_vault', .9, Q['U'].astype(float)); g.J['materials'][-1].update(emissiveFactor=[.5, .5, .5], emissiveTexture=dict(index=g.picture(str(H / 'tex/vault_b'))))
    near.save(H / 'part.glb'); far.save(H / 'floor.glb'); print(tri, *(f'{f} {(H / f).stat().st_size/1e6:.2f} MB' for f in ('part.glb', 'floor.glb')))
if __name__ == '__main__': main()
