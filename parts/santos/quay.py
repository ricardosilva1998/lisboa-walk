# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Old Lisbon quay for the whole riverside: worn coping stones, wall with tide stain, bollards, mooring rings, ladders, timber fenders, tyres, cobble strip; and our own promenade with the poem.
Shared use (Alcântara, Belém):  m = quay(line)  with line = points (x, y, z of the top) from west to east, water on the right;  T, C, M = arrays(m)  gives triangles (n,3,3) project metres, linear colour (n,3), material name (n).
Offsets o are metres from the edge towards the land.     ./run.sh quay.py  = self-check"""
import functools, math
import numpy as np
from study import HERE, ROOT, at, scan
import kit
from kit import Model, beam
from shapely.geometry import Polygon
P = ROOT / 'parts'; tex = lambda d, n: (P / d / f'tex/{n}_c.webp', P / d / f'tex/{n}_n.webp')
kit.MATS.update(coping=((1, 1, 1), .8, *tex('santos', 'coping'), 2.6), cobble=((1, 1, 1), .8, *tex('cais_do_sodre', 'cobble'), 3.4), path=((1, 1, 1), .93, *tex('cais_do_sodre', 'asphalt'), 4), earth=((1, 1, 1), .95, *tex('santos', 'earth'), 2.4),
    marking=((1, 1, 1), .85, *tex('santos', 'marking'), 1.6), rust=((1, 1, 1), .8, *tex('docas', 'rust'), 1.2), paint=((1, 1, 1), .7, *tex('docas', 'paint'), 2.), timber=((1, 1, 1), .85, *tex('docas', 'plank'), 1.6), quaywall=((1, 1, 1), .85, *tex('alfama', 'blocks'), 3.2))
LOW = -11.5      # foot of every wall; the river lies at -10.0
@functools.cache
def _field(seed): return np.random.default_rng(seed).random((64, 64))
def noise(x, y, size=3., seed=1):      # smooth 0..1, repeats after 64 cells
    a = _field(seed); x, y = np.asarray(x, float)/size, np.asarray(y, float)/size; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u*u*(3 - 2*u), v*v*(3 - 2*v)
    return a[i % 64, j % 64]*(1-u)*(1-v) + a[(i+1) % 64, j % 64]*u*(1-v) + a[i % 64, (j+1) % 64]*(1-u)*v + a[(i+1) % 64, (j+1) % 64]*u*v
def cloud(x, y, seed=1): return .5*noise(x, y, 6, seed) + .3*noise(x, y, 1.7, seed + 1) + .2*noise(x, y, .6, seed + 2)
class Line:
    """Quay edge: s metres along it, o metres towards the land (mitred at the bends)."""
    def __init__(s, pts):
        s.p = np.asarray(pts, float); d = np.diff(s.p[:, :2], axis=0); s.l = np.hypot(*d.T); s.s = np.r_[0, np.cumsum(s.l)]; s.L = s.s[-1]; d /= s.l[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; m = np.vstack([n[:1], (n[1:] + n[:-1])/(1 + (n[1:]*n[:-1]).sum(1))[:, None], n[-1:]]); s.m, s.d = m, d
    def __call__(s, t, o=0., z=0.):
        t = np.asarray(t, float); f = lambda c: np.interp(t, s.s, c); return np.stack(np.broadcast_arrays(f(s.p[:, 0]) + f(s.m[:, 0])*o, f(s.p[:, 1]) + f(s.m[:, 1])*o, f(s.p[:, 2]) + z), -1)
    def way(s, t): i = min(max(int(np.searchsorted(s.s, t)) - 1, 0), len(s.d) - 1); d = s.d[i]; return np.array([*d, 0]), np.array([-d[1], d[0], 0])      # along, towards the land
def sheet(m, mat, G, col):
    """Grid of points G (i along, j across, 3), colours the same shape; seen from the side where i x j points."""
    a, b, c, d = G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]; k = np.broadcast_to(col, G.shape); e, f, g, h = k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]
    m.tris(mat, np.concatenate([np.stack([a, b, c], 2), np.stack([a, c, d], 2)]).reshape(-1, 3, 3), np.concatenate([np.stack([e, f, g], 2), np.stack([e, g, h], 2)]).reshape(-1, 3, 3))
def steps(a, b, d): return np.linspace(a, b, max(2, int(round((b - a)/d)) + 1))
def strip(m, L, mat, s0, s1, os, z=0., tone=lambda x, y, o: np.ones(np.shape(x) + (3,)), step=1.2):
    s = np.union1d(steps(s0, s1, step), L.s[(L.s > s0) & (L.s < s1)]); S, O = np.meshgrid(s, os, indexing='ij'); G = L(S, O, np.asarray(z)); sheet(m, mat, G, np.clip(tone(G[..., 0], G[..., 1], O), 0, 1))
def box(m, mat, c, u, v, a, b, z0, z1, col=(1, 1, 1), cap=True):
    """Upright box round c, half lengths a along u and b along v."""
    c, u, v = (np.asarray(q, float)[:3] for q in (c, u, v)); r = [c + u*a*i + v*b*j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; h = lambda p, z: (p[0], p[1], c[2] + z)
    for p, q in zip(r, r[1:] + r[:1]): m.quad(mat, h(p, z0), h(q, z0), h(q, z1), h(p, z1), col)
    if cap: m.quad(mat, *(h(p, z1) for p in r), col); m.quad(mat, *(h(p, z0) for p in r[::-1]), col)
def coping(m, L, s0, s1, w=.93, h=.42, seed=5, skip=()):
    """One row of big stones: every stone its own tone, level and broken outer edge."""
    r = np.random.default_rng(seed); t = s0; strip(m, L, 'coping', s0, s1, (.02, w), -.03, lambda x, y, o: np.full(x.shape + (3,), .22), 3)
    while t < s1 - .3:
        e = min(s1, t + r.uniform(1.1, 2.3)); e = s1 if s1 - e < .6 else e; s = np.linspace(t + .008, e - .008, 7); a = np.abs(r.normal(0, .028, 7)); a[r.integers(7)] += r.random()**4*.16; dz = r.normal(0, .007) + (s - s.mean())*r.normal(0, .004)
        c = np.array((1., .98, .97))*r.uniform(.72, 1.) if r.random() < .8 else np.array((.98, .88, .82))*r.uniform(.7, .95); g = lambda o, q: np.clip((noise(s, s*0 + o, .7, q) - .5)*3.2, 0, 1)[:, None]; C = lambda k, o=0.: np.clip(c*k*.8*(.82 + .3*cloud(*L(s, 0)[:, :2].T, 3))[:, None]*(1 - g(o, 61)*np.array((.42, .30, .52)))*(1 - g(o, 77)*np.array((.42, .42, .40))), 0, 1)      # algae, soot
        G = np.stack([L(s, a - .012, dz - h), L(s, a - .012, dz - .05), L(s, a + .035, dz), L(s, .5, dz), L(s, w, dz)], 1); K = np.stack([C(.62), C(.8), C(.98), C(1, .5), C(.8, .93)], 1); sheet(m, 'coping', G, K)
        for i, q in ((0, 1), (-1, -1)):
            p = [G[i, 1], G[i, 2], G[i, 4], G[i, 4] - (0, 0, .03), G[i, 1] - (0, 0, .03)]
            for j in range(1, 4): m.tris('coping', [[p[0], p[j], p[j + 1]][::q]], c*.4)
        t = e
def wall(m, L, s0, s1, top=-.4, seed=9):
    """Dry stone face with streaks from above; the river (parts/river/water.js) paints the wet, weedy band on it."""
    s = np.union1d(steps(s0, s1, .9), L.s[(L.s > s0) & (L.s < s1)]); zt = L(s)[:, 2] + top; f = np.array([0, .12, .3, .45, .58, .68, .8, 1]); S = np.repeat(s[:, None], 8, 1); Z = zt[:, None] + (LOW - zt)[:, None]*f; G = L(S, .03); G[..., 2] = Z
    C = np.array((1., .95, .88))*(.55 + .45*noise(S, Z, 1.6, seed + 2))[..., None]*(1 - .45*np.clip(noise(S, Z*0, .8, seed + 3) - .62, 0, 1)*2.6)[..., None]
    sheet(m, 'quaywall', G[:, ::-1], np.clip(C, 0, 1)[:, ::-1])
PAINT = dict(bare=None, turquoise=((.08, .42, .42), (.8, .75, .6)), white=((.72, .70, .64), (.05, .05, .06)), pink=((.62, .16, .28), (.85, .8, .7)), yellow=((.75, .45, .06), (.10, .12, .30)))
def bollard(m, L, s, kind='round', paint='bare', o=.47, seed=0):
    """Cast iron, rusty, on its square plate; some painted by hand (own stripes and dots)."""
    r = np.random.default_rng(seed); u, v = L.way(s); c = L(s, o); box(m, 'rust', c, u, v, .5, .46, -.2, .012, (.55, .48, .45)); n = 14; w = np.arange(n + 1)*math.tau/n; pal = PAINT[paint]
    prof = [(.34, .012), (.25, .05), (.19, .12), (.18, .30), (.20, .36), (.31, .42), (.345, .50), (.32, .59), (.22, .655), (0, .68)] if kind == 'round' else [(.30, .012), (.2, .05), (.13, .12), (.12, .26), (.14, .31), (.25, .345), (.27, .38), (.24, .41), (.12, .43), (0, .435)]
    turn = r.uniform(0, 6); G = np.stack([np.stack([c + u*q*math.cos(t) + v*q*math.sin(t)*(1.15 if kind == 'round' else 1) + (0, 0, z) for q, z in prof]) for t in w]); C = np.empty(G.shape)
    for i, t in enumerate(w):
        for j, (q, z) in enumerate(prof):
            k = (.75, .62, .55) if j < 2 or not pal else pal[1] if (math.sin(3*t + turn) > .55 and 3 < j < 8) or j == 4 else pal[0]; rust = noise(t*9 + s, z*40, 1, 6) > .8; C[i, j] = np.array((.5, .36, .3) if rust else k)*r.uniform(.85, 1.1)
    sheet(m, 'rust' if not pal else 'paint', G, np.clip(C, 0, 1))
    if kind == 'horn':
        a = c + (0, 0, .36)
        for e in (-1, 1): beam(m, 'rust', a, a + u*e*.36 + (0, 0, .035), .07, (.7, .6, .55), 6)
def ring(m, L, s, o=.35):      # bent iron staple lying on the stone
    u, v = L.way(s); c = L(s, o); p = [c - u*.2 + (0, 0, -.02), c - u*.17 + (0, 0, .07), c - v*.1 + (0, 0, .1), c + u*.17 + (0, 0, .07), c + u*.2 + (0, 0, -.02)]
    for a, b in zip(p, p[1:]): beam(m, 'rust', a, b, .018, (.6, .5, .45), 5)
def fender(m, L, s): u, v = L.way(s); c = L(s, -.14); box(m, 'timber', c, u, v, .16, .15, LOW - c[2], -.12, (.20, .17, .14))
def ladder(m, L, s):
    u, v = L.way(s); c = L(s, -.09); q = (.55, .45, .4)
    for e in (-.22, .22): beam(m, 'rust', c + u*e + (0, 0, -.05), (*(c + u*e)[:2], LOW + .6), .022, q)
    for z in np.arange(c[2] - .25, LOW + .7, -.32): beam(m, 'rust', (*(c - u*.22)[:2], z), (*(c + u*.22)[:2], z), .014, q)
def tyre(m, L, s, drop=1.1, R=.36, r=.12):
    u, v = L.way(s); c = L(s, -.15, -drop); a, b = np.arange(15)*math.tau/14, np.arange(8)*math.tau/7; G = np.stack([[c + (u*math.cos(i) + np.array((0, 0, 1))*math.sin(i))*(R + r*math.cos(j)) - v*r*math.sin(j) for j in b] for i in a]); sheet(m, 'plain', G, (.022, .022, .023))
    beam(m, 'plain', c + (0, 0, R), L(s, .05, .01), .014, (.12, .10, .07))
def tufts(m, pts, r, size=.13):
    """Grass blades between the stones: three leaves each."""
    for p in pts:
        g = np.array((.16, .20, .05) if r.random() < .6 else (.30, .26, .11))*r.uniform(.7, 1.2)
        for _ in range(4): t = r.uniform(0, 6.28); h = size*r.uniform(.5, 1.2); d = np.array((math.cos(t), math.sin(t), 0)); e = np.array((-d[1], d[0], 0))*.012; q = p + d*h*.5 + (0, 0, h*.8); m.tris('plain', [[p - e, p + e, q], [p + e, p - e, q]], np.stack([[g*.6, g*.6, g*1.2]]*2))
def quay(line, s0=0, s1=None, seed=3, cobble=(.93, 2.2), things=True, tyres=False):
    """The shared piece. cobble: strip of rough stones behind the coping, None for none."""
    L = line if isinstance(line, Line) else Line(line); s1 = s1 or L.L; m = Model(); r = np.random.default_rng(seed); coping(m, L, s0, s1, seed=seed); wall(m, L, s0, s1)
    if cobble: strip(m, L, 'cobble', s0, s1, np.linspace(*cobble, 5), -.012, stony); tufts(m, L(r.uniform(s0, s1, int((s1 - s0)*3)), np.where(r.random(int((s1 - s0)*3)) < .6, cobble[0] + .02, r.uniform(*cobble, int((s1 - s0)*3))), -.01), r)
    if things:
        t = s0 + 4.; i = 0
        while t < s1 - 2:
            horn = r.random() < .35; bollard(m, L, t, 'horn' if horn else 'round', 'bare' if horn else r.choice(['bare', 'turquoise', 'white', 'pink', 'yellow'], p=[.4, .15, .2, .1, .15]), seed=i); g = r.uniform(8, 14)
            if i % 2: ring(m, L, t + g*.35)
            if t + g*.6 < s1: (ladder if i % 4 == 1 else fender)(m, L, t + g*.6)
            if tyres and t + g*.8 < s1: tyre(m, L, t + g*.8)
            t += g; i += 1
    return m
def stony(x, y, o): n = cloud(x, y, 21)[..., None]; g = np.clip(noise(x, y, 1.3, 23)*1.5 - .75 + .5*(np.abs(o - 1.55) > .5), 0, 1)[..., None]*.75; return np.array((.80, .76, .72))*(.55 + .65*n)*(1 - g) + np.array((.42, .48, .22))*g
def soot(x, y, o): return np.array((.43, .44, .46))*(.8 + .4*cloud(x, y, 31))[..., None]
def bare(x, y, o): n = cloud(x, y, 41)[..., None]; g = np.clip(noise(x, y, 2.6, 43)*2.2 - 1.2, 0, 1)[..., None]*.8; return np.array((.30, .30, .33))*(.6 + .7*n)*(1 - g) + np.array((.17, .24, .09))*g
POEM = 'O Tejo é mais belo que o rio que corre pela minha aldeia. Mas o Tejo não é mais belo que o rio que corre pela minha aldeia. Porque o Tejo não é o rio que corre pela minha aldeia. O Tejo tem grandes navios. E navega nele ainda, para aqueles que veem em tudo o que lá não está, a memória das naus. O Tejo desce de Espanha. E o Tejo entra no mar em Portugal. Toda a gente sabe isso. Mas poucos sabem qual é o rio da minha aldeia. E para onde ele vai. E donde ele vem. E por isso porque pertence a menos gente, é mais livre e maior o rio da minha aldeia. Pelo Tejo vai-se para o mundo. Para além do Tejo há a América. E a fortuna daqueles que a encontram. Ninguém nunca pensou no que há para além do rio da minha aldeia. O rio da minha aldeia não faz pensar em nada. Quem está ao pé dele está só ao pé dele.'      # Alberto Caeiro / Fernando Pessoa (died 1935), free of rights
def poem(m, L, s0, o0, text=POEM, cap=.47, wide=1.18, mat='marking', z=.006):
    """White letters along the path, read from the water side. Returns where the text ends."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    f = FontProperties(fname='/System/Library/Fonts/Supplemental/Impact.ttf'); H = TextPath((0, 0), 'H', 10, prop=f).get_extents().height; s = s0
    for ch in text.upper():
        if ch == ' ': s += .24; continue
        g = Polygon()
        for q in TextPath((0, 0), ch, 10, prop=f).to_polygons():
            if len(q) > 3: g = g.symmetric_difference(Polygon(q).buffer(0))
        x0, _, x1, _ = g.bounds; k = cap/H
        for t in kit.tri(g.simplify(.04)): a = t*k; q = L(s + (a[:, 0] - x0*k)*wide, o0 + a[:, 1], z); m.tris(mat, [q], [np.clip(np.repeat((.8 + .3*noise(q[:, 0], q[:, 1], 1.35, 51))[:, None], 3, 1)*(.93, .93, .9), 0, 1)])
        s += (x1 - x0)*k*wide + .06
    return s
