# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the ground and the Adamastor's light version: data/*.webp, data/adamastor_far.glb. Needed again only when a source changes.
uv run -q --with numpy --with scipy --with pillow --with trimesh python parts/santa_catarina/pictures.py
Drawn by code or taken over from our own parts (Sao Roque: stones, setts, wall; Principe Real: ground cover; statues: figure)."""
import pathlib, shutil
import numpy as np, trimesh
from PIL import Image
from scipy import ndimage as nd
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; D = HERE / 'data'; rng = np.random.default_rng(11)
for a, b in (('sao_roque/data/stones_c', 'stones_c'), ('sao_roque/data/stones_n', 'stones_n'), ('sao_roque/data/sett_c', 'sett_c'), ('sao_roque/data/sett_n', 'sett_n'), ('sao_roque/data/wall_c', 'wall_c'), ('principe_real/data/cover_c', 'cover_c')): shutil.copyfile(PARTS / f'{a}.webp', D / f'{b}.webp')
smooth = lambda s, n=1024: (lambda g: g / g.std())(nd.gaussian_filter(rng.normal(size=(n, n)), s, mode='wrap'))
n = 1024; k = n / 4.8; y, x = np.mgrid[:n, :n]; row = (y // (k * .8)).astype(int); u = (x + (row % 2) * k * .6) % n; col = (u // (k * 1.2)).astype(int); joint = np.minimum(np.minimum(y % (k * .8), k * .8 - y % (k * .8)), np.minimum(u % (k * 1.2), k * 1.2 - u % (k * 1.2)))      # esplanade: slabs 1.2 x .8 m in bond, 4.8 m a picture (photos 07, 08)
tone = rng.uniform(.93, 1.05, (7, 5))[np.minimum(row, 6), col % 5]; f = tone * (1 + .02 * smooth(.7) + .02 * smooth(5) + .035 * smooth(45)); f *= 1 - .42 * np.exp(-(joint / 1.6) ** 2); c = np.stack([188 * f, 184 * f, 176 * f], -1); Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(D / 'esplanade_c.webp', quality=82)
z = np.load(PARTS / 'statues/cache/adamastor_far.npz'); print({q: z[q].shape for q in z.files}, z['v'].min(0), z['v'].max(0), z['col'].min(0), z['col'].max(0))
_, i = np.unique(np.floor(z['v'] / .50).astype(int), axis=0, return_inverse=True); i = i.ravel(); k = np.bincount(i); mean = lambda q: np.stack([np.bincount(i, q[:, c].astype(float)) for c in range(3)], 1) / k[:, None]; f = i[z['f']]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; z = dict(v=mean(z['v']), n=mean(z['n']), col=mean(z['col']), f=f); print('far, corners melted in 50 cm:', len(f), 'triangles')      # seen from 130 m on; the budget of the light version needs the rest for the roofs
v = np.stack([z['v'][:, 0], z['v'][:, 2], -z['v'][:, 1]], 1); w = np.stack([z['n'][:, 0], z['n'][:, 2], -z['n'][:, 1]], 1); w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9; col = z['col'][:, :3].astype(float); col = (col / 255) ** 2.2      # a glb counts vertex colours in linear light
m = trimesh.Trimesh(v, z['f'], vertex_normals=w, process=False); m.visual = trimesh.visual.ColorVisuals(m, vertex_colors=np.clip(np.c_[col, np.ones(len(col))] * 255, 0, 255).astype(np.uint8)); (D / 'adamastor_far.glb').write_bytes(trimesh.Scene({'adamastor': m}).export(file_type='glb')); print((D / 'adamastor_far.glb').stat().st_size // 1000, 'kB')
