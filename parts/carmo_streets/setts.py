# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The carriageway and the kerb slabs of floor.glb (after FIXES.md point 3 and REVIEW1 7, 19): setts that differ in size and colour, wheel tracks, dirt and small stones along the kerb, repaired patches. After ground.py:
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/carmo_streets/setts.py      -> tex/sett2_*.webp, tex/kerbdirt.webp, cache/sett_next.npz (then build.py)
Photos: 118, 119 and 149 for the dark blue-grey with paler worn heads, 44 for size and rows across the street. Tracks and patches are invented."""
import math, pathlib, sys
import numpy as np, shapely
from PIL import Image
from scipy.ndimage import gaussian_filter
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); OUT = HERE / 'tex'
SIZE, N = 5.6, 2048      # metres and pixels of the picture, both ways; it closes at the edges

def blur(a, s): return gaussian_filter(a, s, mode='wrap')
def cloud(seed, s): v = blur(np.random.default_rng(seed).normal(size=(N, N)), s); return (v / v.std()).astype('f4')
def picture():
    r = np.random.default_rng(21); px = N / SIZE; X, Y = np.meshgrid(np.arange(N, dtype='f4'), np.arange(N, dtype='f4')); X, Y = X + 2.0 * cloud(1, 22) + .8 * cloud(2, 5), Y + 2.4 * cloud(3, 30) + .8 * cloud(4, 5)      # no edge is straight
    rows = r.uniform(.086, .128, 200); rows = rows[:np.searchsorted(np.cumsum(rows), SIZE)]; edge = np.r_[0, np.cumsum(rows / rows.sum() * N)]; k = np.searchsorted(edge, Y % N, side='right') - 1; k = np.clip(k, 0, len(rows) - 1)
    d, ident, tx, ty = np.zeros((N, N), 'f4'), np.zeros((N, N), 'i4'), np.zeros((N, N), 'f4'), np.zeros((N, N), 'f4'); count = 0
    for i in range(len(rows)):
        w = r.uniform(.085, .165, 90); w = w[:np.searchsorted(np.cumsum(w), SIZE)]; e = np.r_[0, np.cumsum(w / w.sum() * N)]; m = k == i; x = (X[m] + r.uniform(0, N)) % N; j = np.clip(np.searchsorted(e, x, side='right') - 1, 0, len(w) - 1); c, hx = (e[j] + e[j + 1]) / 2, (e[j + 1] - e[j]) / 2; y = (Y[m] % N) - (edge[i] + edge[i + 1]) / 2; hy = (edge[i + 1] - edge[i]) / 2
        gap, turn, cr = r.uniform(1.3, 3.0, len(w))[j], r.normal(0, .035, len(w))[j], r.uniform(3, 9, len(w))[j]; u, v = x - c, y; u, v = u - v * turn, v + u * turn; a, b = np.abs(u) - (hx - gap - cr), np.abs(v) - (hy - gap - cr); d[m] = cr - np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - np.minimum(np.maximum(a, b), 0); ident[m] = count + j; tx[m], ty[m] = u / hx, v / hy; count += len(w)      # d: pixels inside the stone's edge
    of = lambda *a, **q: r.normal(*a, size=count, **q)[ident].astype('f4'); top = np.clip(d / 3.2, 0, 1) ** .7; joint = 1 - np.clip((d + .8) / 2.2, 0, 1); grain, pores = cloud(5, .8), cloud(6, 2.2)
    kind = r.random(count); tint = np.ones((count, 3)) * (.170, .163, .158); tint[kind < .30] = (.138, .133, .132); tint[kind > .72] = (.188, .173, .152); tint[kind > .90] = (.215, .192, .155); tint[kind > .988] = (.27, .255, .23)      # basalt in three greys, some brownish, now and then a paler stone
    tint = tint * np.exp(r.normal(0, .13, (count, 1))) * np.exp(r.normal(0, .02, (count, 3))); c = tint[ident]; worn = np.clip(1 - np.hypot(tx, ty), 0, 1)
    c = c * (1 + .16 * worn + .07 * grain + .07 * pores - .22 * (1 - top))[..., None]; soil = np.array((.165, .150, .128)) * (1 + .22 * grain + .25 * cloud(7, 6))[..., None]; pale = np.clip(cloud(8, 60) - .7, 0, 1)[..., None]; soil = soil * (1 - pale) + np.array((.29, .26, .215)) * pale; moss = np.clip(cloud(9, 45) - 1.1, 0, .8)[..., None]; soil = soil * (1 - moss) + np.array((.088, .102, .050)) * moss; c = c * (1 - joint[..., None]) + soil * joint[..., None]
    h = top * 4.6 + np.maximum(0, 1 - tx ** 2) * .35 + of(0, .55) + tx * of(0, .8) + ty * of(0, .8) + .20 * grain * (1 - joint) + .35 * pores - joint * (1.2 - .5 * grain); gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / 2; n = np.stack([-gx * .5, -gy * .5, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    c = c * np.array((1.10, 1.135, 1.255))      # blue-grey basalt of itself: the light from above is no longer blue (near.js, `canyon`). Red to blue about .87 as in the photos (REVIEW3, 11)
    np.savez_compressed(HERE / 'cache/sett_ident.npz', id=ident[::4, ::4])      # which stone lies where: wear.py lets repairs end at whole setts
    rough = np.clip(.70 - .10 * worn * top + .05 * pores * .5 + of(0, .035) + .22 * joint, .45, .98); put = lambda a, f, q, s=None: (lambda im: (im.resize((s, s), Image.LANCZOS) if s else im).save(OUT / f, quality=q, method=5))(Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')))
    put(np.clip(c, 0, 1) ** (1 / 2.2), 'sett2_color.webp', 84); put(n * .5 + .5, 'sett2_normal.webp', 80); put(np.stack([1 - .55 * joint, rough, rough * 0], -1), 'sett2_orm.webp', 80, 1024); print('setts', count, 'mean colour', c.mean((0, 1)).round(3), 'spread of the stones', np.std(tint.mean(1)).round(3))
def dirt():      # a strip .40 m wide, 3.2 m long: v 0 at the kerb. Fine dust, thicker at the kerb, and small stones with their own light and shade
    W, H = 2048, 256; r = np.random.default_rng(4); f = lambda s, q: (lambda v: v / v.std())(gaussian_filter(np.random.default_rng(q).normal(size=(H, W)), s, mode=('nearest', 'wrap'))); y = np.linspace(0, 1, H)[:, None]; dust = np.clip(1.15 * np.exp(-(y / .30) ** 1.3) + .26 * f((14, 46), 1) * np.exp(-y / .5) - .10, 0, .86) * np.clip(1 + .25 * f(1.2, 2), .3, 1.4); c = np.array((.125, .108, .084)) * (1 + .16 * f(1.5, 3) + .12 * f(9, 5))[..., None]; a = np.clip(dust, 0, .88); a *= np.clip((1 - y) / .12, 0, 1)
    X, Y = np.meshgrid(np.arange(W), np.arange(H))
    for k_ in range(110):
        x, v, s = r.uniform(0, W), min(H - 9, r.exponential(.17) * H + 2), r.uniform(1.3, 4.0) if k_ > 9 else r.uniform(9, 14); col = np.array([(.24, .205, .15), (.29, .25, .19), (.17, .16, .15), (.20, .14, .08)][r.choice(4, p=[.4, .2, .3, .1])] if k_ > 9 else (.17, .095, .035)); t, e = r.uniform(0, 3.14), r.uniform(.6, 1) if k_ > 9 else .42      # sand and grit, ten dry leaves
        x0, x1, y0, y1 = int(x - 22), int(x + 22), max(0, int(v - 20)), min(H, int(v + 20)); xx, yy = np.arange(x0, x1), np.arange(y0, y1); gx, gy = np.meshgrid(xx - x, yy - v); u, w = gx * math.cos(t) + gy * math.sin(t), (gy * math.cos(t) - gx * math.sin(t)) / e; d = np.hypot(u, w) / s; ins = np.clip((1.12 - d) * s * .7, 0, 1); sh = np.clip(1.25 - np.hypot(gx - s * .5, gy - s * .4) / s, 0, 1) * .5; I = np.ix_(yy, xx % W); c[I] = c[I] * (1 - sh[..., None] * .75); a[I] = np.maximum(a[I], sh * .8); lit = col * (1 - .28 * (gx + gy) / s)[..., None]; c[I] = c[I] * (1 - ins[..., None]) + np.clip(lit, .02, 1) * ins[..., None]; a[I] = np.maximum(a[I], ins)
    Image.fromarray((np.clip(np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), a]), 0, 1) * 255).astype('u1')).save(OUT / 'kerbdirt.webp', quality=84, method=5)

def split(t, longest, so):      # halves every edge that is too long at its middle: neighbours agree, so no gaps. Along the street (s) the cells may be three times as long as across
    t = np.concatenate([t, so * (.33, 1)], -1)
    while True:
        e = np.linalg.norm(t[:, [1, 2, 0], 3:] - t[:, :, 3:], axis=2); k = e.argmax(1); big = e.max(1) > longest
        if not big.any(): return t[..., :3]
        b = t[big]; k = k[big]; i = np.arange(len(b)); a, c, d = b[i, k], b[i, (k + 1) % 3], b[i, (k + 2) % 3]; m = (a + c) / 2; t = np.concatenate([t[~big], np.stack([a, m, d], 1), np.stack([m, c, d], 1)])
turn = lambda t: (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])      # twice the area seen from above, below 0 when it looks down
PATCH = [(31.5, -1.2, 2.3, 1.5), (76., -.4, 2.9, 1.2), (127.5, -1.5, 2.6, 1.3), (176., -1., 2.2, 1.6)]      # s, off, along, across
def kerb(G, T, road):      # slabs .9 to 1.6 m long, joints 7 mm, up to 2 mm higher or lower than the next, the edge towards the setts rounded (photos 25, 63, 75). Lengths are invented
    region = shapely.unary_union([shapely.Polygon(q[:, :2]).buffer(.001) for q in T['kerb']]); r = np.random.default_rng(6); P, C, U = [], [], []; line = road.boundary; shapely.prepare(region); rest = region
    def lay(area, dz, tone, shift):
        for g in shapely.get_parts(area):
            if g.geom_type != 'Polygon' or g.area < 2e-6: continue
            for v in shapely.constrained_delaunay_triangles(g).geoms:
                xy = np.array(v.exterior.coords)[:3]; xy = xy if shapely.is_ccw(v.exterior) else xy[::-1]; P.append(np.c_[xy, G.pave(xy) + dz - np.interp(shapely.distance(shapely.points(xy), line), [0, .008, .024], [.018, .005, 0])]); C.append(tone); U.append(G.sp(xy) / 2.4 + shift)
    for e in (-1, 1):
        s = G.START - .9
        while s < 205:
            l = r.uniform(.9, 1.6); S = np.linspace(s, s + l, 4); cell = lambda g: shapely.Polygon([G.at(q, e * (G.half(q, e) - .15)) for q in np.r_[s + g, S[1:-1], s + l - g]] + [G.at(q, e * (G.half(q, e) + G.KERB + .25)) for q in np.r_[s + l - g, S[1:-1][::-1], s + g]]).buffer(0)
            whole_, slab = cell(0).intersection(region), cell(.0035).intersection(region); rest = rest.difference(whole_.buffer(.0005)); dz, tone, shift = float(np.clip(r.normal(0, .0011), -.002, .002)), r.uniform(.90, 1.04) * np.array((1, r.uniform(.985, 1.005), r.uniform(.95, 1.0))), r.uniform(0, 1, 2); a, b = line.buffer(.008), line.buffer(.024)
            for zone in (slab.intersection(a), slab.intersection(b).difference(a), slab.difference(b)): lay(zone, dz, tone, shift)
            lay(whole_.difference(slab), -.009, np.array((.30, .265, .215)), shift); s += l
    lay(rest, 0., np.ones(3), 0.); P, C, U = np.array(P), np.repeat(np.array(C)[:, None], 3, 1), np.array(U); up = turn(P) > 1e-9; P, C, U = P[up], C[up], U[up]; area = shapely.area(region); assert abs(turn(P).sum() / 2 - area) < .4, (turn(P).sum() / 2, area)
    print('kerb triangles', len(T['kerb']), '->', len(P)); return dict(kerb=P, kerb_tone=C, kerb_uv=U[..., ::-1], kerb_edge=shapely.distance(shapely.points(P[..., :2]), line))
def shape():
    import ground as G
    T = np.load(HERE / 'cache/floor.npz'); t = T['sett']; whole = shapely.unary_union([shapely.Polygon(q[:, :2]).buffer(.001) for q in t]); patches = [shapely.Polygon([G.at(s + a * l / 2, o + b * w / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for s, o, l, w in PATCH]; out, mine = [], []
    for q in split(t, .55, T['sett_so']):
        g = shapely.Polygon(q[:, :2]); hit = next((i for i, p in enumerate(patches) if p.intersects(g)), None)
        if hit is None: out.append(q); mine.append(-1); continue
        M = np.linalg.inv(np.c_[q[:, :2], np.ones(3)])      # height inside a triangle stays its own plane
        for part, i in ((g.intersection(patches[hit]), hit), (g.difference(patches[hit]), -1)):
            for p in getattr(part, 'geoms', [part]):
                if p.geom_type != 'Polygon' or p.area < 1e-6: continue
                for v in shapely.constrained_delaunay_triangles(p).geoms: xy = np.array(v.exterior.coords)[:3]; xy = xy if shapely.is_ccw(v.exterior) else xy[::-1]; out.append(np.c_[xy, np.c_[xy, np.ones(3)] @ M @ q[:, 2]]); mine.append(i)
    t = np.array(out); mine = np.array(mine); area = lambda t: np.abs(turn(t)).sum() / 2; assert abs(area(t) - area(T['sett'])) < .05, (area(t), area(T['sett']))
    p = t[..., :2].reshape(-1, 2); so = G.sp(p).reshape(-1, 3, 2); edge = shapely.distance(shapely.points(p), whole.boundary).reshape(-1, 3); s, o = so[..., 0], so[..., 1]
    wander = .16 * np.sin(s / 17) + .10 * np.sin(s / 6.3 + 1); track = sum(np.exp(-((o - wander - e * .76) / .26) ** 2) for e in (-1, 1)) * np.clip((s - 15) / 6, 0, 1) * (mine[:, None] < 0)
    uv = np.stack([o, s], -1) / SIZE; turned = np.stack([s, -o], -1) / SIZE; uv = np.where((mine >= 0)[:, None, None], turned + mine[:, None, None] * np.array((.31, .17)), uv)
    size = np.sqrt(np.abs(turn(np.dstack([uv, uv[..., :1]]))) / np.abs(turn(t))); big_ = np.abs(turn(t)) > 1e-3; assert .85 / SIZE < np.percentile(size[big_], 1) and np.percentile(size[big_], 99) < 1.15 / SIZE, 'the picture is stretched'
    # the strip of dirt: .40 m from the kerb inwards, both sides
    D, DU = [], []; S = np.arange(14.5, 198.5, 1.)
    for e in (-1, 1):
        w = G.half(S, e); rows = [np.c_[[G.at(a, e * (b - q)) for a, b in zip(S, w)], np.zeros(len(S))] for q in (.004, .20, .40)]
        for q in rows: q[:, 2] = G.sett(q[:, :2]) + .004
        for (a, b), (v0, v1) in (((rows[0], rows[1]), (1, .5)), ((rows[1], rows[2]), (.5, 0))):
            for i in range(len(S) - 1): u0, u1 = S[i] / 3.2 + .4 * e, S[i + 1] / 3.2 + .4 * e; q, z = [a[i], a[i + 1], b[i + 1], b[i]], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; D += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; DU += [[z[0], z[1], z[2]], [z[0], z[2], z[3]]]
    D, DU = np.array(D), np.array(DU); down = turn(D) < 0; D[down], DU[down] = D[down][:, ::-1], DU[down][:, ::-1]; keep = shapely.contains(whole.buffer(.02), shapely.points(D[..., :2].mean(1))); D, DU = D[keep], DU[keep]
    assert (turn(t) > 0).all() and (turn(D) > 0).all(); np.savez_compressed(HERE / 'cache/sett_next.npz', **kerb(G, T, whole), sett=t, uv=uv, edge=edge, track=track, patch=mine, dirt=D, dirt_uv=DU); print('sett triangles', len(T['sett']), '->', len(t), 'patches', [(mine == i).sum() for i in range(len(PATCH))], 'dirt', len(D))
if __name__ == '__main__':
    if 'shape' not in sys.argv: picture(); dirt()
    shape()
