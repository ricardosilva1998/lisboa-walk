# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What hall.py, ministry.py, church.py and square.py share. Fronts are drawn as (o out, y to the right seen from the street, true z) and stood on their line with stand(m, piece, left end, right end); everything else in project metres.
One code for both versions: L(near, far) picks; the far version has plain colours only."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'carmo')]
from kit import FAR, L, Mesh, box, run, prism, tube, lathe, inset, strip, arc, ball, stand, pane, slab, sweep, ogive, plate, stair, loft, ccw, leaf, skirt          # noqa: F401
_leaf = leaf
def leaf(m, x, y, z, a, k=1., mat='lioz', tint=(1, 1, 1)): _leaf(m, x, y, z, a, k, mat, tint)
RND = np.random.default_rng(1755)
SIZE = dict(wall=(4.53, 4.96), pier=(4.53, 4.32), lioz=(2.265, 2.265), yellow=(4.53, 4.53), plaster=(4.53, 4.53), tiles=(1.7, 1.6))      # metres per picture, parts/comercio/maps.py
# plain colours (linear): the far version, and near where LOOK has no picture
COL = dict(wall=(.69, .63, .54), lioz=(.74, .68, .59), pier=(.72, .66, .57), dirt=(.36, .33, .29), glass=(.045, .055, .065), blind=(.52, .52, .50), green=(.012, .038, .032), white=(.68, .68, .65), door=(.010, .034, .030), roof=(.20, .19, .18), tile=(.36, .13, .065),
           dome=(.135, .10, .085), iron=(.02, .025, .025), yellow=(.60, .42, .15), plaster=(.68, .67, .62), dark=(.012, .012, .014), rosso=(.21, .012, .022), calw=(.42, .39, .34), calb=(.075, .075, .078), sett=(.105, .098, .09), kerb=(.52, .47, .40), rail=(.17, .165, .16), asphalt=(.12, .117, .112), copper=(.09, .16, .15))
# near: material -> (picture, tint, roughness, metal)
COL.update(steps=(.70, .64, .55), steel=(.34, .34, .33), slab=(.60, .53, .44), minist=(.60, .56, .39), navy=(.030, .045, .085), museum=(.62, .60, .57), metal=(.05, .055, .06), doorr=(.10, .030, .016), banner=(.45, .45, .45))
LOOK = {k: (None, c, .85, 0) for k, c in COL.items()}
LOOK.update(wall=('wall', (1, .985, .95), .85, 0), lioz=('lioz', (1, .985, .95), .8, 0), pier=('pier', (1, .985, .95), .85, 0), dirt=('lioz', (.50, .48, .44), .9, 0), yellow=('yellow', (.93, .93, .98), .9, 0), plaster=('plaster', (1, .99, .97), .9, 0),
            glass=(None, (.02, .026, .032), .04, 0), blind=(None, (.60, .60, .57), .6, 0), green=(None, (.010, .034, .028), .45, 0), white=(None, (.72, .72, .69), .5, 0), door=(None, (.010, .034, .030), .45, .2), iron=(None, (.02, .025, .025), .5, .4), dome=(None, (.135, .10, .085), .6, .3))
KIT = '../../calcada_square/kit/'; SIZE.update({KIT + k: (3, 3) for k in ('white', 'grey')}, sett=(3.2, 3.2), road=(6, 6), band=(4.8, 4.8))
LOOK.update(rail=(None, (.075, .073, .07), .75, 0), calw=(KIT + 'white', (1, 1, 1), .85, 0), calb=(KIT + 'grey', (1, 1, 1), .8, 0), sett=('sett', (1, 1, 1), .8, 0), asphalt=('road', (1, 1, 1), .85, 0), slab=('band', (1, 1, 1), .8, 0), kerb=('lioz', (.86, .84, .80), .85, 0), steps=('lioz', (.95, .93, .89), .85, 0), steel=(None, (.42, .42, .41), .35, .8), copper=(None, (.09, .16, .15), .55, .5))
LOOK.update(minist=('plaster', (.80, .76, .58), .9, 0), museum=('plaster', (1, 1, 1), .9, 0), tile=('tiles', (.95, .45, .30), .85, 0))
def look(k): return (None, (1, 1, 1), .85, 0) if FAR else LOOK[k]
def autouv(mat):
    a, b = (1, 1) if FAR or not LOOK[mat][0] else SIZE[LOOK[mat][0]]
    def f(c, n):
        """Upright faces: up, and along x or y, whichever the wall follows (not its exact turn: round shapes would then share no corner and the file doubles); flat ones from above."""
        ns = np.abs(n[:, 1]) > np.abs(n[:, 0]); t = np.c_[ns, ~ns].astype(float); flat = np.abs(n[:, 2]) > .75
        return np.where(flat[:, None], c[:, :2], np.c_[(c[:, :2] * t).sum(1), c[:, 2]]) / (a, b)
    return f
