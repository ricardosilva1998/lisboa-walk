# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Eight robed figures for the front of the Basílica da Estrela, from the kit `parts/jeronimos/figs`: four on the columns, four in the niches, 2.6 m high, seen from 12 m below. Photo 460; who stands where after the zone's four must-fixes of 23 December.
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -W ignore parts/statues/estrela.py    -> cache/estrela_figures.npz
For each slot below: <slot>_v, _f, _n, _col (linear) and the light _far_v, _far_f, _far_n, _far_col. Metres; origin = middle under the feet, front towards +x (out of the front), z up. All one stone: one material, joined they are one draw."""
import pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O
from republic import cloud
from sdf import Field, ell, tube, V
# slot, kit figure, degrees turned, mirrored, sway of the hips in metres; left to right as a visitor sees them
SLOTS = (('column_1', 'nun', 10, 0, .05), ('column_2', 'nun', 16, 1, -.09), ('column_3', 'virgin', -10, 0, .06), ('column_4', 'queen', -14, 0, -.06), ('niche_low_left', 'nun', 22, 0, -.05), ('niche_low_right', 'nun', -4, 1, .04), ('niche_high_left', 'peter', 4, 0, 0), ('niche_high_right', 'angel', -12, 0, .05))
F = np.float32
def extras(slot, head):
    """What each one carries, as a small closed mesh in the visitor's view (x right, y away, z up), metres; head = middle of the head."""
    f = Field((-.95, -.85, -.02), (.95, .50, 2.85), .011); t = lambda P, w, d=None, k=.02, n=8, up=V(0, -1, 0): f.add(tube([V(*q) for q in P], np.array(w, float), None if d is None else np.array(d, float), up, n=n), k); e = lambda c, r, k=.02: f.add(ell(V(*c), V(*r)), k); hx, hy, hz = head
    def cloth(P, w): f.add(tube([V(*q) for q in P], np.array(w, float), np.array(w, float) * .55, V(0, -1, 0), n=12, info=True), .02, False, lambda X, Y, Z, U: -F(.022) * (F(1) - np.abs(np.sin(U[1] * 2 + U[0] * 5))))
    if slot == 'column_1': cloth([(-.22, .02, 2.02), (-.42, -.06, 1.74), (-.50, -.22, 1.70)], [.12, .13, .09]); cloth([(-.44, -.10, 1.72), (-.42, -.12, 1.40), (-.34, -.14, 1.12)], [.10, .11, .04]); e((-.52, -.30, 1.76), (.05, .05, .06)); t([(-.53, -.31, 1.80), (-.53, -.31, 1.92), (-.53, -.31, 1.96), (-.53, -.31, 2.16), (-.53, -.31, 2.20)], [.055, .018, .06, .075, .03])
    if slot == 'column_2':
        t([(.22, -.36, 1.45), (.36, -.30, 1.90), (.44, -.24, 2.22)], [.022, .020, .014])
        for q in range(9): z = 1.72 + .06 * q; x = .30 + .018 * q; d = (-1) ** q; t([(x, -.32, z), (x + d * .09, -.36, z + .07), (x + d * .13, -.35, z + .15)], [.018, .045, .008], [.012, .018, .006])
    if slot in ('column_3', 'column_4'):
        e((hx, hy + .02, hz + .045), (.150, .180, .140)); cloth([(.30, -.22, 1.62), (.40, -.30, 1.45), (.36, -.30, 1.22), (.30, -.28, .95)], [.09, .15, .13, .05])
        for q in range(7): a = q * 2.4; e((.38 + .10 * np.cos(a), -.38, 1.45 + .11 * np.sin(a)), (.060, .055, .060))
        if slot == 'column_3': e((hx, hy + .20, hz + .02), (.075, .070, .075))
        else:
            for q in (-1, 1): cloth([(hx + q * .10, hy + .03, hz + .10), (hx + q * .155, hy + .03, hz - .06), (hx + q * .19, hy + .04, hz - .28)], [.06, .06, .09])
            for q in range(5): a = 1.571 + (q - 2) * .75; t([(hx, hy, hz + .16), (hx + .11 * np.cos(a), hy, hz + .19 + .09 * np.sin(a))], [.022, .010])
    if slot == 'niche_low_left': t([(-.56, -.20, 0), (-.56, -.20, .06), (-.56, -.20, .10), (-.56, -.20, 1.12), (-.56, -.20, 1.16), (-.56, -.20, 1.22)], [.16, .16, .11, .11, .15, .15], n=6); t([(-.62, -.26, 1.22), (-.50, -.14, 1.66)], [.20, .20], [.035, .035], n=4, up=V(.35, -.9, .3)); cloth([(-.24, .0, 1.95), (-.36, -.12, 1.68), (-.42, -.18, 1.50)], [.11, .11, .06])
    if slot == 'niche_high_right': t([(-.02, -.46, 1.10), (.62, -.36, 2.16)], [.050, .050], [.040, .040], n=4); t([(.30, -.42, 2.10), (.66, -.37, 1.88)], [.048, .048], [.040, .040], n=4); cloth([(.20, .02, 1.98), (.36, -.14, 1.72), (.30, -.36, 1.62)], [.12, .12, .07])
    if not (f.d < 0).any(): return None
    v, q = f.mesh(); q = O.tris(q); n = O.normals(v, q); return v, q, n, O.shade(v, q, n, .02)
