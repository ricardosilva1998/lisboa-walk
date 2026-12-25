# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The port: quay cranes, yard cranes, containers, light masts, and the two passenger stations. Positions from the laser (cache/tall_*.npz), looks from photos riverside-602, 603, 634, 638, 806, 564. No names, no logos."""
import pathlib
import numpy as np, shapely
from shapely.geometry import Polygon
from shapely import unary_union
from kit import Soup, lin
from land import H, W
HERE = pathlib.Path(__file__).resolve().parent; RED, WHITE, GREY, ORANGE = lin('#9c2320'), lin('#d9dbd8'), lin('#7f868a'), lin('#c4472a')
A = np.radians(-5.05); U, V = np.array([np.cos(A), np.sin(A)]), np.array([-np.sin(A), np.cos(A)])          # along the quay (east), away from the river
CRANES = dict(alcantara=[(-3237, -718, .85), (-3198, -719, .9), (-2982, -741, .87), (-2938, -745, .87), (-2785, -757, .78), (-2730, -760, 1.08)], rocha=[(-2647, -767, .78), (-2605, -771, 1.08)])
YARD = dict(alcantara=[(-2867, -678), (-2797, -679), (-2776, -680), (-2747, -683), (-2706, -689), (-2925, -670)], rocha=[(-2608, -704), (-2577, -708)])
MASTS = dict(alcantara=[(-3290, -634), (-3165, -640), (-3040, -650), (-2905, -640), (-2820, -668), (-2700, -664), (-3110, -715), (-2860, -742)], rocha=[(-2560, -678), (-2450, -690), (-2350, -705)])
def crane():
    """Quay crane at the origin, x along the quay, +y to the river: 30 m to the girder, boom raised as in photo 634."""
    s = Soup(); b = lambda p, q, r=.75, c=RED, n=4: s.rod(p, q, r, c, n); w, g = 8.6, 9.
    for x in (-w, w):
        for y in (-g, g):
            s.box([x, y, .1], [1, 0], (5.2, 1.1, 1.3), lin('#c9a227')); b([x, y, 1.2], [x, y, 14.5], .95); b([x, y, 14.5], [x*.8, y, 20], .85); b([x*.8, y, 20], [x*.8, y, 32], .85)
        b([x, -g, 14.5], [x, g, 14.5], .8); b([x*.8, -g, 32], [x*.8, g, 32], .7); b([x, -g, 14.8], [x*.8, g, 31.5], .4)
    for y in (-g, g): b([-w, y, 2.3], [w, y, 2.3], .9); b([-w*.8, y, 32], [w*.8, y, 32], .85); b([-w*.8, y, 26], [w*.8, y, 26], .5)
    for x in (-2.6, 2.6):
        b([x, -g - 25, 33.4], [x, g + 3, 33.4], .85); b([x, 3, 34], [x*.35, 6.5, 47], .5); b([x, g, 34], [x*.35, 6.5, 47], .5); b([x*.35, 6.5, 47], [x, -g - 18, 34], .22)
        P = np.array([[x, g + 3 + 33*t*np.cos(1.0), 33.6 + 33*t*np.sin(1.0)] for t in np.linspace(0, 1, 9)])
        for i in range(8): b(P[i], P[i + 1], .62, WHITE if i % 2 and i > 2 else RED)
        b([x*.35, 6.5, 47], P[5], .16)
    for t in (.3, .6, 1): y = g + 3 + 33*t*np.cos(1.0); z = 33.6 + 33*t*np.sin(1.0); b([-2.6, y, z], [2.6, y, z], .4)
    for y in (-33, -24, -15, -4): b([-2.6, y, 33.4], [2.6, y, 33.4], .45)
    s.box([0, -11.5, 34.6], [0, 1], (12, 6.6, 5), WHITE); s.box([2.6, 4, 29.2], [1, 0], (2.2, 2.6, 2.6), WHITE); s.box([0, 1, 27], [1, 0], (6.3, 1.4, .8), lin('#d8a01d'))
    for z in np.arange(3, 32, 4.8): s.box([w + 1.6, -g, z], [1, 0], (2.2, 2.6, .25), GREY); b([w + 1.6, -g - 1.2, z], [w + 1.6, -g + 1.2, z + 4.8], .16, GREY, 3)
    for y in (-1.2, 1.2): b([w + 2.5, -g + y, 1], [w + 2.5, -g + y, 32], .12, GREY, 3)
    return s
