# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Far forms of the four seated women for the Parliament (from 40 m on): 5,000 triangles each, warm limestone per point, no sheets.
    python3 tools/slot.py $PY -W ignore parts/statues/women_far.py    -> cache/bento_{prudence,justice,fortitude,temperance}_far.npz (v, f, n, col linear), same frame as mon_*.npz"""
import pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np, OpenImageIO as oi
import arch_out as O
for k in ('prudence', 'justice', 'fortitude', 'temperance'):
    d = np.load(HERE / f'cache/mon_{k}.npz'); v, f = d['v'].astype(float), d['f']; im = oi.ImageBuf(str(HERE / f'tex/mon_{k}.webp')).get_pixels(oi.FLOAT)[..., :3] ** 2.2 * (1, .92, .77); h, w = im.shape[:2]; uv = d['uv']; c = im[np.clip(((1 - uv[..., 1]) * h).astype(int), 0, h - 1), np.clip((uv[..., 0] * w).astype(int), 0, w - 1)]
    s, m = np.zeros((len(v), 3)), np.zeros(len(v)); np.add.at(s, f, c); np.add.at(m, f, 1); n = O.normals(v, f); lv, lf, i = O.reduce(v, f, 5000); np.savez_compressed(HERE / f'cache/bento_{k}_far.npz', v=lv.astype('f4'), f=lf.astype('i4'), n=n[i].astype('f4'), col=(s / m[:, None])[i].astype('f4')); print(k, len(lf), lv.min(0).round(2), lv.max(0).round(2), (s / m[:, None]).mean(0).round(2))
    (HERE / 'cache/bento_look').mkdir(exist_ok=True); from sdf import V; O.picture(HERE / f'cache/bento_look/{k}.png', lv, lf, V(-3, -11, -3), V(0, -.9, 1.2), 3., 450, 1., n[i], (s / m[:, None])[i] ** (1 / 2.2) * 255)
