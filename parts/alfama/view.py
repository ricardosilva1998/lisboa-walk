# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two viewpoints over the floors of floors.py: garden of Santa Luzia with pergola, pool terrace, Portas do Sol with its edge, walls, benches, lamps, plants. Coordinates are the place's own (x, y, z).
Lines run so that our side is on the left. make() returns {object name: Mesh}; WALLS and POSTS collect what people bump into."""
import json, math, sys
import numpy as np
from mats2 import HERE, SIZE
from mesh import Mesh, tube, lathe, ball, fuse
from elements import railing, lantern
import zones as Z
from place import local as SE_LOCAL
R = np.random.default_rng(28); WALLS, POSTS = [], []
LIME = (.66, .625, .54)      # old lime wash of the terrace walls, on the calm picture 'whitewash': 'plaster' brings big clouds that come back every 2.6 m (main, 25 December)
WHITE, STONE, OLD, TIMBER, PAINT = (.86, .85, .81), (1, .985, .95), (.86, .83, .76), (.058, .042, .031), (1, .995, .97)
def V(*p): return np.array(p, float)
def left(d): return V(-d[1], d[0])
def quad(m, p, mat, uv=None, tint=(1, 1, 1)): s = SIZE.get(mat, 1); m.add([tuple(q) for q in p], [list(range(len(p)))], mat, tint=tint, uv=None if uv is None else [(u/s, v/s) for u, v in uv])
def upright(m, a, b, z0, z1, mat, s=0., tint=(1, 1, 1), step=2.6, v0=None):
    """Wall face from a to b, seen from the right-hand side."""
    a, b = V(*a), V(*b); L = np.hypot(*(b - a)); n = max(1, round(L/step)); v0 = z0 if v0 is None else v0
    for i in range(n):
        p, q = a + (b - a)*i/n, a + (b - a)*(i + 1)/n; u0, u1 = s + L*i/n, s + L*(i + 1)/n; H = [z0, *sorted(f for z in (Z.Z_GARDEN, Z.Z_POOL, Z.Z_MIRA, Z.Z_LOWER) for f in (z, z + .4) if z0 + .02 < f < z1 - .1 and z1 - z0 > .5), z1]      # a row of its own at the foot, for the dirt
        for h0, h1 in zip(H, H[1:]): quad(m, [(*p, h0), (*q, h0), (*q, h1), (*p, h1)], mat, [(u0, v0 + h0 - z0), (u1, v0 + h0 - z0), (u1, v0 + h1 - z0), (u0, v0 + h1 - z0)], tint)
def solid(m, a, b, t0, t1, z0, z1, mat, tint=(1, 1, 1), top=None, bottom=False, bevel=0., s=0.):
    """Block along a-b between two offsets to the left."""
    a, b = V(*a), V(*b); n = left((b - a)/np.hypot(*(b - a))); p = [a + n*t0, b + n*t0, b + n*t1, a + n*t1]
    for i in range(4): upright(m, p[i], p[(i + 1) % 4], z0, z1 - bevel, mat, s, tint)
    q = p
    if bevel:
        d = (b - a)/np.hypot(*(b - a)); q = [p[0] + (d + n)*bevel, p[1] + (-d + n)*bevel, p[2] + (-d - n)*bevel, p[3] + (d - n)*bevel]
        for i in range(4): j = (i + 1) % 4; quad(m, [(*p[i], z1 - bevel), (*p[j], z1 - bevel), (*q[j], z1), (*q[i], z1)], top or mat, None, tint)
    L = np.hypot(*(b - a)); quad(m, [(*c, z1) for c in q], top or mat, [(s, t0), (s + L, t0), (s + L, t1), (s, t1)], tint)
    if bottom: quad(m, [(*c, z0) for c in p[::-1]], mat, None, tint)
def stop(a, b, t, z0, z1):                                                              # a wall for the walker, free side on the left
    a, b = V(*a), V(*b); n = left((b - a)/np.hypot(*(b - a))); p, q = a + n*t, b + n*t; WALLS.append([round(float(v), 2) for v in (*p, *q, z0, z1)])
def ring(a, b, t0, t1, z0, z1):
    a, b = V(*a), V(*b); n = left((b - a)/np.hypot(*(b - a))); p = [a + n*t0, a + n*t1, b + n*t1, b + n*t0]
    for i in range(4): WALLS.append([round(float(v), 2) for v in (*p[i], *p[(i + 1) % 4], z0, z1)])
def tiled(m, a, b, z0, z1, s=0.):
    """Tile facing (seen from the right of a-b) whose top rows are the band with flowers: base of stone, border cut to whole rows."""
    h = z1 - z0; upright(m, a, b, z0, z1, 'azulejo', s, (.97, .97, .95), 99, v0=1.12 - h)
def card(m, c, n, up, w, h, rect, mat, tint):
    n = V(*n)/np.linalg.norm(n); s = np.cross(up, n); s /= np.linalg.norm(s) + 1e-9; t = np.cross(n, s); c = V(*c); p = [c - s*w/2, c + s*w/2, c + s*w/2 + t*h, c - s*w/2 + t*h]; u0, u1, v0, v1 = rect; m.add([tuple(q) for q in p], [[0, 1, 2, 3]], mat, True, tint, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
VINE, BOUG, TWIG, ROSE = (0, .5, 0, 1), (.5, 1, 0, 1), (0, .5, 0, 1), (.5, 1, 0, 1)

def column(m, c, z, h, r=.165, plinth=True):
    k = float(R.uniform(.9, 1.02)); t = (k, k*.985, k*.94)
    if plinth: q = r*1.55; solid(m, (c[0] - q, c[1] - q), (c[0] + q, c[1] - q), 0, 2*q, z, z + .09, 'lioz', t, bevel=.012)
    lathe(m, [(r*1.42, .09), (r*1.45, .13), (r*1.12, .17), (r*1.02, .21), (r, .5), (r*.93, h - .20), (r*1.05, h - .18), (r*.95, h - .15), (r*1.25, h - .08), (r*1.3, h - .06)], (*c, z), 'lioz', 14, t); q = r*1.38; solid(m, (c[0] - q, c[1] - q), (c[0] + q, c[1] - q), 0, 2*q, z + h - .06, z + h, 'lioz', t, bottom=True)
def roof_beams(m, a, b, t0, t1, z, every=.56, over=.42, tint=TIMBER):
    a, b = V(*a), V(*b); d = (b - a)/np.hypot(*(b - a)); L = np.hypot(*(b - a))
    for t in (t0, t1): solid(m, a - d*.3, b + d*.3, t - .075, t + .075, z, z + .20, 'timber', tint, bottom=True)
    for i in range(int(L/every) + 1): p = a + d*(i*every + .1); k = float(R.uniform(.8, 1.25)); solid(m, p, p + d*.075, t0 - over, t1 + over, z + .20 + float(R.uniform(0, .008)), z + .34, 'timber', tuple(v*k for v in tint), bottom=True)
def vines(m, a, b, t0, t1, z, count, hang):
    a, b = V(*a), V(*b); d = (b - a)/np.hypot(*(b - a)); n = left(d); L = np.hypot(*(b - a))
    for i in range(count):
        s, t = R.uniform(0, L), R.uniform(t0 - .5, t1 + .5); p = a + d*s + n*t; k = float(R.uniform(.75, 1.2)); tt = (k, k, k*.9)
        if i % 3: card(m, (*p, z + R.uniform(-.02, .28)), R.normal(0, .35, 3) + [0, 0, 1], (*R.normal(0, 1, 2), .1), .62, .62, VINE, 'leaves', tt)
        else: h = R.uniform(.35, hang); q = a + d*s + n*(t0 - .4 + R.uniform(0, .5) if R.random() < .7 else t); card(m, (*q, z + .22 - h), (*R.normal(0, 1, 2), .15), (0, 0, 1), .55, h, (0, .5, 1, 0), 'leaves', tt)
def blossom(m, blobs, count, tint=(1, 1, 1), rect=BOUG, mat='leaves', size=.44, green=.15):
    """Bougainvillea: sprays in clouds with gaps between them, green shoots among the flowers, dark green depth."""
    vol = np.array([r[0]*r[1] + r[2]*r[0] + r[1]*r[2] for _, r in blobs]); vol = vol/vol.sum(); f = R.uniform(0, 6.28, 3)
    for (c, r), v in zip(blobs, vol):
        ball(m, c, [q*.42 for q in r], 'hedge', 12, 8, (.10, .12, .07))
        for _ in range(int(5.6*count*v)):
            n = R.normal(0, 1, 3); n /= np.linalg.norm(n); p = V(*c) + n*r*R.uniform(.62, 1.06); hole = math.sin(3.1*p[0] + f[0] + 1.2*p[2])*math.sin(2.7*p[1] + f[1]) + .6*math.sin(4.3*p[2] + f[2] + 1.7*p[0])
            if hole > .62: card(m, V(*c) + n*r*R.uniform(.40, .62) - [0, 0, size*.4], n + R.normal(0, .5, 3), (*R.normal(0, .6, 2), 1), size, size, TWIG, 'twigs', (.42, .46, .36)); continue      # here one looks into the crown: leaves in the shade
            k = float(R.uniform(.7, 1.15))*(.75 + .25*n[2]); shoot = R.random() < green*(1.9 if hole > .25 else .8)
            card(m, p - [0, 0, size*.4], n + R.normal(0, .45, 3), (*R.normal(0, .5, 2), 1), size, size, TWIG if shoot else rect, 'twigs' if shoot else mat, (1.15*k, 1.2*k, .95*k) if shoot else tuple(k*q for q in tint))
def bush(m, c, r, squash=.9, cards=70):
    """Clipped by hand, not a ball: a few lumps, dark inside, loose twigs outside, some of them dry."""
    c = V(*c); k = float(R.uniform(.8, 1.12)); lumps = [(c, r*.80)] + [(c + (lambda n: n/np.linalg.norm(n))(R.normal(0, 1, 3))*[1, 1, squash]*r*.38, r*R.uniform(.45, .62)) for _ in range(5)]
    for q, e in lumps: ball(m, q, (e, e, e*squash), 'hedge', 9, 6, (.26*k, .28*k, .22*k))
    for _ in range(int(1.9*cards)):
        q, e = lumps[R.integers(len(lumps))]; n = R.normal(0, 1, 3); n /= np.linalg.norm(n); n[2] = abs(n[2]) if n[2] < -.4 else n[2]; l = k*(.62 + .38*max(0, n[2]))*R.uniform(.75, 1.2); w = max(.15, min(.34, e*R.uniform(.6, 1.0)))
        card(m, q + n*[e, e, e*squash]*R.uniform(.86, 1.06), np.cross(n, R.normal(0, 1, 3)), n + R.normal(0, .35, 3), w, w*.8, TWIG, 'twigs', (l*1.5, l*1.0, l*.75) if R.random() < .09 else (l, l, l*.92))
def rose(m, c, h, flowers):
    """One rose bush: crossed sprays that lean outwards, darker below; no two alike."""
    k = float(R.uniform(.62, 1.05)); n = int(R.integers(5, 9))
    for i in range(n): w = R.uniform(0, 6.28); d = V(math.cos(w), math.sin(w)); card(m, (c[0] + d[0]*h*.12, c[1] + d[1]*h*.12, c[2] - .03), (*R.normal(0, 1, 2), .08), (*(d*R.uniform(.05, .55)), 1), h*R.uniform(.75, 1.15), h*R.uniform(.65, 1.1), ROSE if i < flowers else TWIG, 'twigs', (k*1.35, k*.95, k*.7) if R.random() < .07 else (k, k*R.uniform(.92, 1.05), k*.9))
def shrub(m, c, r, h, foot=.10):
    """Old clipped bush of the garden (photo 212, January 2023): a dense dome with a flat underside on a short trunk, brown where it was cut too deep."""
    nu, nv, f = 26, 14, R.uniform(0, 6.28, 6); knob = R.normal(0, 1, (9, 3)); knob /= np.linalg.norm(knob, axis=1)[:, None]; P, T, UV = [], [], []; turns = max(1, round(6.28*r/.6)); k = float(R.uniform(.85, 1.1))
    def at(a, w):      # a round, w from the underside (-1) to the top (1)
        u = math.cos(w*math.pi/2); q = .86 + .2*max(0., float((knob @ (u*math.cos(a), u*math.sin(a), math.sin(w*math.pi/2))).max()))**7 + .045*math.sin(2*a + f[0] + 2*w) + .035*math.sin(3*a + f[1] - 3*w) + .02*math.sin(7*a + f[2] + 5*w); e = abs(math.cos(w*math.pi/2))**(.80 if w > 0 else .55); return V(c[0] + r*q*e*math.cos(a), c[1] + r*q*e*math.sin(a), c[2] + foot + h/2*(1 + (1 + (q - 1)*e*.5)*math.copysign(abs(math.sin(w*math.pi/2))**(.95 if w > 0 else .8), w)))      # round on top, no waves there
    def look(a, w): dry = max(0., min(1., 2.6*(math.sin(1.7*a + f[3]) * math.sin(3.1*w + f[4]) + .35*math.sin(5*a + f[5] + 4*w) - .34))); low = .45 + .55*min(1., (w + 1)/.8); g = np.array([.56, .61, .50])*(1 - dry) + np.array([.70, .44, .31])*dry; return tuple(float(v)*k*low for v in g)
    for j in range(nv):
        for i in range(nu + 1): a, w = 2*math.pi*i/nu, -.93 + 1.92*j/(nv - 1); P.append(tuple(at(a, w))); T.append(look(a, w)); UV.append((turns*i/nu, 2.6*h*j/(nv - 1)))
    F = [[j*(nu + 1) + i, j*(nu + 1) + i + 1, (j + 1)*(nu + 1) + i + 1, (j + 1)*(nu + 1) + i] for j in range(nv - 1) for i in range(nu)] + [list(range(nu - 1, -1, -1)), [(nv - 1)*(nu + 1) + i for i in range(nu)]]; m.add(P, F, 'hedge', True, T, UV)
    for _ in range(int(170*r*h)):      # short twigs all over: a soft outline instead of a cut edge
        a, w = R.uniform(0, 6.28), R.uniform(-.85, .97); q = at(a, w); n = q - V(c[0], c[1], c[2] + foot + h*.45); n /= np.linalg.norm(n); g = look(a, w); s = np.cross(n, R.normal(0, 1, 3)); s /= np.linalg.norm(s); card(m, q + n*float(R.uniform(-.05, .05)), .8*n + .6*s, np.cross(s, n) + .55*n, .22, R.uniform(.10, .16), TWIG, 'twigs', tuple(min(1., 1.7*v) for v in g))
    for e in (-1, 1): tube(m, [(c[0] + .05*e, c[1], c[2] - .05), (c[0] + .16*e, c[1] + .06*e, c[2] + foot + .12)], [.045, .035], 'timber', 6, tint=(.26, .20, .15))
    POSTS.append([float(c[0]), float(c[1]), r*.85, c[2], c[2] + foot + h])
def topiary(m, c, h=1.0, r=.27): tube(m, [(*c[:2], c[2] - .05), (c[0] + .02, c[1], c[2] + h*.5), (*c[:2], c[2] + h)], [.024, .02, .018], 'timber', 6, tint=(.20, .16, .12)); bush(m, (*c[:2], c[2] + h + r*.7), r, .92, 60); POSTS.append([*map(float, c[:2]), .12, float(c[2]), float(c[2]) + 1.6])
def inside(p, poly): x, y = p; q = np.roll(poly, -1, 0); a = poly; c = ((a[:, 1] > y) != (q[:, 1] > y)) & (x < (q[:, 0] - a[:, 0])*(y - a[:, 1])/(q[:, 1] - a[:, 1] + 1e-12) + a[:, 0]); return c.sum() % 2 == 1
def rim(m, poly, z, w=.13, h=.10):
    """Low kerb of pale stone round a flower bed."""
    p = np.array(poly[:-1]); d = np.roll(p, -1, 0) - p; d /= np.hypot(*d.T)[:, None] + 1e-9; n = np.c_[d[:, 1], -d[:, 0]]; k = n + np.roll(n, 1, 0); k /= np.maximum((k*n).sum(1), .5)[:, None]
    if sum(p[i, 0]*p[(i+1) % len(p), 1] - p[(i+1) % len(p), 0]*p[i, 1] for i in range(len(p))) < 0: k = -k
    o, i_ = p + k*w, p - k*.02; N = len(p); s = np.r_[0, np.cumsum(np.hypot(*(np.roll(p, -1, 0) - p).T))]; flip = sum(p[i, 0]*p[(i+1) % N, 1] - p[(i+1) % N, 0]*p[i, 1] for i in range(N)) < 0
    for i in range(N):
        j = (i + 1) % N; f = [[(*o[i], z - .03), (*o[j], z - .03), (*o[j], z + h), (*o[i], z + h)], [(*o[i], z + h), (*o[j], z + h), (*i_[j], z + h), (*i_[i], z + h)], [(*i_[j], z - .03), (*i_[i], z - .03), (*i_[i], z + h), (*i_[j], z + h)]]
        for q, (v0, v1) in zip(f, ((0, .13), (.13, .28), (.28, .41))): u = [(s[i], v0), (s[i+1], v0), (s[i+1], v1), (s[i], v1)]; quad(m, q[::-1] if flip else q, 'coping', u[::-1] if flip else u, STONE)
def lamp(m, c, z, h=3.3):
    """Green cast-iron post with a four-sided Lisbon lantern."""
    lathe(m, [(.17, 0), (.17, .06), (.13, .10), (.13, .45), (.15, .49), (.085, .60), (.06, .78), (.052, 1.2), (.045, h - .5), (.065, h - .47), (.045, h - .42), (.035, h - .05), (.075, h)], (*c, z), 'greeniron', 12); q = lambda r, zz: [(c[0] + r*math.cos(w), c[1] + r*math.sin(w), z + h + zz) for w in np.arange(5)*math.tau/4 + .6]
    from mesh import strip
    for r0, z0, r1, z1, mt in ((q_[0]*1.3, q_[1]*1.3, q_[2]*1.3, q_[3]*1.3, q_[4]) for q_ in ((.05, -.02, .115, .03, 'greeniron'), (.115, .03, .20, .50, 'lampglass'), (.20, .50, .235, .53, 'greeniron'), (.235, .53, .10, .70, 'greeniron'), (.10, .70, .07, .80, 'greeniron'), (.07, .80, .01, .86, 'greeniron'))): strip(m, q(r0, z0), q(r1, z1), mt)
    for a, b in zip(q(.15, .04), q(.26, .65)): tube(m, [a, b], .011, 'greeniron', 4)
    ball(m, (*c, z + h + .22), (.045, .045, .08), 'opal', 7, 5); POSTS.append([float(c[0]), float(c[1]), .18, float(z), float(z) + 3])
def slab_bench(m, c, turn, z, L=2.1): d = V(math.cos(turn), math.sin(turn)); n = left(d); a, b = V(*c) - d*L/2 - n*.26, V(*c) + d*L/2 - n*.26; solid(m, a, b, 0, .52, z + .27, z + .45, 'lioz', STONE, bottom=True, bevel=.015); [solid(m, a + d*s, a + d*(s + .42), .06, .46, z - .02, z + .27, 'lioz', OLD) for s in (.2, L - .62)]; ring(a, b, 0, .52, z, z + .45)
def wood_bench(m, c, turn, z, L=1.8):
    d = V(math.cos(turn), math.sin(turn)); n = left(d); o = V(*c) - d*L/2; G = (.035, .085, .055)
    for y, zz, w, t in ((.0, .42, .10, .035), (.125, .425, .10, .035), (.25, .42, .10, .035), (.37, .41, .10, .035)): solid(m, o, o + d*L, y, y + w, z + zz, z + zz + t, 'timber', G, bottom=True)
    for y, zz in ((.47, .56), (.50, .70), (.53, .84)): solid(m, o, o + d*L, y, y + .035, z + zz, z + zz + .10, 'timber', G, bottom=True)
    for s in (.18, L - .18): p = lambda y, zz: (*(o + d*s + n*y), z + zz); tube(m, [p(.02, 0), p(.05, .22), p(.02, .41), p(.45, .40), p(.50, .60), p(.56, .95)], .018, 'greeniron', 5); tube(m, [p(.45, .40), p(.43, .2), p(.52, 0)], .018, 'greeniron', 5)
    ring(o, o + d*L, 0, .55, z, z + .45)
def bollard(m, c, z): lathe(m, [(.045, 0), (.045, .92), (.040, .95), (.0, .955)], (*c, z), 'steelpost', 10); POSTS.append([float(c[0]), float(c[1]), .06, float(z), float(z) + .95])

PED = V(678.38, -463.93)
def garden(M):
    """Santa Luzia, the upper garden: edge with tiled planters, pergola and vines, beds."""
    m, g, z = M['luzia_garden'], M['luzia_plants'], Z.Z_GARDEN; line = [V(674.0, -482.1), V(688.2, -470.5), V(703.1, -463.1)]; H = .92
    for k, (a, b) in enumerate(zip(line, line[1:])):
        d = (b - a)/np.hypot(*(b - a)); n = left(d); L = np.hypot(*(b - a)); N = round(L/3.3); w = L/N
        upright(m, a - n*.02, b - n*.02, 32., z + H - .10, 'whitewash', tint=LIME); stop(a, b, .97, z, z + 3)
        for i in range(N):
            p, q = a + d*w*i, a + d*w*(i + 1); seat = i % 3 == 1; e0, e1 = p, q
            if seat:                                                                    # a tiled bench let into the planter
                p, q = p + d*.55, q - d*.55; solid(m, e0, p, 0, .95, z - .3, z + H - .09, 'azulejo', top='lioz'); solid(m, q, e1, 0, .95, z - .3, z + H - .09, 'azulejo', top='lioz')
                upright(m, q + n*.48, p + n*.48, z, z + .12, 'lioz'); tiled(m, q + n*.48, p + n*.48, z + .45, z + H - .09); solid(m, p, q, .46, .95, z - .3, z + .45, 'azulejo', (.97, .97, .95)); solid(m, p, q, .44, .98, z + .45, z + .50, 'coping', STONE, bevel=.012)
                solid(m, p, q, -.05, .50, z + H - .09, z + H, 'coping', STONE, bottom=True, bevel=.012)
                for u, v in ((e0, p), (q, e1)): solid(m, u - d*.03, v + d*.03, -.05, 1., z + H - .09, z + H, 'coping', STONE, bottom=True, bevel=.012); tiled(m, v + n*.955, u + n*.955, z + .12, z + H - .09)
            else:
                upright(m, q + n*.97, p + n*.97, z - .1, z + .12, 'lioz', tint=OLD); tiled(m, q + n*.95, p + n*.95, z + .12, z + H - .09, w*i)
                for t0, t1 in ((-.05, .24), (.66, 1.)): solid(m, p, q, t0, t1, z + H - .09, z + H, 'coping', STONE, bottom=True, bevel=.012)
                quad(m, [(*(p + n*.2), z + H - .14), (*(q + n*.2), z + H - .14), (*(q + n*.7), z + H - .14), (*(p + n*.7), z + H - .14)], 'soil', None, (.36, .28, .20))
                for _ in range(9): c = p + d*R.uniform(.2, w - .2) + n*R.uniform(.3, .6); card(g, (*c, z + H - .16), (*R.normal(0, 1, 2), .1), (0, 0, 1), .45, .30, TWIG, 'twigs', (.9, 1, .8))
        for i in range(N + 1):
            p = a + d*min(max(w*i, .3), L - .3)
            if k and i == 0: continue
            column(m, p + n*.70, z + H, 2.12); c = p + n*3.75; column(m, c, z + .74, 2.30)
            if i < N and i % 3 != 2:                                                    # low tiled walls between the inner columns, every third bay stays open
                q = a + d*min(w*(i + 1), L - .3); solid(m, p, q, 3.53, 3.97, z - .2, z + .12, 'lioz', OLD); tiled(m, p + n*3.55, q + n*3.55, z + .12, z + .66); tiled(m, q + n*3.95, p + n*3.95, z + .12, z + .66); solid(m, p - d*.24, q + d*.24, 3.50, 4.0, z + .66, z + .74, 'coping', STONE, bottom=True, bevel=.012); ring(p, q, 3.53, 3.97, z, z + .74)
            else: solid(m, p - d*.24, p + d*.24, 3.51, 3.99, z - .2, z + .74, 'lioz', STONE); ring(p - d*.24, p + d*.24, 3.51, 3.99, z, z + 3)
        for i in range(2, N, 3):
            for e in (.55, w - .55): c = a + d*(w*i + e) + n*4.35; lathe(m, [(.19, 0), (.19, .10), (.155, .14), (.15, .80), (.175, .83), (.175, .88), (.11, .97), (.0, 1.02)], (*c, z), 'lioz', 14, STONE); POSTS.append([float(c[0]), float(c[1]), .2, z, z + 1])
        roof_beams(m, a, b, .70, 3.75, z + 3.04, tint=(.075, .055, .042)); vines(g, a, b if k == 0 else a + d*L*.55, .70, 3.75, z + 3.2, int((420, 260)[k]), .95)
        for i in range(1, N, 2): lamp(m, a + d*w*(i + .5) + n*4.55, z, 3.6)
    beds = json.loads((HERE / 'data/beds.json').read_text())
    for b in beds:
        rim(m, b, z); p = np.array(b[:-1]); c0, c1 = p.min(0), p.max(0); mid = p.mean(0); pts, big = [], []
        size = abs(sum(u[0]*v[1] - v[0]*u[1] for u, v in zip(p, np.roll(p, -1, 0))))/2
        for _ in range(900):                                                            # the big bushes stand near the rim, mostly at the corners
            q = R.uniform(c0, c1)
            if len(big) < max(1, round(size/6.5)) and inside(q, p) and .85 < np.min(np.hypot(*(p - q).T)) < 1.35 and all(np.hypot(*(q - o[:2])) > 2. for o in big) and np.hypot(*(q - PED)) > 1.6: big.append((*q, R.uniform(.44, .66)))
        for x, y, e in big: shrub(g, (x, y, z), e, e*R.uniform(1.45, 1.75))
        for _ in range(3500):
            q = R.uniform(c0, c1)
            if inside(q, p) and np.hypot(*(q - PED)) > .8 and np.min(np.hypot(*(p - q).T)) > .45 and all(np.hypot(q[0] - o[0], q[1] - o[1]) > o[2] + .1 for o in big) and all(np.hypot(*(q - o)) > R.uniform(.27, .43) for o in pts): pts.append(q)
        for j, q in enumerate(pts):
            u = R.random(); wave = .5 + .5*math.sin(q[0]*1.3 + 2*math.sin(q[1]*.9))      # taller and barer places, not an even carpet
            if u > .55: rose(g, (*q, z), R.uniform(.34, .50) + .26*wave, 0 if u < .86 else int(R.integers(1, 4)))
            if u < .012: topiary(g, (*q, z), R.uniform(.75, 1.0), .16)
        P, L = np.vstack([p, p[:1]]), np.r_[0, np.cumsum(np.hypot(*(np.roll(p, -1, 0) - p).T))]
        line_ = [e + (mid - e)/np.hypot(*(mid - e))*.24 for e in (V(np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])) for t in np.arange(0, L[-1] + .1, .16))]      # one dense body under the twigs, not a row of balls
        runs_ = np.split(np.arange(len(line_)), np.flatnonzero(np.diff([inside(q, p) for q in line_])) + 1)
        for run in runs_:
            if len(run) > 2 and inside(line_[run[0]], p): tube(g, [(*(line_[i] + R.normal(0, .015, 2)), z + .13 + R.uniform(-.02, .02)) for i in run], [R.uniform(.12, .19) for _ in run], 'hedge', 8, True, (.24, .27, .16))
        for t in np.arange(0, L[-1], .21):                                              # low hedge along the rim, half of it dry
            e = V(np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])); q = e + (mid - e)/np.hypot(*(mid - e))*.24; k = R.uniform(.7, 1.05)
            if inside(q, p): [card(g, (*(q + R.normal(0, .05, 2)), z + .04), (*R.normal(0, 1, 2), 0), (0, 0, 1), .40, R.uniform(.34, .52), TWIG, 'twigs', (min(1, k*1.45), k*1.12, k*.62) if R.random() < .6 else (k, k, k*.9)) for _ in range(3)]
        n = np.roll(p, -1, 0) - p; WALLS.extend([[round(float(v), 2) for v in (*p[(i + 1) % len(p)], *p[i], z, z + .3)] for i in range(0, len(p)) if np.hypot(*n[i]) > .3])
    for c, t in (((669.6, -463.4), -.9), ((683.8, -457.6), -.52), ((692.2, -459.4), 2.63), ((679.0, -469.6), .73)): wood_bench(m, c, t, z)
    c = PED; d = V(math.cos(.175), math.sin(.175))      # pedestal of the bust (church_bust.py stands on it)
    P = lambda r, z0, z1, **k: solid(m, c - d*r, c + d*r, -r, r, z0, z1, 'lioz', STONE, **k)
    P(.55, z - .1, z + .28, bevel=.03); P(.36, z + .28, z + .55, bevel=.05); P(.25, z + .55, 47.26); ring(c - d*.55, c + d*.55, -.55, .55, z, z + 2)
    blossom(g, [(V(x, y, z + h), r) for x, y, h, r in ((675.3, -457.9, 2.9, (1.6, .9, 1.8)), (677.6, -457.3, 4.7, (2.2, 1.1, 1.5)), (680.5, -457.1, 3.7, (2.1, 1.2, 1.4)), (682.9, -456.4, 3.0, (1.7, 1.1, 1.1)), (679.0, -457.6, 2.3, (1.3, .8, 1.0)), (674.2, -458.7, 1.3, (.8, .6, .9)), (676.6, -457.6, 3.6, (2.0, 1.0, 1.6)), (679.3, -457.3, 3.9, (2.0, 1.0, 1.5)), (681.8, -456.7, 3.6, (1.8, 1.0, 1.3)))], 1150, (.88, .84, 1.18), green=.6)
    for foot, path in (((675.9, -458.4), [(-.2, .1, .9), (.3, .4, 2.0), (1.2, .8, 3.3), (2.6, 1.0, 4.3)]), ((676.3, -458.6), [(.25, .0, 1.0), (.2, .5, 2.2), (-.4, .7, 3.2)])):      # two old stems (photo 212)
        tube(g, [(*foot, z - .05)] + [(foot[0] + x, foot[1] + y, z + h) for x, y, h in path], [.12] + list(np.linspace(.09, .035, len(path))), 'timber', 7, tint=(.30, .24, .18)); POSTS.append([*foot, .14, z, z + 2])
    blossom(g, [(V(694.6, -452.2, z + 2.4), (1.7, 1.3, 1.1)), (V(696.0, -453.2, z + 1.9), (1.3, 1.2, .9))], 260, green=.40); tube(g, [(695.0, -452.4, z - .05), (694.8, -452.3, z + 1.7)], [.10, .06], 'timber', 7, tint=(.24, .19, .14))
    a, b = V(703.1, -463.1), V(696.2, -450.4); solid(m, a, b, 0, .35, 32., z + .55, 'whitewash', LIME); solid(m, a, b, -.04, .39, z + .55, z + .63, 'coping', STONE, bevel=.012, bottom=True); railing(m, [tuple(a + left((b - a)/np.hypot(*(b - a)))*.17), tuple(b + left((b - a)/np.hypot(*(b - a)))*.17)], z + .63, .5, 'bars', 'iron'); stop(a, b, .35, z, z + 3)

def pool(M):
    """The lower terrace with the long basin, its own pergola and the white wall under the cafe."""
    m, g, z = M['luzia_pool'], M['luzia_plants'], Z.Z_POOL; p = [V(*q) for q in Z.POOL]; p = p if sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else p[::-1]; c = sum(p)/4
    for a, b in zip(p, p[1:] + p[:1]):
        d = (b - a)/np.hypot(*(b - a)); n = left(d); solid(m, a, b, 0, .42, z - .25, z + .30, 'lioz', STONE, bevel=.012); upright(m, b + n*.42, a + n*.42, z - .7, z + .29, 'lioz', tint=(.35, .75, .78)); stop(b, a, -.02, z, z + .3)
    q = [a + ((p[(i + 1) % 4] - a)/np.hypot(*(p[(i + 1) % 4] - a)) + (p[i - 1] - a)/np.hypot(*(p[i - 1] - a)))*.42 for i, a in enumerate(p)]; quad(m, [(*v, z + .14) for v in q], 'water'); d = (p[1] - p[0])/np.hypot(*(p[1] - p[0]))
    s = min(range(4), key=lambda i: (p[i] + p[(i + 1) % 4])[1]); e = (p[s] + p[(s + 1) % 4])/2; d = (p[(s + 1) % 4] - p[s])/np.hypot(*(p[(s + 1) % 4] - p[s])); solid(m, e - d*.3, e + d*.3, -.52, .14, z - .1, z + .60, 'lioz', (.80, .76, .68), bevel=.015); solid(m, e - d*.34, e + d*.34, -.56, .18, z + .60, z + .68, 'coping', STONE, bevel=.012); ring(e - d*.34, e + d*.34, -.56, .18, z, z + .7)
    a, b = V(654.9, -509.4), V(662.6, -491.8); d = (b - a)/np.hypot(*(b - a)); n = left(d); L = np.hypot(*(b - a)); N = 6; w = (L - .8)/N
    upright(m, a - n*.02, b - n*.02, 30., z + .85, 'whitewash', tint=PAINT); solid(m, a, b, 0, .36, z - .2, z + .85, 'whitewash', PAINT); tiled(m, b + n*.37, a + n*.37, z + .12, z + .85); solid(m, a, b, -.04, .42, z + .85, z + .93, 'coping', STONE, bottom=True, bevel=.012); railing(m, [tuple(a + n*.18), tuple(b + n*.18)], z + .93, .38, 'bars', 'iron'); stop(a, b, .37, z, z + 3); solid(m, a, b, 3.15, 3.40, z - .2, z + .10, 'kerb', STONE)
    for i in range(N + 1):
        r = a + d*(.4 + w*i); solid(m, r - d*.17, r + d*.17, .04, .38, z, z + 2.86, 'whitewash', PAINT); column(m, r + n*2.85, z + .02, 2.84, .15, False); POSTS.append([*map(float, r + n*2.85), .2, z, z + 3])
    roof_beams(m, a, b, .21, 2.85, z + 2.86)
    top = Z.Z_GARDEN + .03; W = [V(662.9, -487.0), V(657.9, -484.8), V(655.9, -484.0), V(*Z.POOL_STEPS[1])]                              # white wall under the cafe terrace, seen from the pool
    for a, b, h in ((W[0], W[1], z + 2.2), (W[1], W[2], z + 2.2), (W[2], W[3], z + 2.2)): solid(m, b, a, -.25, 0, z - .3, h, 'whitewash', PAINT); solid(m, b, a, -.30, .05, h, h + .08, 'coping', STONE, bottom=True, bevel=.012); stop(a, b, .27, z, z + 3)
    a, b = V(658.9, -485.24), V(655.4, -483.78); d = (b - a)/np.hypot(*(b - a)); o = left(d)*.262; n = left(d); solid(m, a, b, .24, .34, z + .28, z + 2.36, 'coping', STONE, bottom=True); upright(m, b - d*.06 + n*.35, a + d*.06 + n*.35, z + .34, z + 2.30, 'azulejo', tint=(.50, .80, .72), step=99); e = (a + b)/2 + o; lathe(m, [(.10, 0), (.30, .12), (.42, .24), (.44, .28), (.38, .27), (.05, .20)], (*(e + left(d)*.12), z + .62), 'lioz', 16, STONE); solid(m, a, b, .26, .80, z - .1, z + .30, 'lioz', STONE, bevel=.015)
    a, b = V(655.0, -483.6), V(652.8, -482.65); d = (b - a)/np.hypot(*(b - a)); o = left(d)
    for i in range(8):
        q = a + (b - a)*(i + float(R.uniform(.1, .9)))/8 + o*.55; h = float(R.uniform(.5, 1.5)); k = float(R.uniform(.8, 1.2))
        for _ in range(4): card(g, (*q, z - .03), (*R.normal(0, 1, 2), .1), (*R.normal(0, .22, 2), 1), h*.55, h, TWIG, 'twigs', (k, k*R.uniform(.85, 1.), k*.7))
    e0, e1 = V(658.6, -484.2), V(653.4, -481.97); e = (e1 - e0)/np.hypot(*(e1 - e0)); solid(m, e0, e1, 1.05, 1.42, z + .36, z + .46, 'lioz', STONE, bottom=True, bevel=.01); [solid(m, e0 + e*t, e0 + e*(t + .22), 1.12, 1.36, z - .1, z + .36, 'lioz', STONE) for t in (.4, 2.6, 4.9)]
    blossom(g, [(V(660.6, -488.9, z + 4.0), (3.4, 3.1, 2.0)), (V(658.4, -487.6, z + 3.2), (2.2, 2.1, 1.4)), (V(660.9, -489.3, z + 5.2), (2.4, 2.2, 1.3)), (V(661.4, -491.8, z + 3.9), (2.0, 2.2, 1.1)), (V(659.4, -491.0, z + 3.0), (1.7, 1.7, 1.1))], 1500); tube(g, [(661.2, -488.6, z - .05), (661.0, -488.7, z + 1.), (660.7, -488.9, z + 2.4)], [.13, .10, .07], 'timber', 7, tint=(.24, .19, .14)); POSTS.append([661.2, -488.6, .2, z, z + 2])
    for a, b, h in ((V(643.3, -493.8), V(647.2, -486.2), 41.62), (V(647.2, -486.2), V(649.9, -481.4), 42.20)): solid(m, a, b, -.02, .30, z - .3, h, 'blocks', (.80, .84, .90)); solid(m, a, b, -.06, .34, h, h + .08, 'coping', STONE, bottom=True, bevel=.012); stop(b, a, .04, z, h); stop(a, b, .32, z, h)      # low wall towards the path that climbs beside the street
    for _ in range(16): q = V(R.uniform(638.5, 651), R.uniform(-522, -513)); P = np.array(Z.POOL_GARDEN); inside(q, P) and bush(g, (*q, z + .4), R.uniform(.4, .9), .85, 26)
    crown = [(657.2, -474.6), (661.4, -469.3)]                                                                                         # cafe terrace: parapet and railing on its free sides
    C = [V(657.6, -474.8), V(666.9, -486.1), V(667.4, -486.9), V(672.7, -483.1), V(674.0, -482.1)]
    for a, b in zip(C, C[1:]): solid(m, a, b, 0, .22, top - 4.5, top + .28, 'whitewash', PAINT); solid(m, a, b, -.03, .25, top + .28, top + .34, 'coping', STONE, bottom=True, bevel=.01); n = left((b - a)/np.hypot(*(b - a))); railing(m, [tuple(a + n*.11), tuple(b + n*.11)], top + .34, .62, 'bars', 'iron'); stop(a, b, .24, top, top + 3)
    d = (C[1] - C[0])/np.hypot(*(C[1] - C[0])); n = -left(d); a, b = C[0] + d*.9, C[1] - d*2.2      # the cafe under the terrace: dark glazed front, awning (photo 1111)
    for i in range(5): p = a + (b - a)*(i + .12)/5; q = a + (b - a)*(i + .88)/5; solid(m, q, p, -.02, .05, 41.9, 44.0, 'timber', (.035, .035, .034)); solid(m, q, p, -.02, .09, 44.0, 44.1, 'coping', STONE, bottom=True)
    p, q, f = [(*(c + n*t), h) for c in (a, b) for t, h in ((.02, 44.55), (1.7, 44.15), (1.7, 43.9))][:3], [(*(b + n*t), h) for t, h in ((.02, 44.55), (1.7, 44.15), (1.7, 43.9))], (.92, .91, .88)
    for k in (0, 1): F_ = [p[k], p[k + 1], q[k + 1], q[k]]; quad(m, F_, 'whitewash', None, f); quad(m, F_[::-1], 'whitewash', None, f)
    a, b = V(661.5, -469.6), V(657.6, -474.8); solid(m, a, b, 0, .22, top - 3, top + .28, 'whitewash', PAINT); solid(m, a, b, -.03, .25, top + .28, top + .34, 'coping', STONE, bottom=True, bevel=.01); n = left((b - a)/np.hypot(*(b - a))); railing(m, [tuple(a + n*.11), tuple(b + n*.11)], top + .34, .62, 'bars', 'iron'); stop(a, b, .24, top, top + 3)

def retaining(M, name='se_wall', heights='wall.json'):
    """Retaining wall of the square before the Se, over the lane below (heights: data/wall.json from floors.py); the same under Rua da Saudade. No photo of it: old stained plaster, stone coping, plain iron railing."""
    m = M[name]; P = json.loads((HERE / 'data' / heights).read_text()); s = 0.; T = (.78, .74, .66)
    for (x0, y0, z0, l0), (x1, y1, z1, l1) in zip(P, P[1:]):
        a, b = V(x0, y0), V(x1, y1); L = float(np.hypot(*(b - a)))
        if L < .05: continue
        n = left((b - a)/L); lo = min(l0, l1) - .8; z = max(z0, z1) + .02; o = -n*.30; H = [lo, lo + 1.6, z]
        for h0, h1 in zip(H, H[1:]): k = .72 if h0 == lo else 1; quad(m, [(*(a + o), h0), (*(b + o), h0), (*(b + o), h1), (*(a + o), h1)], 'whitewash', [(s, h0), (s + L, h0), (s + L, h1), (s, h1)], tuple(k*t for t in T))
        solid(m, a, b, -.36, .10, z - .05, z + .12, 'coping', STONE, bottom=True, bevel=.012, s=s); railing(m, [tuple(a - n*.13), tuple(b - n*.13)], z + .12, .95, 'bars', 'iron'); stop(a, b, .14, z - 1, z + 3); stop(b, a, .36, lo, z + 1); s += L

def limoeiro(M):
    """Largo do Limoeiro: wall under the terrace, stair wall and railings (zones.FLIGHT; the laser gives places and heights, no photo: old sandstone, stone coping)."""
    m = M['limoeiro']; f = Z.FLIGHT; x0, x1, y0, y1, lo, hi = (f[k] for k in ('x0', 'x1', 'y0', 'y1', 'low', 'high')); T = (.86, .83, .76); foot = lo - .5; face = lambda y: 626.15 + (y + 552.23)*3.32/14.21 + .1      # the house front on the right
    solid(m, (x1, y0), (612.0, y0), .0, .45, foot, hi + .02, 'blocks', T)
    solid(m, (x1 - .1, y0), (612.0, y0), -.05, .5, hi + .02, hi + .14, 'coping', STONE, bottom=True, bevel=.015); railing(m, [(612.1, y0 - .2), (x1 - .1, y0 - .2)], hi + .14, .92, 'bars', 'iron'); stop((x1, y0), (612.0, y0), .5, hi - .5, hi + 3); stop((612.0, y0), (x1, y0), .05, foot, hi + .1)
    e = face(y1); solid(m, (e, y1), (x1, y1), -.30, .0, foot, hi + .86, 'blocks', T); solid(m, (e, y1), (x1 - .05, y1), -.35, .05, hi + .86, hi + .96, 'coping', STONE, bottom=True, bevel=.015); stop((e, y1), (x1, y1), .05, hi - .5, hi + 3); stop((x1, y1), (e, y1), .35, foot, hi + .9)
    rise = (hi - lo)/(x1 - x0); n = 8                                                       # the stair's outer wall, its top .8 m over the steps
    for i in range(n):
        a, b = x0 + (x1 - x0)*i/n, x0 + (x1 - x0)*(i + 1)/n; h0, h1 = lo + .8 + (a - x0)*rise, lo + .8 + (b - x0)*rise; o, q = y1 + .30, y1
        for y, p in ((o, (b, a)), (q, (a, b))): z_ = dict([(a, h0), (b, h1)]); k = .8 if y == o else .9; [quad(m, [(p[0], y, u0[0]), (p[1], y, u0[1]), (p[1], y, u1[1]), (p[0], y, u1[0])], 'blocks', [(p[0] - x0, u0[0] - foot), (p[1] - x0, u0[1] - foot), (p[1] - x0, u1[1] - foot), (p[0] - x0, u1[0] - foot)], tuple(v*w for v in T)) for u0, u1, w in (((foot, foot), (lo + .45, lo + .45), k), ((lo + .45, lo + .45), (z_[p[0]], z_[p[1]]), 1))]
        for (y, s) in ((q - .04, 1), (o + .04, -1)): p = [(a, y, h0), (b, y, h1), (b, y, h1 + .1), (a, y, h0 + .1)]; quad(m, p[::s], 'coping', None, STONE)
        quad(m, [(a, q - .04, h0 + .1), (b, q - .04, h1 + .1), (b, o + .04, h1 + .1), (a, o + .04, h0 + .1)], 'coping', None, STONE)
        stop((b, q), (a, q), .05, h0 - 1.2, h1 + .5); stop((a, o), (b, o), .05, foot, h0)
    solid(m, (x0 - .32, y1 - .06), (x0 + .02, y1 - .06), .0, .42, foot, lo + 1.02, 'blocks', T, bevel=.02); solid(m, (x0 - .36, y1 - .10), (x0 + .06, y1 - .10), .0, .50, lo + 1.02, lo + 1.12, 'coping', STONE, bottom=True, bevel=.015)      # post at its foot

def door(a, b, half=0.):
    """Where the passage under the roof terrace (zones.PASSAGE) meets the wall a-b: its two sides as distances along the wall, or None."""
    p, q = V(*Z.PASSAGE['west']), V(*Z.PASSAGE['east']); d = (q - p)/np.hypot(*(q - p)); n = left(d); L = np.hypot(*(b - a)); e = (b - a)/L; k = e @ n
    if abs(k) < .3 or min((a - p) @ d, (b - p) @ d) > np.hypot(*(q - p)) + 3 or max((a - p) @ d, (b - p) @ d) < -3: return None
    t = sorted((s*Z.PASSAGE['half'] - (a - p) @ n)/k for s in (-1, 1)); t = [min(max(v, 0.), L) for v in t]; return t if t[1] - t[0] > .02 else None
def under_terrace(m, a, b):
    """Wall of the roof terrace, open where the passage goes through."""
    L = np.hypot(*(b - a)); e = (b - a)/L; t = door(a, b); top = Z.Z_MIRA + .18
    if t is None: solid(m, a, b, 0, .25, 30., top, 'whitewash', LIME); return
    for u, v in ((0, t[0]), (t[1], L)):
        if v - u > .02: solid(m, a + e*u, a + e*v, 0, .04, 30., Z.Z_MIRA - .1, 'whitewash', LIME, s=u); solid(m, a + e*u, a + e*v, 0, .25, Z.Z_MIRA - .1, top, 'whitewash', LIME, s=u)      # thin below: its end would stand in the slanting passage
    solid(m, a + e*t[0], a + e*t[1], 0, .25, Z.PASSAGE['top'], Z.Z_MIRA - .1, 'whitewash', LIME, bottom=True, s=t[0]); solid(m, a + e*t[0], a + e*t[1], 0, .25, Z.Z_MIRA - .1, top, 'whitewash', LIME, s=t[0]);      # corners at the same heights as beside it: the dirt is reckoned per corner
    solid(m, a + e*t[0], a + e*t[1], 0, .25, 30., min(Z.PASSAGE['z']) - .06, 'whitewash', LIME, s=t[0])
def frames(m):
    """Old stone round both mouths of the passage: jambs, lintel, threshold; and a stone string beside the stairs of Rua Norberto de Araujo, where loose cobbles showed between treads and wall."""
    Q = [V(*c) for c in Z.MIRADOURO]; h, top = Z.PASSAGE['half'], Z.PASSAGE['top']; p, q = V(*Z.PASSAGE['west']), V(*Z.PASSAGE['east']); d = (q - p)/np.hypot(*(q - p)); n = left(d); w = .26
    for a, b, c, z in ((Q[1], Q[2], p, Z.PASSAGE['z'][0]), (Q[6], Q[7], q, Z.PASSAGE['z'][1])):
        e = (b - a)/np.hypot(*(b - a)); mid = a + e*((c - a) @ e); r = h/abs(e @ n)          # the passage crosses the wall at a slant
        for s in (-1, 1): u, v = sorted((s*r, s*(r + w))); [solid(m, mid + e*u, mid + e*v, -.05, .16, z0, z1, 'coping', k, bevel=.012, s=s*3 + z0) for z0, z1, k in ((z - .7, z + .62, STONE), (z + .62, z + 1.5, OLD), (z + 1.5, top, STONE))]
        solid(m, mid - e*(r + w + .06), mid + e*(r + w + .06), -.06, .16, top, top + .30, 'coping', OLD, bottom=True, bevel=.012); solid(m, mid - e*(r - .005), mid + e*(r - .005), -.10, .22, z - .7, z + .012, 'coping', STONE, bevel=.01)
    a, b = Q[0], Q[1]; e = (b - a)/np.hypot(*(b - a)); g = left(e); T = FL['T'][np.isin(FL['M'], ('cubes', 'step'))].reshape(-1, 3); L = np.hypot(*(b - a)); z = []
    ts = np.linspace(1.2, L, 9)
    for t in ts: k = np.hypot(*(T[:, :2] - (a + e*t - g*.2)).T) < .55; z.append(T[k & (T[:, 2] < 43.2), 2].max() if (k & (T[:, 2] < 43.2)).any() else np.nan)
    z = np.interp(ts, ts[np.isfinite(z)], np.array(z)[np.isfinite(z)]); z = np.polyval(np.polyfit(ts, z, 1), ts) + .10
    for t0, t1, z0, z1 in zip(ts, ts[1:], z, z[1:]): c0, c1, f0, f1 = a + e*t0, a + e*t1, a + e*t0 - g*.34, a + e*t1 - g*.34; quad(m, [(*f0, z0), (*f1, z1), (*c1, z1), (*c0, z0)], 'coping', [(t0, 0), (t1, 0), (t1, .34), (t0, .34)], STONE); quad(m, [(*f0, z0 - .6), (*f1, z1 - .6), (*f1, z1), (*f0, z0)], 'coping', [(t0, -.6), (t1, -.6), (t1, 0), (t0, 0)], OLD)
    quad(m, [(*f1, z1 - .6), (*c1, z1 - .6), (*c1, z1), (*f1, z1)], 'coping', [(0, 0), (.34, 0), (.34, .6), (0, .6)], OLD); print('stone string beside the stairs, slope', round(float((z[-1] - z[0])/(ts[-1] - ts[0])), 2), 'ends at', round(float(z[-1]), 2))
def passage(m, m2):
    """Walls and ceiling of the passage, painted darker towards the middle (the page lights every face with the whole sky); railings of the stairs behind it."""
    p, q = V(*Z.PASSAGE['west']), V(*Z.PASSAGE['east']); d = (q - p)/np.hypot(*(q - p)); n = left(d); h, L, N = Z.PASSAGE['half'], np.hypot(*(q - p)), 6; z0, z1 = min(Z.PASSAGE['z']) - .3, Z.PASSAGE['top']; Q = [V(*c) for c in Z.MIRADOURO]; ends = []
    for s in (-1, 1):                                                                        # where this side meets the terrace's walls
        c = p + n*s*h; hits = []
        for a, b in zip(Q, Q[1:] + Q[:1]):
            e = b - a; k = d[0]*e[1] - d[1]*e[0]
            if abs(k) > 1e-6:
                t, u = ((a - c)[0]*e[1] - (a - c)[1]*e[0])/k, ((a - c)[0]*d[1] - (a - c)[1]*d[0])/k
                if -.001 <= u <= 1.001: hits.append(t)
        ends.append((max(v for v in hits if v < L/2), min(v for v in hits if v > L/2)))
    at = lambda s, f: p + n*s*h + d*(ends[0 if s < 0 else 1][0]*(1 - f) + ends[0 if s < 0 else 1][1]*f); shade = lambda f: tuple(v*(.13 + .55*abs(2*f - 1)**1.6) for v in LIME)      # smooth from corner to corner: one tone per piece stood there as stripes
    for i in range(N):
        f, g = i/N, (i + 1)/N; k, l = shade(f), shade(g)
        for s in (-1, 1):
            a, b = (at(s, f), at(s, g)) if s < 0 else (at(s, g), at(s, f)); quad(m, [(*b, z0), (*a, z0), (*a, z1), (*b, z1)], 'whitewash', [(L*(g if s < 0 else f), z0), (L*(f if s < 0 else g), z0), (L*(f if s < 0 else g), z1), (L*(g if s < 0 else f), z1)], [l, k, k, l] if s < 0 else [k, l, l, k])
        quad(m, [(*at(-1, f), z1), (*at(1, f), z1), (*at(1, g), z1), (*at(-1, g), z1)], 'whitewash', None, [k, k, l, l])
    for s in (-1, 1): a, b = at(s, 0), at(s, 1); stop(*((a, b) if s < 0 else (b, a)), 0, z0, z1)
    a, b = (V(*c) for c in Z.PASSAGE_STEPS['line']); d = (b - a)/np.hypot(*(b - a)); n = left(d); L = np.hypot(*(b - a)); w = Z.PASSAGE_STEPS['width']/2 - .07; zs = [v if v is not None else 35.6 for v in Z.PASSAGE_STEPS['z']]; f = lambda t: float(np.interp(t, Z.PASSAGE_STEPS['s'], zs)); ts = np.linspace(.3, L - .3, 10)
    N = 31; o = n*(w + .085)
    for i in range(N):      # closed below the treads: the yard lies up to 5 m lower
        u, v = a + d*L*i/N, a + d*L*(i + 1)/N; z = f(L*(i + 1)/N) - .1
        if z > 33.9: upright(m, u - o, v - o, 33.4, z, 'whitewash', L*i/N, LIME); upright(m, v + o, u + o, 33.4, z, 'whitewash', L*i/N, LIME)
    for (x0, y0, z0), (x1, y1, z1) in zip(Z.YARD_WALL, Z.YARD_WALL[1:]):      # low wall between the lane and the roofs below
        u, v = V(x0, y0), V(x1, y1); k = max(1, round(math.dist(u, v)/2.4))
        for i in range(k): g, h_ = u + (v - u)*i/k, u + (v - u)*(i + 1)/k; t = max(z0 + (z1 - z0)*i/k, z0 + (z1 - z0)*(i + 1)/k) + .82; solid(m, g, h_, 0, .3, 30., t, 'whitewash', LIME); solid(m, g, h_, -.03, .33, t, t + .07, 'coping', STONE, bottom=True, bevel=.012)
        stop(u, v, .33, z1 - 3, z1 + 3); stop(v, u, .05, 28, z1 + .8)
    for s in (-1, 1):
        ts = np.linspace(.3, L - (1.5 if s > 0 else .3), 10)      # the street leaves on the left, before the last treads
        c = [(a + n*s*w + d*t, f(t)) for t in ts]
        for up in (.92, .5): tube(m2, [(*u, z + up) for u, z in c], .02 if up > .9 else .012, 'iron', 6)
        for u, z in c: tube(m2, [(*u, z - .15), (*u, z + .92)], .016, 'iron', 5)
        for (u, z), (v, y) in zip(c, c[1:]): stop(*((u, v) if s < 0 else (v, u)), 0, min(z, y) - .4, max(z, y) + 1)

def portas(M):
    """Portas do Sol: the open square's edge over the roofs, the roof terrace beside the stairs, the lower cafe terrace."""
    m = M['portas_edge']; zp = Z.z_portas
    E = [V(683.4, -367.7), V(710.5, -408.4), V(710.1, -411.3), V(706.8, -424.4), V(707.4, -426.0), V(701.8, -429.5), V(700.4, -430.3)]; E = E[::-1]
    for a, b in zip(E, E[1:]):
        d = (b - a)/np.hypot(*(b - a)); L = np.hypot(*(b - a)); N = max(1, round(L/6))
        for i in range(N): p, q = a + d*L*i/N, a + d*L*(i + 1)/N; z = max(zp(*p), zp(*q)); solid(m, p, q, 0, .42, 30., z + .42, 'whitewash', LIME); solid(m, p, q, -.05, .47, z + .42, z + .52, 'coping', STONE, bottom=True, bevel=.015); n = left(d); railing(m, [tuple(p + n*.21), tuple(q + n*.21)], z + .52, .56, 'bars', 'steelpost', .13)
        stop(a, b, .45, 40, 47)
    Q = [V(*q) for q in Z.MIRADOURO]; Q = Q if sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(Q, Q[1:] + Q[:1])) > 0 else Q[::-1]
    for a, b in zip(Q, Q[1:] + Q[:1]):
        if np.hypot(*((a + b)/2 - V(697.6, -430.15))) < 1.5: continue                                                                 # open towards the square
        under_terrace(m, a, b); solid(m, a, b, -.03, .28, Z.Z_MIRA + .18, Z.Z_MIRA + .26, 'coping', STONE, bottom=True, bevel=.012); n = left((b - a)/np.hypot(*(b - a))); railing(m, [tuple(a + n*.12), tuple(b + n*.12)], Z.Z_MIRA + .26, .84, 'bars', 'steelpost', .12); stop(a, b, .27, Z.Z_MIRA, Z.Z_MIRA + 3)
    m = M['portas_lower']; zl = Z.Z_LOWER; W = [V(713.8, -396.9), V(716.9, -403.5), V(727.9, -400.3), V(735.3, -397.7), V(731.4, -389.6), V(739.1, -385.9), V(735.2, -377.9), V(729.5, -366.9), V(725.5, -352.0)]
    for a, b in zip(W, W[1:]): solid(m, a, b, 0, .3, 24., zl + .5, 'whitewash', LIME); solid(m, a, b, -.03, .33, zl + .5, zl + .58, 'coping', STONE, bottom=True, bevel=.012); n = left((b - a)/np.hypot(*(b - a))); railing(m, [tuple(a + n*.15), tuple(b + n*.15)], zl + .58, .48, 'bars', 'iron', .13); stop(a, b, .33, zl, zl + 3)
    for a, b, h in ((V(725.5, -352.0), V(717.2, -354.36), 39.95), (V(717.2, -354.36), V(711.4, -356.0), 41.55), (V(711.4, -356.0), V(706.2, -352.14), 42.25), (V(706.2, -352.14), V(695.5, -344.2), 42.95), *((V(*Z.LOWER[i]), V(*Z.LOWER[i - 1]), 43.05) for i in (3, 2, 1))):      # its high side: retaining wall of the street above
        solid(m, a, b, 0, .3, 34., h, 'whitewash', LIME); solid(m, a, b, -.03, .33, h, h + .08, 'coping', STONE, bottom=True, bevel=.012); n = left((b - a)/np.hypot(*(b - a))); railing(m, [tuple(a + n*.15), tuple(b + n*.15)], h + .08, .75, 'bars', 'iron', .13); stop(a, b, .33, zl, zl + 3); stop(b, a, .05, 34, h + 2)
    passage(m, m); frames(m)
    for a, b in ((V(714.2, -399.0), V(713.5, -404.3)), (V(713.5, -404.3), V(713.4, -410.3)), (V(713.4, -410.3), V(711.75, -410.8))): solid(m, b, a, 0, .25, 34., 37.4, 'whitewash', LIME); solid(m, b, a, -.03, .28, 37.4, 37.48, 'coping', STONE, bottom=True, bevel=.012); stop(b, a, .28, 35, 39)      # over the drop beside the upper end of Beco de Santa Helena (laser: 2 to 6 m)
    a, b = V(696.4, -363.2), V(713.8, -396.9); solid(m, a, b, 0, .3, 34., zl + .5, 'whitewash', LIME); solid(m, a, b, -.03, .33, zl + .5, zl + .58, 'coping', STONE, bottom=True, bevel=.012); stop(a, b, .33, zl, zl + 3); stop(b, a, .05, 34, zl + .5)
    m = M['portas_things']
    for c, t in (((693.5, -396.5), -1.17), ((699.2, -404.0), .9), ((688.6, -383.0), -1.17), ((697.5, -419.0), -1.3)): slab_bench(m, c, t, float(zp(*c)))
    for c in ((684.8, -372.6), (688.6, -386.5), (700.6, -416.6), (696.4, -426.0)): lamp(m, V(*c), float(zp(*c)), 3.9)
    K = [V(678.4, -375.9), V(691.0, -408.4), V(695.0, -418.0), V(696.1, -424.6)]
    for a, b in zip(K, K[1:]):
        L = np.hypot(*(b - a)); N = round(L/1.9)
        for i in range(N): c = a + (b - a)*(i + .5)/N - left((b - a)/L)*.2; bollard(m, c, floor_z(*c, .8) - .02)
    for a, b in zip(Z.KERB_WEST, Z.KERB_WEST[1:]):      # along the west kerb too, open at the tram stop (photo 111)
        a, b = V(*a), V(*b); L = np.hypot(*(b - a)); N = max(1, round(L/1.9))
        for i in range(N):
            c = a + (b - a)*(i + .5)/N + left((b - a)/L)*.2
            if c[1] < -386 and not -398.6 < c[1] < -393.4: bollard(m, c, floor_z(*c, .8) - .02)
    a = V(678.34, -398.12); d = V(-.366, .931); n = left(d); b = a + d*4.2; z = float(floor_z(*a)); DK = (.035, .04, .042)                    # tram shelter on the west side (photos 36, 120): back towards the palace
    for q in (0, 1.4, 2.8, 4.2): c = a + d*q + n*1.25; solid(m, c - d*.03, c + d*.03, -.03, .03, z - .05, z + 2.45, 'steelpost', DK)
    for q in (0, 4.2): c = a + d*q; solid(m, c - d*.03, c + d*.03, -.03, .03, z - .05, z + 2.45, 'steelpost', DK)
    solid(m, a - d*.25, b + d*.25, -.25, 1.45, z + 2.45, z + 2.55, 'steelpost', DK, bottom=True); solid(m, a + d*.05, b - d*.05, 1.24, 1.26, z + .25, z + 2.3, 'shopglass'); solid(m, a + d*.9, b - d*.9, .75, 1.12, z + .42, z + .47, 'timber', (.10, .07, .05), bottom=True)
    for q in (1.2, 3.0): c = a + d*q; solid(m, c - d*.03, c + d*.03, .8, 1.07, z, z + .42, 'steelpost', DK)
    ring(a, b, 1.15, 1.3, z, z + 2.5); vincent(M['portas_things'])
