# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The lift car at the lower stop -> car.glb.   uv run -q --with numpy --with 'shapely>=2.1' python parts/lavra/car.py   (then pack.mjs car)
Read off photos 875, 876, 955 (sizes by eye): one level cabin, so the downhill end is a tall yellow front; the lower edge follows the rails. Left out on purpose: numbers, writing, adverts, graffiti.
Shapes and the glTF writer come from parts/bica (models.py, glb.py), only read."""
import pathlib, sys, types
import numpy as np, shapely
from shapely.geometry import Polygon, box as rect
import lav as V
sys.modules.setdefault('paving', types.SimpleNamespace(H=V.HERE)); sys.path.append(str(V.HERE.parent / 'bica'))      # models.py wants the Bica's street only to build that street
import models as M, glb
S0, L, W = 9., 3.7, 1.02      # middle of the car on the south track, half length, half width
SILL, TOP = 1.95, 3.2         # above the rails at the middle: lower edge of the windows' white part, eaves
a, b = V.TS.at(np.array([S0 - 3, S0 + 3])); t = (b - a) / np.hypot(*(b - a)); e = np.array([-t[1], t[0]]); C = V.TS.at(np.array([S0]))[0]; K = float(V.z(*b) - V.z(*a)) / 6; Z = float(V.z(*C))
def corners(): return [C + t * x * (L + .1) + e * y * W for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def car():
    YE, WH, RED, IN = 'e39a00', 'f4f1ea', '7a2f1c', 'c9b893'; Q = M.Place((*C, Z), (*t, 0), (*e, 0)); low = lambda x: .34 + K * x
    ring = [(-L, -.5), (-L, .5), (-L + .2, .86), (-L + .5, W), (L - .5, W), (L - .2, .86), (L, .5), (L, -.5), (L - .2, -.86), (L - .5, -W), (-L + .5, -W), (-L + .2, -.86)][::-1]      # plan, counterclockwise: flat middle, a slanted pane at each corner
    for p, q in zip(ring, ring[1:] + ring[:1]):
        p, q = np.array(p), np.array(q); l = np.hypot(*(q - p)); d = (q - p) / l; n = np.array([-d[1], d[0]])      # n points inwards
        P = M.Place(Q((*p, 0)), d[0] * Q.A[0] + d[1] * Q.A[1], n[0] * Q.A[0] + n[1] * Q.A[1]); h0, h1 = low(p[0]), low(q[0]); side = l > 4; mid = .9 < l < 4
        cut = np.linspace(0, l, 7 if side else 2); holes = []
        for i, (c0, c1) in enumerate(zip(cut, cut[1:])):
            up = side and (p[0] + d[0] * (c0 + c1) / 2) > L - 1.5      # the door: last field at the uphill end
            g = rect(c0 + .055, SILL + (.02 if not up else .12), c1 - .055, SILL + .98); holes.append(g); M.panel(P, g.buffer(-.04), .035, .035, 'b9c4c4', 'pane')
            if mid or up: M.panel(P, g.difference(g.buffer(-.05, join_style='mitre')), -.005, .05, RED, back=True); M.box(P, (c0 + .06, .0, SILL + .34), (c1 - .06, .045, SILL + .39), RED)
            if up: M.panel(P, rect(c0 + .05, 1.2, c1 - .05, SILL + .12).difference(rect(c0 + .14, 1.3, c1 - .14, SILL + .02)), -.012, .02, RED); M.panel(P, rect(c0 + .14, 1.3, c1 - .14, SILL + .02), .015, .02, '8d3d22')
        cut = shapely.unary_union(holes); skin = lambda q_, y, c, m='body': M.panel(P, Polygon(q_).difference(cut), y, .06, c, m)
        skin([(0, h0), (l, h1), (l, SILL), (0, SILL)], 0, YE); skin([(0, SILL), (l, SILL), (l, TOP), (0, TOP)], -.004, WH); skin([(0, SILL - .03), (l, SILL - .03), (l, SILL + .03), (0, SILL + .03)], -.022, WH)
        skin([(0, h0 - .03), (l, h1 - .03), (l, h1 + .05), (0, h0 + .05)], -.01, '3a2016'); skin([(0, TOP - .05), (l, TOP - .05), (l, TOP + .04), (0, TOP + .04)], -.06, WH)
        k0 = SILL - .86
        if h0 < k0 and h1 < k0: skin([(0, k0), (l, k0), (l, k0 + .03), (0, k0 + .03)], -.012, 'a86c00')      # seam across the front (photos 871, 872)
        M.panel(P, Polygon([(0, h0 - .24), (l, h1 - .24), (l, h1), (0, h0)]), .16, .18, '15130f', 'iron')      # dark undercarriage, set back
        if mid:      # slatted guard in front of the wheels
            for j in range(4): M.box(P, (.02, .05, h0 - .07 - .065 * j), (l - .02, .08, h0 - .035 - .065 * j), '2b241e', 'iron')
            for x in np.linspace(.08, l - .08, 5): M.box(P, (x - .015, .08, h0 - .28), (x + .015, .10, h0), '2b241e', 'iron')
        M.panel(P, rect(0, 1.2, l, TOP).difference(cut), .06, .06, IN, back=True)      # lining
        if mid:      # lamp in a dark ring
            v = np.linspace(0, 2 * np.pi, 25)[:-1]; R = lambda r, x=.10, z=-.42: Polygon([(l / 2 + x + r * np.cos(w), SILL + z + r * np.sin(w)) for w in v]); M.panel(P, R(.17).difference(R(.13)), -.09, 0, '3a2016'); M.panel(P, R(.13).difference(R(.10)), -.075, 0, 'a9823f'); M.panel(P, R(.10), -.03, -.03, 'c9b08a', 'body'); M.panel(P, R(.045), -.05, -.03, 'ffd08a', 'glow'); [M.panel(P, R(.06, x, -.36).difference(R(.035, x, -.36)), -.015, 0, 'efe6cf') for x in (-.32, -.21)]      # and the two rings
        for (k1, z1), (k2, z2) in zip(((1.03, TOP + .04), (.86, TOP + .2), (.5, TOP + .29)), ((.86, TOP + .2), (.5, TOP + .29), (0, TOP + .32))):      # roof
            sx = lambda x, k: x - np.sign(x) * (1 - k) * W; A, B, B2, A2 = (Q((sx(r[0], k), r[1] * k, z)) for r, k, z in ((p, k1, z1), (q, k1, z1), (q, k2, z2), (p, k2, z2))); f = np.array([[A, B, B2], [A, B2, A2]]); f[np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2] < 0] = f[np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2] < 0][:, ::-1]; M.add(f, 'b7b6b0', 'body')
    fl = Polygon(ring).buffer(-.06); f = np.array([list(k.exterior.coords)[:3] for k in shapely.constrained_delaunay_triangles(fl).geoms])
    for z in (1.15, TOP): u = Q(np.concatenate([f, np.full((*f.shape[:2], 1), z)], 2)); M.add(np.concatenate([u, u[:, ::-1]]), '4a3324' if z < 2 else 'e6e0d0', 'paint')
    for g in (-1, 1): M.box(Q, (-L + .7, g * .5, 1.55), (L - 1.6, g * .9, 1.6), '9a6a3c'); M.box(Q, (-L + .7, g * .84, 1.6), (L - 1.6, g * .9, 2.05), '9a6a3c')      # benches
    u = Q(np.concatenate([f, (low(f[..., 0]) + .02)[..., None]], 2)); M.add(np.concatenate([u, u[:, ::-1]]), '15130f', 'iron')      # dark underside
    s = M.Place((*C, Z), (*t, K), (*e, 0))      # what follows the rails: beams, wheels
    for y in (-.45, .45):
        M.box(s, (-L + .3, y - .05, .2), (L - .3, y + .05, .34), '1c1916', 'iron')
        for x in (-2.2, 2.2): w = np.linspace(0, 2 * np.pi, 17); M.add(s(np.array([[(x, y + o, .25), (x + .25 * np.cos(i), y + o, .25 + .25 * np.sin(i)), (x + .25 * np.cos(j), y + o, .25 + .25 * np.sin(j))] for i, j in zip(w, w[1:]) for o in (-.03, .03)])), '2a2523', 'iron')
    H = TOP + .3; R = '4d3a30'      # frame on the roof with the two collectors (photo 955)
    for x in (-.5, .5):
        M.rod(Q, (x, -.8, H + .3), (x, .8, H + .3), .025, R)
        for y in (-.6, .6): M.rod(Q, (x, y, H - .1), (x, y, H + .3), .025, R)
    for y in (-.5, .5):
        for v in (-.16, .16): M.path(Q, [(-.3, y + v, H + .33), (-.62, y + v, H + .75), (0, y + v, H + 1.25), (.62, y + v, H + .75), (.3, y + v, H + .33)], .012, '2c2a29', n=4)
        for x, z in ((-.3, .33), (.3, .33), (-.62, .75), (.62, .75), (0, 1.25)): M.rod(Q, (x, y - .24, H + z), (x, y + .24, H + z), .012, '2c2a29', n=4)
if __name__ == '__main__':
    car(); T, col, K_ = np.concatenate(M.T).astype(float), np.repeat(np.concatenate(M.C)[:, None], 3, 1), np.array(M.M); G = glb.Glb()
    for k, rough in dict(paint=.5, body=.55, iron=.6, pane=.05, glow=.5).items():
        m = K_ == k; G.mesh('car_' + k, T[m], col[m], 'lv_car_' + k, rough, crease=.8 if k == 'body' else None); q = G.J['materials'][-1]
        if k in ('iron', 'pane'): q['doubleSided'] = True
        if k == 'pane': q['alphaMode'] = 'BLEND'; q['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, .22]
        if k == 'glow': q['emissiveFactor'] = [1., .78, .42]
    G.save(V.HERE / 'car.glb'); print(len(T), 'triangles', {k: int((K_ == k).sum()) for k in set(K_)}, 'slope', round(K, 3), 'middle', C.round(2), round(Z, 2), 'corners', [c.round(1).tolist() for c in corners()])
