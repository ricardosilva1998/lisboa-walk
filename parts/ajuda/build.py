# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Puts the place together and writes it, without Blender.   sh parts/ajuda/run.sh build.py [look]
above.glb        far version and light palace: palace, tower, houses, coloured ground (near.js leaves that ground out)
floor_light.glb  smooth ground with walls: carries the walking until the real one is there
floor.glb        ground with beds, stairs, walls, hedges, basins, houses. aj_ramp is not drawn: it carries the walking on the stairs
palace.glb       palace and Torre do Galo          figures.glb  statues' pieces in place
walk.json        walls, posts, open borders        trees.json, data/hedges.json, data/cypress.json  places for the kits"""
import json, math, pathlib, subprocess, sys
import land, numpy as np, palace, shapely
from shape import Bag, Face, SIZE, arch, hip
from shapely import LineString, Point, Polygon
from land import HERE, O, W, UV, st
sys.path.insert(0, str(HERE.parent / 'restauradores')); import glb, osm
P_ = HERE.parent; tex = lambda q: str(P_ / f'{q}.webp'); own = lambda q: str(HERE / f'tex/{q}.webp'); LIOZ = dict(c=tex('avenida/tex/marques_lioz_c'), n=tex('avenida/tex/marques_lioz_n'))
LOOKS = dict(aj_stone=dict(**LIOZ, col=(.93, .92, .84), rough=.8), aj_steps=dict(**LIOZ, col=(.86, .85, .78), rough=.8), aj_ramp=dict(col=(.8, .8, .75)), aj_rust=dict(c=tex('restauradores/tex/block_c'), n=tex('restauradores/tex/block_n'), col=(.95, .93, .86), rough=.85), aj_white=dict(col=(.80, .79, .75), rough=.7), aj_tile=dict(c=own('tile'), rough=.85), aj_grey=dict(col=(.23, .23, .22), rough=.8), aj_iron=dict(col=(.05, .05, .05), rough=.5), aj_dark=dict(col=(.018, .018, .02), rough=.9),
    ajuda_palace_glass=dict(c=own('window'), rough=.3), ajuda_west_glass=dict(col=(.10, .17, .22), rough=.12), aj_galo=dict(**LIOZ, col=(.86, .77, .64), rough=.9), aj_bronze=dict(col=(.13, .16, .11), rough=.5, metal=.5), aj_copper=dict(col=(.15, .28, .22), rough=.6), aj_rust_iron=dict(col=(.16, .08, .05), rough=.8),
    aj_floor_gravel=dict(c=tex('castle/tex/gravel'), n=tex('castle/tex/gravel_n'), col=(1., .9, .84), rough=.95), aj_grass=dict(c=own('grass'), rough=.95), aj_hedge=dict(c=own('hedge'), rough=.95), aj_soil=dict(c=tex('castle/tex/gravel'), n=tex('castle/tex/gravel_n'), col=(.72, .6, .5), rough=1.), aj_water=dict(col=(.05, .09, .08), rough=.06), aj_calcada=dict(c=tex('ground/tex/pale_c'), n=tex('ground/tex/pale_n'), rough=.85), aj_sett=dict(c=tex('ground/tex/worn_c'), n=tex('ground/tex/worn_n'), rough=.85),
    aj_asphalt=dict(c=tex('chiado/tex/asphalt_color'), n=tex('chiado/tex/asphalt_normal'), rough=.95), aj_flag=dict(c=tex('restauradores/tex/block_c'), n=tex('restauradores/tex/block_n'), rough=.6), aj_court=dict(c=tex('ground/tex/basalt_b'), n=tex('ground/tex/basalt_n'), rough=.85), aj_wall=dict(c=tex('buildings/tex/plaster_c'), n=tex('buildings/tex/plaster_n'), rough=.9), aj_front=dict(c=own('front'), rough=.8), aj_plain=dict(rough=.9), aj_figure=dict(rough=.75), aj_crest=dict(c=tex('statues/tex/crest_ajuda'), n=tex('statues/tex/crest_ajuda_n'), r=tex('statues/tex/crest_ajuda_orm')))
NAME = dict(aj_field='aj_calcada', aj_road='aj_asphalt', aj_park='aj_asphalt', aj_earth='aj_floor_gravel'); WALK = ('aj_stone', 'aj_court', 'aj_flag', 'aj_asphalt', 'aj_sett', 'aj_calcada', 'aj_floor_gravel', 'aj_grass', 'aj_soil')
G = lambda x, y: float(land.z(np.array([x]), np.array([y]))[0]); r2 = lambda *q: [round(float(a), 2) for a in q]
OUT = {'walls': [], 'posts': []}; both = lambda a, b, z0, z1: OUT['walls'].extend([r2(*a, *b, z0, z1), r2(*b, *a, z0, z1)])
# --- ground -------------------------------------------------------------------------------------------------------------------
def ground(bag, fine):
    P, k, Z, D = land.net(fine); mats = [NAME.get(z[2], z[2]) for z in Z]
    for m in sorted(set(mats)): t = np.isin(k, [i for i, q in enumerate(mats) if q == m and not (fine and Z[i][0] == 'stairs')]); bag.tri(m, P[t])
    if fine: bag.tri('aj_ramp', P[np.isin(k, [i for i, z in enumerate(Z) if z[0] == 'stairs'])])
    for ax, ay, bx, by, ha, hb, la, lb, j in D:      # upright where two levels meet
        high = (ha - la + hb - lb) / 2 > .25; bag.quad('aj_wall' if high else 'aj_steps', (ax, ay, la - (.1 if high else 0)), (bx, by, lb - (.1 if high else 0)), (bx, by, hb), (ax, ay, ha), (.93, .9, .82) if high else (.8, .8, .78))
    return P, k, Z, D
def shear(bag, make, a, b, za, zb):      # a piece made level between a and b, set on a slope
    q = Bag(False); f = Face(q, a, b); make(q, f)
    for m, l in q.d.items():
        for P, N, C, uv in l: P = P.copy(); P[..., 2] += za + (zb - za) * np.clip((P[..., :2] - f.a) @ f.d / f.L, 0, 1); bag.tri(m, P, None, C, uv)
BALUSTER = {633011717, 633011713, 633011715, 633011712}
def walls(bag, fine):
    for i, (g, up) in land.WALLS.items():
        for l in getattr(g, 'geoms', [g]):
            c = shapely.get_coordinates(shapely.segmentize(l.simplify(.15), 4. if fine else 8.)); tint = (.93, .9, .82) if i not in land.DAMAS else (.86, .62, .52)
            for a, b in zip(c, c[1:]):
                d = (b - a) / (np.hypot(*(b - a)) + 1e-9); n = np.array([-d[1], d[0]]) * .06; h = [[land.z(*(np.array([[q]]) for q in p + s * n), *(np.array([[q]]) for q in p + s * 40 * n))[0, 0] for s in (1, -1)] for p in (a + d * .02, b - d * .02)]; za, zb = (min(h[0]) if a[1] > 927 else max(h[0]), min(h[1]) if b[1] > 927 else max(h[1])) if i == 'calcada' else (max(h[0]), max(h[1])); lo = min(min(h[0]), min(h[1])); both(a, b, lo - 1., max(za, zb) + max(up, 1.))
                def make(q, f):
                    if fine and i in BALUSTER: f.block('aj_stone', 0, f.L, -.26, .26, -.14, .02, back=True); palace.rail(f, 0., 0, f.L, [0, f.L], .18, 1.05, .30, True); return
                    if not fine: [e.wall('aj_wall', -(max(za, zb) - lo) - .3, up, (), .2, tint=tint) for e in (f, Face(q, b, a))]; q.quad('aj_wall', f.at(0, .2, up), f.at(f.L, .2, up), f.at(f.L, -.2, up), f.at(0, -.2, up), tint); return
                    [e.block('aj_wall', 0, e.L, 0, .2, -(max(za, zb) - lo) - .3, up, tint, under=False) for e in (f, Face(q, b, a))]
                np.hypot(*(b - a)) > .05 and shear(bag, make, a, b, za, zb)
def steps(bag, a, b, za, zb, w, foot=.3):      # drawn steps; one walks on the ramp under them
    a, b = np.array(a, float), np.array(b, float)
    if za > zb: a, b, za, zb = b, a, zb, za
    d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]) * w / 2; l = np.hypot(*(b - a)); k = max(1, round((zb - za) / .16)); f = Face(bag, a + n, a - n)
    for i in range(k): f.block('aj_steps', 0, f.L, -l, -l * i / k, za - foot, za + (zb - za) * (i + 1) / k, under=False, back=i == k - 1)
def stairs(bag):
    for a, b, za, zb, w in (f[2] for f in land.FLIGHTS.values()): steps(bag, a, b, za, zb, w)
    for (u0, z0), (u1, z1) in zip(land.MU, land.MU[1:]):
        v = [float(np.interp(u, *land._w.T)) - .25 for u in (u0, u1)]; m = (112.66 + min(v)) / 2 + .1; w = min(v) - 112.66 + .3; a, b = W(u0, m), W(u1, m)
        if z1 - z0 > .5: steps(bag, a, b, z0, z1, w)
        else: f = Face(bag, W(u0, min(v) + .2), W(u0, 112.66)); f.block('aj_steps', 0, f.L, -(u1 - u0), 0, z0 - .3, z1, under=False)
    L, H = land.LOW, land.HIGH; h = (H - L) / 3; steps(bag, st(0, -6.64), st(0, -3), L, L + h, 4.1)
    def slab(s0, s1, t0, t1, z): f = Face(bag, st(s0, t0), st(s1, t0)); f.block('aj_steps', 0, f.L, -(t1 - t0), 0, L - .3, z, under=False, back=True)
    slab(-1.95, 1.95, -3, 0, L + h); slab(-1.95, 1.95, 0, 2.95, H)
    for s in (-1, 1): steps(bag, st(s * 1.95, -1.5), st(s * 5.85, -1.5), L + h, L + 2 * h, 3., h + .3); steps(bag, st(s * 5.85, 1.475), st(s * 1.95, 1.475), L + 2 * h, H, 2.95, 2 * h + .3); slab(*sorted((s * 5.85, s * 8.7)), -3, 2.95, L + 2 * h)
def garden_stair(bag):      # front of the great stair (photo 43): pale stone face with two doors, niche in the middle, balustrades on every open side
    L, H = land.LOW, land.HIGH; h = (H - L) / 3; T_ = (1., .97, .9)
    def rail(a, b, za, zb, ends=None):
        def make(q, f): palace.rail(f, 0., 0, f.L, [0, f.L] if ends is None else ends, .12, 1.0, .34, True)
        p, q = np.array(st(*a)), np.array(st(*b)); shear(bag, make, p, q, za, zb); d = (q - p) / np.hypot(*(q - p)); i = np.array([-d[1], d[0]]) * .2; both(p + i, q + i, min(za, zb) - .5, max(za, zb) + 1.5)      # one stops before the rail, not on it
    for k in (-1, 1):
        o = (lambda p, q: (p, q)) if k > 0 else (lambda p, q: (q, p)); z = lambda p, q: (p, q) if k > 0 else (q, p)
        a, b = o((k * 1.95, -3.05), (k * 5.85, -3.05)); za, zb = z(L + h, L + 2 * h); f = Face(bag, st(*a), st(*b)); bag.quad('aj_stone', f.at(0, 0, L - .3), f.at(f.L, 0, L - .3), f.at(f.L, 0, zb), f.at(0, 0, za), T_); rail(a, b, za, zb)
        a, b = o((k * 5.85, -3.05), (k * 8.7, -3.05)); f = Face(bag, st(*a), st(*b)); f.wall('aj_stone', L - .3, L + 2 * h, [arch(f.L / 2, 1.15, L - .02, L + 1.75, 10)], tint=T_, deep=.3); f.wall('aj_soil', L - .3, L + 2.5, (), -.28, f.L / 2 - .7, f.L / 2 + .7); f.block('aj_stone', 0, f.L, 0, .1, L - .3, L + .35, T_); rail(a, b, L + 2 * h, L + 2 * h)
        a, b = o((k * 8.72, -3.), (k * 8.72, 2.7)); f = Face(bag, st(*a), st(*b)); f.wall('aj_stone', L - .3, L + 2 * h, tint=T_, deep=0); rail(a, b, L + 2 * h, L + 2 * h)
        a, b = o((k * 1.95, -.03), (k * 5.85, -.03)); f = Face(bag, st(*a), st(*b)); za, zb = z(H, L + 2 * h); bag.quad('aj_stone', f.at(0, 0, L + h), f.at(f.L, 0, L + h), f.at(f.L, 0, zb), f.at(0, 0, za), T_); rail(a, b, za, zb)
    f = Face(bag, st(-1.95, -.03), st(1.95, -.03)); f.wall('aj_stone', L + h, H, [arch(f.L / 2, 1.5, L + h + .55, L + h + 2., 12)], tint=T_, deep=.6); f.wall('aj_stone', L + h, H, (), -.58, f.L / 2 - .9, f.L / 2 + .9, tint=(.8, .78, .7)); f.block('aj_stone', 0, f.L, 0, .12, H - .25, H, T_); rail((-1.95, -.03), (1.95, -.03), H, H)
# --- houses, garden, statue ------------------------------------------------------------------------------------------------------
TINT = [(1, .98, .92), (.98, .90, .74), (.95, .95, .95), (.93, .78, .68), (1, .95, .84)]
def houses(bag, solid=True):
    for i, (k, (t, p)) in enumerate(sorted(land.HOUSES.items())):
        r = shapely.get_coordinates(shapely.geometry.polygon.orient(p.simplify(.2), 1.).exterior)[:-1]; yy, xx = np.mgrid[land.Y0:land.Y1 + 1, land.X0:land.X1 + 1]; q = shapely.contains_xy(p, xx, yy); z = land.z(r[:, 0], r[:, 1]); base = z.min() - .5; top = np.nanpercentile(land.TOP[q], 60) if q.any() else z.max() + 3; h = top - z.max()
        if h < 1.5: h = 3.
        floors = max(1, round((h - .6) / 3.3)); eave = z.max() + (h - .4 if h < 3.6 else floors * 3.3 + .3); tint = TINT[i % 5]
        for a, b in zip(r, np.roll(r, -1, 0)):
            f = Face(bag, a, b); n = int(f.L // 3.0)
            if h < 3 or p.area < 30 or n < 1: f.wall('aj_wall', base, eave, tint=tint); continue
            f.wall('aj_wall', base, z.max(), tint=tint)
            for e in range(floors): s = z.max() + e * 3.3; f.pic('aj_front', 0, f.L, s, s + 3.3 if e < floors - 1 else eave, (0, 16.15 * 60 / 2048, n, 19.6 * 60 / 2048), 0, tint)
        hip(bag, 'aj_tile', list(map(tuple, r)), [], eave, .4, 2.2, 8.)
def king():
    x, y = land.RING; return x, y, G(x, y)
def statue(bag, n=24):
    x, y, z = king(); R = [4.9, 4.5, 3.7, 3.35, 3.0, 2.7]; prof = [(R[0], -.3)]
    for i, r in enumerate(R): prof += [(r, .16 * i), (r, .16 * (i + 1))] if i else [(r, .16)]
    bag.lathe('aj_steps', prof + [(0, .96)], (x, y, z), n, soft=False); t = math.atan2(land.B_, land.A_) - math.pi / 2; c, s = math.cos(t), math.sin(t)
    for a, z0, z1 in ((1.25, .96, 1.3), (1.12, 1.3, 1.62), (.92, 1.62, 4.2), (1.0, 4.2, 4.35), (1.12, 4.35, 4.6), (.9, 4.6, 4.86)): q = [(x + c * u - s * v, y + s * u + c * v) for u, v in ((-a, -a), (a, -a), (a, a), (-a, a))]; [bag.quad('aj_stone', (*q[i], z + z0), (*q[(i + 1) % 4], z + z0), (*q[(i + 1) % 4], z + z1), (*q[i], z + z1)) for i in range(4)]; bag.quad('aj_stone', *[(*e, z + z1) for e in q]); bag.quad('aj_stone', *[(*e, z + z0) for e in q[::-1]])
def extrude(bag, mat, p, h, down=.15, tint=(1, 1, 1), z=None, top=None):
    p = shapely.geometry.polygon.orient(p, 1.); f = (lambda x, y: np.full(len(x), z)) if z is not None else (lambda x, y: land.z(np.asarray(x), np.asarray(y)))
    for r in (p.exterior, *p.interiors): c = shapely.get_coordinates(r); q = f(*c.T); [bag.quad(mat, (*a, za - down), (*b, zb - down), (*b, zb + h), (*a, za + h), tint) for a, b, za, zb in zip(c, c[1:], q, q[1:])]
    bag.poly(top or mat, shapely.get_coordinates(p.exterior), [shapely.get_coordinates(r) for r in p.interiors], lambda v: np.c_[v, f(*v.T) + h], tint)
def inset(c, d):      # closed ring, its corners moved d to the left along their bisector
    c = c[:-1]; a, b = c - np.roll(c, 1, 0), np.roll(c, -1, 0) - c; a, b = (np.stack([-q[:, 1], q[:, 0]], 1) / (np.hypot(*q.T)[:, None] + 1e-9) for q in (a, b)); n = c + (a + b) * d / np.maximum(1 + (a * b).sum(1), .5)[:, None]; return np.r_[n, n[:1]]
def clipped(bag, p, h, r=.07):      # a clipped hedge: upright sides, rounded shoulder
    p = shapely.geometry.polygon.orient(p, 1.); f = lambda c: land.z(*c.T); tops = []
    for q in (p.exterior, *p.interiors):
        c = shapely.get_coordinates(q); i = inset(c, r); zc = f(c); tops.append(i)
        for a, b, u, v, za, zb in zip(c, c[1:], i, i[1:], zc, zc[1:]): bag.quad('aj_hedge', (*a, za - .15), (*b, zb - .15), (*b, zb + h - r), (*a, za + h - r), (.8, .8, .8)); bag.quad('aj_hedge', (*a, za + h - r), (*b, zb + h - r), (*v, zb + h), (*u, za + h))
    top = Polygon(tops[0], tops[1:])
    if not top.is_valid: raise ValueError('hedge too narrow')
    bag.poly('aj_hedge', tops[0], tops[1:], lambda v: np.c_[v, f(np.asarray(v)) + h])
def ball(bag, p):
    c = p.centroid; r = math.sqrt(p.area / math.pi); z = G(c.x, c.y); k = r * 1.04; m = .3 + k * .8; a = np.linspace(-.93, math.pi / 2, 9)
    bag.lathe('aj_hedge', [(r * 1.02, -.15), (r * 1.06, .3), (r * .9, .42), (r * .5, .46)], (c.x, c.y, z), 16, tint=(.8, .8, .8)); bag.lathe('aj_hedge', [(k * math.cos(q), m + k * math.sin(q)) for q in a], (c.x, c.y, z), 16)
def hedges(bag, h=.6):
    out = []; plain = balls = 0
    for p in shapely.get_parts(shapely.segmentize(land.hedges(), 5.)):
        try:
            if 4 * math.pi * p.area / p.length ** 2 > .88 and p.area < 9: ball(bag, p); balls += 1      # the map's small round ones are clipped balls (photos 43, 48)
            else: clipped(bag, p, h)
        except ValueError: plain += 1; extrude(bag, 'aj_hedge', p, h)
        out.append([[r2(*q) for q in r.coords] for r in (p.exterior, *p.interiors)]); [OUT['walls'].append(r2(*a, *b, min(z) - 1., max(z) + .9)) for r in map(shapely.get_coordinates, (lambda o: (o.exterior, *o.interiors))(shapely.geometry.polygon.orient(p, 1.).simplify(.1))) for a, b in zip(r[1:], r) for z in [land.z(np.array([a[0], b[0]]), np.array([a[1], b[1]]))]]
    print(len(out), 'hedges,', balls, 'balls,', plain, 'too narrow for a rounded shoulder'); return out
def basins(bag, figures=None):
    """Round pools with a stone rim; the Fonte das Quarenta Bicas gets three tiers with the statues' animals."""
    w = [g for n, g, m, up in land.beds() if n == 'water'][0]
    for p in shapely.get_parts(w):
        if p.area < 1.2: continue
        p = p.simplify(.05); z = float(land.z(*shapely.get_coordinates(p.exterior).T).mean()); big = p.area > 90; rim = p.buffer(.32, join_style='mitre').difference(p); h = .62 if big else .42
        for q in shapely.get_parts(rim): extrude(bag, 'aj_steps', q, h, .6, z=z)
        bag.poly('aj_water', shapely.get_coordinates(p.exterior), (), lambda v: np.c_[v, np.full(len(v), z + h - .14)]); e = shapely.get_coordinates(shapely.geometry.polygon.orient(p.buffer(.32, join_style='mitre'), 1.).exterior); [OUT['walls'].append(r2(*b, *a, z - 1, z + h + .3)) for a, b in zip(e, e[1:])]
        if not big: continue
        c = p.centroid
        for i, (d, t, kinds) in enumerate(((2.2, 1.2, ('coil', 'fish', 'duck', 'fish')), (3.8, 1.9, ('knot', 'fish')), (5.2, 2.7, ('seahorse',)))):
            for q in shapely.get_parts(p.buffer(-d, join_style='round').simplify(.05)):
                if q.area < .8: continue
                extrude(bag, 'aj_steps', q, t, t + .3, z=z); r = q.buffer(-.45 if i < 2 else -.2)
                if figures is None or r.is_empty: continue
                r = max(shapely.get_parts(r), key=lambda o: o.area).exterior; n = max(1, int(r.length / (1.9 if i < 2 else 1.5)))
                for j in range(n): a = r.interpolate((j + .5) / n, normalized=True); figures(f"ajuda_{kinds[j % len(kinds)]}", (a.x, a.y, z + t), math.atan2(a.y - c.y, a.x - c.x), .62)