def vincent(m):
    """Saint Vincent with the ship: white stone on a high pedestal, simplified."""
    c = V(*Z.VINCENT); z = float(Z.z_portas(*c)); B = lambda r, z0, z1, t=STONE, v=.02: solid(m, c - (r, r), c + (r, -r), 0, 2*r, z + z0, z + z1, 'lioz', t, bevel=v)
    B(1.15, -.1, .22); B(.95, .22, .44); B(.62, .44, .62, v=.06); B(.50, .62, 2.35); B(.62, 2.35, 2.50, v=.05); ring(c - (1.15, 1.15), c + (1.15, -1.15), 0, 2.3, z, z + 5); s = Mesh(); T = lambda x, y, h: (c[0] + x, c[1] + y, z + 2.5 + h)
    n, prof = 40, [(.36, 0), (.35, .15), (.31, .7), (.27, 1.1), (.25, 1.4), (.29, 1.72), (.27, 1.9), (.12, 2.0)]; fold = lambda w, h: 1 + .10*math.sin(7*w + 1.3*h)*(1 - h/2.2) + .05*math.sin(13*w - 2*h)*(1 - h/2.4)
    s.add([T(r*1.08*fold(w, h)*math.cos(w), r*.86*fold(w, h)*math.sin(w), h) for r, h in prof for w in np.arange(n)*math.tau/n], [[j*n + i, j*n + (i + 1) % n, (j + 1)*n + (i + 1) % n, (j + 1)*n + i] for j in range(len(prof) - 1) for i in range(n)] + [list(range(n))[::-1], [(len(prof) - 1)*n + i for i in range(n)]], 'lioz', True)
    tube(s, [T(0, 0, 1.9), T(0, -.02, 2.12)], .075, 'lioz', 10, True); ball(s, T(0, -.03, 2.26), (.115, .135, .165), 'lioz', 16, 12); ball(s, T(0, .02, 2.31), (.135, .135, .15), 'lioz', 14, 10); ball(s, T(0, -.16, 2.24), (.02, .03, .035), 'lioz', 8, 6)
    for g in (-1, 1): tube(s, [T(g*.27, 0, 1.78), T(g*.40, -.06, 1.45), T(g*.33, -.32, 1.26), T(g*.16, -.45, 1.30)], [.10, .11, .085, .05], 'lioz', 10, True); tube(s, [T(g*.36, -.02, 1.5), T(g*.37, -.05, 1.0), T(g*.30, -.1, .75)], [.10, .07, .03], 'lioz', 8, True)
    ball(s, T(0, -.50, 1.36), (.34, .12, .11), 'lioz', 14, 8); tube(s, [T(0, -.50, 1.4), T(0, -.50, 1.86)], .02, 'lioz', 6, True); tube(s, [T(-.13, -.50, 1.55), T(0, -.56, 1.66), T(.13, -.50, 1.55)], [.05, .09, .05], 'lioz', 8, True); f = fuse(s, .022, 9000, .5, 1); f.t = [(a, b*.985, d*.94) for a, b, d in f.t]; m.join(f)