PATH = (2.25, 6.55)
def promenade(m, L, s0, s1, text_at=None, inner=16.):
    """Steel edge, black cycle way with dots, steel edge, bare earth with the old crane rail."""
    a, b = PATH; strip(m, L, 'path', s0, s1, np.linspace(a, b, 4), 0, soot); q = lambda x, y, o: np.full(x.shape + (3,), .30)*(1, 1, 1.05)
    for o in (a, b + .05): strip(m, L, 'rust', s0, s1, (o - .055, o), .012, q, 4); [sheet(m, 'rust', np.stack([L(t := steps(s0, s1, 4), o - (0 if e else .055), .012 if e else -.03), L(t, o - (0 if e else .055), -.03 if e else .012)], 1), (.26, .26, .27)) for e in (0, 1)]
    strip(m, L, 'earth', s0, s1, np.r_[b + .05, np.linspace(b + .62, inner, 5)], -.01, bare); w = np.arange(12)*math.tau/12
    for e in (.0, .11): strip(m, L, 'rust', s0, s1, (b + .62 + e, b + .67 + e), .008, q, 4)
    for t in np.arange(s0 + 1, s1 - .5, 1.92):
        c = L(t, b - 1.6, .006); m.tris('marking', [[c, c + (.105*math.cos(i), .105*math.sin(i), 0), c + (.105*math.cos(j), .105*math.sin(j), 0)] for i, j in zip(w, np.r_[w[1:], w[0] + math.tau])], (.85, .85, .82))
    if text_at is not None: poem(m, L, text_at, a + .92)
