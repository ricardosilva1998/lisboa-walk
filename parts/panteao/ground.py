# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""floor.glb by plain code, a second instead of an endless Blender job (smart_project never ended on the many loose steps, 23 December): the triangles of floor.py, painted, and the lamps.
uv run -q --with numpy --with pillow python parts/panteao/ground.py        after floor.py"""
import json, math, pathlib, sys
import io
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE.parent / 'bica')); import glb
class Glb(glb.Glb):
    full = False
    def picture(s, f):
        """Shared pictures of the other parts, made small enough: the ground is loaded with the light version (3 MB together)."""
        f = f[:-2] + '_c' if f.endswith('_b') else f; n = 512 if f.endswith('_n') else 768
        if s.full: glb.TEX = HERE.parent; return super().picture(f if (glb.TEX / f'{f}.webp').exists() else f[:-2])          # the saints' colour picture has no _c
        glb.TEX = HERE / 'cache/small'; t = glb.TEX / f'{f}.webp'; t.parent.mkdir(parents=True, exist_ok=True); im = Image.open(HERE.parent / f'{f}.webp').convert('RGB'); im.thumbnail((n, n), Image.LANCZOS); im.save(t, quality=70 if f.endswith('_c') else 60, method=6); return super().picture(f)
    def mesh(s, name, T, col, mat, rough, uv=None, tex=None, smooth=False, normal=None):
        """As the shared writer, but normals can be given and a missing relief picture is left out."""
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-7; T, n, col = T[ok], n[ok], np.broadcast_to(col, T.shape)[ok]; n = np.repeat(n[:, None], 3, 1) if normal is None else normal[ok]
        if smooth: q, i = np.unique(np.round(T.reshape(-1, 3), 2), axis=0, return_inverse=True); a = np.zeros((len(q), 3)); np.add.at(a, i.ravel(), n.reshape(-1, 3)); n = a[i.ravel()].reshape(-1, 3, 3)
        n = n / (np.linalg.norm(n, axis=2, keepdims=True) + 1e-20); turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).reshape(-1, 3); rows = [turn(T).astype('f4'), np.round(turn(n), 2).astype('f4'), np.c_[np.round(np.clip(col, 0, 1).reshape(-1, 3) * 255), np.full(T.size // 3, 255)].astype('f4')] + ([uv[ok].reshape(-1, 2).astype('f4')] if uv is not None else [])
        V, ix = np.unique(np.concatenate(rows, 1), axis=0, return_inverse=True); at = dict(POSITION=s.acc(V[:, :3], 'VEC3', 5126, min=V[:, :3].min(0).tolist(), max=V[:, :3].max(0).tolist()), NORMAL=s.acc(np.c_[np.round(V[:, 3:6] * 127), np.zeros(len(V))].astype('i1'), 'VEC3', 5120, normalized=True), COLOR_0=s.acc(V[:, 6:10].astype('u1'), 'VEC4', 5121, normalized=True)); s.J['bufferViews'][glb.at_view(s, at['NORMAL'])]['byteStride'] = 4
        if uv is not None: at['TEXCOORD_0'] = s.acc(V[:, 10:12], 'VEC2', 5126)
        p = dict(roughnessFactor=rough, metallicFactor=0.); m = dict(name=mat, pbrMetallicRoughness=p)
        if tex: p['baseColorTexture'] = dict(index=s.picture(tex + '_b'))
        if tex and (HERE.parent / f'{tex}_n.webp').exists(): m['normalTexture'] = dict(index=s.picture(tex + '_n'))
        s.J['materials'].append(m); s.J['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=s.acc(ix.reshape(-1).astype('u4'), 'SCALAR', 5125), material=len(s.J['materials']) - 1)])); s.J['nodes'].append(dict(name=name, mesh=len(s.J['meshes']) - 1)); s.J['scenes'][0]['nodes'].append(len(s.J['nodes']) - 1); return len(T)
A = math.radians(13); C, S = math.cos(A), math.sin(A)
# material: picture, metres per sheet, roughness, tint
LOOK = dict(platform=('carmo/data/stones', 6.1, .88, (.72, .715, .69)), podium=('panteao/tex/stone', 6., .42, (.90, .84, .77)), step=('panteao/tex/stone', 6., .6, (.93, .90, .84)), stair=('panteao/tex/stone', 6., .8, (.90, .86, .79)), coping=('carmo/tex/dressed', 2.2, .85, (.84, .80, .73)), curb=('carmo/tex/lime', 5., .85, (.92, .90, .85)), wall=('panteao/tex/ivy', 5., .95, (.95, .93, .9)), grass=('panteao/tex/lawn', 3., .95, (.62, .60, .55)))
def lathe(prof, x, y, z, n):
    """Triangles (k, 3, 3) of a turned piece; prof from below upwards as (radius, height)."""
    a = np.arange(n + 1) * math.tau / n; P = np.array([[(x + r * math.cos(t), y + r * math.sin(t), z + h) for t in a] for r, h in prof]); p, q, r, s = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; return np.concatenate([np.stack([p, q, r], 2).reshape(-1, 3, 3), np.stack([p, r, s], 2).reshape(-1, 3, 3)])
def main():
    G = Glb(); n = 0
    for k, T in np.load(HERE / 'cache/floor.npz').items():
        T = T.astype(float); pic, size, rough, tint = LOOK[k]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); flat = abs(N[:, 2]) > .5 * np.linalg.norm(N, axis=1) + 1e-12; u, v = T[..., 0] * C + T[..., 1] * S, -T[..., 0] * S + T[..., 1] * C
        side = np.where((abs(N[:, 0] * C + N[:, 1] * S) > abs(-N[:, 0] * S + N[:, 1] * C))[:, None], v, u); uv = np.where(flat[:, None, None], np.stack([u, v], -1), np.stack([side, T[..., 2]], -1)) / size; uv[..., 1] = -uv[..., 1]
        w = 1 + .07 * glb.noise(T[..., :2].reshape(-1, 2), 9, 3).reshape(T.shape[:2]) + .05 * glb.noise(T[..., :2].reshape(-1, 2), 2.5, 4).reshape(T.shape[:2]); col = np.array(tint)[None, None] * w[..., None]
        if k in ('step', 'stair', 'coping', 'curb'): col = col * np.where(flat[:, None, None], 1., np.where((np.ptp(T[..., 2], axis=1) > .07)[:, None, None], .50 if k in ('step', 'stair') else .8, .85))          # upright faces hold the dirt
        if k == 'wall': lo = T[..., 2].min(1, keepdims=True); col = col * (1 + .25 * glb.noise(T[..., :2].reshape(-1, 2), 6, 8).reshape(T.shape[:2])[..., None].clip(-.5, 1))          # brown winter ivy, bare in places
        n += G.mesh('panteao_' + k, T, col, 'panteao_' + k, rough, uv, pic, smooth=k in ('platform', 'grass'))
    iron, milk = [], []
    for x, y, z in json.loads((HERE / 'data/walk.json').read_text())['lamps']:          # iron post with a lantern, 5.3 m (photos 156, 205), small forms by eye
        iron += [lathe([(.19, -.1), (.19, .28), (.13, .36), (.12, .8), (.085, .92), (.06, 1.1), (.045, 4.1), (.075, 4.15), (.045, 4.25), (.13, 4.4)], x, y, z, 7), lathe([(.28, 4.9), (.28, 4.95), (.12, 5.12), (.035, 5.3), (.0, 5.35)], x, y, z, 6)]; milk.append(lathe([(.13, 4.4), (.23, 4.92)], x, y, z, 6))
    n += G.mesh('panteao_iron', np.concatenate(iron), (.022, .033, .030), 'panteao_iron', .5, smooth=True) + G.mesh('panteao_milk', np.concatenate(milk), (.75, .72, .64), 'panteao_milk', .35)
    f = HERE / 'floor.glb'; G.save(f); mb = f.stat().st_size / 1e6; print('floor.glb', n, 'triangles', round(mb, 2), 'MB'); assert n < 11000 and mb < 1.8
if __name__ == '__main__': main()
