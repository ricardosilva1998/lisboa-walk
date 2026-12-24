# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bridge to the shared kit in ../buildings (import only) and the few shapes it lacks. Kit frame: o = out of the wall (+X), s = along it to the right (+Y), z up; for the fronts s = -x."""
import math, pathlib, random, sys, types
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'buildings'))
import bpy, numpy as np, tex, drape
from mathutils import Matrix
tex.TEX = HERE / 'tex'; tex.PH = HERE / 'cache/ph'; drape.CACHE = HERE / 'cache'      # or tex.save() writes into the west side
from mesh import *; from mesh import build as _build
from elements import *; import elements, mats
from fronts import quad, reveal, blade, room, lettering, stroke, C
import plan
ROT = math.radians(90 - plan.TURN); FRONT = Matrix.Translation((0, plan.Y0, 0)) @ Matrix.Rotation(ROT, 4, 'Z')
assert abs((FRONT @ Matrix.Translation((0, 28.6, 0))).translation.y + 101.35) < .16 and abs((FRONT @ Matrix.Translation((0, 28.6, 0))).translation.x + 28.6) < .15, 'front frame is off'

CLAY = dict(plaster=(.62, .60, .56), stone=(.46, .44, .40), field=(.42, .26, .035), clay=(.36, .15, .08), white=(.66, .66, .63), green=(.009, .017, .015), iron=(.02, .02, .02), lead=(.10, .11, .12), pane=(.03, .035, .04), floor=(.25, .24, .23), dark=(.10, .10, .10), far=(.50, .47, .42), red=(.50, .01, .015), gilt=(.55, .38, .10), blue=(.02, .03, .12), black=(.02, .02, .022), frost=(.30, .32, .27), grey=(.42, .42, .40), cream=(.50, .42, .25), bgreen=(.02, .30, .16), orange=(.75, .20, .01), lilac=(.35, .305, .345), violet=(.185, .135, .205), mirror=(.27, .32, .38), wood=(.17, .07, .03), urn=(.44, .42, .38), vault=(.40, .37, .31), cable=(.055, .055, .057), farsky=(.10, .18, .32), goods=(.3, .28, .25), doorglass=(.3, .3, .3), bluemarble=(.27, .30, .33), taverna=(.4, .35, .3), mortar=(.4, .38, .34), rua=(.4, .38, .34), rust=(.12, .05, .03), canopy=(.30, .32, .27), pratas=(.03, .035, .05), joias=(.02, .03, .10), dining=(.05, .045, .04), copper=(.20, .075, .035), vitrine=(.05, .04, .035), montras=(.15, .06, .05), vodamark=(.5, .1, .1), mercearia=(.06, .045, .03), lojas=(.2, .15, .1), seat=(.30, .06, .02), bench=(.09, .085, .03))
def clay():
    """Flat colours for judging shape. Tinted things, lights and glass come from the kit as they are."""
    M = mats.materials(tex.TEX)
    for k, c in CLAY.items(): m = M[k] = bpy.data.materials.new('clay_' + k); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF'].inputs; p['Base Color'].default_value = (*c, 1); p['Roughness'].default_value = .1 if k in ('pane', 'mirror') else .8
    M['shopglass'] = mats._material('clay_glass', (.86, .93, .95), .03, 0, 1.5, alpha=.12)
    for k in ('marble', 'cloth'): M[k] = mats._material('clay_' + k, rough=.7, tint=True)
    M['silver'], M['gold'] = M['alu'], M['gilt']
    return M
class Unit:
    """One house: merged meshes by name, and instances (mesh name, mesh, (o, s, z, angle, scale s, scale z)). Angle 90 = facing right (west)."""
    def __init__(s): s.m, s.inst = {}, []
    def __getitem__(s, k): return s.m.setdefault(k, Mesh())
    def put(s, name, mesh, o=0, y=0, z=0, ang=0, sy=1, sz=1): s.inst.append((name, mesh, (o, y, z, ang, sy, sz)))
    def join(s, u, ang=0, o=0, y=0):
        """Add a unit drawn facing the square, turned and moved: a flank."""
        c, k = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for n, m in u.m.items(): s[n].join(turn(m, ang, o, y))
        s.inst += [(n, m, (o + a * c - b * k, y + a * k + b * c, z, t + ang, sy, sz)) for n, m, (a, b, z, t, sy, sz) in u.inst]
    def flat(s):
        """Everything as one mesh, for the overlay."""
        out = Mesh()
        for n, m in s.m.items(): n[:4] == 'far_' or out.join(m)
        for _, m, (o, y, z, ang, sy, sz) in s.inst: k = Mesh(); k.join(m); k.v = [(a, b * sy, c * sz) for a, b, c in k.v]; out.join(turn(k, ang, o, y, z))
        return out