# --- the statues' pieces -----------------------------------------------------------------------------------------------------------
def figures():
    items = []
    def put(name, at, turn, k=1., tint=1.):
        d = np.load(P_ / f'statues/cache/{name}.npz'); f = d['f']; c, s = math.cos(turn), math.sin(turn); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); v = d['v'] @ R.T * k + at; crest = 'uv' in d; q = v[f]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); vn = np.zeros_like(v)
        [np.add.at(vn, f[:, i], n) for i in range(3)]; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; N = (d['n'] @ R.T)[f] if 'n' in d else vn[f]; items.append(dict(name='crest' if crest else 'figure', mat='aj_crest' if crest else 'aj_figure', P=q, N=N, uv=d['uv'] if crest else np.zeros((len(f), 3, 2)), tint=None if crest else d['col'][f] * tint))
    return items, put
def join(items):
    out = {}
    for i in items: out.setdefault(i['mat'], []).append(i)
    return [dict(name=l[0]['name'], mat=m, **{k: np.concatenate([q[k] for q in l]) for k in ('P', 'N', 'uv')}, tint=None if l[0]['tint'] is None else np.concatenate([q['tint'] for q in l])) for m, l in out.items()]
EAST = math.atan2(-land.A_, land.B_)      # the direction the palace's front looks to
def placed():
    items, put = figures(); x, y, z = king(); put('king_ajuda', (x, y, z + 4.86), EAST); F = palace.F
    for n in ('ajuda_pediment_left', 'ajuda_pediment_right'): put(n, (*W(land.UC, .45), F + 24.), EAST)
    put('ajuda_arms', (*W(land.UC, .45), F + 26.7), EAST)
    for u0, u1, v0, v1 in ((0, 17.7, 0, 16.7), (111, 128.1, 0, 17.5)):      # four on each side of a tower
        for i in range(4):
            for j in range(4):
                if i in (0, 3) or j in (0, 3): u, v = u0 + (u1 - u0) * i / 3, v0 + (v1 - v0) * j / 3; du, dv = (i == 3) - (i == 0), (j == 3) - (j == 0); a, b = W(du, dv); a, b = a - land.OX, b - land.OY; put('ajuda_trophy_corner' if du and dv else 'ajuda_trophy_side', (*W(u, v), F + 30.75), math.atan2(b, a))
    return items, put
