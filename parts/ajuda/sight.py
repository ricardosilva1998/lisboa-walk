# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What one sees of the palace from the river: lowest visible height at each target, laser surface with houses and trees in between.   ../belem_river/run.sh ../ajuda/sight.py"""
import sys; sys.path[:0] = ['tools']; import guard, numpy as np
from height import height
EYES = {'Belem quay': (-5500, -330, -5.5), 'Belem river station': (-5250, -250, -5), 'MAAT roof': (-4660, -470, 6), 'Padrao top': (-6250, -350, 45), 'ferry on the water': (-5200, -1000, -5), 'bridge deck': (-3830, -1300, 62), 'Cristo Rei deck': (-3850, -2850, 175), 'Praca do Imperio': (-6150, -30, -4)}
GOALS = {'south front, middle': (-5093, 882, 71, 104), 'SE tower': (-5044, 868, 74, 112), 'NE tower': (-5011, 975, 79, 112), 'Torre do Galo': (-4909, 938, 81, 114), 'west wing, south end': (-5141, 893, 72, 105)}
keys = [(e, t) for e in EYES for t in GOALS]; X, Y = [], []; s = np.linspace(.01, 1, 700)
for e, t in keys: a, b = np.array(EYES[e][:2], float), np.array(GOALS[t][:2], float); q = a + np.outer(s, b - a); X.append(q[:, 0]); Y.append(q[:, 1])
top = height(np.concatenate(X), np.concatenate(Y))[1].reshape(len(keys), -1)
for (e, t), h, x, y in zip(keys, top, X, Y):
    ez = EYES[e][2]; D = np.hypot(GOALS[t][0] - EYES[e][0], GOALS[t][1] - EYES[e][1]); d = s*D; m = (d < D - 14) & np.isfinite(h) & (d > 25); low = ez + np.max((h[m] - ez)/d[m])*D; f, r = GOALS[t][2:]
    print(f'{e:20s} {t:22s} {D:5.0f} m  seen from z {max(low, f):6.1f} up to {r}: {100*np.clip((r - max(low, f))/(r - f), 0, 1):3.0f} %   {(r - max(low, f))/D*57.3 if low < r else 0:.2f} deg')