def arrays(m): T = np.concatenate([t for l in m.p.values() for t, *_ in l]); C = np.concatenate([c.mean(1) for l in m.p.values() for *_, c in l]); M = np.concatenate([np.full(sum(len(t) for t, *_ in l), k) for k, l in m.p.items()]); return T, C, M
def edge():
    """Our straight quay from the west border to the restaurant corner, height from the laser."""
    xy = np.array([(-1604, -542), (-1262, -574.3), (-1098, -587)], float); L = Line(np.c_[xy, np.zeros(3)]); s = np.union1d(steps(0, L.L, 12), L.s); g = scan('ground'); f = np.array([np.median(at(g, *L(np.linspace(max(0, t - 12), min(L.L, t + 12), 25), 3.)[:, :2].T)) for t in s]); return Line(np.c_[L(s)[:, :2], np.convolve(np.pad(f, 2, 'edge'), np.ones(5)/5, 'valid')])
if __name__ == '__main__':
    L = Line([(0, 0, -7), (60, -4, -7), (100, -20, -6.8)]); assert np.allclose(L(30, 2)[1] > L(30)[1], True); m = quay(L, tyres=True); T, C, M = arrays(m); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); assert len(T) == len(C) == len(M) and np.isfinite(T).all() and C.min() >= 0
    assert (n[M == 'cobble', 2] > 0).all() and (n[M == 'quaywall', 1] < 0).all(), 'floor looks up, wall looks at the water'; t = Model(); assert poem(t, L, 5, 3, 'O TEJO') > 6; assert (np.concatenate([q[1] for q in t.p['marking']])[..., 2] > .9).all(); e = edge(); print('quay fine;', m.count()/L.L, 'triangles a metre; our edge', round(e.L), 'm, top', e.p[:, 2].round(2))