# --- trees --------------------------------------------------------------------------------------------------------------------------
KIND = (('Phoenix', 'washingtonia'), ('Washingtonia', 'washingtonia'), ('Olea', 'olive'), ('Pinus', 'pine'), ('Jacaranda', 'jacaranda'), ('Tipuana', 'tipuana'), ('Platanus', 'plane'), ('Ficus', 'plane'), ('Populus', 'poplar'), ('Celtis', 'nettle'), ('Araucaria', 'pine')); HIGH = dict(nettle=9.12, plane=16.2, jacaranda=9.63, tipuana=11.5, olive=5.55, pine=13.4, poplar=8.5, young=6.28, washingtonia=11.)
def trees():
    from scipy import ndimage
    C = [(*land.P[i], land.nodes[i]['tags'].get('species') or land.nodes[i]['tags'].get('genus') or '') for i in land.nodes if i in land.P and land.nodes[i].get('tags', {}).get('natural') == 'tree'] + [(*osm.xy(t['geometry']['y'], t['geometry']['x']), t['attributes'].get('ESPECIE_VA') or '') for t in osm.city('trees')]
    D = np.nan_to_num(land.TOP - land.G); peak = (D == ndimage.maximum_filter(D, 7)) & (D > 4.5); yy, xx = np.nonzero(peak); C += [(x + land.X0, y + land.Y0, '') for x, y in zip(xx, yy)]
    roads = shapely.unary_union([g for n, g, m, up in land.zones(False) if n in ('road', 'sett')]); no = shapely.unary_union([land.BUILT.buffer(1.6), land.STAIRS.buffer(.8), roads.buffer(-.2), Point(land.RING).buffer(6), *(g.buffer(.5) for g, _ in land.WALLS.values()), *[Point(*c).buffer(2.5) for c in CYPRESS]]); shapely.prepare(no); hedge = land.hedges(); w = [g for n, g, m, up in land.beds() if n == 'water'][0].buffer(.6); out, last = {}, []; rnd = np.random.default_rng(4)
    for x, y, s in C:
        if not O.buffer(-.8).contains(Point(x, y)) or no.contains(Point(x, y)) or w.contains(Point(x, y)): continue
        j, i = round(y - land.Y0), round(x - land.X0); h = float(D[max(j - 2, 0):j + 3, max(i - 2, 0):i + 3].max()); near = 2.5 if s else 5.
        if h < 2.5 or any(math.hypot(x - a, y - b) < near for a, b in last): continue
        h = min(h, 26.); kind = next((k for q, k in KIND if q in s), None) or ('pine' if h > 18 and rnd.random() < .5 else 'plane' if h > 13 else 'nettle' if h > 6 else 'olive'); last.append((x, y)); z = G(x, y); out.setdefault(kind, []).append([*r2(x, y, z - .05), int(rnd.integers(0, 360)), round(h / HIGH[kind], 2), round(h, 1)]); OUT['posts'].append(r2(x, y, .3 if h > 9 else .2, z - 1, z + 4))
    return out
