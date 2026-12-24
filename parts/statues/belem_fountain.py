# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two robed stone figures on the fountain bay of Belém palace, 1.8 m, seen from the street far below: from the kit `parts/jeronimos/figs`, like estrela.py. Photos: belem-13, 25, 33.
    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -W ignore parts/statues/belem_fountain.py    -> cache/belem_fountain.npz
Keys left_v, _f, _n, _col (linear), left_far_v ..., and the same for right. Metres; origin = middle under the feet, front towards +x, z up; left and right as the visitor sees them."""
import pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O, estrela
from sdf import V
out, P, o = {}, [], 0
for k, (slot, name, turn) in enumerate((('left', 'virgin', 8), ('right', 'queen', -8))):
    for level, far in ((1, ''), (2, 'far_')):
        v, f, n, c = estrela.one(name, turn, level, k + 20); top = v[:, 2].max() - .16; v[:, 2] = np.where(v[:, 2] > top, top + (v[:, 2] - top) * .30, v[:, 2]); v = v * (V(.88, .88, 1) * 1.8 / v[:, 2].max()); n = O.normals(v, f)      # crown pressed flat into the hair, a little slimmer
        for key, a in (('v', v.astype('f4')), ('f', f.astype('i4')), ('n', n.astype('f4')), ('col', ((np.clip(c, 4, 255) / 255) ** 2.2).astype('f4'))): out[f'{slot}_{far}{key}'] = a
        print(slot, far, len(f), v.min(0).round(2), v.max(0).round(2))
        if level == 1: P.append((np.stack([v[:, 1] + (k - .5) * 1.6, -v[:, 0], v[:, 2]], 1), f + o, np.stack([n[:, 1], -n[:, 0], n[:, 2]], 1), c)); o += len(v)
np.savez_compressed(HERE / 'cache/belem_fountain.npz', **out); v, f, n, c = (np.concatenate(x) for x in zip(*P)); O.picture(HERE / 'cache/belem_fountain.png', v, f, V(0, -9, -2), V(0, 0, .95), 2.2, 700, 1.5, n, c)
