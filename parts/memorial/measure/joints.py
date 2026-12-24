# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where a giant's joints fall in the photo against where the photo shows them (seconds, no shape is made): uv run -q --with numpy --with scipy --with pillow --with trimesh python parts/memorial/measure/joints.py south|north"""
import pathlib, sys
sys.dont_write_bytecode = True; P = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P), str(P / 'measure'), str(P.parents[1] / 'tools')]
import guard, numpy as np, cam, giants as G
WANT = dict(south=(275, dict(head=(452, 1215), upperR=(372, 1212), upperL=(522, 1235), thighR=(325, 1300), shinR=(317, 1461), footR=(158, 1545), shinL=(407, 1368), footL=(454, 1541), handL=(468, 1346))),
    north=(263, dict(head=(1059, 1804), upperL=(1062, 1880), upperR=(1177, 1812), foreR=(1252, 1827), handR=(1184, 1775), thighR=(1240, 1925), shinR=(1350, 2040), footR=(1332, 2112))))
n = sys.argv[1]; ph, w = WANT[n]; got = {}; man = G.man
class Stop(Exception): pass
def spy(*a, **k): b, W, J = man(*a, **k); got.update({q: J(q) if q != 'head' else W(b.to('head', b.eye + G.A(0, .09, .03))) for q in ('head', 'neck', *[x + s for x in ('upper', 'fore', 'hand', 'thigh', 'shin', 'foot') for s in 'LR'])}); raise Stop
G.man = spy; G.Field.solid = lambda s, *a, **k: s
import west; west.Field.solid = G.Field.solid
import people as Q; Q.Person.face = Q.Person.fat = Q.Person.grow = lambda s, *a, **k: s; Q.Person.skin = lambda s: [(np.zeros((1, 3)), np.zeros((1, 3), int))]      # joints only, no skin
NONE = G.Field((-1.4, -3.3, 1.2), (1.8, 3.3, 4.8), .6)
def joints():
    try: getattr(G, n)(NONE)
    except Stop: pass
class No:
    def __enter__(s): return NONE
    def __exit__(s, *a): return False
G.part = lambda *a: No()
if 'fit' in sys.argv:      # turns the trunk, moves hip, feet and knees a little until the joints meet the photo; prints the numbers for giants.py
    from scipy.optimize import least_squares
    keep = {}
    def catch(*a, **k): keep['a'], keep['k'] = a, k; raise Stop
    G.man = catch; joints(); a = list(keep['a']); hip, dirs, arms, legs = a[1:5]; W3 = {q: np.array(v) for q, v in dict(south=dict(upperM=(.15, -1.15, 3.66), head=(.55, -1.46, 3.66)), north=dict(upperM=(.38, 1.28, 3.50), head=(.74, 1.50, 3.66)))[n].items()}
    x0 = np.concatenate([hip, np.ravel(dirs), np.ravel([[l[0], l[1]] for l in legs.values()])]).astype(float); m = 3 + 30
    def build(x): L = {k: (tuple(x[m + 6 * i:m + 6 * i + 3]), tuple(x[m + 6 * i + 3:m + 6 * i + 6]), v[2]) for i, (k, v) in enumerate(legs.items())}; return tuple(x[:3]), x[3:m].reshape(5, 2, 3), arms, L
    def res(x):
        try: spy(NONE, *build(x), *a[5:], **keep['k'])
        except Stop: pass
        s = np.r_[[.10] * 3, [.14] * 6, [.3] * 6, [.35] * 12, [.12] * 6, ([.05] * 3 + [.5] * 3) * 2]; mid = (got['upperL'] + got['upperR']) / 2
        return np.r_[np.ravel([(cam.pix(ph, got[q])[0] - v) / 9 for q, v in w.items()]), (mid - W3['upperM']) / .08, (got['head'] - W3['head']) / .06, (x - x0) / s]
    r = least_squares(res, x0, diff_step=1e-3, max_nfev=14); hip, dirs, _, L = build(r.x); f = lambda v: '(' + ', '.join(f'{q:.2f}' for q in v) + ')'
    print('cost', round(float((res(x0) ** 2).sum()), 1), '->', round(2 * r.cost, 1)); print('hip', f(hip), 'dirs', ', '.join(f'({f(u)}, {f(v)})' for u, v in dirs)); print('legs', {k: f'{f(v[0])}, {f(v[1])}' for k, v in L.items()}); res(r.x)
else: joints()
for q, p in got.items():
    x = cam.pix(ph, p)[0]; print(f'{q:8}', np.round(p, 2), 'px', x.round(), '' if q not in w else f'photo {w[q]}  off {np.round(x - w[q])}')