CYPRESS = [(-4999, 903), (-4992, 925), (-4971, 918), (-4978, 895)]      # laser peaks 11.7 m on both sides of the axis, photos 18 and 259
def cypress(bag):
    out = []
    for x, y in CYPRESS: j, i = y - land.Y0, x - land.X0; h = float(np.nanmax((land.TOP - land.G)[j - 1:j + 2, i - 1:i + 2])); z = G(x, y); out.append(r2(x, y, z, h)); bag.lathe('aj_hedge', [(.12, -.1), (.13, .5), (.75, .9), (.95, h * .25), (.8, h * .6), (.4, h * .88), (0, h)], (x, y, z), 10, tint=(.5, .6, .55)); OUT['posts'].append(r2(x, y, .5, z - 1, z + 4))
    return out
# --- what stops a walker ---------------------------------------------------------------------------------------------------------------
def stops(D):
    for ax, ay, bx, by, ha, hb, la, lb, j in D:
        if (ha - la + hb - lb) / 2 > .3 or max(ha - la, hb - lb) > .28: both((ax, ay), (bx, by), min(la, lb) - 1., max(ha, hb) + 1.)
    OUT['walls'].append((-5146.05, 1043.94, -5146.4, 1045.4, 85., 97.))      # end of a garden wall at the border: the city's ground lies .9 m lower for its last metre
    free = land.OPENS.buffer(.3)
    for p in shapely.get_parts(land.FLOOR):
        for r in (lambda o: (o.exterior, *o.interiors))(shapely.geometry.polygon.orient(p, 1.)):
            c = shapely.get_coordinates(shapely.segmentize(r.simplify(.05), 6.)); m = (c[1:] + c[:-1]) / 2; z = land.raw(*m.T); [OUT['walls'].append(r2(*a, *b, h - 6, h + 12)) for a, b, q, h in zip(c, c[1:], m, z) if not free.contains(Point(q))]
    for u in (land.UC - 3.1, land.UC + 3.1, land.UC - 9.1, land.UC + 9.1, land.UC - 10.7, land.UC + 10.7): x, y = W(u, .3); OUT['posts'].append(r2(x, y, .75, 77, 90))
    x, y, z = king(); OUT['posts'].append(r2(x, y, 4.95, z - 1, z + 6))
