# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras 1.65 m above our floor -> cams.json.   $U parts/alfama_core/cams.py"""
import json, os, pathlib, sys
import numpy as np
from scipy import ndimage as nd
os.environ['PLACE'] = 'alfama_core'; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'alfama')); sys.dont_write_bytecode = True
from rows import ground, HERE
C = {      # where one stands, where one looks, how much higher (+) or lower the look ends, mm
    '10-araujo-top': ((704, -462), (692, -482), -4, 24), '11-araujo-bend': ((689, -489), (674, -522), -4, 24), '12-miguel-front': ((747, -571), (735, -556), 6, 20), '13-largo-miguel': ((756, -566), (722, -546), 2, 22),
    '14-rua-miguel': ((760, -543), (800, -526), 0, 24), '15-rua-miguel-east': ((838, -512), (800, -526), 1, 24), '16-sao-pedro': ((775, -581), (815, -569), 0, 24), '17-chafariz': ((862, -580), (826, -566), 3, 22), '18-chafariz-west': ((838, -580), (880, -566), 3, 22), '19-calcadinha': ((742, -543), (722, -518), 3, 24), '20-mexias': ((852, -553), (839, -524), 1, 24),
    '23-steep-cantina': ((706, -528), (714, -521), 0, 22), '24-steep-canas': ((697, -533), (706, -537), 0, 22), '25-steep-church': ((752, -546), (757, -556), 0, 22), '26-steep-araujo': ((690, -486), (690, -496), 0, 22), '27-cantina-wall': ((714, -529), (708, -521), 0, 22), '28-canas-wall': ((710, -536), (702, -535), 1, 22), '29-galeria-wall': ((699, -522), (699, -514), 1, 22), '30-trigo-seam': ((876, -574), (884, -577), -1.2, 22),
    '21-fountain': ((848, -581), (841, -565), 1.2, 24), '22-fountain-near': ((835, -575.5), (842.5, -567), -.6, 24)}
EV_ = {'10-araujo-top': .8, '11-araujo-bend': .8, '14-rua-miguel': .7, '15-rua-miguel-east': .8, '16-sao-pedro': 3.2, '19-calcadinha': .8, '20-mexias': 3.}      # narrow lanes get little light in Blender; the walk has its own
W = np.load(HERE / 'cache/reach.npz'); X0, Y0, S = W['x']; room = nd.distance_transform_edt(W['R'])*S; J = np.argwhere(room > .75)[:, ::-1]*S + (X0, Y0)      # only where the walking check really comes, 0.75 m more than the 0.28 m the check itself keeps: at least 1 m from every wall
def view(n, q):      # metres one sees from n towards q before a wall
    d = (np.array(q) - n)/np.hypot(*(np.array(q) - n)); t = np.arange(0, 30, S); i, j = ((n[1] + d[1]*t - Y0)/S).astype(int), ((n[0] + d[0]*t - X0)/S).astype(int); ok = (i >= 0) & (j >= 0) & (i < room.shape[0]) & (j < room.shape[1]); ok[ok] = W['R'][i[ok], j[ok]]; return float(t[np.argmin(ok)]) if not ok.all() else 30.
out, seen = {}, {}
for k, (p, q, up, mm) in C.items():
    near = J[np.hypot(*(J - p).T) < 5]; assert len(near), k; far = np.array([view(c, q) for c in near]); n = near[(np.minimum(far, 14) - .8*np.hypot(*(near - p).T)).argmax()]; seen[k] = view(n, q); assert seen[k] >= 5, (k, seen[k]); p = tuple(round(float(v), 2) for v in n); a, b = ground(*p), ground(*q); assert a is not None, k; out[k] = dict(pos=[*p, round(float(a) + 1.65, 2)], look=[*q, round(float(b if b is not None else a) + 1.65 + up, 2)], mm=mm, **({'ev': EV_[k]} if k in EV_ else {}))
(HERE / 'cams.json').write_text(json.dumps(out, indent=1)); print(len(out), 'cameras', {k: (v['pos'], f'{seen[k]:.0f} m clear') for k, v in out.items()})