tris = lambda m: sum(len(f) - 2 for f in m.f)
def tally(units):
    """Triangles stored (each shared mesh once) and drawn."""
    shared = {n: tris(m) for u in units for n, m, _ in u.inst}; own = sum(tris(m) for u in units for n, m in u.m.items() if n[:4] != 'far_'); return own + sum(shared.values()), own + sum(shared[n] for u in units for n, _, _ in u.inst)
def place(mesh, name, coll, M, sheets={}, lightmap=True):
    """Mesh in the front frame -> object in the world, transform applied."""
    ob = _build(mesh, name, coll, M, mats.autouv(sheets), lightmap=lightmap); ob.data.transform(FRONT); return ob
_shared = {}
def place_unit(u, key, coll, M, finish='clay', sheets={}, lightmap=True):
    """finish: a mesh shared by houses with different materials is kept once for each look."""
    for n, m in u.m.items(): n[:4] == 'far_' or place(m, n if n.startswith(('brand_', 'behind_')) or n.startswith(('A_street', 'A_behind')) else f'{key}_{n}', coll, M, sheets, lightmap and n not in ('iron', 'glass'))
    for n, m, (o, y, z, ang, sy, sz) in u.inst:
        if (n, finish) not in _shared: ob = _build(m, n, coll, M, mats.autouv(sheets), lightmap=False); _shared[n, finish] = ob.data
        else: ob = bpy.data.objects.new(n, _shared[n, finish]); coll.objects.link(ob)
        ob.matrix_world = FRONT @ Matrix.Translation((o, y, z)) @ Matrix.Rotation(math.radians(ang), 4, 'Z') @ Matrix.Diagonal((1, sy, sz, 1))

def mould(m, path, prof, mat='stone', kind='plan', caps=False, cut=None, tint=(1, 1, 1)):
    """Profile swept along a path with mitred corners. Path runs to the right (s grows along a front).
    plan: path (s, o), profile (out from it, z), from bottom to top. face: path (s, z) on the wall, profile (outwards across the path, o), from the underside over the front to the top.
    cut: direction of the end cuts instead of square ones."""
    p = np.array(path, float); d = np.diff(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]
    k = np.vstack([n[:1], (n[:-1] + n[1:]) / (1 + (n[:-1] * n[1:]).sum(1))[:, None], n[-1:]])
    if cut is not None: c = np.array(cut, float); k[0], k[-1] = c / (c @ n[0]), c / (c @ n[-1])
    v = [(q[1] + e[1] * a, q[0] + e[0] * a, b) if kind == 'plan' else (b, q[0] + e[0] * a, q[1] + e[1] * a) for q, e in zip(p, k) for a, b in prof]; w = len(prof)
    m.add(v, [[j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1] for j in range(len(p) - 1) for i in range(w - 1)], mat, tint=tint)
    if caps: m.add(v[:w], [list(range(w))], mat, tint=tint); m.add(v[-w:], [list(range(w))[::-1]], mat, tint=tint)
    return m
def rail_strips(m, path, z, top, gap=.42):
    """The same rail for the light version (mesh far_rail, which only far.py reads): hand rail, foot rail and few uprights as flat strips along a plan path of (o, s)."""
    for (o, s), (p, q) in zip(path, path[1:]):
        n = max(1, round(math.dist((o, s), (p, q)) / gap)); at = lambda t: (o + (p - o) * t, s + (q - s) * t); e = .017 / max(.05, math.dist((o, s), (p, q)))
        for t0, t1, a, b in ((0, 1, top - .055, top), (0, 1, z + .06, z + .095), *((i / n - e, i / n + e, z + .095, top - .055) for i in range(1, n + 1))): (c, d), (g, h) = at(t0), at(t1); m.add([(c, d, a), (g, h, a), (g, h, b), (c, d, b)], [[0, 1, 2, 3]], 'far_rail')
