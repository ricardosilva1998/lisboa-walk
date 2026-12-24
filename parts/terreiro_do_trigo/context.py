# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city round us, only for preview.py -> cache/context.npz.   ./run.sh context.py"""
import json
import numpy as np, shapely
from shapely.geometry import Polygon
from study import HERE
from simple import ground, houses
O = json.loads((HERE / 'data/outline.json').read_text()); OUT = Polygon(O['outline']); T, K = ground(); c = T.mean(1); s = ~shapely.contains_xy(OUT, c[:, 0], c[:, 1]); COL = dict(asphalt=(.075, .076, .08), sett=(.17, .168, .16), green=(.075, .11, .035), quay=(.27, .265, .25), water=(.03, .06, .07), pool=(.03, .04, .03)); t, k = [T[s]], [np.array([COL.get(q, (.38, .365, .34)) for q in K[s]])]
R = np.random.default_rng(2)
for h, (a, kind, _) in houses().items():
    if h in O['houses']: continue
    w = np.array([(.72, .69, .62), (.70, .60, .42), (.62, .44, .36), (.74, .73, .70)][R.integers(4)]); t.append(a); k.append(np.where((kind == 1)[:, None], (.33, .125, .07), np.where((kind == 2)[:, None], (.38, .36, .33), w)))
np.savez_compressed(HERE / 'cache/context.npz', T=np.concatenate(t).astype('f4'), C=np.concatenate(k).astype('f4')); print(sum(map(len, t)), 'triangles')