def grey(k): return (k, k * .985, k * .95)
def rnd(*a): return float(np.random.default_rng(abs(hash(tuple(round(x, 2) for x in a))) % 2**32).uniform())
def rect(y, w, z0, z1): return [(y + w / 2, z0), (y + w / 2, z1), (y - w / 2, z1), (y - w / 2, z0)]
def round_(y, w, z0, zs, n=None): return ogive(y, w, z0, zs, zs + w / 2, n or L(9, 5))
def circle(y, z, r, n=None, k=1.): n = n or L(28, 10); return [(y + r * math.cos(a), z + r * k * math.sin(a)) for a in np.arange(n) * math.tau / n]
def ring(m, a, oa, b, ob, mat, tint=(1, 1, 1), closed=False):
    """Band between two equally long (y, z) lines at depths oa and ob: jambs, reveals."""
    n = len(a); m.add([(oa, *q) for q in a] + [(ob, *q) for q in b], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n if closed else n - 1)], mat, tint=tint)
def wall(m, y0, y1, z0, z1, holes, mat='wall', o=0., deep=.38, back='dark', jamb='lioz', tint=(1, 1, 1)):
    """Piece of wall with openings (counterclockwise lines from the lower right corner), their reveals and what is behind them."""
    if FAR and not back: return pane(m, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], [], o, mat, tint)
    pane(m, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], holes, o, mat, tint)
    for h in holes: ring(m, h, o, h, o - deep, jamb, grey(.86), True); back and pane(m, h, [], o - deep, back)
def moulding(m, y0, y1, z, prof, mat='lioz', o=0., tint=(1, 1, 1), top='dirt'):
    """Moulding along the front, prof [(out, up)...]; its upper side, where rain stands, is dirty."""
    p = [(o + a, z + b) for a, b in prof]; run(m, p, y0, y1, mat, tint, 1e9)
    a, b = prof[-2], prof[-1]
    if top and abs(a[1] - b[1]) < .12 * abs(a[0] - b[0]) + .02: m.add([(o + a[0], y0, z + a[1] + .004), (o + a[0], y1, z + a[1] + .004), (o + b[0], y1, z + b[1] + .004), (o + b[0], y0, z + b[1] + .004)], [[0, 1, 2, 3]], top)
def corner(m, path, z, prof, mat='lioz', closed=True, tint=(1, 1, 1)):
    """Moulding round the whole building; path counterclockwise in plan."""
    skirt(m, path, [(a, z + b) for a, b in prof], mat, tint, closed)
def baluster(m, o, y, z, h, r=.075, mat='lioz'):
    if FAR: return box(m, o - .05, o + .05, y - .055, y + .055, z, z + h, mat)
    lathe(m, [(r, 0), (r, h * .08), (r * .62, h * .13), (r, h * .34), (r * .46, h * .78), (r * .85, h * .88), (r, h)], (o, y, z), mat, 6)
def balustrade(m, y0, y1, o, z, h=.95, step=.26, piers=(), deep=.30, mat='lioz', pier_w=.5):
    """Foot, balusters, rail; piers: middles of solid blocks. o: middle of its depth."""
    box(m, o - deep / 2, o + deep / 2, y0, y1, z, z + .14, mat, .0, True); box(m, o - deep / 2 - .04, o + deep / 2 + .04, y0, y1, z + h - .13, z + h, mat, L(.02, 0), True); m.add([(o + s * (deep / 2 + .02), y, z + h + .003) for s, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))], [[0, 1, 2, 3]], 'dirt')
    e = [y0, *[q for p in sorted(piers) for q in (p - pier_w / 2, p + pier_w / 2)], y1]
    for p in piers: box(m, o - deep / 2 - .05, o + deep / 2 + .05, p - pier_w / 2, p + pier_w / 2, z, z + h + .05, mat, L(.02, 0), True)
    for a, b in zip(e[::2], e[1::2]):
        if b - a < .3: continue
        if FAR: m.add([(o, a, z + .14), (o, b, z + .14), (o, b, z + h - .13), (o, a, z + h - .13)], [[0, 1, 2, 3], [3, 2, 1, 0]], mat, tint=grey(.62)); continue
        n = max(1, round((b - a) / step))
        for i in range(n): baluster(m, o, a + (i + .5) * (b - a) / n, z + .14, h - .27)
