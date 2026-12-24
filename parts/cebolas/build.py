# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground, square, backs and roofs -> near.glb (textures) and floor.glb (light version: colour per corner; carries the walking all the time), data/solid.json.   $U parts/cebolas/build.py      (first paint.py, floors.py, rows.py)"""
import json
import numpy as np
import things
from kit import HERE, MAT, Glb, Shape
KIND = dict(asphalt='asphalt', sett='sett', cubes='calcada', kerb='calcada', granite='sett', slab='calcada', square='calcada', yard='loose', soil='grass', step='steps', wallstone='wall')
TINT = dict(kerb=(.92, .9, .86), yard=(.62, .60, .57), step=(.95, .93, .9), wallstone=(.95, .93, .88)); LOOK = dict(asphalt=(.085, .085, .09), sett=(.15, .145, .135), cubes=(.27, .24, .18), granite=(.255, .245, .225), kerb=(.40, .385, .355), slab=(.42, .40, .37), square=(.44, .365, .30), yard=(.26, .23, .19), soil=(.075, .115, .035), step=(.42, .40, .37), wallstone=(.42, .40, .36)); SOFT = ('asphalt', 'sett', 'cubes', 'granite', 'soil', 'square')
def noise(p, s, seed): r = np.random.default_rng(seed); k = r.normal(size=(7, 2)); k *= (2*np.pi/s*r.uniform(.6, 1.8, 7)/np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 7)).sum(1)/2.6
size_ = lambda t: np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2      # the light version leaves out crumbs nobody sees from afar
def shell(g, S, C, textured):
    """Backs and roofs of the plain houses."""
    red = np.abs(C - (.33, .125, .07)).sum(1) < .01
    if textured:
        t = S[red]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; h = np.c_[-n[:, 1], n[:, 0], 0*n[:, 0]]; L = np.linalg.norm(h, axis=1); h = np.where((L < .02)[:, None], (1., 0, 0), h/np.maximum(L, 1e-9)[:, None]); v = np.cross(n, h); tex, nor, rough, size = MAT['tile']; g.mesh('roofs', t, np.ones(3), g.material('cebolas_tile', tex, nor, rough), np.stack([np.einsum('nkj,nj->nk', t, h), np.einsum('nkj,nj->nk', t, v)], -1)/size*(1, -1)); S, C = S[~red], C[~red]
    g.mesh('shell', S, np.repeat(C[:, None], 3, 1), g.material('cebolas_shell', rough=.92))
def main():
    F = np.load(HERE / 'cache/floors.npz'); T, K, U = F['T'].astype(float), F['M'].astype(str), F['uv'].astype(float); S = np.load(HERE / 'cache/shell.npz'); S, C = S['T'].astype(float), S['C'].astype(float); near, light = Glb(), Glb(); w = lambda t: (1 + .09*noise(t[..., :2].reshape(-1, 2), 9, 3) + .08*noise(t[..., :2].reshape(-1, 2), 2.6, 4)).reshape(-1, 3, 1)
    for k in np.unique(K):
        m = K == k; tex, nor, rough, size = MAT[k]; near.mesh(f'floor_{KIND[k]}_{k}', T[m], np.clip(w(T[m])*.93*np.array(TINT.get(k, (1, 1, 1))), 0, 1), near.material('cebolas_' + k, tex, nor, rough), U[m]/size*(1, -1), k in SOFT); v = T[m][np.ptp(T[m][:, :, 2], 1) > 1.] if k == 'wallstone' else T[m][size_(T[m]) > .01] if k == 'yard' else T[m]; light.mesh('light_' + k, v, w(v)*LOOK[k], light.material('cebolas_floor_' + KIND[k], rough=.92), smooth=k in SOFT)
    shell(near, S, C, True); near.shape('things', things.make()); t, c = things.far(); big = [np.load(HERE / f'cache/far_{q}.npz') for q in ('bicos', 'church')]; t, c = (np.concatenate([q, *(b[n].astype(float) for b in big)]) for q, n in ((t, 'T'), (c, 'C'))); big = size_(S) > .15; light.mesh('light_shell', np.concatenate([S[big], t]), np.concatenate([np.repeat(C[big][:, None], 3, 1), c]), light.material('cebolas_shell', rough=.92))
    (HERE / 'data/solid.json').write_text(json.dumps(dict(walls=things.WALLS, posts=things.POSTS))); near.save(HERE / 'near.glb'); light.save(HERE / 'floor.glb')
if __name__ == '__main__': main()
