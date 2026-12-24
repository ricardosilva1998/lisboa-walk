# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run --with numpy --with trimesh --with rtree --with scipy --with pillow python parts/vehicles/check/headroom.py : who walks about inside (`walk`, `floors` in ride.js): how close does the eye come to a wall, a pole or the roof? Under .14 m the camera cuts them open (near plane .1)."""
import json, pathlib, subprocess, numpy as np, trimesh
H = pathlib.Path(__file__).resolve().parent.parent; bad = 0
R = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "const { RIDES } = await import(process.cwd() + '/ride.js'); console.log(JSON.stringify(RIDES))"], cwd=H))
for k, f in (('28', 'inside/tram28/inside.glb'), ('b12', 'cache/inside/bus12/raw.glb')): # raw: the same shapes, not packed
    m = trimesh.load(H / f).to_geometry(); near = trimesh.proximity.ProximityQuery(m)
    P = np.array([[x, [h for z0, h in R[k]['floors'] if z >= z0][-1] + 1.62, z] for a, b, c, d in R[k]['walk'] for x in np.linspace(a, c, 7) for z in np.arange(b, d + .01, .1)]); D = near.on_surface(P)[1]; at, ray, _ = m.ray.intersects_location(P, np.tile([0, 1, 0], (len(P), 1)), multiple_hits=False)
    print(k, len(P), 'places, nearest', D.min().round(3), 'm at', P[D.argmin()].round(2), '; under .14:', int((D < .14).sum()), '; roof', (at[:, 1] - P[ray, 1]).min().round(2), 'above the eye; no roof over', len(P) - len(set(ray)))
    for p in P[D < .14][:12]: print('  ', p.round(2)); bad += 1
raise SystemExit(bool(bad))