def turn(mesh, ang, o=0, s=0, z=0):
    """Mesh turned about the vertical and moved: 90 makes a thing on a wall face to the right (west)."""
    c, k = math.cos(math.radians(ang)), math.sin(math.radians(ang)); mesh.v = [(o + a * c - b * k, s + a * k + b * c, z + h) for a, b, h in mesh.v]; return mesh
def solid(m, s0, s1, o0, o1, z0, z1, mat='plaster', b=0): return box(m, o0, o1, s0, s1, z0, z1, mat, b, True)
def panel(m, o, s0, s1, z0, z1, w=.05, d=.02, mat='stone', b=.006):
    """Raised border round a sunk panel."""
    for q in ((s0, s1, z0, z0 + w), (s0, s1, z1 - w, z1), (s0, s0 + w, z0 + w, z1 - w), (s1 - w, s1, z0 + w, z1 - w)): box(m, o, o + d, *q, mat, b)

def ashlar(m, s0, s1, zs, holes=(), o=.05, step=1.2, back=.06, mat='stone', b=.010, odd=.5, bed=True):
    """Courses of stone blocks with open joints round rectangular holes (s0, s1, z0, z1); zs = joint heights; odd: how far every other course is shifted, in blocks."""
    for r, (c, d) in enumerate(zip(zs, zs[1:])):
        ed = [s0, *[v for h in sorted(holes) if h[2] < (c + d) / 2 < h[3] for v in h[:2]], s1]
        for a, e in zip(ed[::2], ed[1::2]):
            if e - a < .03: continue
            n = max(1, round((e - a) / step)); q = [a] + [a + (e - a) * (i + odd * (r % 2)) / n for i in range(n + 1) if .12 < (i + odd * (r % 2)) * (e - a) / n < e - a - .12] + [e]
            for u, v in zip(q, q[1:]): box(m, o - back, o, u + .003, v - .003, c + .003, d - .003, mat, b)
    if bed: w = Mesh(); wall(w, s0, s1, zs[0], zs[-1], list(holes), 'dark', 99); m.join(w, (o - b * 1.3, 0, 0))
def letters(m, s, y, z, w, h, o, mat, font='Arial Bold.ttf', depth=.02, grow=0, tint=(1, 1, 1), rot=0, round_=False):
    """Lettering stretched to a measured size: centre y, foot z, width w, height h. rot turns it round the middle of its foot; round_: smooth curves, for big signs near the street."""
    if h < .18: o, depth = o + depth, 0                         # nobody sees the sides of small letters
    g = .08 if round_ else .06; t = Mesh(); lettering(t, s, 0, 0, g, 0, mat, font, tint, depth, grow * g); v = np.array(t.v, float).reshape(-1, 3); a, b = v.min(0), v.max(0); c, k = math.cos(rot), math.sin(rot)
    if depth: t.f, t.m, t.s = map(list, zip(*[q for q in zip(t.f, t.m, t.s) if max(v[i][0] for i in q[0]) > v[:, 0].max() / 2]))      # nobody sees their backs
    p = (v[:, 1] - (a[1] + b[1]) / 2) * w / (b[1] - a[1]); q = (v[:, 2] - a[2]) * h / (b[2] - a[2]); t.v = [(o + e, y + f * c - g * k, z + f * k + g * c) for e, f, g in zip(v[:, 0], p, q)]; m.join(t)