PLACE = np.array(json.loads((HERE / 'data/outline.json').read_text())['outline']); FL = np.load(HERE / 'cache/floors.npz'); _k = np.isin(FL['M'], ('steel', 'groove', 'kerb'), invert=True); PTS = FL['T'][_k].reshape(-1, 3).astype(float); ROADT = FL['T'][FL['M'] == 'sett'][:, :, :2].astype(float); e_, f_ = ROADT[:, 1] - ROADT[:, 0], ROADT[:, 2] - ROADT[:, 0]; ROADT = ROADT[np.abs(e_[:, 0]*f_[:, 1] - e_[:, 1]*f_[:, 0]) > 1e-3]
def floor_z(x, y, r=1.5): d = np.hypot(PTS[:, 0] - x, PTS[:, 1] - y); n = d < max(r, d.min() + .05); return float(np.median(PTS[n, 2]))
def hit(p, d, fronts, far=13):                                                         # distance from p along d to the first house front
    best = None
    for a, b in fronts:
        e = b - a; k = d[0]*e[1] - d[1]*e[0]
        if abs(k) < 1e-6: continue
        w = a - p; t = (w[0]*e[1] - w[1]*e[0])/k; u = (w[0]*d[1] - w[1]*d[0])/k
        if 1 < t < (best or far) and 0 <= u <= 1: best = t
    return best
