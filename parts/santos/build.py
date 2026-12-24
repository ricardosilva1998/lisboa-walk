# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Packs the place: floor.glb (light: ground, plain quay, plain houses; carries the walking), near.glb (full), data/walk.json, place.json.     ./run.sh floors.py first, then ./run.sh build.py"""
import json, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from study import HERE, ROOT, at, scan
import builds, garden, outline, halt, kit, floors, quay, street, things, square
from floors import H, L, OUT, WAY, height, river
from kit import Model
from quay import cloud, noise, sheet, strip
LOOK = dict(house=('floor_sett', (.6, .6, .6)), ballast=('floor_gravel', (.33, .29, .26)), road=('floor_road', (.88, .87, .86)), sett=('floor_sett', (.95, .93, .90)), paving=('floor_paving', (.93, .90, .84)), square=('floor_paving', (.86, .84, .80)), green=('floor_green', (.62, .60, .42)), path=('floor_road', (.72, .71, .70)), yard=('floor_sett', (.80, .77, .72)), kerb=('wallplain', (.60, .58, .54)), skirt=('wallplain', (.36, .35, .33)))
WALLS, POSTS = [], []
def both(P, z0, z1):      # invisible wall that holds from both sides
    for a, b in zip(P, P[1:]): WALLS.extend([[*a, *b, z0, z1], [*b, *a, z0, z1]])
def ring(poly, z0, z1): P = np.array(shapely.geometry.polygon.orient(poly.simplify(.12), -1).exterior.coords)[:, :2]; WALLS.extend([[*a, *b, z0, z1] for a, b in zip(P, P[1:])])
def pour(m, soup, mat):
    if soup.n: T, C, U = soup.get(); m.tris(mat, T, C, U)
def ground(m):
    T, K = floors.floor(); c = T.mean(1); UNDER = shapely.contains_xy(unary_union(list(floors.PLATFORM.values())), c[:, 0], c[:, 1]); NORTH = (K == 'yard') & (floors.north(c[:, 0], c[:, 1])); K = np.where(NORTH, 'square', K)
    for k, (mat, c) in LOOK.items(): t = T[(K == k) & ~UNDER] if k == 'house' else T[K == k]; q = t.reshape(-1, 3); f = (.86 + .28*cloud(q[:, 0], q[:, 1], 71))[:, None]; m.tris(mat, t, np.clip(np.array(c)*f, 0, 1).reshape(-1, 3, 3))
    k = floors.L(0., 0.); near = Point(k[0], k[1]).buffer(9); own = unary_union([Polygon(t[:, :2]).buffer(.002) for t in T if np.hypot(*(t[:, :2].mean(0) - k[:2])) < 30])      # the promenade ends square, Rocha's quay slanting: what stays open between them
    for g in getattr(rest := OUT.intersection(near).difference(floors.quayland()).difference(own), 'geoms', [rest]):
        if g.area > .02: m.flat('floor_road', g.buffer(.12, join_style='mitre'), float(k[2]) - .015, (.42, .42, .42))
def rails(m, fine):
    bed, iron = river.Soup(), river.Soup()
    for i, w in enumerate(floors.RAIL):
        for q in river.lines(LineString(w['p']).intersection(OUT)): P = river.cut(q, 9); river.rails(bed, iron, P, floors.bed, i % 5)
    pour(m, bed, 'floor_track')
    if fine: pour(m, iron, 'steel')
def tram(m):      # rails and their grooves, laid on the drawn ground
    for w in floors.TRAM:
        for q in river.lines(LineString(w['p']).simplify(.03).intersection(OUT.buffer(-.1))):
            for o in (-.45, .45):
                for e, r, dz, c in ((0, .04, .012, (.20, .19, .18)), (.06, .02, .014, (.02, .02, .02))): street.drape(m, 'steel', q.offset_curve(o + e).buffer(r, cap_style='flat'), dz, c)
