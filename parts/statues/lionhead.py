# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roaring lion of the lions' bank (Rua Áurea): head with open mouth, long straight mane, two paws over the sill. One model, six places.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/lionhead.py [look]    -> cache/lionhead{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; origin = middle of the sill's top on the wall behind the lion, front towards +x, +y to the viewer's right, z up (built facing -y). 1.4 m wide over the paws, 0.80 high above the sill, stands out 0.53. The sill's front edge must lie 0.10 before the wall. Photo: baixa-grid 246."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O
from republic import cloud
from sdf import Field, ell, tube, V
F = np.float32
def lion(vox=.0036):
    f = Field((-.76, -.58, -.16), (.76, .03, .88), vox); P = lambda x, o, z: V(x, -o, z)
    e = lambda x, o, z, r, k=.02, sub=False: f.add(ell(P(x, o, z), r), k, sub); t = lambda p, w, d=None, k=.02, sub=False, n=8, up=V(0, -1, 0): f.add(tube([P(*q) for q in p], np.array(w, float), None if d is None else np.array(d, float), up, n=n), k, sub)
    r = np.random.default_rng(3)
    def lock(p, w, u=.4, g=0.):      # a flat tress combed into fine strands
        f.add(tube([P(*q) for q in p], np.array(w), np.array(w) * u, V(0, -1, .15), n=14, info=True), .010, disp=lambda X, Y, Z, U: .0042 * np.sin(U[1] * 5 + g + U[0] * 5) + .0022 * np.sin(U[1] * 11 + 2 * g))
    e(0, .02, .42, (.44, .13, .38)); e(0, .06, .10, (.40, .10, .15), .05); e(0, .13, .46, (.245, .22, .29), .04)      # mane, chest, skull
    for s in (-1, 1): e(s * .315, .10, .705, (.092, .040, .088), .015); e(s * .320, .145, .700, (.060, .035, .058), .015, True); t([(s * .250, .13, .64), (s * .240, .15, .74), (s * .320, .14, .795), (s * .395, .12, .74), (s * .385, .12, .65)], [.014, .017, .017, .016, .010], k=.008); t([(s * .27, .13, .68), (s * .33, .135, .70), (s * .36, .13, .73)], [.012, .010, .004], k=.01)      # ears
    # crown: tresses falling outwards from the parting
    for i, a in enumerate(np.linspace(-1.25, 1.25, 11)): s, c = math.sin(a), math.cos(a); j = r.uniform(-.02, .02, 3); lock([(s * .07, .27, .655 + c * .02), (s * .16 + j[0], .235, .70 + c * .055), (s * .27 + j[1], .15, .70 + c * .090 + j[2]), (s * .36, .06, .66 + c * .085)], [.030, .040, .036, .010], .45, i)
    for s in (-1, 1):      # sides: long tresses from the temple down to the paws, two layers
        for lay, (m, lift, wd) in enumerate(((7, 0, .046), (6, .035, .040))):
            for i, q in enumerate(np.linspace(0, 1, m)):
                j = r.uniform(-.018, .018, 6); A = np.array([(.185, .27, .655), (.32, .19, .60), (.435, .11, .42), (.56, .05, .20)]); B = np.array([(.215, .25, .44), (.265, .20, .31), (.245, .18, .16), (.33, .15, .015)]); p = A + (B - A) * q; p[1:, 0] += j[:3]; p[1:, 2] += j[3:]; p[:, 1] += lift * np.array([.5, 1, .9, .4]); p[2, 0] += .030 * math.sin(q * 9 + lay * 2); p[:, 0] *= s; lock([tuple(z) for z in p], [wd * .6, wd, wd * .95, wd * .18], .42, i + lay + s)
    for i, x in enumerate(np.linspace(-.36, .36, 13)): lock([(x * .8, .16, .20), (x * .95, .17, .12), (x * 1.05 + .02 * math.sin(i * 2.3), .165, .04), (x * 1.08, .13, -.02)], [.030, .040, .036, .016], .5, i + 3)      # chest, down to the sill
    for i, x in enumerate(np.linspace(-.20, .20, 8)): lock([(x * .9, .25, .17), (x * 1.05, .235, .10), (x * 1.15 + .02 * math.sin(i * 2), .20, .02), (x * 1.3, .17, -.0)], [.028, .036, .030, .008], .45, i)      # under the chin
    # face
    e(0, .22, .47, (.205, .165, .23), .03); t([(0, .27, .66), (0, .345, .60), (0, .425, .545), (0, .475, .50)], [.080, .072, .074, .066], [.06, .055, .055, .050], .03)
    for s in (-1, 1):
        e(s * .185, .245, .53, (.066, .070, .060), .03); t([(s * .200, .20, .47), (s * .195, .21, .34), (s * .165, .235, .21)], [.070, .072, .060], k=.03)      # cheekbone, jaw muscle
        e(s * .118, .315, .425, (.088, .115, .095), .04); e(s * .066, .425, .435, (.080, .080, .064), .025); t([(s * .012, .485, .410), (s * .070, .465, .385), (s * .122, .395, .345), (s * .142, .320, .290)], [.022, .028, .027, .022], k=.022)      # pads, lip
    e(0, .34, .270, (.112, .20, .100), .012, True); e(0, .44, .262, (.105, .16, .072), .015, True)      # the open mouth
    for s in (-1, 1): t([(s * .140, .27, .27), (s * .130, .31, .205), (s * .088, .385, .165), (0, .420, .152)], [.036, .036, .033, .034], k=.022)
    e(0, .385, .125, (.080, .058, .045), .02); e(0, .29, .175, (.105, .12, .030), .015); t([(0, .22, .215), (0, .32, .222), (0, .375, .205)], [.052, .050, .034], [.018, .018, .012], .008, up=V(0, 0, 1)); t([(0, .24, .236), (0, .36, .224)], [.004, .004], k=.006, sub=True)      # chin, floor, tongue
    for s in (-1, 1):
        t([(s * .078, .425, .365), (s * .080, .435, .315), (s * .074, .430, .258)], [.020, .016, .004], k=.006); t([(s * .072, .385, .170), (s * .078, .395, .215), (s * .076, .390, .262)], [.019, .015, .004], k=.006)      # canines
        for x in (.012, .034, .053): e(s * x, .455 - x * .25, .352, (.0105, .010, .018), .004); e(s * x, .405 - x * .2, .196, (.0100, .010, .016), .004)
        for i in range(4): t([(s * (.030 + .022 * i), .492 - .010 * i, .425 - .010 * i), (s * (.075 + .018 * i), .478 - .022 * i, .430 - .020 * i)], [.0035, .0035], k=.008, sub=True)      # whisker lines
    e(0, .505, .490, (.074, .036, .034), .006); e(0, .515, .462, (.036, .028, .034), .010); t([(0, .530, .470), (0, .515, .425), (0, .495, .395)], [.005, .005, .004], k=.008, sub=True)
    for s in (-1, 1): t([(s * .022, .550, .474), (s * .046, .535, .476), (s * .066, .510, .488)], [.013, .015, .006], k=.005, sub=True); t([(s * .040, .520, .512), (s * .080, .495, .496), (s * .076, .490, .462)], [.010, .014, .010], k=.008)      # nostrils
    for s in (-1, 1):
        e(s * .118, .320, .592, (.044, .030, .030), .012, True); e(s * .118, .285, .590, (.032, .030, .030), .004); e(s * .116, .318, .590, (.010, .008, .011), .003, True)      # eyes
        t([(s * .072, .335, .578), (s * .100, .325, .618), (s * .135, .312, .620), (s * .165, .280, .590)], [.010, .012, .012, .008], k=.006); t([(s * .072, .335, .576), (s * .110, .325, .562), (s * .160, .285, .575)], [.008, .010, .008], k=.006)
        t([(s * .028, .345, .640), (s * .075, .350, .668), (s * .135, .325, .672), (s * .195, .255, .625)], [.030, .038, .034, .018], [.030, .034, .030, .016], .016)      # brows
        t([(s * .050, .400, .575), (s * .085, .365, .550), (s * .130, .330, .535)], [.008, .010, .006], k=.014, sub=True)
    t([(0, .335, .700), (0, .355, .640), (0, .385, .600)], [.010, .010, .004], k=.02, sub=True)
    for i, x in enumerate((-.055, -.028, 0, .028, .055)): lock([(x, .425, .125), (x * 1.2, .425, .085), (x * 1.1 + .012 * (-1) ** i, .405, .035 + abs(x) * .4), (x * .8, .385, .015 + abs(x) * .5)], [.017, .022, .017, .005], .6, i)      # beard
    for s in (-1, 1):      # paws hanging over the sill
        t([(s * .46, .0, .085), (s * .52, .08, .085), (s * .545, .150, .050)], [.110, .118, .120], [.075, .078, .070], .02, up=V(0, 0, 1))
        for i, a in enumerate((-.105, -.036, .036, .105)):
            x = s * .545 + a; d = .012 * (abs(a) < .05); t([(x * 1.0, .130 + d, .075), (x + a * .10, .190 + d, .050), (x + a * .14, .205 + d, -.010), (x + a * .12, .180 + d, -.060 - d)], [.034, .040, .041, .030], k=.008); t([(x + a * .12, .205 + d, -.050), (x + a * .12, .222 + d, -.075 - d), (x + a * .12, .210 + d, -.100 - d)], [.013, .011, .003], k=.005)
        for a in (-.070, 0, .070): t([(s * .545 + a, .175, .115), (s * .545 + a * 1.1, .245, .040), (s * .545 + a * 1.12, .235, -.050)], [.004, .008, .008], k=.012, sub=True)
    y, z = f.ax[1][None, :, None], f.ax[2][None, None]; f.d = np.maximum(f.d, np.maximum(y, np.minimum(-z, y + F(.104)))).astype(F); return f.mesh()      # flat on the wall; below the sill only before its edge
