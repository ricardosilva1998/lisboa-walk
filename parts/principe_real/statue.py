# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Monument with the bronze Republic (parts/statues/REPUBLIC.md) set in place -> glb/republic.glb, two meshes: bronze, rock; project metres. Again only when the statues session changes it.
uv run -q --with numpy --with trimesh python parts/principe_real/statue.py"""
import json, pathlib
import numpy as np, trimesh
HERE = pathlib.Path(__file__).resolve().parent; AT, TURN = (-644, 487), np.radians(-18); z = json.loads((HERE / 'data/floor.json').read_text())['level']['monument']; c, s = np.cos(TURN), np.sin(TURN); scene = trimesh.Scene()
turned = lambda v: np.c_[v[:, 0] * c - v[:, 1] * s, v[:, 2], -(v[:, 0] * s + v[:, 1] * c)]      # and z up to y up
for n in ('bronze', 'rock'):
    q = np.load(HERE.parent / f'statues/cache/republic_{n}.npz'); m = trimesh.Trimesh(turned(q['v'].astype(float)) + [AT[0], z, -AT[1]], q['f'].astype(int), vertex_normals=turned(q['n'].astype(float)), vertex_colors=np.clip(np.c_[q['col'][:, :3], np.ones(len(q['v']))] * 255, 0, 255).astype(np.uint8), process=False)
    scene.add_geometry(m, node_name=n, geom_name=n); print(n, len(m.faces), m.bounds.round(1).tolist())
(HERE / 'glb/republic.glb').write_bytes(scene.export(file_type='glb', include_normals=True))