def yard_crane():
    """Crane on wheels over six rows of containers, legs along y."""
    s = Soup(); b = lambda p, q, r=.45, c=ORANGE: s.rod(p, q, r, c, 4)
    for y in (-11.7, 11.7):
        for x in (-3.6, 3.6): b([x, y, 1.2], [x, y, 18.4]); s.box([x, y, 0], [1, 0], (2.4, .6, 1.3), lin('#24262a'))
        b([-4.6, y, 1.6], [4.6, y, 1.6], .5); b([-3.6, y, 17.8], [3.6, y, 17.8], .4)
    for x in (-3.6, 3.6): b([x, -13, 18.8], [x, 13, 18.8], .75)
    s.box([0, 4, 19.4], [1, 0], (7.6, 4.4, 2.), WHITE); s.box([0, 4, 13.2], [1, 0], (12.2, 2.4, .5), lin('#d8a01d')); return s
def light_mast():
    s = Soup(); s.rod([0, 0, -.3], [0, 0, 30], .36, GREY, 6, .16); s.rod([0, 0, 29.4], [0, 0, 29.7], 1.5, GREY, 8)
    for a in np.arange(6)*np.pi/3: s.box([1.5*np.cos(a), 1.5*np.sin(a), 29.5], [np.cos(a), np.sin(a)], (.35, .8, .6), lin('#c8ccd0'))
    return s
