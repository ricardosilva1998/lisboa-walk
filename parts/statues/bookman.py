# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Largo de São Carlos: bronze man in a coat with an open book for a head, hands behind his back, on a low dark plinth.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/bookman.py [look]    -> cache/bookman{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; origin = middle of the plinth on the ground, front (the book's back) towards +x, +y to the viewer's right, z up (built facing -y). 3.1 m high. Photos: sao_carlos 3, 216, 218."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O
from republic import cloud
from sdf import Field, ell, tube, V
F = np.float32; Z0 = .34
def slab(f, c, h, r=.01, deg=0., k=.004, sub=False):
    a = math.radians(deg); x, y, z = f.ax[0][:, None, None] - F(c[0]), f.ax[1][None, :, None] - F(c[1]), f.ax[2][None, None] - F(c[2]); u, w = x * F(math.cos(a)) + y * F(math.sin(a)), y * F(math.cos(a)) - x * F(math.sin(a)); q = [np.abs(p) - F(b - r) for p, b in zip((u, w, z), h)]
    d = np.sqrt(sum(np.maximum(p, 0) ** 2 for p in q)) + np.minimum(np.maximum(np.maximum(*q[:2]), q[2]), 0) - F(r); f.d = np.maximum(f.d, -d) if sub else np.minimum(f.d, d) - np.maximum(k - np.abs(f.d - d), 0) ** 2 / F(4 * k); f.d = f.d.astype(F)
def man(vox=.0065):
    f = Field((-.62, -.55, -.12), (.62, .55, 3.18), vox); t = lambda p, w, d=None, k=.02, n=10: f.add(tube([V(*q) for q in p], np.array(w), None if d is None else np.array(d), V(0, -1, 0), n=n), k)
    for s in (-1, 1):      # trousers with a crease, wider ends over the shoes
        t([(s * .115, .02, 1.72), (s * .125, .01, 1.30), (s * .130, 0, .95), (s * .126, .012, .62), (s * .122, .01, Z0 + .10)], [.112, .108, .094, .082, .088], [.125, .115, .102, .090, .098], .012); t([(s * .130, -.092, 1.45), (s * .134, -.098, .95), (s * .126, -.088, Z0 + .12)], [.010, .012, .010], k=.03); t([(s * .118, .10, 1.45), (s * .126, .10, .95), (s * .122, .10, Z0 + .12)], [.010, .012, .010], k=.03)
    zc = f.ax[2][None, None]; f.d = np.maximum(f.d, F(Z0 + .055) - zc)
    for s in (-1, 1): t([(s * .118, .05, Z0 + .040), (s * .130, -.08, Z0 + .040), (s * .148, -.20, Z0 + .032)], [.056, .060, .046], [.045, .046, .034], .006)
    legs = f.d.copy(); f.d[:] = 1      # the jacket is its own shell: cut straight at the hem, standing out over the trousers
    f.add(tube([V(0, .02, 1.36), V(0, .02, 1.50), V(0, .015, 1.64), V(0, .01, 1.90), V(0, .005, 2.12), V(0, .015, 2.32), V(0, .02, 2.42)], np.array([.300, .292, .272, .232, .262, .262, .150]), np.array([.225, .218, .198, .166, .178, .165, .100]), V(0, -1, 0), n=14), .03)
    for s in (-1, 1): t([(s * .215, .02, 2.36), (s * .285, .06, 2.16), (s * .295, .12, 1.96), (s * .250, .20, 1.82), (s * .150, .245, 1.755)], [.098, .098, .090, .082, .078], [.10, .10, .090, .080, .076], .03)      # sleeves
    f.d = np.maximum(f.d, F(1.475) + F(.05) * np.abs(f.ax[0][:, None, None]) - zc); inner = f.d + F(.030); f.d = np.where(zc < 1.53, np.maximum(f.d, -np.maximum(inner, zc - F(1.53))), f.d).astype(F)      # hollow under the hem
    for s in (-1, 1):      # cuffs, hands laid together, lapels, collar
        t([(s * .170, .238, 1.768), (s * .145, .247, 1.752)], [.086, .086], [.084, .084], .004, 4); t([(s * .125, .250, 1.745), (s * .05, .262, 1.735), (-s * .03, .275 + .02 * s, 1.72)], [.048, .050, .036], [.040, .034, .026], .008)
        t([(s * .150, -.128, 2.36), (s * .125, -.172, 2.22), (s * .062, -.186, 2.06), (s * .012, -.178, 1.94)], [.030, .058, .040, .010], [.012, .014, .012, .008], .004)
        t([(s * .02, .125, 2.46), (s * .095, .085, 2.47), (s * .120, .0, 2.45), (s * .085, -.085, 2.40), (s * .150, -.130, 2.34)], [.030, .034, .034, .034, .030], [.014] * 5, .004)
    t([(.0, -.186, 1.95), (.016, -.186, 1.86), (.030, -.215, 1.62), (.045, -.232, 1.48)], [.010, .010, .010, .010], k=.012); t([(0, .222, 1.47), (0, .212, 1.66)], [.007, .005], k=.004)
    f.add(tube([V(0, .235, 1.40), V(0, .235, 1.66)], np.array([.006, .003]), n=5), .004, sub=True)
    for z, y in ((1.90, -.178), (1.78, -.188)): f.add(ell(V(.045, y, z), (.017, .010, .017)), .003)
    f.d = np.minimum(f.d, legs); t([(0, .01, 2.36), (0, -.03, 2.50)], [.075, .055], k=.02)
    C = V(0, .0, 2.80); g = 47.      # the book: spine to the front, covers going back, pages between
    for s in (-1, 1):
        d = V(s * math.sin(math.radians(g)), math.cos(math.radians(g)), 0); slab(f, C + V(0, -.15, 0) + d * .165, (.172, .012, .30), .006, s * (90 - g)); slab(f, C + V(0, -.120, 0) + d * .150 + V(-s * .024, .022, 0), (.140, .020, .280), .010, s * (90 - g)); slab(f, C + V(0, -.150, .06) + d * .175 + V(s * .010, -.009, 0), (.075, .006, .065), .003, s * (90 - g))
    t([(0, -.152, 2.505), (0, -.152, 3.095)], [.020, .020], k=.010)
    X = f.ax[0][:, None, None]; Y = f.ax[1][None, :, None]; Z = f.ax[2][None, None]; on = (Z > Z0 + .1) & (Z < 2.42); a = np.arctan2(Y, X); f.d = np.where(on, f.d + F(.0012) * np.sin(a * 46 + 5 * np.sin(Z * 4)) * np.sin(Z * 9 + a * 3), f.d).astype(F)      # drawn with the comb
    slab(f, (0, 0, .055), (.56, .47, .115), .012); slab(f, (0, 0, .25), (.50, .41, .092), .012)
    for x in (-.17, .17): slab(f, (x, 0, Z0 + .002), (.004, .60, .008), .001, sub=True)
    return f.mesh()