def on_road(p):
    a, b, c = ROADT[:, 0], ROADT[:, 1], ROADT[:, 2]; side = lambda u, v: (v[:, 0] - u[:, 0])*(p[1] - u[:, 1]) - (v[:, 1] - u[:, 1])*(p[0] - u[:, 0]); k = np.stack([side(a, b), side(b, c), side(c, a)]); return bool(((k >= 0).all(0) | (k <= 0).all(0)).any())
def of_the_se(a, b): u = [SE_LOCAL(*q) for q in (a, b)]; return all(-1.5 < q[0] < 80 and -13 < q[1] < 26 for q in u)
def wires(M):
    """Overhead line of the tram: contact wire taut between points 5.6 m over the rails, one span across both tracks from house wall to house wall, or to a green pole off the road (photos 91, 96, 111, 974, 983, 1528). Nothing is fixed to the Se."""
    m = M['wires']; F = [(V(*w[:2]), V(*w[2:4])) for w in json.loads((HERE / 'data/churches.json').read_text())['walls']]; SEF = [f for f in F if of_the_se(*f)]; F = [f for f in F if not of_the_se(*f) and np.hypot(*(f[0] - (327.9, -590.2))) > 4]; B = (.02, .02, .02); segs = []
    for w in json.loads((HERE / 'data/osm.json').read_text())['ways']:
        if w['tags'].get('railway') != 'tram': continue
        p = V(*w['p']); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, l[-1], max(2, round(l[-1]) + 1)); q = np.c_[np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])]; ok = np.array([inside(c, PLACE) for c in q])
        for run in np.split(np.arange(len(q)), np.flatnonzero(np.diff(ok)) + 1):
            if not ok[run[0]] or len(run) < 4: continue
            c = q[run]; z = np.array([floor_z(*v, 1.) for v in c]); z = np.convolve(np.r_[np.full(8, z[0]), z, np.full(8, z[-1])], np.ones(17)/17, 'valid'); i = 0      # the road of the laser is bumpy: the wire is not
            while i < len(c) - 1:
                j = i + 1
                while j + 1 < len(c) and j + 1 - i <= 22:
                    e = c[j + 1] - c[i]; off = np.abs(e[0]*(c[i:j + 2, 1] - c[i, 1]) - e[1]*(c[i:j + 2, 0] - c[i, 0])).max()/(np.hypot(*e) + 1e-9)
                    if off > .32 or np.abs(np.linspace(z[i], z[j + 1], j + 2 - i) - z[i:j + 2]).max() > .12: break
                    j += 1
                segs.append((c[i], float(z[i]) + 5.6, c[j], float(z[j]) + 5.6)); tube(m, [(*c[i], z[i] + 5.6), (*c[j], z[j] + 5.6)], .011, 'iron', 3, tint=B); i = j
    def bend(a, b):      # the wire changes direction here: it must be seen to be held
        v = b - a
        for c, _, e, _ in segs:
            if np.hypot(*(e - a)) < .01: u = e - c; return abs(u[0]*v[1] - u[1]*v[0])/(np.hypot(*u)*np.hypot(*v) + 1e-9) > .06
        return False
    seen = []
    for a, za, b, _ in segs:
        bent = bend(a, b)
        if any(np.hypot(*(a - o)) < (4 if bent else 17) for o in seen) or np.hypot(*(b - a)) < .5: continue
        n = left((b - a)/np.hypot(*(b - a))); held = [(0., za)]
        for c, zc, e, ze in segs:                                                           # the other track under the same span
            v = e - c; k = n[0]*v[1] - n[1]*v[0]
            if abs(k) < 1e-6: continue
            r = c - a; t = (r[0]*v[1] - r[1]*v[0])/k; u = (r[0]*n[1] - r[1]*n[0])/k
            if 1. < abs(t) < 5. and 0 <= u <= 1 and all(abs(t - q) > 1. for q, _ in held): held.append((float(t), zc + (ze - zc)*float(u)))
        held.sort(); ends, poles = [], []
        for g, (t0, z0) in ((-1, held[0]), (1, held[-1])):
            p = a + n*t0; end = None; before_se = 322 < a[0] < 385 and -596 < a[1] < -566
            for turn in (0, .5, -.5, .95, -.95):
                d = V(n[0]*math.cos(turn) - n[1]*math.sin(turn), n[0]*math.sin(turn) + n[1]*math.cos(turn))*g; far = 45 if before_se else 13; t = hit(p, d, F, far); se = hit(p, d, SEF, far)
                if t is not None and (se is None or t < se): end = (*(p + d*(t - .03)), z0 + .22); break
                if not before_se: break
            if end is None and not before_se:
                for t in np.arange(1.2, 9, .2):
                    c = p + n*g*t
                    if on_road(c) or on_road(c + n*g*.45) or not inside(c, PLACE): continue
                    c = c + n*g*.3; z = floor_z(*c, .8)
                    if abs(z - (z0 - 5.6)) < 1.5: poles.append((c, z)); end = (*c, z0 + .22)
                    break
            if end is None: continue
            ends.append(end)
        if not ends or len(ends) < 2 and not bent: continue      # in a bend one pull-off wire to one side holds it
        seen += [a + n*t for t, _ in held]
        for c, z in poles: lathe(m, [(.13, -.1), (.13, .5), (.085, .55), (.07, z0 - z + .7), (.09, z0 - z + .75), (.0, z0 - z + .85)], (*c, z), 'greeniron', 10); POSTS.append([*map(float, c), .15, float(z), float(z) + 6])
        for e in ends: ball(m, e, (.07, .07, .09), 'iron', 8, 6, B)
        line_ = [(*(a + n*t), z + .03) for t, z in held]
        if len(ends) == 2: line_ = [ends[0], *line_, ends[1]]
        else: line_ = [ends[0], *line_] if (np.array(ends[0][:2]) - a) @ n < 0 else [*line_, ends[0]]
        tube(m, line_, .007, 'iron', 3, tint=B)