COL = dict(aj_calcada=(.62, .60, .55), aj_asphalt=(.11, .11, .11), aj_sett=(.30, .28, .25), aj_floor_gravel=(.60, .47, .33), aj_grass=(.12, .15, .045), aj_soil=(.16, .11, .07), aj_stone=(.66, .65, .56), aj_steps=(.62, .60, .53), aj_rust=(.58, .56, .48), aj_flag=(.55, .53, .47), aj_court=(.12, .12, .11), aj_wall=(.62, .58, .48), aj_white=(.80, .79, .75), aj_tile=(.30, .10, .065), aj_grey=(.23, .23, .22), ajuda_west_glass=(.10, .17, .22), aj_galo=(.62, .54, .42), aj_dark=(.02, .02, .02), aj_bronze=(.13, .16, .11), aj_copper=(.15, .28, .22), aj_rust_iron=(.16, .08, .05), aj_iron=(.05, .05, .05), aj_hedge=(.10, .14, .03))
def paint(items, name):      # everything without a picture into one coloured material
    q = [dict(i, name=name, mat='aj_plain', tint=np.broadcast_to(COL[i['mat']], i['P'].shape) * (1 if i['tint'] is None else i['tint'])) for i in items if i['mat'] in COL]; return join(q) + [dict(i, name='front') for i in items if i['mat'] == 'aj_front']