BOX = [lin(c) for c in ('#8a3a24', '#7a2f22', '#9a4a2c', '#2c4a72', '#223a5c', '#8b9195', '#a7acae', '#c9ccca', '#2f5b4c', '#b5562c', '#5c2a22')]; ODDS = np.array([5, 4, 3, 3, 2, 4, 3, 3, 1, 2, 3], float)
def containers(soup, name, keep, seed=4):
    """Stacks on the laser's rows: cells of one container, as many tiers as the laser is high. keep: polygon of the yard. Returns the footprints for the walls."""
    t = np.load(HERE/f'cache/tall_{name}.npz'); s = t['s']; X, Y = np.meshgrid(t['x0'] + 2*np.arange(s.shape[1]), t['y0'] + 2*np.arange(s.shape[0])); h = s - H(X.ravel(), Y.ravel()).reshape(s.shape); bad = np.zeros(h.shape, bool)
    for x, y, _ in CRANES[name]: bad |= (abs(X - x) < 15) & (abs(Y - y) < 34)
    for x, y in YARD[name]: bad |= (abs(X - x) < 7) & (abs(Y - y) < 17)
    r = np.random.default_rng(seed); foot = []; ok = shapely.contains_xy(keep, X, Y) & ~bad; p = np.stack([X, Y], -1)[ok]; q = np.c_[p @ U, p @ V]; hh = h[ok]; L, B = 12.6, 2.75; I = np.c_[np.floor(q[:, 0]/L), np.floor(q[:, 1]/B)].astype(int); K, inv = np.unique(I, axis=0, return_inverse=True); inv = inv.ravel(); n = np.bincount(inv); m = np.bincount(inv, hh)/n
    P = {tuple(k): min(5, int(round(v/2.6))) for k, v, c in zip(K, m, n) if c >= 5 and v > 1.7}
    for (i, j), tiers in P.items():
        c = U*(i + .5)*L + V*(j + .5)*B; g = float(H(*c)[0]); hid = min(P.get((i, j - 1), 0), P.get((i, j + 1), 0)); two = r.random() < .18; foot.append((i, j, tiers, g))
        for z in range(tiers):
            for part in ((-.25, 5.9), (.25, 5.9)) if two else ((0, 12.1),):
                col = np.array(BOX[r.choice(len(BOX), p=ODDS/ODDS.sum())])*r.uniform(.8, 1.12); m0 = c + U*part[0]*L; a = Soup(); a.box([*m0, g + z*2.59 + .02], U, (part[1], 2.44, 2.57), col); T, C, UV = a.get(); f = np.ones(10, bool)          # sides that nobody can see stay away
                if z < tiers - 1: f[8:] = False
                if z < P.get((i, j - 1), 0): f[0:2] = False
                if z < P.get((i, j + 1), 0): f[4:6] = False
                if z < P.get((i - 1, j), 0) and part[0] <= 0: f[6:8] = False
                if z < P.get((i + 1, j), 0) and part[0] >= 0: f[2:4] = False
                soup.add(T[f], C[f]*(1 - .12*(z == 0))*1.12, UV[f])
    ring = []
    for (i, j), k in P.items():          # walls only where a row ends
        q = [U*(i + a)*L + V*(j + b)*B for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; g = float(H(*q[0])[0])
        for a, b, n in ((1, 0, (0, -1)), (2, 1, (1, 0)), (3, 2, (0, 1)), (0, 3, (-1, 0))):
            if (i + n[0], j + n[1]) not in P: ring.append([*q[a], *q[b], g - 1, g + 2.6*k])
    return ring
def arc(c, r, a0, a1, n): t = np.radians(np.linspace(a0, a1, n)); return np.c_[c[0] + r[0]*np.cos(t), c[1] + r[1]*np.sin(t)]
def courses(soup, f, ring, z0, z1, col, out=.03, block=1.35, row=.62, seed=2):
    """Stone blocks in rows on the walls of a ring: each a little lighter or darker, a dark joint between. f: the building's Frame. Lies between wall and window panes (.05)."""
    r = np.array(shapely.geometry.polygon.orient(Polygon(ring).buffer(out, join_style='mitre')).exterior.coords)[:, :2]; rnd = np.random.default_rng(seed); n = max(1, round((z1 - z0)/row)); h = (z1 - z0)/n
    for a, b in zip(r, r[1:]):
        L = np.hypot(*(b - a)); p, q = f.w([a, b]); soup.quad([*p, f.g + z0], [*q, f.g + z0], [*q, f.g + z1], [*p, f.g + z1], np.array(col)*.62)
        d = (q - p)/L; o = np.array([d[1], -d[0]])*.008; m = max(1, round(L/block)); w = L/m
        for k in range(n):
            for s0 in np.arange(-(k % 2)*w/2, L - .05, w):
                e, g = max(s0, 0) + .008, min(s0 + w, L) - .008
                if g - e > .05: u, v = p + d*e + o, p + d*g + o; z, y = f.g + z0 + k*h + .008, f.g + z0 + (k + 1)*h - .008; soup.quad([*u, z], [*v, z], [*v, y], [*u, y], np.array(col)*(1 + .09*(rnd.random() - .5)*np.array([1, 1.1, 1.3])))
def museum_near(soup, bars):          # riverside-714, 802: ground floor of stone blocks, a frame round the middle windows of the front
    c = np.array((-2951., -308.)); f = Frame(lambda k: soup, bars, c, TURN, ground(at(c, 0, -20))); ST = lin('#d3cabb')
    front = unary_union([Polygon(box_(50, 63, -13.5, 13.5)), Polygon(box_(61, 64.2, -4.6, 4.6))]).exterior.coords[:-1]; body = unary_union([Polygon(box_(-62, 31, -14, 13)), Polygon(box_(-62.8, -54, -3.6, 3.6))]).exterior.coords[:-1]
    for r, z in ((front, 4.5), (body, 4.6)): courses(soup, f, r, -.8, z, ST)
    f.prism(Polygon(front).buffer(.12, join_style='mitre').exterior.coords[:-1], 4.5, 4.72, ST, under=True)
    for y in (-3.35, 3.35): soup.box([*f.w([(64.35, y)])[0], f.g + 5.5], [np.cos(f.a), np.sin(f.a)], (.4, .5, 8.3), ST)
    f.prism(box_(64.2, 64.75, -3.6, 3.6), 13.8, 14.25, ST, under=True); u = [np.cos(f.a), np.sin(f.a)]
    for y in (-2.318, -.773, .773, 2.318): soup.box([*f.w([(64.62, y)])[0], f.g], u, (.62, .5, 4.75), ST)          # door: square pillars in front of the glass
    for y in (-2.4, 0, 2.4): pole(f, 60.5, y, 15.9, 8.)
    for z in (6.4, 11.):          # stone frame with a sill round every group of windows
        for (ax, ay), (bx, by), n, w, sp in (((63, -13.5), (63, -4.8), 3, 1.75, (.18, .82)), ((63, 4.8), (63, 13.5), 3, 1.75, (.18, .82)), ((50, -13.5), (63, -13.5), 4, 1.7, (.15, .85)), ((63, 13.5), (50, 13.5), 4, 1.7, (.15, .85))):
            a, b = np.array((ax, ay)), np.array((bx, by)); L = np.hypot(*(b - a)); d = (b - a)/L; o = np.array([d[1], -d[0]])*.1; m = (a + b)/2 + o; step = L*(sp[1] - sp[0])/n; v = f.w([a, b]); v = (v[1] - v[0])/L; wide = step*(n - 1) + w + .3
            for zz, t, deep in ((z - .2, .2, .42), (z + 2.6, .16, .26)): soup.box([*f.w([m])[0], f.g + zz], v, (wide, deep, t), ST)
            for i in range(n + 1): k = np.clip((i - n/2)*step, -wide/2 + .1, wide/2 - .1); soup.box([*f.w([m + d*k])[0], f.g + z], v, (.2 if i in (0, n) else max(.2, step - w), .26, 2.6), ST)
class Frame:
    """A building in its own frame: x along the front, y out of it, z over the ground. part(name) gives the soup of a material; frames of windows go to the near file (bars)."""
    def __init__(s, part, bars, at, turn, g): s.p, s.bars, s.at, s.a, s.g, s.rings = part, bars, np.asarray(at, float), np.radians(turn), g, []
    def w(s, p): p = np.asarray(p, float); c, n = np.cos(s.a), np.sin(s.a); return np.c_[s.at[0] + c*p[:, 0] - n*p[:, 1], s.at[1] + n*p[:, 0] + c*p[:, 1]]
    def prism(s, ring, z0, z1, col, soup='plaster', cap=None, under=False, solid=False):
        ring = shapely.geometry.polygon.orient(Polygon(ring)); r = np.array(ring.exterior.coords)[:, :2]; p = s.w(r); M = s.p(soup); z0, z1 = s.g + z0, s.g + z1; h = (z1 - z0)/4
        for a, b in zip(p, p[1:]): L = np.hypot(*(b - a))/4; M.quad([*a, z0], [*b, z0], [*b, z1], [*a, z1], col, [(0, 0), (L, 0), (L, h), (0, h)])
        for t in shapely.constrained_delaunay_triangles(ring).geoms:
            q = np.array(t.exterior.coords)[:3, :2]; q = q if np.linalg.det(q[1:] - q[0]) > 0 else q[::-1]; k = s.w(q); (s.p('roof') if cap else M).add([np.c_[k, [z1]*3]], cap or col)
            if under: M.add([np.c_[k[::-1], [z0]*3]], col)
        if solid: s.rings.append(p)
        return r
    def mass(s, ring, h, col, stone=1., rim=.25):          # walls, grey roof, a rim, a stone foot
        r = s.prism(ring, -.8, h, col, cap=lin('#a5a197'), solid=True); out = lambda d: np.array(Polygon(ring).buffer(d, join_style='mitre').exterior.coords)
        if rim: s.prism(out(rim), h - .35, h + .02, col, under=True)
        if stone: s.prism(out(.06), -.8, stone, lin('#8f8a80'), 'stone')
        return r
    def panes(s, a, b, z0, z1, n, wide, out=.05, frame=True, span=(0, 1), pic='tall_glass', col=lin('#252d33'), bar='#c9c4b4', cell=(1.1, 1.3), thick=1.):          # n windows on the wall from a to b, outside on the right hand
        a, b = np.asarray(a, float), np.asarray(b, float); a, b = a + (b - a)*span[0], a + (b - a)*span[1]; L = np.hypot(*(b - a)); u = (b - a)/L; o = np.array([u[1], -u[0]]); g = s.g
        for i in range(n):
            m = a + u*L*(i + .5)/n + o*out; p, q = s.w([m - u*wide/2, m + u*wide/2]); s.p(pic).quad([*p, g + z0], [*q, g + z0], [*q, g + z1], [*p, g + z1], col)
            if frame:
                e = s.w([m + o*.05])[0]; d = (q - p)/np.hypot(*(q - p)); c = lin(bar)
                for f in np.linspace(-.5, .5, max(2, int(wide/cell[0]) + 1)): s.bars.box([*(e + d*f*wide), g + z0], d, (.09*thick, .08, z1 - z0), c)
                for z in np.linspace(z0, z1, max(2, round((z1 - z0)/cell[1]) + 1)): s.bars.box([*e, g + z - .04], d, (wide, .08, .09*thick), c)
    def surround(s, a, b, z0, z1, n, col, deep=.2, post=.17):          # near file: head, sill and posts between n windows, standing out from the glass, a shadow line round every pane
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.hypot(*(b - a)); u = (b - a)/L; o = np.array([u[1], -u[0]])*deep/2; v = s.w([a, b]); v = (v[1] - v[0])/L
        for z, t, d in ((z0 - .12, .12, deep + .1), (z1, .14, deep + .04)): s.bars.box([*s.w([(a + b)/2 + o])[0], s.g + z], v, (L + .3, d, t), col)
        for k in np.linspace(0, L, n + 1): s.bars.box([*s.w([a + u*k + o])[0], s.g + z0], v, (post, deep, z1 - z0), col)
    def rows(s, ring, h, floors, every=7., wide=2.8, low=1.4, sides=None):
        r = np.array(shapely.geometry.polygon.orient(Polygon(ring)).exterior.coords)[:, :2]; f = (h - .8)/floors
        for k, (a, b) in enumerate(zip(r, r[1:])):
            L = np.hypot(*(b - a))
            if L > 6 and (sides is None or k in sides): [s.panes(a, b, low + i*f, min(low + 2. + i*f, h - .9), max(1, int(L//every)), wide) for i in range(floors)]
    def bow(s, hw, front, top, eaves, col, reach=3.2, fins='#8f8a80', out=None, rise=0., **look):          # curved front with four stone fins, three tall windows, three doors, a canopy
        ring = np.r_[arc((0, 0), (hw, front), 0, 180, 13), [[-hw, -1], [hw, -1]]]; s.mass(ring, top, col, 1.1, .5); f = arc((0, 0), (hw, front), 128, 52, 4)
        for a, b in zip(f, f[1:]): w = np.hypot(*(b - a)) - 1.3; s.panes(b, a, eaves + 1.2, top - 1.6, 1, w, out or .3 + front*.06, **look); s.panes(b, a, .1, eaves - .5, 1, w, out or .3 + front*.06, **look)
        for p in f: s.p('stone').box([*s.w([p])[0], s.g], [np.cos(s.a), np.sin(s.a)], (.95, 1.5, top - .5 + rise), lin(fins))
        s.prism(arc((0, 0), (hw*1.05 + 1, front + reach), 172, 8, 15), eaves, eaves + .5, col, under=True)
    def gallery(s, x0, x1, y0, y1, z, col, feet=9.):          # long covered gallery on pillars between station and quay
        s.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z - .7, z, col, under=True, cap=lin('#a5a197'))
        for x in np.arange(x0 + 1, x1, feet):
            for y in (y0 + .6, y1 - .6): c = s.w([(x, y)])[0]; s.p('stone').box([*c, s.g - .2], [np.cos(s.a), np.sin(s.a)], (.6, .6, z - .6), lin('#cfc8b0')); s.rings.append(s.w([(x - .4, y - .4), (x + .4, y - .4), (x + .4, y + .4), (x - .4, y + .4), (x - .4, y - .4)]))
box_ = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
TURN = -5.05; at = lambda c, x, y: np.array(c) + x*U + y*V; ground = lambda c: float(H(*c)[0])
def disc(f, x, y, z, r): t = np.radians(np.arange(0, 360, 45)); p = [[*f.w([(x - r*np.cos(a), y)])[0], f.g + z + r*np.sin(a)] for a in t]; f.p('tall_glass').add([[p[0], p[i], p[i + 1]] for i in range(1, 7)], lin('#252d33'))          # round window in a wall that looks to +y
def pole(f, x, y, z, h): a = f.w([(x, y)])[0]; f.bars.rod([*a, f.g + z], [*a, f.g + z + h], .05, lin('#8d9090'), 5, .03)
def gare_alcantara(part, bars):          # heights and lengths: laser, looks: riverside-806: strips of six narrow windows, tall glass set back between dark stone pillars, stair window, round windows; behind and further along free
    c = at((-3397, -590), 0, 6); f = Frame(part, bars, c, TURN, ground(at(c, 0, 12))); C = lin('#e6dfc2')
    look = dict(bar='#8b9797', cell=(.8, .95), thick=.6, col=lin('#2e3a42')); six = lambda a, b, y: (f.panes((b, y), (a, y), 7.2, 9.3, 6, .92, **look), f.surround((b, y), (a, y), 7.2, 9.3, 6, C))          # a strip of six is 6.6 m long
    west, east, front = box_(-33.5, -9.5, -17, 0), box_(9.5, 65.5, -17, -2.5), box_(12, 65.5, -2.5, 2.5)
    for r, h in ((west, 13), (east, 15), (front, 11.8)): f.mass(r, h, C)
    f.rows(west, 13, 3, sides=(0, 3)); f.rows(east, 15, 3, sides=(0, 1)); f.rows(front, 11.8, 2, sides=(1,))
    six(-17.4, -10.8, 0); f.panes((-18.6, 0), (-20.4, 0), 1.4, 11.2, 1, 1.5, **look)
    for x in (-23.2, -27.2, -31.2): f.panes((x + 1.2, 0), (x - 1.2, 0), 6.9, 8.8, 1, 2.2, **look); f.panes((x + 1.1, 0), (x - 1.1, 0), .1, 3.4, 1, 2., .1, **look); f.surround((x + 1.2, 0), (x - 1.2, 0), 6.9, 8.8, 1, C); f.surround((x + 1.1, 0), (x - 1.1, 0), .1, 3.4, 1, C, .28); disc(f, x, .06, 11., .42)
    for x in np.arange(13.5, 60, 9.6): six(x, x + 6.6, 2.5); f.panes((x + 5.4, 2.5), (x + 1.2, 2.5), .1, 3.3, 2, 1.9, .1, **look); f.surround((x + 5.4, 2.5), (x + 1.2, 2.5), .1, 3.3, 2, C, .28)
    f.mass(box_(-9.5, 9.5, -17, -.5), 20.3, C, 0); f.bow(9.6, 8, 15.6, 5., C, fins='#8d8480', out=.3, rise=1.1, bar='#9a9c94', cell=(.58, .85), thick=.6); pole(f, 0, 2, 15.6, 9.); f.prism(box_(14, 60, 2.6, 5.4), 4.1, 4.5, C, under=True)
    for x in (-6, 0, 6): disc(f, x, -.44, 18.2, .6)
    f.gallery(-83, 128, -23.5, -17.6, 6.1, C); return f.rings
def gare_rocha(part, bars):          # riverside-564
    c = at((-2297, -685), 21, 23); f = Frame(part, bars, c, TURN, ground(at(c, 0, 12))); C = lin('#ece9df'); t = np.radians(np.linspace(0, 90, 5)); lobe = [(13, -14), *[(9 + 4*np.cos(a), -4 + 4*np.sin(a)) for a in t], *[(-9 - 4*np.sin(a), -4 + 4*np.cos(a)) for a in t], (-13, -14)]
    f.mass(lobe, 11.2, C, .9, .5); f.bow(6.6, .8, 12., 4.8, C, 3.6, '#c6c2b6')
    for x, w0 in ((9, 22.5), (-9, 112.5)):          # tall windows bent round the two corners, one pane on each flat piece of the wall
        q = arc((x, -4), (4, 4), w0, w0 + 45, 3); [f.panes(a, b, 3., 8.6, 1, np.hypot(*(b - a)) - .02) for a, b in zip(q, q[1:])]
    r = box_(9.5, 19, -35, -20); f.mass(r, 11.3, C); f.rows(r, 11.3, 2); f.mass(box_(-69, -9.5, -35, -21), 11.5, C); n = 6; u = [np.cos(f.a), np.sin(f.a)]          # long wing, riverside-616: bays with two window bands, dark ground floor under a canopy, curved roof
    for y, a, b in ((-21, -9.5, -69), (-35, -69, -9.5)):
        for z0, z1 in ((6., 7.6), (7.9, 9.7)): f.panes((a, y), (b, y), z0, z1, n, 59.5/n - 1.7)
        k = 1 if y == -21 else -1; f.prism(box_(-68.4, -10.1, *sorted((y, y + k*.04))), .9, 3.3, lin('#45443f')); f.prism(box_(-69, -9.6, *sorted((y, y + k*2.6))), 3.45, 3.75, C, under=True)
        for x in np.linspace(-68.55, -9.95, n + 1): part('plaster').box([*f.w([(x, y + k*.12)])[0], f.g - .3], u, (.9, .5, 11.8), C)
    q = arc((-28, 11.4), (7.2, 2.6), 0, 180, 11); w = lambda x, i: [*f.w([(x, q[i][0])])[0], f.g + q[i][1]]
    for i in range(10): part('roof').quad(w(-9.5, i), w(-69.2, i), w(-69.2, i + 1), w(-9.5, i + 1), lin('#4a4742')); part('plaster').add([[w(-69.05, i + 1), w(-69.05, i), [*f.w([(-69.05, -28)])[0], f.g + 11.4]]], C)
    f.mass(box_(-9.5, 9.5, -35, -13.5), 19.6, C, 0); f.panes((8.6, -13.5), (-8.6, -13.5), 12.6, 18.2, 6, 1.7)          # the hall over the entrance: six tall windows between fins
    for x in np.linspace(-8.6, 8.6, 7): part('plaster').box([*f.w([(x, -13.3)])[0], f.g + 11.5], u, (.55, .8, 7.3), C)
    f.gallery(-75, 34, -41.5, -35.6, 6.1, C); return f.rings
def museum(part, bars):          # riverside-714, 769, 802; no letters, no banner
    c = np.array((-2951., -308.)); f = Frame(part, bars, c, TURN, ground(at(c, 0, -20))); C, G_, ST = lin('#efeee8'), lin('#b98a35'), lin('#cfc9ba'); body, east, north = box_(-62, 31, -14, 13), box_(50, 63, -13.5, 13.5), box_(31, 50, 5, 13)
    f.mass(body, 20.4, C, 0, .45); f.prism(box_(-52, 27, -9.5, 9.5), 20.4, 23.6, G_, cap=lin('#8d887c')); f.mass(box_(-62.8, -54, -3.6, 3.6), 28.6, C, 0, .35); f.prism(box_(24, 31.4, -4, 4), 20.4, 28.2, C, cap=lin('#a5a197')); f.prism(box_(-19, -14, 2, 8), 23.6, 29, C, cap=lin('#a5a197')); f.mass(north, 15, C, 1.); f.mass(east, 15.2, C, 0, .5); f.mass(box_(61, 64.2, -4.6, 4.6), 15.9, C, 0, .4)
    f.prism([(-62.12, -14.12), (31, -14.12), (31, 13.12), (-62.12, 13.12)], -.8, .9, ST, 'stone')
    f.panes((-62, 13), (-62, 3.7), .5, 4.3, 5, 1.75); f.panes((-62, -3.7), (-62, -14), .5, 4.3, 6, 1.6)          # glass foot of the west end
    for a, b in (((-62, -14), (31, -14)), ((31, 13), (-62, 13))): f.panes(a, b, 1.2, 3.8, 23, 2.7); f.prism([(p[0], p[1]*1.012) for p in box_(-62, 31, -14, 13)], 4.6, 4.9, ST, 'stone', under=True) if a[1] < 0 else None
    for i in range(5): f.panes((-62.8, 1.6), (-62.8, -1.6), 1.5 + i*4.2, 3.7 + i*4.2, 1, 2.4)
    for x in (-34, 3):          # projecting stairs with small windows, reliefs of pale stone between
        for y, k in ((-14, 1), (13, -1)):
            f.mass(box_(x - 4, x + 4, *sorted((y, y - k*.7))), 21.6, C, 0, .3); e = ((x - 4, y - .7*k), (x + 4, y - .7*k)) if k > 0 else ((x + 4, y - .7*k), (x - 4, y - .7*k)); [f.panes(*e, 6 + 3.6*i, 8 + 3.6*i, 2, 1.1) for i in range(4)]
    for x in (-48, -16, 18):
        for y, k in ((-14, 1), (13, -1)): f.prism(box_(x - 5, x + 5, *sorted((y, y - k*.16))), 9, 13, ST, 'stone')
    for i, z in enumerate((1., 6.4, 11.)):
        for a, b in (((63, -13.5), (63, -4.8)), ((63, 4.8), (63, 13.5))): f.panes(a, b, z, z + 2.6, 3, 1.75, span=(.18, .82))
        if i: f.panes((64.2, -4.6), (64.2, 4.6), z, z + 2.6, 3, 1.6, span=(.18, .82))
        for a, b in (((50, -13.5), (63, -13.5)), ((63, 13.5), (50, 13.5))): f.panes(a, b, z, z + 2.6, 4, 1.7, span=(.15, .85))
    f.panes((64.2, -4.6), (64.2, 4.6), .1, 3.9, 5, 1.3, span=(.08, .92))
    for y in (-1.5, 1.5): f.p('stone').box([*f.w([(64.5, y)])[0], f.g + 5.5], [np.cos(f.a), np.sin(f.a)], (.7, .6, 8.3), ST)
    f.prism(box_(64.2, 65.6, -4.2, 4.2), 5., 6.2, ST, 'stone', under=True); return f.rings