def slope(m, fine):
    """Paved slope of Cais do Gás down into the water, stone ribs every 9 m, and its two piers."""
    P = np.array([p for p, _ in floors.SLOPE]); F = np.array([f for _, f in floors.SLOPE]); a, b = P[0], P[-1]; d = (b - a)/np.hypot(*(b - a)); o = np.array([d[1], -d[0]]); n = o if o@(F[0] - P[0]) > 0 else -o; full = np.hypot(*(b - a)); S = np.r_[-.15, np.linspace(0, full, 56 if fine else 12), full + .15]      # 15 cm under the cobbles at both ends, 25 cm along the top, else a slit
    Q = np.array([-.25, 0, .5, 3.2, 5.4, 6.8, 8.2, 9.6, 13.7]); top = H(*(a + d*S[:, None] - n*.6).T); top[[0, -1]] -= .02; Z = np.linspace(0, 1, 6)
    fall = np.interp(Q, [0, .5, 3.2, 6.4, 9.6, 13.7], [0, 0, .16, .42, .70, 1.]); G = np.stack([np.stack([np.c_[a + d*S[:, None] + n*q, top + (-10.9 - top)*f - (.04 if q < 0 else 0)] for q, f in zip(Q, fall)], 1)], 0)[0]; x, y = G[..., 0], G[..., 1]; tone = np.array((.74, .72, .66))*(.6 + .6*cloud(x, y, 81))[..., None]; sheet(m, 'floor_bank', G if (d[0]*n[1] - d[1]*n[0]) > 0 else G[:, ::-1], np.clip(tone if (d[0]*n[1] - d[1]*n[0]) > 0 else tone[:, ::-1], 0, 1))
    if fine:
        for s in np.arange(4.5, full, 9.):
            p = a + d*s; t = float(np.interp(s, S, top)); e = [np.r_[p + n*q, t + (-10.9 - t)*f + .1] for q, f in zip(Q[1:], fall[1:])]
            for u, v in zip(e, e[1:]): w = np.r_[d*.19, 0]; m.quad('coping', *([u - w, u + w, v + w, v - w] if (d[0]*n[1] - d[1]*n[0]) > 0 else [u - w, v - w, v + w, u + w]), (.44, .42, .37)); m.quad("coping", u - w - (0, 0, .15), u - w, v - w, v - w - (0, 0, .15), (.4, .37, .32)); m.quad('coping', u + w, u + w - (0, 0, .15), v + w - (0, 0, .15), v + w, (.4, .37, .32))
    foot = [a + n*9.4 + d*1, b + n*9.4 - d*1]; both([a - d*.5 + n*.3, a - d*.5 + n*9.4, foot[1] + d*1.5, b + d*.5 + n*.3], -12, -5)
    for i in (714594684, 430399067): r = Polygon(WAY[i]['p']).buffer(0); m.prism('quaywall' if fine else 'wallplain', r.exterior.coords, -11.5, -7.35, (.62, .56, .46), topmat='coping' if fine else 'coping5', topcol=(.75, .72, .66))
CORNER = floors.CORNER
def edges(m, fine):
    """The bent quay round the restaurant corner."""
    L2 = quay.Line(floors.bent().p + (0, 0, .06)); q = quay.quay(L2, cobble=None) if fine else plain(L2); m.join(q); c = [L2(s, .3)[:2] for s in L2.s]; both(c, -12, -4)
def plain(L2, inner=None):      # the same quay for the far version
    m = Model(); s = np.union1d(quay.steps(0, L2.L, 40), L2.s); p = lambda o, z: L2(s, o, z); low = L2(s, 0.); low[:, 2] = quay.LOW; sheet(m, 'wallplain', np.stack([low, p(0., 0.)], 1), (.36, .32, .26)); strip(m, L2, 'coping5', 0, L2.L, (0, .93), 0, lambda x, y, o: np.full(x.shape + (3,), .85), 40); return m
