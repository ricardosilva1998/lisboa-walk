# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Largest height step to Campo das Cebolas and Praça do Comércio along the shared lines. uv run -q --with numpy --with trimesh --with shapely python parts/sul_sueste/seam_check.py"""
import pathlib, sys
import numpy as np, trimesh
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'parts/cais_do_sodre')); import tiles
e = np.load(ROOT / 'parts/sul_sueste/cache/ground.npz')['edge']; bad = 0
for name, f, box, d in (('cebolas', 'cebolas/floor.glb', (329.9, 355.5, -870, -812), (.03, 0)), ('comercio', 'comercio/ground.glb', (106, 139, -825.1, -806), (-.04, .04))):
    T = np.concatenate([g.triangles for g in trimesh.load(ROOT / 'parts' / f, force='scene').dump()]); T = np.stack([T[..., 0], -T[..., 2], T[..., 1]], -1); T = T[T[..., 2].max(1) < -4]
    p = e[(e[:, 0] > box[0]) & (e[:, 0] < box[1]) & (e[:, 1] > box[2]) & (e[:, 1] <= box[3])]; h = tiles.heights(T, p[:, :2] + d); q = abs(h - p[:, 2]); i = np.nanargmax(q); print(name, len(p), 'points,', int(np.isnan(q).sum()), 'without floor on the other side, largest step', q[i].round(3), 'm at', p[i, :2].round(1)); bad += q[i] > .1
sys.exit(bool(bad))
