# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the trees stand, how high and wide -> data/trees.json [[kind, x, y, height, crown width], ...].   $U parts/cebolas/crowns.py
Crowns are the tops of the laser scan (surface minus ground); kinds: map (needle or broad), city list (stone pines on the square)."""
import json
import numpy as np, shapely
from scipy import ndimage as nd
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from study import HERE, X0, Y0, STEP, scan
import floors as F
O = json.loads((HERE / 'data/osm.json').read_text()); node = [(n['p'], n['tags']) for n in O['nodes'] if n['tags'].get('natural') == 'tree']; H = np.nan_to_num(scan('top') - scan('ground')); yy, xx = np.mgrid[0:H.shape[0], 0:H.shape[1]]; X, Y = X0 + xx*STEP, Y0 + yy*STEP
solid = unary_union([Polygon(F.REL['r1388352'][0]).buffer(1)] + [F.HOUSES.buffer(1.2), F.INPI.buffer(1), F.OLD.buffer(1), F.WAY[983756127].buffer(.6)]); ok = shapely.contains_xy(F.OUT.difference(solid), X, Y); H = np.where(ok, H, 0); S = nd.gaussian_filter(H, 1.6); peak = (S == nd.maximum_filter(S, 7)) & (S > 1.7); out = []
for i, j in np.argwhere(peak):
    x, y = X[i, j], Y[i, j]; h = H[max(i - 3, 0):i + 4, max(j - 3, 0):j + 4].max(); lab = [t for p, t in node if np.hypot(p[0] - x, p[1] - y) < 4]
    if h < 2.4: continue
    r = 0
    for a in np.arange(0, 6.28, .4):
        k = 1
        while k < 14 and S[int(np.clip(i + k*np.sin(a), 0, S.shape[0] - 1)), int(np.clip(j + k*np.cos(a), 0, S.shape[1] - 1))] > .45*S[i, j]: k += 1
        r += k*STEP/16
    pine = F.SQ.contains(Point(x, y)) and y < -700 and x < 392
    if not (pine or lab or 390 < x < 445 and y < -760): continue
    out.append(['pine' if pine else 'broad', round(float(x), 2), round(float(y), 2), round(float(h), 1), round(float(2*r), 1)])
for p, t in node:      # young street trees by the avenue and in the streets, too thin for the laser
    if F.OUT.contains(Point(*p)) and not solid.contains(Point(*p)) and min(np.hypot(p[0] - q[1], p[1] - q[2]) for q in out) > 4: i, j = int((p[1] - Y0)/STEP), int((p[0] - X0)/STEP); h = float(H[i - 4:i + 5, j - 4:j + 5].max()); print('from the map', p, round(h, 1)); out.append(['broad', *p, round(min(max(h, 4.5), 9), 1), round(min(max(h*.7, 3.), 6), 1)])
(HERE / 'data/trees.json').write_text(json.dumps(out).replace('], ', '],\n')); print(len(out), 'trees', sum(t[0] == 'pine' for t in out), 'pines'); [print(*t) for t in out]