def straight(m, fine):
    if fine:
        m.join(quay.quay(L)); quay.promenade(m, L, 0, L.L, text_at=8., inner=floors.BAND + .15)
    else:
        m.join(plain(L)); strip(m, L, 'floor_sett', 0, L.L, (.93, 2.25), -.01, lambda x, y, o: np.full(x.shape + (3,), .8), 40); strip(m, L, 'floor_road', 0, L.L, quay.PATH, 0, lambda x, y, o: np.full(x.shape + (3,), .42), 40); strip(m, L, 'floor_gravel', 0, L.L, (quay.PATH[1], floors.BAND + .15), -.01, quay.bare, 14)
    both([L(s, .35)[:2] for s in L.s], -12, -4)
def fences(m):
    s = river.Soup()
    for i in (478296897, 478296898):
        for q in river.lines(LineString(WAY[i]['p']).intersection(OUT.buffer(-.2)).difference(halt.GATE)): P = river.cut(q, 8); river.fence(s, P, H); both(river.cut(q.simplify(.15), 60), -9, -3)
    for q in (((-1600.4, -371.45), (-1610.8, -368.6)), ((-1592.4, -379.05), (-1603.1, -380.4))): P = river.cut(LineString(q), 8); river.fence(s, P, H); both(np.array(q), -9, -3)      # from the platforms' west ends to where Rocha's fence begins
    pour(m, s, 'fence')
def yardwall(m):      # old wall of the station yard from the kiosk to Cais do Gás, and the throat of the tracks, where nobody walks
    P = np.array([*WAY[478296901]['p'], *WAY[636698076]['p'][1:]]); l = LineString(P).intersection(OUT.buffer(-.1))
    for q in river.lines(l):
        c = river.cut(q, 5); z = H(*c.T)
        for a, b, za, zb in zip(c, c[1:], z, z[1:]):
            for p, r, zp, zr, o in ((a, b, za, zb, 1), (b, a, zb, za, 1)):
                d = (r - p)/np.hypot(*(r - p)); n = np.array([d[1], -d[0]])*.12; lo, hi = min(zp, zr) - .5, max(zp, zr) + 2.3; f = kit.Front(m, p + n, r + n); f.face('plaster', shapely.box(0, lo, f.L, hi), 0, builds.tone('plaster', builds.K('#cdc9bd'))); f.box('plain', -.02, f.L + .02, hi, hi + .08, -.24, .04, (.42, .40, .36), ends=False)
                if not m.light: builds.spray(f, max(zp, zr), [], int(abs(p[0]*3 + p[1])), .5)
        both(c, -9, -3)
    both([(-986, -556.5), np.array(l.interpolate(l.length*.62).coords[0])], -9, -3)
def ring_low(p): return float(min(H(*np.array([p.exterior.interpolate(s).coords[0] for s in np.arange(0, p.length, 2.)]).T)))      # a house stands on the lowest ground round it
def tall(i):      # eaves, more or less: height most of the roof reaches
    p = floors.HOUSE[i].buffer(-1)
    if p.is_empty: return None
    g = [(x, y) for x in np.arange(p.bounds[0], p.bounds[2], 1.2) for y in np.arange(p.bounds[1], p.bounds[3], 1.2) if p.contains(Point(x, y))]
    return float(np.percentile(at(scan('top'), *np.array(g).T), 60)) if len(g) > 2 else None