def bead(m, c, r, mat='gilt'):
    """Bead of eight faces, for the long rows."""
    r = np.broadcast_to(r, 3); m.add([(c[0] + a * r[0], c[1] + b * r[1], c[2] + e * r[2]) for a, b, e in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [[i, (i + 1) % 4, 4] for i in range(4)] + [[(i + 1) % 4, i, 5] for i in range(4)], mat, True)
def dome(m, c, r, mat='gilt', n=8):
    """Round bead on a flat ground, seen from in front only: as cheap as `bead`, but round."""
    m.add([(c[0], c[1] + r * math.cos(a), c[2] + r * math.sin(a)) for a in np.arange(n) * math.tau / n] + [(c[0] + r, c[1], c[2])], [[i, (i + 1) % n, n] for i in range(n)], mat, True)
def loom(m, P, at=lambda s: 0, n=1, r=.005, sag=.05):
    """n loose cables along the wall from clip to clip (s, z), each hanging its own way between them; at(s): depth of the wall."""
    q_ = random.Random(round(abs(P[0][0] * 131 + P[0][1] * 17)))
    for j in range(n):
        f = q_.uniform(.4, 1.3); q = []
        for (a, z), (b, y) in zip(P, P[1:]): w = abs(b - a); k = 5 if w > .8 else 3 if w > .3 else 1; d = sag * f * q_.uniform(.5, 1.6) * min(w, 1.4); q += [(at(a) + .02 + .010 * j, a + (b - a) * t + .010 * j * (w < .1), z + (y - z) * t - d * 4 * t * (1 - t) - .012 * j) for t in np.arange(k) / k]
        tube(m, q + [(at(P[-1][0]) + .02 + .010 * j, *P[-1])], r * (1 - .18 * j), 'cable', 3)
_a = lambda c, z, a, b, t0, t1, n=9: [(c + a * math.cos(w), z + b * math.sin(w)) for w in np.radians(np.linspace(t0, t1, n))]
PEN = dict(A=[[(0, 0), (.5, 1)], [(1, 0), (.5, 1)], [(.13, .26), (.87, .26)]], E=[[(.12, 0), (.12, 1)], [(0, 1), (.95, 1)], [(0, 0), (1, 0)], [(.12, .52), (.7, .52)]], F=[[(.15, 0), (.15, 1)], [(0, 1), (1, 1)], [(.15, .52), (.75, .52)]], H=[[(.12, 0), (.12, 1)], [(.88, 0), (.88, 1)], [(.12, .55), (.88, .55)]], I=[[(.5, 0), (.5, 1)]], L=[[(.15, 1), (.15, 0)], [(0, 0), (1, 0)]],
           M=[[(.08, 0), (.08, 1)], [(.08, 1), (.5, .3)], [(.5, .3), (.92, 1)], [(.92, 1), (.92, 0)]], O=[_a(.5, .5, .5, .5, 0, 360, 17)], P=[[(.12, 0), (.12, 1)], [(0, 1), (.5, 1), *_a(.5, .74, .45, .26, 72, -72, 6), (.5, .48), (.12, .48)]], S=[_a(.5, .75, .42, .25, 25, 262, 9) + _a(.5, .25, .47, .25, 82, -155, 9)], T=[[(.5, 0), (.5, 1)], [(0, 1), (1, 1)]], U=[[(.1, 1), (.1, .35), *_a(.5, .35, .4, .35, 200, 340, 6), (.9, .35), (.9, 1)]], J=[[(.72, 1), (.72, .3), *_a(.36, .3, .36, .3, -25, -170, 7)]])
PEN.update(Q=PEN['O'] + [[(.55, .25), (1.05, -.08)]], R=PEN['P'] + [[(.48, .48), (.95, 0)]], **{',': [[(.6, .10), (.3, -.16)]], '7': [[(0, 1), (1, 1)], [(1, 1), (.35, 0)]], '9': [_a(.5, .68, .42, .32, 0, 360, 11), [(.92, .68), (.85, .3), (.5, 0)]]})
PEN.update(V=[[(0, 1), (.5, 0)], [(.5, 0), (1, 1)]], N=[[(.1, 0), (.1, 1)], [(.1, 1), (.9, 0)], [(.9, 0), (.9, 1)]], B=[[(.12, 0), (.12, 1)], [(0, 1), (.5, 1), *_a(.5, .76, .36, .24, 72, -72, 6), (.12, .52)], [(.12, .52), (.52, .52), *_a(.52, .26, .44, .26, 72, -72, 6), (0, 0)]], D=[[(.12, 0), (.12, 1)], [(0, 1), (.42, 1), *_a(.42, .5, .54, .5, 72, -72, 8), (0, 0)]])
def pen(m, ch, s, z, w, h, o, t, mat='gilt', rot=0):
    """One slender capital drawn with strokes of width t and small serifs, a low ridge along each stroke; foot centre at (s, z), turned by rot."""
    c, k = math.cos(rot), math.sin(rot); L = [[((x - .5) * w, y * h) for x, y in q] for q in PEN[ch]]; L += [[(p[0] - 1.1 * t, p[1]), (p[0] + 1.1 * t, p[1])] for q in L for p, n in ((q[0], q[1]), (q[-1], q[-2])) if min(abs(p[1]), abs(p[1] - h)) < 1e-6 and abs(n[1] - p[1]) > 2 * abs(n[0] - p[0])]
    for i, q in enumerate(L):
        p = np.array(q); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; e = np.c_[-d[:, 1], d[:, 0]] * t / 2 * (.7 if len(q) == 2 and abs(p[0, 1] - p[1, 1]) < 1e-9 else 1); R = [[(o + g, s + a * c - b * k, z + a * k + b * c) for a, b in v] for g, v in ((0, p - e), (.005, p), (0, p + e))]; strip(m, R[0], R[1], mat); strip(m, R[1], R[2], mat)
def word(m, text, s, z, W, h, o, t, mat='gilt'):
    """A word over the width W, letters of their own width with even gaps."""
    f = [{'I': .2, 'O': 1.2, 'M': 1.2}.get(c, 1) for c in text]; w = W / (sum(f) + .38 * (len(f) - 1)); x = s - W / 2
    for c, q in zip(text, f): pen(m, c, x + q * w / 2, z, w * max(q, .5), h, o, t, mat); x += (q + .38) * w
def shop_card(m, o, a, b, z0, z1, i=0, deep=0):
    """Shop behind glass on one flat card (paint.rua), for openings nobody comes close to from the square. deep: the card stands that far behind a clear pane, with side walls, floor and ceiling."""
    if deep: quad(m, o, a, b, z0, z1, 'shopglass'); m.add([(p, s, z) for p in (o, o - deep) for s, z in ((a, z0), (b, z0), (b, z1), (a, z1))], [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k][::-1] for k in range(4)], 'dark'); o -= deep
    v = .285 + .25 * (i % 2); m.add([(o, a, z0), (o, b, z0), (o, b, z1), (o, a, z1)], [[0, 1, 2, 3]], 'rua', uv=[(v, .02), (v + .18, .02), (v + .18, .395), (v, .395)])