if __name__ == '__main__':
    look = 'look' in sys.argv; LK = HERE / 'cache/lionhead_look'; LK.mkdir(exist_ok=True); v, q = lion(); t = O.tris(q); v, t = O.main_pieces(v, t, .01)[:2]; assert O.closed(t); n = O.normals(v, t); a = O.shade(v, t, n, .012); print('box', v.min(0).round(2), v.max(0).round(2), len(t), 'shade', np.percentile(a, (5, 50, 95)).round(2))
    c = V(196, 190, 178) * (1 + .05 * cloud(v, .2, 1) + .05 * cloud(v, .03, 2))[:, None]; run = np.clip(cloud(v * (1, 1, .15), .05, 4) - .2, 0, 1) * .35 + .35 * np.clip(-n[:, 2], 0, 1); c = c + (V(112, 106, 98) - c) * np.clip(run, 0, 1)[:, None]; m = np.clip(1 - (((v - V(0, -.33, .265)) / (.118, .15, .10)) ** 2).sum(1) * .55, 0, 1); col = np.clip(c * (1 - .80 * np.clip(a, 0, 1) ** .9)[:, None] * (1 - .55 * m)[:, None], 6, 255); turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1)
    for k, m in (('', 14000), ('_far', 900)):
        lv, lf, i = O.reduce(v, t, m); back = (lv[lf][..., 1] > -.004).all(1); lf = lf[~back]      # no triangles on the wall
        if not look: np.savez_compressed(HERE / f'cache/lionhead{k}.npz', v=turn(lv).astype('f4'), f=lf.astype('i4'), n=turn(n[i]).astype('f4'), col=((col[i] / 255) ** 2.2).astype('f4'))
        print('LIONHEAD', k, len(lf))
        if not k:
            for j, (eye, at, h) in enumerate(((V(0, -5, -2.0), V(0, 0, .34), 1.15), (V(-3.4, -3.6, -1.8), V(0, 0, .34), 1.15), (V(3.6, -2.0, -1.8), V(0, 0, .34), 1.15))): O.picture(LK / f'{j}.png', lv, lf, eye, at, h, 700, 1.35, n[i], col[i])