def one(name, turn, level, k, mirror=0, sway=0., slot='', dark=False):
    z = np.load(HERE.parent / f'jeronimos/figs/{name}.npz'); v, f, s = z[f'v{level}'].astype(float) * 2.55, z[f'f{level}'], z[f's{level}']; top = v[:, 2].max()
    if mirror: v = v * (1, -1, 1); f = f[:, ::-1]
    if slot in ('column_3', 'column_4'): v[:, 2] = np.where(v[:, 2] > top - .19, top - .19 + (v[:, 2] - top + .19) * .05, v[:, 2])      # no crowns: pressed flat, hair or veil goes over
    a = np.radians(turn); v = np.stack([v[:, 0] * np.cos(a) - v[:, 1] * np.sin(a), v[:, 0] * np.sin(a) + v[:, 1] * np.cos(a), v[:, 2]], 1); v[:, 1] += sway * np.sin(np.pi * np.clip(v[:, 2] / 2.4, 0, 1)); green = np.zeros(len(v), bool)
    if slot:
        h = v[v[:, 2] > top - .33].mean(0); X = extras(slot, (h[1], -h[0], top - .19))
        if X is not None:
            i = O.reduce(X[0], X[1], 1100 if level == 1 else 260); xv = np.stack([-i[0][:, 1], i[0][:, 0], i[0][:, 2]], 1); f = np.concatenate([f, i[1] + len(v)]); v = np.concatenate([v, xv]); s = np.concatenate([s, 1 - .8 * np.clip(X[3][i[2]], 0, 1)]); green = np.concatenate([green, (xv[:, 1] < -.40) & (xv[:, 2] > 1.80) & (slot == 'column_1')])
    n = O.normals(v, f); c = V(224, 215, 201) * (1 + .06 * cloud(v, .30, k))[:, None]; run = np.clip(cloud(v * (1, 1, .15), .12, k + 20) - .15 + .55 * np.clip(n[:, 2], 0, 1), 0, 1)[:, None]; c = c + (V(98, 96, 88) - c) * run * (.55 if dark or not slot else .25)
    if dark: w = np.clip((v[:, 2] + .28 * cloud(v * (1, 1, .5), .22, k + 40) - 1.25) / .45, 0, 1)[:, None]; c = c + (V(88, 86, 82) - c) * w * .85      # soot and lichen on head, shoulders and arms
    c[green] = V(52, 74, 68); c = c * (.42 + .58 * np.clip(s * 1.15, 0, 1))[:, None]; return v, f, n, c
if __name__ == '__main__':
    out, P, o = {}, [], 0; tot = [0, 0]
    for k, (slot, name, turn, mirror, sway) in enumerate(SLOTS):
        for level, far in ((1, ''), (2, 'far_')):
            v, f, n, c = one(name, turn, level, k, mirror, sway, slot, slot.startswith('column')); tot[level - 1] += len(f)
            for key, a in (('v', v.astype('f4')), ('f', f.astype('i4')), ('n', n.astype('f4')), ('col', ((np.clip(c, 4, 255) / 255) ** 2.2).astype('f4'))): out[f'{slot}_{far}{key}'] = a
            if level == 1: P.append((np.stack([v[:, 1] + (k - 3.5) * 1.75, -v[:, 0], v[:, 2]], 1), f + o, np.stack([n[:, 1], -n[:, 0], n[:, 2]], 1), c)); o += len(v)
    np.savez_compressed(HERE / 'cache/estrela_figures.npz', **out); print('ESTRELA', tot); v, f, n, c = (np.concatenate(x) for x in zip(*P)); O.picture(HERE / 'cache/estrela.png', v, f, V(0, -17, -9), V(0, 0, 1.3), 5.2, 600, 2.9, n, c)