def far():
    """Two materials: the drawn front, and one plain material with colours."""
    p = palace.plain(); w = p.d.pop('ajuda_palace_glass'); p.d.setdefault('aj_front', []).extend((P, N, C, np.stack([(1.2 + uv[..., 0] * 3 % 1 * 2.05) / 4.45, (10.4 + uv[..., 1] * 4.2) * 60 / 2048], -1)) for P, N, C, uv in w); palace.galo(p, False); h = Bag(False); houses(h); statue(h, 10); cypress(h)
    for u0, u1, v0, v1 in ((0, 17.7, 0, 16.7), (111, 128.1, 0, 17.5)): [h.lathe('aj_stone', [(.55, 0), (.6, .9), (.35, 1.7), (.3, 2.5), (0, 2.8)], (*W(u0 + (u1 - u0) * i / 3, v0 + (v1 - v0) * j / 3), palace.F + 30.75), 5) for i in range(4) for j in range(4) if i in (0, 3) or j in (0, 3)]
    a = p.items('p') + h.items('h'); fronts = [i for i in a if i['mat'] == 'aj_front']; f = join([dict(i, name='front', tint=np.ones_like(i['P']) if i['tint'] is None else i['tint']) for i in fronts]); figs, put = figures(); F = palace.F; x, y, z = king(); put('king_ajuda_far', (x, y, z + 4.86), EAST)
    for n in ('ajuda_pediment_left_far', 'ajuda_pediment_right_far'): put(n, (*W(land.UC, .5), F + 24.), EAST)
    g = Bag(False); ground(g, False); walls(g, False); body = join([*[dict(i, name='body', mat='aj_plain', tint=np.broadcast_to(COL[i['mat']], i['P'].shape) * (1 if i['tint'] is None else i['tint'])) for i in a if i['mat'] in COL], *[dict(i, name='body', mat='aj_plain') for i in figs]]); fl = join([dict(i, name='ground', mat='aj_plain', tint=np.broadcast_to(COL[i['mat']], i['P'].shape) * (1 if i['tint'] is None else i['tint'])) for i in g.items('g') if i['mat'] in COL])
    return f + body + fl