def console(m, y, z, h, d, w=.30, o=0., mat='lioz'):
    """Scroll bracket under a balcony or hood, top at z, d out, h high."""
    if FAR: return prism_y(m, [(o, z - h), (o + d * .45, z - h * .75), (o + d, z - h * .3), (o + d, z), (o, z)], y - w / 2, y + w / 2, mat)
    t = np.linspace(0, 1, 9); c = [(o + d * (.16 + .80 * q ** 1.6 + .05 * math.sin(q * 6.3)), z - h + h * (.16 + .84 * q)) for q in t]; p = [(o, z - h * .98), *c, (o + d, z), (o, z)]; prism_y(m, p, y - w / 2, y + w / 2, mat)
    for a, b, r in ((.16, .13, .13), (.80, .82, .17)):
        r *= h; [m.add([(o + d * a + r * .9 * math.cos(t), y + s * (w / 2 + .03), z - h + h * b + r * math.sin(t)) for t in np.arange(10) * math.tau / 10], [list(range(10))[::-s]], mat) for s in (1, -1)]; tube(m, [(o + d * a, y - w / 2 - .03, z - h + h * b), (o + d * a, y + w / 2 + .03, z - h + h * b)], r * .9, mat, 10)
    leaf(m, o + d * .55, y, z - h * .75, 0, h * 1.1, mat)
def prism_y(m, prof, y0, y1, mat, tint=(1, 1, 1)):
    """Side view (o, z), hollow corners allowed, drawn out along the front from y0 to y1 (y0 < y1)."""
    p = ccw(prof); n = len(p); m.add([(o, y, z) for y in (y0, y1) for o, z in p], [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)] + [list(range(n)), [n + i for i in range(n)][::-1]], mat, tint=tint)      # ccw already turns every face outwards; fix() turned hollow ones round
def fix(m, k):
    """The last k faces, one closed convex piece: all look outwards."""
    f = m.f[-k:]; c = np.mean([m.v[i] for q in f for i in q], 0)
    for j, q in enumerate(f):
        p = np.array([m.v[i] for i in q]); nrm = np.cross(p[1] - p[0], p[2] - p[0])
        if np.dot(nrm, p.mean(0) - c) < 0: m.f[len(m.f) - k + j] = q[::-1]
def capital(m, o, y, z, r, h, flat=False, mat='lioz'):
    """Corinthian: bell, two rows of leaves, corner scrolls, plate. flat: on a pilaster of half width r that stands .16 out from o."""
    a = 1.32 * r
    if FAR: return box(m, o - (0 if flat else a), o + (.3 if flat else a), y - a, y + a, z, z + h, mat, 0, True, tint=grey(.8))
    if flat: prism(m, [(y - r, z), (y + r, z), (y + r * 1.12, z + h * .85), (y - r * 1.12, z + h * .85)], o, o + .18, mat, tint=grey(.7))
    else: lathe(m, [(r * .95, 0), (r * 1.05, h * .03), (r * .95, h * .07), (r * .92, h * .5), (r * 1.1, h * .85)], (o, y, z), mat, 16, grey(.7))
    if flat:
        for k, zz, n in ((h * 1.7, 0, 3), (h * 1.9, h * .26, 2)): [leaf(m, o + .16, y + (i - (n - 1) / 2) * 2 * r / n, z + zz, 0, k, mat) for i in range(n)]
        for s in (-1, 1): scroll(m, o + .24, y + s * r * 1.08, z + h * .76, h * .13, mat)
        box(m, o, o + .30, y - a, y + a, z + h * .87, z + h, mat, .02)
    else:
        for k, zz, n, t in ((h * 1.7, 0, 8, 0), (h * 1.9, h * .26, 8, .5)): [leaf(m, o + r * .9 * math.cos(w), y + r * .9 * math.sin(w), z + zz, w, k, mat) for w in (np.arange(n) + t) * math.tau / n]
        for w in (np.arange(4) + .5) * math.tau / 4: scroll(m, o + 1.32 * r * math.cos(w), y + 1.32 * r * math.sin(w), z + h * .76, h * .13, mat)
        box(m, o - a, o + a, y - a, y + a, z + h * .87, z + h, mat, .02, True)
def scroll(m, o, y, z, r, mat): ball(m, (o, y, z), (r, r, r), mat, 8, 5); ball(m, (o + r * .5, y, z), (r * .7, r * .5, r * .5), mat, 6, 4)
def pilaster(m, y, w, z0, z1, cap, o=0., out=.16, base=True, mat='pier'):
    """Flat column with base and capital; z1 is the top of the capital, cap its height."""
    box(m, o, o + out, y - w / 2, y + w / 2, z0, z1 - cap, mat, L(.015, 0))
    if base: [box(m, o, o + out + d, y - w / 2 - d, y + w / 2 + d, z0 + a, z0 + b, 'lioz', L(.03, 0)) for d, a, b in ((.13, 0, .20), (.08, .20, .34), (.04, .34, .42))]
    if not FAR and base: box(m, o + out, o + out + .012, y - w / 2 + .14, y + w / 2 - .14, z0 + .65, z1 - cap - .2, mat, .01)
    if cap: capital(m, o + out - .16, y, z1 - cap, w / 2, cap, True)