if __name__ == '__main__':
    look = 'look' in sys.argv; LK = HERE / 'cache/bookman_look'; LK.mkdir(exist_ok=True); v, q = man(); t = O.tris(q); v, t = O.main_pieces(v, t, .01)[:2]; assert O.closed(t); n = O.normals(v, t); a = O.shade(v, t, n, .02); print('box', v.min(0).round(2), v.max(0).round(2), len(t))
    b = V(104, 80, 56) * (1 + .10 * cloud(v, .05, 6))[:, None]; w = np.clip(.25 + .5 * cloud(v * (1, 1, .15), .07, 3) + .5 * np.clip((1.5 - v[:, 2]) / 1.0, 0, 1) * (v[:, 2] > Z0 + .02), 0, 1)[:, None]; col = b + (V(182, 134, 82) - b) * w * .6; pl = (v[:, 2] < Z0 + .012)[:, None]; col = np.where(pl, V(62, 60, 57) * (1 + .15 * cloud(v, .06, 9))[:, None], col); col = np.clip(col * (1 - .6 * np.clip(a, 0, 1))[:, None], 4, 255); turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1)
    for k, m in (('', 14000), ('_far', 900)):
        lv, lf, near = O.reduce(v, t, m)
        ln, lc = n[near], col[near]; z = lv[lf][..., 2]; flat = (z < Z0 + .013).all(1) | (z > 2.505).all(1); c = lf[flat]; q = lv[c]; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); w /= np.linalg.norm(w, axis=1)[:, None] + 1e-12      # book and plinth: hard edges, every triangle its own corners
        lv, ln, lc, lf = np.vstack([lv, q.reshape(-1, 3)]), np.vstack([ln, np.repeat(w, 3, 0)]), np.vstack([lc, lc[c].reshape(-1, 3)]), np.vstack([lf[~flat], len(lv) + np.arange(3 * len(c)).reshape(-1, 3)]); used = np.unique(lf); new = np.zeros(len(lv), int); new[used] = np.arange(len(used)); lv, ln, lc, lf = lv[used], ln[used], lc[used], new[lf]
        if not look: np.savez_compressed(HERE / f'cache/bookman{k}.npz', v=turn(lv).astype('f4'), f=lf.astype('i4'), n=turn(ln).astype('f4'), col=((lc / 255) ** 2.2).astype('f4'))
        print('BOOKMAN', k, len(lf))
        if not k:
            for i, e in enumerate((V(-1.6, -6, 1.5), V(5, -3.5, 1.5), V(2, 6, 1.6))): O.picture(LK / f'{i}.png', lv, lf, e, V(0, 0, 1.5), 3.4, 900, .72, ln, lc)