WALL = ['#d9d2c0', '#cfc9bb', '#d6c39a', '#c9ccc9', '#e0dccf', '#c8b79c']; G = lambda i: ring_low(floors.HOUSE[i])
SKIP = (429914778, 1286260824)      # the halt: halt.py; the kiosk: square.py
def hoarding(m):      # board fence round the two building sites (outline.SITES)
    for i in outline.SITES:
        for q in river.lines(LineString(WAY[i]['p']).intersection(OUT.buffer(-.3)).difference(unary_union(list(floors.HOUSE.values())).buffer(.3))):
            c = river.cut(q, 6); z = H(*c.T)
            for a, b, za, zb in zip(c, c[1:], z, z[1:]):
                for p, r, zp, zr in ((a, b, za, zb), (b, a, zb, za)):
                    d = (r - p)/np.hypot(*(r - p)); n = np.array([d[1], -d[0]])*.03; f = kit.Front(m, p + n, r + n); lo, hi = min(zp, zr) - .4, max(zp, zr) + 2.1; f.face('plaster', shapely.box(0, lo, f.L, hi), 0, builds.tone('plaster', builds.K('#b9bdb8')))
                    if not m.light: [f.box('plain', y, y + .06, lo, hi, 0, .05, (.30, .32, .31)) for y in np.arange(0, f.L - .1, 1.5)]; builds.spray(f, max(zp, zr), [], int(abs(p[0]*5 + p[1])), .35)
            both(c, -9, -3)
def houses(m):
    r = np.random.default_rng(4); z = lambda x, y: height(x, y)[0]; done = [*SKIP, *builds.sheds(m, G)]; builds.montemar(m, 714614149, G(714614149)); builds.portugalia(m, 242864980, G(242864980))
    for i in (830436881, 830436880): builds.edp(m, i, float(G(i)), 26.3, r)
    for i, s in builds.BLOCKS.items(): builds.block(m, i, float(G(i)), tall(i), s)
    done += [714614149, 242864980, 830436881, 830436880, *builds.BLOCKS]; S = [river.Soup() for _ in range(4)]
    for i, p in floors.HOUSE.items():
        t = tall(i); g = float(G(i))
        if t is None or t - g < 1.6: continue
        ring(p, g - 1, t)
        if i not in done and t - g > 5.5 and not (p.area > 400 and t - g < 7.5): builds.block(m, i, g, t, dict(wall=builds.K(WALL[i % 6]), storey=3.3, shop=3.5, roof=(.92, .60, .45) if t - g < 14 and p.area < 500 else None))      # any house gets real windows and doors
        elif i not in done: river.house(*S, list(p.exterior.coords), g, t, WALL[i % 6], '#a4704f' if t - g < 9 else '#aaa69c', t - g < 7.5 and p.area > 180)
    for s, k in zip(S, ('wallplain', 'glass', 'plain', 'plain')):
        if s.n: T, C, U = s.get(); m.tris(k, T, C)
    if not m.light:
        builds.terrace(m, (-1048.5, -591.5), (-1019, -622), 1, z, POSTS); builds.terrace(m, (-1108, -578.8), (-1085.6, -580.7), 1, z, POSTS)
def light():
    G_, F, B = Model(), Model(), Model(light=True); ground(G_); halt.floor(G_); rails(G_, False); straight(F, False); edges(F, False); slope(F, False); houses(B); halt.build(B, WALLS, POSTS); F.join(B); return dict(ground=G_, far=F)
def full():
    m = Model(); rails(m, True); m.p.pop('floor_track', None); tram(m); straight(m, True); edges(m, True); slope(m, True); fences(m); yardwall(m); hoarding(m); houses(m); halt.build(m, WALLS, POSTS); street.build(m, POSTS); garden.build(m, both); square.build(m, both, POSTS); things.furnish(m, L, 2, 330); return dict(near=m)
if __name__ == '__main__':
    kit.write('floor.glb', light(), prefix='santos_'); WALLS.clear(); POSTS.clear(); kit.write('near.glb', full(), prefix='santos_'); r2 = lambda w: [round(float(v), 2) for v in w]
    (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=[r2(w) for w in WALLS], posts=[r2(p) for p in POSTS]), separators=(',', ':'))); O = [r2(p) for p in OUT.exterior.coords[:-1]]
    (HERE / 'place.json').write_text(json.dumps(dict(name='Santos', add='addSantos', outline=O, hide=outline.stray(OUT), noCars=[], files=['bandeira/far', 'bandeira/part']), ensure_ascii=False)); print(len(WALLS), 'walls')