def lights(m, h, o, y, w, z0, z1, kind='window', arch=None):
    """Joinery in an opening h: green outer frame, white sashes, glass with blinds behind. arch: spring height."""
    if FAR:      # flush, a hand's width before the wall: no opening is cut there
        o += (.55 if kind == 'door' else .38) + .03; pane(m, h, [], o, 'door' if kind == 'door' else 'blind', grey(1 if kind == 'door' else .62)); t = arch or z0 + (z1 - z0) * .7; return m.add([(o + .02, y - w / 2, t - .22), (o + .02, y + w / 2, t - .22), (o + .02, y + w / 2, t), (o + .02, y - w / 2, t)], [[0, 1, 2, 3]], 'green')
    if kind == 'door': return grille(m, h, o, y, w, z0, z1, arch)
    f = inset(h, .075); pane(m, h, [list(map(tuple, f))], o + .07, 'green'); ring(m, [tuple(q) for q in f], o + .07, [tuple(q) for q in f], o, 'green', closed=True); pane(m, [tuple(q) for q in f], [], o, 'glass')
    r = lambda y0, y1, a, b, mat='white', d=.05: box(m, o + .004, o + d, y0, y1, a, b, mat)
    a, b = y - w / 2 + .075, y + w / 2 - .075; t = arch or z0 + (z1 - z0) * .70
    r(a, b, t - .16, t, 'green', .08); r(y - .055, y + .055, z0 + .08, t - .16, d=.06)
    for s0, s1 in ((a, y - .055), (y + .055, b)):
        r(s0, s0 + .075, z0 + .08, t - .16); r(s1 - .075, s1, z0 + .08, t - .16); r(s0, s1, z0 + .08, z0 + .08 + (z1 - z0) * .13); r(s0, s1, t - .24, t - .16); zz = z0 + (t - z0) * .55; r(s0, s1, zz, zz + .035)
        m.add([(o + .012, s0 + .07, z0 + .3), (o + .012, s1 - .07, z0 + .3), (o + .012, s1 - .07, t - .2), (o + .012, s0 + .07, t - .2)], [[0, 1, 2, 3]], 'blind', tint=grey(.72 + .28 * rnd(o + y, z0)))
    if arch: r(y - .035, y + .035, t, z1 - .09); g = inset(h, .15); pane(m, [q for q in map(tuple, g) if q[1] >= t - .01] or h, [], o + .010, 'blind', grey(.9))
    else: r(a, b, z1 - .17, z1 - .075); r(a, a + .07, t, z1 - .07); r(b - .07, b, t, z1 - .07); m.add([(o + .012, a, t), (o + .012, b, t), (o + .012, b, z1 - .1), (o + .012, a, z1 - .1)], [[0, 1, 2, 3]], 'blind', tint=grey(.9))
def grille(m, h, o, y, w, z0, z1, arch):
    """Green iron doors: two leaves with rosettes, a fan in the arch, dark hall behind."""
    ring(m, h, o, h, o - .25, 'dark', closed=True); pane(m, h, [], o - .25, 'dark'); f = [tuple(q) for q in inset(h, .09)]; pane(m, h, [f], o + .05, 'door'); a, b = y - w / 2 + .09, y + w / 2 - .09; bar = lambda y0, y1, p, q, d=.05: box(m, o - .02, o + d, y0, y1, p, q, 'door')
    bar(a, b, arch - .12, arch + .08, .08); bar(y - .06, y + .06, z0, arch, .07); bar(a, b, z0, z0 + .55); r = w / 2 - .09
    for t in np.linspace(0, math.pi, 13): tube(m, [(o, y + .22 * math.cos(t), arch + .08 + .22 * math.sin(t)), (o, y + r * math.cos(t), arch + (r) * math.sin(t))], .022, 'door', 5)
    for q in (.5, .78): tube(m, [(o, y + r * q * math.cos(t), arch + .06 + r * q * math.sin(t)) for t in np.linspace(0, math.pi, 15)], .025, 'door', 5)
    for s0, s1 in ((a, y - .06), (y + .06, b)):
        n = 5; [bar(q - .013, q + .013, z0 + .5, arch - .1, .03) for q in np.linspace(s0, s1, n + 2)[1:-1]]; c = (s0 + s1) / 2; hh = (arch - .12 - z0 - .55) / 4
        for i in range(4): zz = z0 + .55 + hh * (i + .5); bar(s0, s1, zz + hh / 2 - .03, zz + hh / 2 + .03); tube(m, [(o + .03, c + .20 * math.cos(t), zz + .27 * math.sin(t)) for t in np.linspace(0, math.tau, 15)], .024, 'door', 5); ball(m, (o + .03, c, zz), (.03, .07, .07), 'door', 6, 4)
