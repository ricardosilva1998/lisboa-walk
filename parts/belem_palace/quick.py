# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes only, flat colours, no shadows, no browser (the renderer of parts/terreiro_do_trigo/quick.py on our files).   ../belem_river/run.sh ../belem_palace/quick.py [--far] view view   -> cache/q-<view>.png ; views in views.json"""
import sys, json
from shape import HERE, ROOT
far = '--far' in sys.argv; sys.argv = [a for a in sys.argv if a != '--far']
src = (ROOT / 'parts/terreiro_do_trigo/quick.py').read_text(); src = src[:src.index('A = [q for f in')].replace("'cams.json'", "'views.json'").replace('W = 900', 'W = 900').replace('from study import', 'from shape import')
exec(compile(src, 'quick', 'exec'))
near = [t for f in (('floor.glb', 'marks_far.glb') if far else ('near.glb',)) for t in load(HERE / f)]; T, C, D = (np.concatenate([q[i] for q in near]) for i in range(3))
for k in names:
    e = np.array(CAMS[k]['pos'], float); ok = np.linalg.norm(T[:, 0] - e, axis=1) < 420; shot(k + ('-far' if far else ''), T[ok], C[ok], D[ok]) if not far else (CAMS.update({k + '-far': CAMS[k]}), shot(k + '-far', T[ok], C[ok], D[ok]))
