# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""How much of a vehicle's sunny outside does its simple shade (the boxes `bodies` in near.next.js or ferry.js) wrongly darken, and the other way round? Straight vehicle, sun 40 degrees high from 8 sides, glass counts as wall on both sides.
    uv run --offline -q --with trimesh --with numpy --with networkx --with scipy --with pillow --with embreex python parts/vehicles/check/shade.py"""
import json, pathlib, re, subprocess, sys, numpy as np, trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
V = pathlib.Path(__file__).resolve().parents[1]; src = next((q for q in sys.argv[1:] if q != '-v'), 'near.next.js')
js = f"import fs from 'node:fs'; const t = fs.readFileSync('{V / src}', 'utf8'), a = t.indexOf('const KINDS ='), b = t.indexOf('\\n}};', a) + 3; const BUS_LAMPS = 0, BUS_GLASS = 0; const K = eval('(' + t.slice(t.indexOf('{{', a), b - 1) + ')'); console.log(JSON.stringify(Object.fromEntries(Object.entries(K).map(([k, v]) => [k, {{ bodies: v.bodies, roof: v.roof, joint: v.joint }}]))))"
K = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', js]))
FILE = {'28': ('tram_walk', 'tram_LOD0'), '15': ('out/articulado', 'articulado_LOD0'), 'b12': ('out/bus12', 'bus12_LOD0'), 'b18': ('out/bus18', 'bus18_LOD0')}; bad = 0
for k, kind in K.items():
    s = trimesh.load(V / f'{FILE[k][0]}.glb'); ms, own = [], []
    names = {'15': ['front', 'middle', 'rear'], 'b18': ['', 'body2']}.get(k, [''])
    for n in s.graph.nodes_geometry:
        path = [str(p) for p in s.graph.transforms.shortest_path('world', n)]
        if FILE[k][1] not in path: continue
        T, g = s.graph[n]; m = s.geometry[g]; m = trimesh.Trimesh(trimesh.transform_points(m.vertices, T), m.faces, process=False); ms.append(m)
        own.append(max((i for i, w in enumerate(names) if w and any(re.search(rf'(^|_){w}_0$', p) for p in path)), default=0))
    A = trimesh.util.concatenate(ms); at = [np.eye(4)] * len(names)      # frames of the bodies, straight
    for i, w in enumerate(names):
        if w: at[i] = s.graph[next(str(n) for n in s.graph.nodes if re.search(rf'(^|_){w}_0$', str(n)))][0]
    if k == 'b18': at[0] = np.eye(4)
    R = RayMeshIntersector(A); P, F = trimesh.sample.sample_surface(A, 60000, seed=1); N = A.face_normals[F]; out = []; rows = []
    lo, hi = A.bounds; mid = (lo + hi) / 2
    for i in range(8):
        a = np.radians(45 * i + 12); d = np.array([np.sin(a) * .766, .643, np.cos(a) * .766]); y = (N @ d > .15) & (P[:, 1] > .75) & (P[:, 1] < kind['roof']); p, n = P[y], N[y]
        true = ~R.intersects_any(p + n * 4e-3, np.tile(d, (len(p), 1))); dark = np.zeros(len(p), bool)
        for j, (l, h) in enumerate(kind['bodies']):
            M = np.linalg.inv(at[min(j, len(at) - 1)] if len(at) > 1 and len(kind['bodies']) == len(at) else at[0]); q = trimesh.transform_points(p, M) + (M[:3, :3] @ d) * .08; e = M[:3, :3] @ d; e = np.sign(e) * np.maximum(abs(e), 1e-4)
            u, v = (np.array(l) - q) / e, (np.array(h) - q) / e; t0, t1 = np.minimum(u, v).max(1), np.maximum(u, v).min(1); dark |= (t1 >= 0) & (t0 <= t1) & (q[:, 1] <= kind['roof'])
        rows.append(((dark & true).sum() / max(true.sum(), 1), (~dark & ~true).sum() / max((~true).sum(), 1)))
        if '-v' in sys.argv and (dark & true).any(): w = p[dark & true]; print('   ', i, np.round(np.percentile(w, [5, 50, 95], axis=0), 2).tolist())
    r = np.array(rows) * 100; print(k, 'wrongly dark %', r[:, 0].round().astype(int).tolist(), 'mean', r[:, 0].mean().round(1), '| wrongly sunny %', r[:, 1].round().astype(int).tolist()); bad += r[:, 0].max() > 12
sys.exit(bool(bad))
