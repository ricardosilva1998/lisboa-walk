# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pale winged figure for the Moorish walk of Casa do Alentejo (Santo Antão): the robed Michael of `parts/jeronimos/figs`, with raised wings and a rock foot. The real one wears nothing; ours is a clothed adult on purpose.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/angel_house.py    -> cache/angel_house.npz (v, f, n, col linear)
Metres; origin = middle of the foot's underside, front towards +x, z up; 1.30 m to the wing tips. Photo: 388 of docs/city/photos/sao-domingos.json."""
import pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O
from republic import cloud
from sdf import Field, ell, tube, V, unit
F = np.float32
def wings(vox=.0042):
    f = Field((-.52, -.66, -.02), (.26, .66, 1.36), vox)
    for s in (-1, 1):
        bone = np.array([(-.085, s * .055, .90), (-.150, s * .150, .99), (-.215, s * .290, 1.10), (-.270, s * .430, 1.20)]); at = lambda q: np.array([np.interp(q, np.linspace(0, 1, 4), bone[:, k]) for k in range(3)])
        for row, (n, l0, l1, w, o) in enumerate(((13, .22, .30, .034, 0), (11, .15, .19, .032, .010), (9, .085, .10, .030, .019))):      # long, middle and short feathers, the shorter rows on top
            for q in np.linspace(.04, 1, n):
                a = np.interp(q, (0, .45, 1), (-1.75, -.95, .55)); d = unit(V(-.42 - .10 * q, s * np.cos(a), np.sin(a))); nrm = unit(np.cross(bone[3] - bone[0], V(-.3, 0, -1)) * -s); nrm = nrm if nrm[0] > 0 else -nrm; l = l0 + (l1 - l0) * q; p = at(q) + nrm * o
                f.add(tube(np.array([p, p + d * l * .45 + nrm * .008, p + d * l * .85 + nrm * .004, p + d * l]), np.array([.6, 1, .85, .25]) * w * .62, np.array([.010, .009, .007, .004]), nrm, n=5), .003)
        f.add(tube(bone, np.array([.040, .040, .034, .018]), np.array([.032, .030, .026, .014]), n=8), .014)
    r = np.random.default_rng(4)
    for i in range(26): a = r.uniform(0, 6.28); q = r.uniform(.03, .15); f.add(ell(V(q * np.cos(a), q * np.sin(a), r.uniform(.03, .15)), r.uniform(.035, .070, 3)), .012)
    f.add(ell(V(0, 0, .05), V(.225, .215, .10)), .012, disp=lambda X, Y, Z, U: -.016 * np.abs(np.sin(X * 23 + Z * 31 + 1.3 * np.sin(Y * 29))) - .010 * np.abs(np.sin(Y * 41 - Z * 37 + X * 13))); f.d = np.maximum(f.d, -f.ax[2][None, None]).astype(F); return f.mesh()
if __name__ == '__main__':
    z = np.load(HERE.parent / 'jeronimos/figs/michael.npz'); fv, ff = z['v0'].astype(float) * .93 + V(0, 0, .165), z['f0']; fn = O.normals(fv, ff); fa = np.full(len(fv), .15)
    v, q = wings(); v[:, 1] *= np.where(v[:, 2] > .5, .74, 1.); t = O.tris(q); v, t = O.main_pieces(v, t, .004)[:2]; n = O.normals(v, t); a = O.shade(v, t, n, .010); lv, lf, i = O.reduce(v, t, 9000)
    V_, N_, A_ = np.concatenate([fv, lv]), np.concatenate([fn, n[i]]), np.concatenate([fa, a[i]]); T = np.concatenate([ff, lf + len(fv)]); c = V(222, 206, 176) * (1 + .03 * cloud(V_, .05, 2))[:, None] * (1 - .5 * np.clip(A_, 0, 1))[:, None]; c *= (.80 + .20 * np.clip(N_[:, 2] * .6 + .6, 0, 1))[:, None]
    np.savez_compressed(HERE / 'cache/angel_house.npz', v=V_.astype('f4'), f=T.astype('i4'), n=N_.astype('f4'), col=((np.clip(c, 4, 255) / 255) ** 2.2).astype('f4')); print('ANGEL', len(T), V_.min(0).round(2), V_.max(0).round(2))
    LK = HERE / 'cache/angel_look'; LK.mkdir(exist_ok=True); g = np.stack([V_[:, 1], -V_[:, 0], V_[:, 2]], 1); gn = np.stack([N_[:, 1], -N_[:, 0], N_[:, 2]], 1)
    for k, e in enumerate((V(.3, -4, .8), V(-3, -2.4, .8), V(2, 3.4, .9), V(-3.6, .3, .8))): O.picture(LK / f'{k}.png', g, T, e, V(0, 0, .67), 1.45, 800, .9, gn, c)