def main():
    assert set(COL) >= {m for m in LOOKS if m in WALK}; f = far(); glb.save(HERE / 'above.glb', f, LOOKS); OUT['walls'].clear(); OUT['posts'].clear()
    l = Bag(False); ground(l, False); walls(l, False); glb.save(HERE / 'floor_light.glb', l.items('light'), {m: {k: v for k, v in q.items() if k != 'n'} for m, q in LOOKS.items()})      # no bumps: it only stands while the real floor loads
    OUT['walls'].clear()
    figs, put = placed(); g = Bag(False); P, k, Z, D = ground(g, True); walls(g, True); stairs(g); garden_stair(g); houses(g); statue(g); h = hedges(g); basins(g, put); c = cypress(Bag(False)); stops(D); t = trees(); glb.save(HERE / 'floor.glb', g.items('floor'), LOOKS)
    p = palace.detail(); palace.galo(p); glb.save(HERE / 'palace.glb', p.items('palace'), LOOKS); glb.save(HERE / 'figures.glb', join(figs), LOOKS)
    (HERE / 'walk.json').write_text(json.dumps(dict(**OUT, open=[r2(*a, *b) for a, b in land.OPEN]), separators=(',', ':'))); (HERE / 'trees.json').write_text(json.dumps(t, separators=(',', ':'))); (HERE / 'data/cypress.json').write_text(json.dumps(dict(note='x, y, z of the foot, height; from the laser', places=c))); (HERE / 'data/hedges.json').write_text(json.dumps(dict(note='clipped box, 0.6 m high: outlines in our metres, first ring outside, others holes', outlines=h), separators=(',', ':')))
    print(len(OUT['walls']), 'walls', len(OUT['posts']), 'posts;', {a: len(b) for a, b in t.items()}, 'trees;', len(h), 'hedges'); subprocess.run(['node', str(HERE / 'pack.mjs'), 'above', 'floor_light', 'floor', 'palace', 'figures'], check=True, cwd=HERE.parent.parent); return f, l, g, p, figs
if __name__ == '__main__':
    f, l, g, p, figs = main()
    if 'look' in sys.argv:
        import pickle; pickle.dump(dict(far=f, light=l.items('l'), near=[i for i in g.items('floor') if i['mat'] != 'aj_ramp'] + p.items('p') + figs), open(HERE / 'cache/built.pkl', 'wb'))
