"""Shapes only, flat colours, no shadows, no browser (the renderer of parts/terreiro_do_trigo/quick.py on our files).   ./run.sh quick.py d-river e-tower   -> cache/q-<view>.png"""
import sys, json, pathlib
from study import HERE, ROOT
src = (ROOT / 'parts/terreiro_do_trigo/quick.py').read_text(); V = json.loads((HERE / 'views.json').read_text()); src = src[:src.index('A = [q for f in')].replace("'cams.json'", "'views.json'").replace('W = 900', 'W = 760')
exec(compile(src, 'quick', 'exec'))
near = load(HERE / 'near.glb'); T, C, D = (np.concatenate([q[i] for q in near]) for i in range(3))
for k in names:
    e = np.array(CAMS[k]['pos'], float); ok = np.linalg.norm(T[:, 0] - e, axis=1) < 160; shot(k, T[ok], C[ok], D[ok])