def weed(m, o, s, z, h=.16, n=6):
    """Tuft of grass in a gutter or on a ledge: bent blades of one triangle and a half."""
    r = random.Random(round(s * 100 + z)); 
    for _ in range(n): a = r.uniform(0, 6.3); d = h * r.uniform(.5, 1.1); e = r.uniform(.15, .6) * d; c, k = math.cos(a), math.sin(a); g = r.uniform(.7, 1.2); m.add([(o - k * .008, s + c * .008, z), (o + k * .008, s - c * .008, z), (o + c * e * .4, s + k * e * .4, z + d * .7), (o + c * e, s + k * e, z + d)], [[0, 1, 2], [0, 2, 3]], 'matte', False, (.085 * g, .105 * g, .03 * g))
def shift(mesh, o=0, y=0, z=0): k = Mesh(); k.join(mesh, (o, y, z)); return k
def scrolls(m, o, y, z, R, turns, a0, r, mat='iron', n=11, sides=3, plane='wall', grow=1):
    """Iron spiral starting at angle a0 (degrees) with radius R and winding inwards. plane 'wall': seen from the street, 'side': standing out from the wall."""
    t = np.linspace(0, 1, n + 1); w = np.radians(a0) + turns * math.tau * t; q = R * (1 - .78 * t); p = [(o, y + b * math.cos(c), z + b * math.sin(c)) if plane == 'wall' else (o + b * math.cos(c), y, z + b * math.sin(c)) for b, c in zip(q, w)]
    tube(m, p, r, mat, sides, up=(1, 0, 0) if plane == 'wall' else (0, 1, 0))
