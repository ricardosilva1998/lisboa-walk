# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Houses of the simple city round here -> cache/context.npz, for the preview only.   $U parts/alfama/context.py"""
import json
import numpy as np
from study import HERE
from simple import houses
own = set(json.loads((HERE / 'data/outline.json').read_text())['houses']); T, C, S = [], [], []; r = np.random.default_rng(5); PAL = [(.80, .78, .72), (.78, .70, .52), (.74, .52, .44), (.82, .80, .78), (.70, .62, .55)]
for k, (t, c, f) in houses().items():
    w = PAL[r.integers(0, 5)]; T.append(t); C.append(np.where(np.isin(c, (1,))[:, None], (.42, .17, .10), np.where((c == 2)[:, None], (.45, .43, .40), w))); S.append(np.full(len(t), ('x' if k in own else 'o') + k))
np.savez_compressed(HERE / 'cache/context.npz', T=np.concatenate(T).astype('f4'), C=np.concatenate(C).astype('f4'), S=np.concatenate(S)); print(sum(map(len, T)), 'triangles')
