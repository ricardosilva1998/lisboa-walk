# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground, backs and roofs -> floor.glb (light, carries the walking) and part.glb (near), without Blender.   $U parts/madalena/glb.py      (place.py and houses.py first; $U: see place.py)
Pictures: the pavings of parts/figueira/tex_ground, painted by code; wear lies on the vertices."""
import io, json, struct, sys
import numpy as np
from PIL import Image
import church, place
front = place.front
H = place.H; TEX = place.R / 'parts/figueira/tex_ground'
M = dict(stone=('calcada_stone', 'slab', .82, (3.6, 3.6)), asphalt=('asphalt', 'asphalt', .93, (3.4, 3.4)), sett=('sett', 'sett', .92, (7.5, 3.75)), cubes=('calcada', 'field', .86, (7.2, 7.2)), face=('calcada_face', 'slab', .85, (3.6, 3.6)), kerb=('calcada_kerb', 'stone', .8, None), white=('asphalt_white', None, .8, None), steel=('sett_steel', None, .38, None), groove=('sett_groove', None, .9, None), step=('steps', 'slab', .85, (3.6, 3.6)), pale=('steps_church', 'slab', .85, (3.6, 3.6)))
FLAT = dict(stone=(.44, .42, .38), asphalt=(.14, .14, .145), sett=(.13, .125, .12), cubes=(.42, .40, .36), face=(.36, .34, .31), kerb=(.44, .42, .38), white=(.62, .61, .57), steel=(.33, .32, .31), groove=(.02, .02, .02), step=(.40, .38, .34), pale=(.40, .38, .34))      # linear colours from far, and of what has no picture
def noise(p, s, seed): r = np.random.default_rng(seed); k = r.normal(size=(7, 2)); k *= (2*np.pi/s*r.uniform(.6, 1.8, 7)/np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 7)).sum(1)/2.6
class Glb:
    def __init__(s): s.J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); s.bin = bytearray(); s.pic = {}
    def view(s, b): s.bin += b'\0'*(-len(s.bin) % 4); s.J['bufferViews'].append(dict(buffer=0, byteOffset=len(s.bin), byteLength=len(b))); s.bin += b; return len(s.J['bufferViews']) - 1
    def acc(s, a, kind, comp, **k): s.J['accessors'].append(dict(bufferView=s.view(a.tobytes()), componentType=comp, count=len(a), type=kind, **k)); return len(s.J['accessors']) - 1
    def picture(s, f):
        if f not in s.pic: J = s.J; J.setdefault('images', []).append(dict(bufferView=s.view((TEX / f'{f}.webp').read_bytes()), mimeType='image/webp')); J.setdefault('samplers', [dict(wrapS=10497, wrapT=10497, magFilter=9729, minFilter=9987)]); J.setdefault('textures', []).append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); J['extensionsUsed'] = J['extensionsRequired'] = ['EXT_texture_webp']; s.pic[f] = len(J['textures']) - 1
        return s.pic[f]
    def mesh(s, name, T, col, mat, rough, uv=None, tex=None, smooth=False, nrm=None, bright=1, normals=None):
        """T (n, 3, 3) in metres of the project, col linear, one a corner."""
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-7; T, n, col = T[ok], n[ok], np.broadcast_to(col, T.shape)[ok]; n = np.repeat(n[:, None], 3, 1)
        if smooth: q, i = np.unique(np.round(T.reshape(-1, 3), 2), axis=0, return_inverse=True); a = np.zeros((len(q), 3)); np.add.at(a, i.ravel(), n.reshape(-1, 3)); n = a[i.ravel()].reshape(-1, 3, 3)
        if normals is not None: n = normals[ok]
        n = n/np.linalg.norm(n, axis=2, keepdims=True); turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).reshape(-1, 3); rows = [turn(T).astype('f4'), np.round(turn(n), 2).astype('f4'), np.c_[np.round(np.clip(col, 0, 1).reshape(-1, 3)*255), np.full(T.size//3, 255)].astype('f4')] + ([uv[ok].reshape(-1, 2).astype('f4')] if uv is not None else [])
        V, ix = np.unique(np.concatenate(rows, 1), axis=0, return_inverse=True); at = dict(POSITION=s.acc(V[:, :3], 'VEC3', 5126, min=V[:, :3].min(0).tolist(), max=V[:, :3].max(0).tolist()), NORMAL=s.acc(np.c_[np.round(V[:, 3:6]*127), np.zeros(len(V))].astype('i1'), 'VEC3', 5120, normalized=True), COLOR_0=s.acc(V[:, 6:10].astype('u1'), 'VEC4', 5121, normalized=True))
        s.J['bufferViews'][at_view(s, at['NORMAL'])]['byteStride'] = 4
        if uv is not None: at['TEXCOORD_0'] = s.acc(V[:, 10:12], 'VEC2', 5126)
        p = dict(roughnessFactor=rough, metallicFactor=0.); m = dict(name=mat, pbrMetallicRoughness=p)
        if tex: p['baseColorTexture'] = dict(index=s.picture(tex + '_b'))
        if np.any(np.not_equal(bright, 1)): p['baseColorFactor'] = [*np.broadcast_to(bright, 3).tolist(), 1]      # above 1: the picture is darker than the street (photo 23); three.js takes it
        if tex or nrm: m['normalTexture'] = dict(index=s.picture((nrm or tex) + '_n'))
        s.J['materials'].append(m); s.J['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=s.acc(ix.reshape(-1).astype('u4'), 'SCALAR', 5125), material=len(s.J['materials']) - 1)])); s.J['nodes'].append(dict(name=name, mesh=len(s.J['meshes']) - 1)); s.J['scenes'][0]['nodes'].append(len(s.J['nodes']) - 1); return len(T)
    def save(s, path): s.bin += b'\0'*(-len(s.bin) % 4); s.J['buffers'] = [dict(byteLength=len(s.bin))]; h = json.dumps(s.J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); path.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(h) + len(s.bin), len(h), 0x4E4F534A) + h + struct.pack('<II', len(s.bin), 0x004E4942) + s.bin)
def at_view(g, a): return g.J['accessors'][a]['bufferView']
def main():
    F = np.load(H / 'cache/floors.npz'); T, K, U = F['T'].astype(float), F['M'].astype(object), F['uv'].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); K[np.isin(K, ['kerb', 'stone']) & (np.abs(n[:, 2]) < .5*np.linalg.norm(n, axis=1))] = 'face'; S = np.load(H / 'cache/shell.npz'); near, far, tri = Glb(), Glb(), {}
    road = T[np.isin(K, ['asphalt', 'sett'])].reshape(-1, 3)[:, :2]
    a, b = map(np.array, place.CHURCH); d = (b - a)/np.linalg.norm(b - a); c = T[:, :, :2].mean(1) - a; near_ = (c @ d > -1) & (c @ d < 23) & (np.abs(c @ (d[1], -d[0])) < 6); K[(K == 'step') & near_] = 'pale'      # steps and terrace of the church: pale limestone (photos 6, 9, 12), joints along the front, no patches
    for k in M:
        m = K == k
        if not m.any(): continue
        t, (name, tex, rough, size) = T[m], M[k]; p = t[:, :, :2].reshape(-1, 2); w = 1 + .07*noise(p, 11, 3) + .06*noise(p, 3.1, 4) if k not in ('steel', 'groove') else np.ones(len(p)); w = np.clip(w*(.93 if tex else 1), .6, 1.05).reshape(-1, 3, 1)
        if k == 'kerb': i = np.arange(len(t))//2; c = (i*7) % 16; u = np.stack([np.where(np.arange(len(t))[:, None] % 2 == 0, [[0, 1, 1]], [[0, 1, 0]]), np.where(np.arange(len(t))[:, None] % 2 == 0, [[0, 0, 1]], [[0, 1, 1]])], -1)*.92 + .04; uv = np.stack([u[..., 0]/4 + (c % 4/4)[:, None], 1 - (.75 - c//4/4)[:, None] - u[..., 1]/4], -1)
        elif tex: uv = (t[:, :, :2] if k != 'face' else np.stack([t[:, :, 0] + t[:, :, 1], t[:, :, 2]], -1))/size
        if k in ('step', 'pale'): uv = U[m]*2.4/3.6
        if k == 'pale': up = np.abs(n[m][:, 2]) > .5*np.linalg.norm(n[m], axis=1); q = t[:, :, :2] - a; uv[up] = (np.stack([q @ d, q @ (d[1], -d[0])], -1)/3.6)[up]; w = np.where(up, 1.05, .95)[:, None, None]*np.ones((1, 3, 1))
        if k in ('steel', 'groove', 'white'): uv = None
        tri[k] = near.mesh('madalena_' + name, t, w*np.array((.94, 1, 1.02) if k == 'kerb' else (1, 1, 1)) if tex else w*FLAT[k], 'madalena_floor_' + name, rough, uv, tex, k in ('asphalt', 'sett', 'cubes'), bright=dict(asphalt=1.7, pale=(2.3, 2.15, 1.9)).get(k, 1))
        if k in ('asphalt', 'sett', 'cubes', 'step', 'pale', 'stone'): s0 = F['T0'][F['M0'] == k].astype(float) if k not in ('step', 'pale') else t; far.mesh('madalena_far_' + name, s0, np.array(FLAT[k])*.95, 'madalena_floor_' + name, rough)
    a = np.linspace(0, 2*np.pi, 7)[:-1]; prof = [(.055, -.1), (.055, .12), (.038, .16), (.036, .82), (.05, .86), (.05, .94), (0, .98)]; ring = [np.c_[np.cos(a)*r, np.sin(a)*r, np.full(6, z)] for r, z in prof]; post = np.array([t for p, q in zip(ring, ring[1:]) for i in range(6) for j in [(i + 1) % 6] for t in ((p[i], p[j], q[j]), (p[i], q[j], q[i]))]); at = np.array(json.loads((H / 'data/posts.json').read_text()))
    tri['posts'] = near.mesh('madalena_posts', (post[None] + at[:, None, None]).reshape(-1, 3, 3), np.array((.018, .024, .021)), 'madalena_posts', .5, smooth=False)
    s, us, iron, cs = church.ramp(H); s, us, cs = (np.concatenate(q) for q in zip((s, us, cs), church.gate(H))); nr = len(s) - 672; back = cs.max(1) < .14
    w = np.clip(1 + .03*noise(s.reshape(-1, 3)[:, :2]*3 + s.reshape(-1, 3)[:, 2:], 2.2, 9), .7, 1.15).reshape(-1, 3, 1)*cs[:, None]; tri['wall'] = near.mesh('madalena_wall', s, w, 'madalena_limestone', .85, us/3.6, None, nrm='slab'); e = back | (cs.max(1) > .43) | (np.arange(len(s)) >= nr) | (np.linalg.norm(s[:, :, :2] - place.HILL[1], axis=2).max(1) < .5); far.mesh('madalena_far_wall', s[e], np.where(back[:, None], cs/.3, cs)[:, None][e], 'madalena_limestone', .85)      # the end of the wall on the hill too, else one looks behind it while the street loads; from far: large pieces, no single stones
    for g, lod in ((near, 0), (far, 2)):      # church front: parts/carved/madalena.py
        for mat, (t, uv, c, N) in front.world(front.whole(lod), *place.CHURCH, normals=True).items(): stone = mat == 'plaster'; w = c*(1 + .05*noise(t.reshape(-1, 3)[:, :2]*3 + t.reshape(-1, 3)[:, 2:], 2.2, 9).reshape(-1, 3, 1)) if stone else c; tri[f'church {mat} {lod}'] = g.mesh('madalena_church_' + mat, t, w*.72 if stone else w, 'madalena_church_' + mat, dict(plaster=.88, glass=.12, paint=.6)[mat], uv/3.6 if stone and g is near else None, None, nrm='slab' if stone and g is near else None, normals=N)
    bars = []; r = place.rail(); z0 = place.TERRACE
    def bar(p, q, w, za, zb): e = (q - p)/np.linalg.norm(q - p); n = np.array([-e[1], e[0]])*w; c = [p - n, q - n, q + n, p + n]; lo, hi = ([(*v, z) for v in c] for z in (za, zb)); bars.extend([(hi[0], hi[1], hi[2]), (hi[0], hi[2], hi[3])]); [bars.extend([(lo[i], lo[j], hi[j]), (lo[i], hi[j], hi[i])]) for i in range(4) for j in [(i + 1) % 4]]
    for p, q in zip(r, r[1:]): e = (q - p)/np.linalg.norm(q - p); L = np.linalg.norm(q - p); bar(p, q, .025, z0 + .92, z0 + .96); bar(p, q, .012, z0 + .1, z0 + .13); [bar(p + e*(x - .009), p + e*(x + .009), .009, z0, z0 + .92) for x in np.linspace(.01, L - .01, round(L/.13))]
    iron = np.r_[iron, np.array(bars)]      # the terrace of the church
    tri['rail'] = near.mesh('madalena_rail', iron, np.array((.012, .06, .04)), 'madalena_iron', .5)
    c = np.repeat(S['C'].astype(float)[:, None], 3, 1)
    for g in (near, far): tri['shell'] = g.mesh('madalena_shell', S['T'].astype(float), c, 'madalena_shell', .9)
    near.save(H / 'part.glb'); far.save(H / 'floor.glb'); print(tri, *(f'{f} {(H / f).stat().st_size/1e6:.2f} MB' for f in ('part.glb', 'floor.glb')))
if __name__ == '__main__': main()