def azurara():
    f = next(q for q in json.loads((HERE / 'data/houses.json').read_text()) if q['id'] == 'w98550235_3'); a, b = V(*f['b']), V(*f['a']); d = (b - a)/np.hypot(*(b - a)); return (a + b)/2, d, V(d[1], -d[0]) if np.dot(V(d[1], -d[0]), V(1, 1)) > 0 else V(-d[1], d[0]), min(f['z']) - .1
def portal(M):
    """Doorway of the Azurara palace: pairs of columns, entablature, scrolls and a small gabled piece with an oval rosette between them (photos 33, 112). Then the stone blocks of the tower house beside it."""
    m = M['azurara_portal']; c, d, o, z = azurara(); T = (.70, .655, .575); G = (.50, .46, .39); S = (.40, .37, .32); ccw = np.dot(V(d[1], -d[0]), o) > 0
    def prism(poly, t0, t1, mat='lioz', tint=T):      # poly: points (along the wall, height), counter-clockwise seen from the street with d to the right
        n = len(poly); P = [(*(c + d*x + o*t), z + h) for t in (t0, t1) for x, h in poly]; F = [list(range(n, 2*n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]; m.add(P, F if ccw else [q[::-1] for q in F], mat, False, tint)
    bl = lambda s0, s1, t0, t1, z0, z1, mat='lioz', tint=T: prism([(s0, z0), (s1, z0), (s1, z1), (s0, z1)], t0, t1, mat, tint)
    W, D = (.115, .062, .036), (.055, .030, .018); bl(-1.32, 1.32, .05, .09, 0, 4.1, 'timber', D)
    for g in (-1, 1):
        q = lambda x0, x1: (min(g*x0, g*x1), max(g*x0, g*x1))
        for h0, h1 in ((.12, .95), (1.05, 1.95), (2.05, 2.95)): bl(*q(.05, 1.28), .09, .13, h0, h1, 'timber', W); [bl(*q(x, x + .46), .13, .16, h0 + .12, h1 - .12, 'timber', (.14, .078, .045)) for x in (.13, .74)]
        bl(*q(.05, 1.28), .09, .12, 3.08, 4.02, 'iron', (.03, .03, .03)); [bl(*q(x, x + .03), .12, .14, 3.08, 4.02, 'timber', W) for x in (.05, .35, .65, .95, 1.25)]
        bl(*q(1.30, 1.62), .04, .30, 0, 4.15); bl(*q(1.62, 2.62), .04, .16, 0, 4.7, tint=G); bl(*q(1.58, 2.66), .04, .78, 0, .95); bl(*q(1.55, 2.69), .04, .80, .95, 1.05)
        for x in (1.86, 2.38):
            e = c + d*g*x + o*.46; lathe(m, [(.21, 0), (.22, .05), (.175, .10), (.185, .16), (.16, .22), (.165, 1.2), (.145, 3.05), (.16, 3.08), (.15, 3.12), (.20, 3.22), (.23, 3.42), (.23, 3.46)], (*e, z + 1.05), 'lioz', 16, T)
            for w_ in np.linspace(-1.35, 1.35, 7): u = d*math.sin(w_) + o*math.cos(w_); tube(m, [(*(e + u*r_), z + 1.05 + h_) for r_, h_ in ((.168, .34), (.167, 1.2), (.147, 3.0))], .011, 'lioz', 4, True, S)
        bl(*q(1.58, 2.66), .04, .74, 4.51, 4.62)
        k = [(2.80 - 1.45*w, 5.42 + .80*math.sin(w*1.45)**1.6) for w in np.linspace(0, 1, 9)]                                                                # scroll: a swinging band with a roll at each end
        for (x0, h0), (x1, h1) in zip(k, k[1:]): v = [(g*x0, h0), (g*x1, h1), (g*x1, h1 + .26), (g*x0, h0 + .26)]; prism(v if g < 0 else v[::-1], .04, .62); v = [(g*x0, h0 + .26), (g*x1, h1 + .26), (g*x1, h1 + .34), (g*x0, h0 + .34)]; prism(v if g < 0 else v[::-1], .04, .72)
        for x, h, e in ((2.66, 5.74, .34), (1.30, 6.42, .32)): u = np.linspace(0, 2*np.pi, 15)[:-1]; prism([(g*x + e*math.cos(w), h + e*math.sin(w)) for w in u], .04, .74); tube(m, [(*(c + d*(g*x - g*e*(1 - .8*k_)*math.cos(k_*12.6)) + o*.755), z + h + e*(1 - .8*k_)*math.sin(k_*12.6)) for k_ in np.linspace(0, 1, 30)], np.linspace(.05, .025, 30), 'lioz', 6, True, T, up=(*o, 0))
        e = c + d*g*2.45 + o*.4; lathe(m, [(.21, 0), (.21, .12), (.10, .20), (.26, .50), (.21, .68), (.09, .77), (.22, .98), (.17, 1.18), (.07, 1.25), (.12, 1.40), (.0, 1.62)], (*e, z + 6.02), 'lioz', 14, T)
        bl(*q(.72, .98), .04, .46, 5.42, 7.0); e = c + d*g*1.02 + o*.3; lathe(m, [(.10, 0), (.10, .06), (.04, .10), (.10, .24), (.03, .34), (.0, .42)], (*e, z + 7.26), 'lioz', 10, T)
    for x in np.linspace(-2.52, 2.52, 13): bl(x - .075, x + .075, .66, .74, 4.66, 4.98, tint=T); bl(x + .11, x + .31, .66, .675, 4.70, 4.94, tint=S) if x < 2.5 else None      # frieze: raised blocks, dark fields between
    for x in np.linspace(-2.82, 2.82, 27): bl(x - .05, x + .05, .80, .90, 5.06, 5.14, tint=T)                                                   # row of teeth under the cornice
    prism([(-.24, 3.95), (.24, 3.95), (.34, 4.62), (-.34, 4.62)], .30, .52); prism([(-.14, 4.05), (.14, 4.05), (.20, 4.5), (-.20, 4.5)], .52, .58, tint=G)      # keystone
    bl(-1.62, 1.62, .04, .34, 4.1, 4.55); bl(-2.70, 2.70, .04, .66, 4.62, 5.0); bl(-2.78, 2.78, .04, .80, 5.0, 5.14); bl(-2.90, 2.90, .04, .94, 5.14, 5.30); bl(-3.0, 3.0, .04, 1.02, 5.30, 5.42); bl(-.95, .95, .04, .30, 5.42, 7.0, tint=G)
    bl(-1.15, 1.15, .04, .56, 7.0, 7.12); bl(-1.25, 1.25, .04, .66, 7.12, 7.24); prism([(-1.2, 7.24), (1.2, 7.24), (0, 7.95)], .04, .46, tint=G)
    for g in (-1, 1): v = [(g*1.3, 7.24), (0, 7.98), (0, 8.13), (g*1.3, 7.36)]; prism(v if g < 0 else v[::-1], .04, .66)
    u = np.linspace(0, 2*np.pi, 23)[:-1]; prism([(.55*math.cos(w), 6.22 + .70*math.sin(w)) for w in u], .30, .44); prism([(.43*math.cos(w), 6.22 + .57*math.sin(w)) for w in u], .44, .45, tint=(.34, .31, .27)); prism([(.12*math.cos(w), 6.22 + .15*math.sin(w)) for w in u], .45, .52)
    for w in np.arange(12)*np.pi/6: e = V(-math.sin(w), math.cos(w))*.035; a, b = V(.12*math.cos(w), 6.22 + .15*math.sin(w)), V(.42*math.cos(w), 6.22 + .56*math.sin(w)); prism([tuple(a - e), tuple(b - 2*e), tuple(b + 2*e), tuple(a + e)], .45, .50)
    grime = np.random.default_rng(31)      # streaks of rain under every ledge (photo 33)
    for x0, x1, t, top, fall, count in ((-2.6, -1.62, .16, 4.5, 1.6, 9), (1.62, 2.6, .16, 4.5, 1.6, 9), (-1.6, 1.6, .34, 4.54, .3, 10), (-2.7, 2.7, .66, 4.99, .3, 22), (-3.0, 3.0, 1.02, 5.415, .12, 26), (-.93, .93, .30, 6.98, 1.2, 9), (-2.66, -1.58, .78, .93, .7, 8), (1.58, 2.66, .78, .93, .7, 8)):
        for _ in range(count): x = float(grime.uniform(x0, x1 - .08)); w_ = float(grime.uniform(.02, .08)); h_ = float(grime.uniform(.25, 1))*fall; k_ = float(grime.uniform(.55, .9)); prism([(x + w_*.3, top - h_), (x + w_*.7, top - h_), (x + w_, top), (x, top)], t + .001, t + .002, tint=(S[0]*k_, S[1]*k_, S[2]*k_*.95))
    ring(*((c + d*2.7, c - d*2.7) if np.dot(left(-d), o) > 0 else (c - d*2.7, c + d*2.7)), 0, .8, z, z + 5)
    kx, kh = .78, .9; m.v = [tuple((lambda p, s: (*(p[:2] + d*s*(kx - 1)), z + (p[2] - z)*kh))(np.array(v), float(np.dot(np.array(v[:2]) - c, d)))) for v in m.v]      # the doorway: 30 % of the front, not 40 (photos 33, 112)
    f = next(q for q in json.loads((HERE / 'data/houses.json').read_text()) if q['id'] == 'w98550235_5'); a, b = V(*f['a']), V(*f['b']); L = np.hypot(*(b - a)); e = (b - a)/L; q = V(e[1], -e[0]); mid = f['bays'][0]; B = f['base'] if 'base' in f else max(f['z'])
    gaps = [(h - .32, h + t) for h, t in ((f['floors'][0][0], 2.0), (f['floors'][1][0], 3.1), (f['floors'][2][0], 2.0))]; H = [4.2] + [v for g in gaps for v in g] + [f['top'] - B - .35]      # blocks of sandstone round the windows, 4 cm before the plaster
    for i, (h0, h1) in enumerate(zip(H, H[1:])):
        for s0, s1 in ([(.03, L - .03)] if i % 2 == 0 else [(.03, mid - .86), (mid + .86, L - .03)]): p = [a + e*s0 + q*.04, a + e*s1 + q*.04]; quad(m, [(*p[0], B + h0), (*p[1], B + h0), (*p[1], B + h1), (*p[0], B + h1)], 'blocks', [(.55*s0, .55*h0), (.55*s1, .55*h0), (.55*s1, .55*h1), (.55*s0, .55*h1)], tint=(.62, .46, .27))
def palace(M):
    """What the house tool has not got for the Azurara palace (photos 31, 33): cornices over the tall windows, small square windows below them, one barred window low at the left, two dark downpipes, broad smooth corner stones, one small dormer, tiles closed down to the eave."""
    m = M['portas_palace']; f = next(q for q in json.loads((HERE / 'data/houses.json').read_text()) if q['id'] == 'w98550235_3'); a, b = V(*f['a']), V(*f['b']); L = float(np.hypot(*(b - a))); u = (b - a)/L; o = V(u[1], -u[0]); B = f.get('base', max((max(f['z']) + min(f['z']))/2, max(f['z']) - 1.22)); E = f['top'] - B
    def box(s0, s1, t0, t1, h0, h1, mat='lioz', tint=STONE): solid(m, a + u*s0, a + u*s1, -t1, -t0, B + h0, B + h1, mat, tint, bottom=True)      # t: out from the wall; solid() counts to the left, which is into the house
    DARK, FRAME = (.035, .045, .06), (.93, .91, .84)
    for s in f['bays']:
        box(s - .72, s + .72, 0, .10, 10.86, 11.02); box(s - .9, s + .9, 0, .24, 11.02, 11.13); box(s - .82, s + .82, 0, .17, 11.13, 11.20, tint=OLD)
    for s, h0, h1, t in [(s + e, 5.45, 6.65, 0) for s, e in zip((f['bays'][0], f['bays'][1], f['bays'][3], f['bays'][4]), (0, -.36, .36, 0))] + [(f['bays'][0], 2.98, 4.06, .13)]:
        box(s - .56, s + .56, t, t + .03, h0, h1, 'iron', DARK)
        for x0, x1, y0, y1 in ((-.72, -.56, -.16, .0), (.56, .72, -.16, .0), (-.72, .72, .0, .16), (-.72, .72, -.16, .0)): box(s + x0, s + x1, t, t + .09, *((h0 - .16, h1 + .16) if abs(x1 - x0) < .2 else ((h1, h1 + .16) if y1 > 0 else (h0 - .16, h0))))
        for x in ((-.19, .19) if t else (0.,)): box(s + x - .02, s + x + .02, t + .03, t + .05, h0, h1, 'iron' if t else 'plaster', DARK if t else FRAME)
        for y in (1/3, 2/3): box(s - .56, s + .56, t + .03, t + .05, h0 + (h1 - h0)*y - .02, h0 + (h1 - h0)*y + .02, 'iron' if t else 'plaster', DARK if t else FRAME)
    for s in (3.14, L - 3.14): tube(m, [(*(a + u*s + o*.14), B + h) for h in (.05, E - .35)] , .06, 'iron', 8, True, (.05, .05, .055))
    for s0, s1 in ((0, .74), (L - .74, L)): box(s0, s1, 0, .075, 4.36, E - .12, tint=OLD)
    quad(m, [(*(a + u*s + o*t), B + h) for s, t, h in ((-.2, -.28, E + .18), (L + .2, -.28, E + .18), (L + .2, -.55, E + .62), (-.2, -.55, E + .62))], 'iron', None, (.16, .06, .035))
    s = L - 2.2; box(s - .55, s + .55, -1.9, -1.0, E + .6, E + 1.7, 'plaster', OLD); box(s - .34, s + .34, -1.0, -.97, E + .82, E + 1.55, 'iron', DARK); box(s - .02, s + .02, -.97, -.95, E + .82, E + 1.55, 'plaster', FRAME)
    for e in (-1, 1): quad(m, [(*(a + u*(s + x) + o*t), B + h) for x, t, h in ((e*.68, -.94, E + 1.66), (0, -.94, E + 2.06), (0, -2.1, E + 2.06), (e*.68, -2.1, E + 1.66))][::e], 'iron', None, (.22, .085, .045))
def steps_bed(M):
    """Top of Rua Norberto de Araujo: the garden's wall right out to the outline (the city's ground stuck out of it), low wall and bushes along the soil beside the steps."""
    m, g, top = M['luzia_garden'], M['luzia_plants'], Z.Z_GARDEN + .82; w, e, c = V(689.06, -470.29), V(703.42, -463.50), V(703.1, -463.1)      # 14 cm over the outline: the lanes' border stones and a sliver of the city's ground stand there
    for a, b in ((V(688.96, -470.1), w), (w, e), (e, c)): upright(m, a, b, 30., top, 'whitewash', tint=LIME)
    quad(m, [(*q, top) for q in (w, e, c, V(689., -470.1))], 'coping', None, STONE); stop(w, e, 0, 28, 46)
    P = [V(*q) for q in Z.STEPS_EDGE]
    for a, b in zip(P, P[1:]):
        L = np.hypot(*(b - a)); N = max(1, round(L/1.5)); n = left((b - a)/L); q = [a + (b - a)*i/N for i in range(N + 1)]; g_ = np.array([floor_z(*k, .7) for k in q]); h = np.maximum(np.convolve(np.pad(g_, 2, 'edge'), np.ones(5)/5, 'valid') + .55, g_ + .4)
        for i, (c, d, u, v) in enumerate(zip(q, q[1:], h, h[1:])):
            i_, o_ = c - n*.28, d - n*.28; s = L*i/N; t = L*(i + 1)/N
            r = [(s, 0), (s, 1.3), (t, 1.3), (t, 0)]; quad(m, [(*c, u - 1.3), (*c, u), (*d, v), (*d, v - 1.3)], 'whitewash', r, LIME); quad(m, [(*i_, u - 1.3), (*i_, u), (*o_, v), (*o_, v - 1.3)][::-1], 'whitewash', r[::-1], LIME)
            quad(m, [(*c, u), (*i_, u), (*o_, v), (*d, v)], 'coping', [(s, 0), (s, .28), (t, .28), (t, 0)], STONE)
        for c, z_ in ((q[0], h[0]), (q[-1], h[-1])): f = [(*c, z_ - 1.3), (*(c - n*.28), z_ - 1.3), (*(c - n*.28), z_), (*c, z_)]; quad(m, f, 'whitewash', None, LIME); quad(m, f[::-1], 'whitewash', None, LIME)
        stop(a, b, 0, min(h) - 2, max(h) + .4)
    d = (P[1] - P[0])/np.hypot(*(P[1] - P[0])); n = left(d)
    for k, o, r in ((2.2, 1.1, .62), (4.6, 1.3, .75), (7.2, 1.0, .55), (9.4, 1.5, .8), (11.8, 1.1, .65), (14., 1.7, .85), (15.6, 1.0, .5), (17.6, 1.6, .7), (19., 1.0, .45), (12.8, 3.0, .7), (16.6, 3.0, .65)):
        c = P[0] + d*k - n*o
        for j in range(9):      # leafy sprays that each stand in the soil, no dark ball
            w = R.uniform(0, 6.28); e = c + V(math.cos(w), math.sin(w))*r*(0 if j == 0 else R.uniform(.25, .8)); rose(g, (*e, floor_z(*e, .6)), r*R.uniform(1., 1.5), 0)
def fradique(M):
    """Covered way from Rua do Chao da Feira into Patio de Dom Fradique: walls and ceiling with beams between the opening in the front (near.js) and a stone portal in the face towards the yard."""
    m = M['fradique']; F = Z.FRADIQUE; w, e, h, high = V(*F['west']), V(*F['east']), F['half'], F['high']; L = np.hypot(*(e - w)); d = (e - w)/L; n = left(d); OCHRE = (.80, .60, .36); zw, ze = floor_z(*(w + d*.5), .9), floor_z(*(e - d*.5), .9)
    fl = lambda t: zw + (ze - zw)*(t*L - .5)/(L - 1); dark = lambda t, k=1.: tuple(v*k*(.20 + .50*abs(2*t - 1)**1.5) for v in (.74, .64, .48)); N = 9; t0 = .28/L; ts = [t0 + (1 - t0)*i/N for i in range(N + 1)]
    for u, v in zip(ts, ts[1:]):
        a, b = w + d*L*u, w + d*L*v
        for s in (-1, 1):
            p, q = (a + n*s*h, b + n*s*h); rows = ((-.6, .0, .55), (.0, .7, .66), (.7, high + .05, 1.))
            for lo, hi, k in rows:
                f = [(*q, fl(v) + lo), (*p, fl(u) + lo), (*p, fl(u) + hi), (*q, fl(v) + hi)]; k1 = 1. if hi > 1 else k + .12; c = [dark(v, k), dark(u, k), dark(u, k1), dark(v, k1)]; r = [(L*v, lo), (L*u, lo), (L*u, hi), (L*v, hi)]      # darker at the foot
                quad(m, f if s < 0 else f[::-1], 'whitewash', r if s < 0 else r[::-1], c if s < 0 else c[::-1])
        c = fl(u) + high + .05, fl(v) + high + .05; quad(m, [(*(a - n*h), c[0]), (*(a + n*h), c[0]), (*(b + n*h), c[1]), (*(b - n*h), c[1])], 'whitewash', None, [dark(u, .8)]*2 + [dark(v, .8)]*2)
    for i in range(11): t = .06 + .88*i/10; c = w + d*L*t; z = fl(t) + high + .06; solid(m, c + n*h, c - n*h, -.09, .09, z - .2, z, 'timber', tuple(v*(.7 + 1.1*abs(2*t - 1)) for v in TIMBER), bottom=True)
    for s in (-1, 1): a, b = w + n*s*h, e + n*s*h; stop(*((a, b) if s < 0 else (b, a)), 0, ze - 2, zw + 4)
    f_ = V(.2892, -.9573); solid(m, w - f_*h, w + f_*h, -.135, .10, zw - .4, 62.10, 'lioz', STONE, bevel=.012)      # threshold over the foot of the front
    t = .42; c = w + d*L*t + n*h; z = fl(t); solid(m, c + d*.62, c - d*.62, 0, .07, z - .3, z + 2.25, 'lioz', dark(t, 1.5), bottom=True); solid(m, c + d*.47, c - d*.47, .05, .09, z - .3, z + 2.1, 'timber', (.055, .075, .06))      # a closed door halfway
    # the house's face towards the yard: ochre lime wash with a grey foot, the portal, three windows
    P = [V(611.13, -340.62), V(611.13, -341.9), V(611.75, -346.9), V(612.74, -351.25)]; o_ = lambda q: float((q - e) @ n); y = [o_(q) for q in P]
    at = lambda s: V(np.interp(-s, [-v for v in y], [q[0] for q in P]), np.interp(-s, [-v for v in y], [q[1] for q in P])); g = lambda s: floor_z(*(at(s) - d*.2), .8); top = 71.45; H = ze + high; J = h
    def face(s0, s1, lo, hi, tint, mat='whitewash'): upright(m, at(s0), at(s1), lo, hi, mat, s0, tint, 9.)
    cuts = [y[3], y[2], -J, J, y[1], y[0]]; assert cuts == sorted(cuts), cuts
    foot = {k: max(g(s) for s in cuts if s*k > 0) + .75 for k in (-1, 1)}
    for s0, s1 in zip(cuts, cuts[1:]):
        if s0 == -J: face(s0, s1, H, top, OCHRE); continue
        z = foot[1 if s0 > 0 else -1]; face(s0, s1, ze - 3.5, z, (.46, .44, .40)); face(s0, s1, z, top, OCHRE)
    for s in (-1, 1): a = at(s*(J + .11)); solid(m, a - n*.11, a + n*.11, -.07, .30, ze - .8, H, 'lioz', STONE)
    a, b = at(-J - .22), at(J + .22); solid(m, a, b, -.09, .30, H, H + .26, 'lioz', STONE, bottom=True)
    for s, z, b_, h_ in ((-4.6, ze + 1.35, .95, 1.25), (-4.6, ze + 5.2, 1., 1.6), (0., ze + 5.2, 1., 1.6)):
        c = at(s); u = at(s + .4) - at(s - .4); u /= np.hypot(*u); solid(m, c - u*(b_/2 + .16), c + u*(b_/2 + .16), -.05, .02, z - .16, z + h_ + .16, 'lioz', STONE, bottom=True); solid(m, c - u*b_/2, c + u*b_/2, -.056, .0, z, z + h_, 'timber', (.016, .019, .022))
        for k in (-.5, 0, .5): solid(m, c + u*(k*(b_ - .06) - .03), c + u*(k*(b_ - .06) + .03), -.075, .0, z, z + h_, 'timber', (.16, .06, .035))
        for k in (0, .5, 1): solid(m, c - u*b_/2, c + u*b_/2, -.073, .0, z + k*(h_ - .06), z + k*(h_ - .06) + .06, 'timber', (.16, .06, .035), bottom=True)
def make():
    M = {k: Mesh() for k in ('luzia_garden', 'luzia_plants', 'luzia_pool', 'portas_edge', 'portas_lower', 'portas_things', 'wires', 'azurara_portal', 'se_wall', 'saudade_wall', 'portas_palace', 'limoeiro', 'fradique')}; retaining(M); retaining(M, 'saudade_wall', 'wall_saudade.json'); limoeiro(M); garden(M); pool(M); portas(M); wires(M); portal(M); palace(M); steps_bed(M); fradique(M); return M
