# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared street objects for the Avenida and for the river bank.

    import sys; sys.path.insert(0, '<repo>/parts/props'); import avenida_river as ar
    me = ar.iron_bench(level='near')      # a bpy mesh; same arguments give the same mesh; level 'near' | 'mid' | 'far' (far=True means level='far')

All stand on the ground: origin on the paving, front (the walker's side) towards +Y, metres, linear colours. cafe_set() gives a list of placements, like details.bike_row.
iron_bench and the slim bollard are the shapes of parts/avenida/things.py, called there; table and chairs are cafe.py and street_props.py.
Photos (reference/refs/): avenida/avenida-264, 262 (bench, bin), avenida-12 (kiosk tables), 017 (dock), docas-021 (lamp, drum), padrao 19 (bollard with chain). No photo: tub, stone bench, taxi sign, lifebuoy, rods.
Counts: NOTES.md, "Avenida and riverside". Check and pictures: avenida_river_pictures.py."""
import functools, importlib.util, math, pathlib, random, sys
import numpy as np
from mathutils import Vector
import cafe, details, street_props
from cafe import bend
from details import BLACK, DARK, STEEL, W3, Bag, Rot, T, finish, piece
P = pathlib.Path(__file__).resolve().parent.parent
cafe.SPEC.update({'stone': dict(col='../../calcada_square/tex/lioz_color', nrm='../../calcada_square/tex/lioz_normal', rough=.75)})
STONE, GREEN, ORANGE, WHITE, YELLOW, BLUE = (.60, .57, .50), (.012, .062, .036), (.72, .10, .012), (.78, .77, .73), (.52, .33, .03), (.010, .060, .30)
pick = lambda level, near, mid, far: dict(near=near, mid=mid, far=far)[level]

@functools.lru_cache(None)
def _avenida():
    """parts/avenida/things.py, imported aside: a street's own `things` or `mesh` stays what it is"""
    old, path = sys.modules.get('mesh'), sys.path[:]; sys.modules['mesh'] = details._kit()[0]
    try: s = importlib.util.spec_from_file_location('avenida_things', P / 'avenida/things.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
    finally:
        sys.path[:] = path; sys.modules.pop('mesh')
        if old: sys.modules['mesh'] = old
def _theirs(name, light):
    """A piece of the avenue as a Bag in our one shared material"""
    m = getattr(_avenida(), name).__wrapped__(far=light); b, g = Bag(), Bag(); details._from_kit(b, m, {k: ('plain', np.ones(3)) for k in set(m.m)}); g.put(b, Rot(-90, 'Z')); return g      # _from_kit turns by 90 degrees

# ---------------------------------------------------------------- Avenida
@piece
def iron_bench(wear=.4, seed=0, level='near'):
    """Slatted bench with a rolled back on curled iron legs, 1.9 m along x, one sits towards +Y."""
    if level != 'far': g = _theirs('bench', level == 'mid')
    else:
        g = Bag(); c = (.018, .036, .026); g.box((1.9, .50, .03), T((0, .16, .43)), 'plain', c, 0); g.box((1.9, .03, .42), T((0, -.19, .645)) @ Rot(20, 'X'), 'plain', c, 0)
        for x in (-.8, .8): g.box((.04, .56, .42), T((x, .10, .21)), 'plain', BLACK, 0)
    return finish(g, 'iron_bench', level, wear, seed)

@piece
def stone_bench(length=1.9, colour=STONE, wear=.6, seed=0, level='near'):
    """Limestone slab on two blocks, no back, 0.50 deep, 0.45 high."""
    g = Bag(); near = level == 'near'; mt = 'stone' if near else 'plain'; c = np.array(colour) * (1.25 if near else 1)
    if level == 'far': g.box((length, .50, .45), T((0, 0, .225)), mt, c * .9, 0)
    else:
        g.box((length, .50, .13), T((0, 0, .385)), mt, c, .014 if near else 0)
        for s in (-1, 1): g.box((.30, .40, .32), T((s * (length / 2 - .32), 0, .16)), mt, c * .88, .010 if near else 0)
    if near: r = random.Random(seed); o = np.array((r.random(), r.random())); g.uv = [np.array([p[[i for i in range(3) if i != int(np.argmax(np.abs(q)))]] for p, q in zip(v, n)]) + o for v, n in zip(g.v, g.n)]      # one metre of picture on every side
    return finish(g, 'stone_bench', level, wear, seed)

def cafe_set(chairs=3, size=.70, colour=(.020, .085, .050), top=(.52, .52, .50), turn=20, wear=.5, seed=0, level='near'):
    """Round table with folding chairs round it: [(mesh, (x, y, degrees)), ...], table first. Two different meshes, whatever the number."""
    assert level in ('near', 'mid', 'far'), level; r = random.Random(seed + 5); light = level != 'near'
    out = [(cafe.table(size=size, round_=True, cloth=None, bare=top, on=(), wear=wear, seed=0, far=light), (0, 0, 0))]; chair = street_props.folding_chair(colour=colour, frame=GREEN, wear=wear, seed=0, far=light)
    for i in range(chairs): a = turn + i * 360 / chairs + r.uniform(-9, 9); d = size / 2 + r.uniform(.22, .36); out.append((chair, (d * math.cos(math.radians(a)), d * math.sin(math.radians(a)), a + 90 + r.uniform(-12, 12))))
    return out

@piece
def flower_tub(radius=.42, height=.52, flowers=(.62, .02, .03), colour=(.50, .47, .41), wear=.5, seed=0, level='near'):
    """Round tub with a thick rim, leaves and flowers up to 0.35 m above it. flowers: colour, or None for leaves only."""
    g = Bag(); r = random.Random(seed + 31); R, H = radius, height; near, far = level == 'near', level == 'far'
    g.lathe([(R * .70, 0), (R * .72, .05), (R * .93, H - .10), (R * .93, H - .10), (R, H - .085), (R, H - .012), (R * .985, H), (R * .88, H), (R * .86, H - .05)] if near else [(R * .70, 0), (R, H)] if far else [(R * .70, 0), (R * .93, H - .09), (R, H - .08), (R, H), (R * .88, H)], (0, 0, 0), 'plain', colour, pick(level, 22, 12, 6))
    g.lathe([(R * .95, H - .05), (0, H - .04)], (0, 0, 0), 'plain', (.045, .030, .019), pick(level, 12, 8, 6))
    def card(q, a, z, s, tilt, col, cell): M = Rot(a, 'Z') @ T((0, q, z)) @ Rot(tilt, 'X'); g.quad([tuple(M @ Vector(p)) for p in ((s, 0, -s), (-s, 0, -s), (-s, 0, s), (s, 0, s))], col, cell, 'detail_cut')
    n = pick(level, 20, 9, 3); s = pick(level, .17, .20, .25) * R / .42
    for i in range(n): k = r.uniform(.6, 1.05); card(R * .8 * math.sqrt((i + .5) / n) if not far else .02, i * (137.5 if not far else 60), H + s * r.uniform(.45, .8), s * r.uniform(.85, 1.1), r.uniform(-55, 5) if not far else 0, (k, k * 1.05, k * .8), 'leaves')
    m = 0 if not flowers else pick(level, 13, 6, 2)
    for i in range(m): k = r.uniform(.75, 1.15); card(R * .75 * math.sqrt((i + .5) / m) if not far else .05, i * 137.5 + 40, H + s * r.uniform(1.0, 1.35), s * .75, r.uniform(-75, -25), np.minimum(np.array(flowers) * k, 1), 'flowers')
    return finish(g, 'flower_tub', level, wear, seed)

@piece
def bike_dock(n=4, gap=.70, wear=.4, seed=0, level='near'):
    """n empty docks for shared bicycles on their slab along x, middle at 0; the bicycles come from +Y. No name, no number. 0.95 high."""
    g = Bag(); near, far = level == 'near', level == 'far'; bev = .006 if near else 0; L = n * gap
    g.box((L, .80, .08), T((0, 0, .04)), 'plain', (.40, .39, .36), .012 if near else 0)
    for i in range(n):
        x = (i - (n - 1) / 2) * gap
        g.box((.07, .05, .80), T((x, -.13, .47)) @ Rot(-14, 'X'), 'plain', (.11, .115, .12), bev)      # flat bar leaning to the bicycle
        g.box((.15, .36, .13), T((x, .05, .885)), 'plain', (.46, .47, .47), .016 if near else 0)
        if far: continue
        g.quad([W3(-x + u, v, .232) for u, v in ((-.030, .845), (.030, .845), (.030, .925), (-.030, .925))], (.012, .012, .012)); g.box((.20, .22, .012), T((x, -.23, .086)), 'plain', (.16, .16, .165), 0)      # mouth of the lock, foot plate
        g.quad([(x - .035, .10, .952), (x + .035, .10, .952), (x + .035, .16, .952), (x - .035, .16, .952)], (.05, .42, .10))      # lamp: free
        if near:
            for s in (-1, 1):
                g.tube([(x + s * .045, .22, .885), (x + s * .045, .30, .885)], .010, 5, 'plain', DARK)      # guides of the lock
                for y in (-.30, -.16): g.box((.018, .018, .010), T((x + s * .075, y, .096)), 'plain', STEEL, 0)
    return finish(g, 'bike_dock', level, wear, seed)

_bar = lambda x0, x1, y0, y1: ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
_leg = lambda x0, x1, w=.032: ((x0, 0), (x0 + w, 0), (x1 + w, 1), (x1, 1))      # a slanted stroke from x0 at the foot to x1 at the top
STROKES = {'T': (.100, (_bar(0, .100, .82, 1), _bar(.035, .065, 0, .82))), 'A': (.122, (_leg(0, .045), _leg(.090, .045), _bar(.028, .094, .24, .40))),
           'X': (.112, (_leg(0, .078, .034), _leg(.078, 0, .034))), 'I': (.030, (_bar(0, .030, 0, 1),))}

@piece
def taxi_sign(text='TAXI', height=2.75, both=True, wear=.35, seed=0, level='near'):
    """Blue plate 0.60 x 0.70 m with a white field and the word (letters of STROKES only), on a grey pole; both: the same on its back."""
    g = Bag(); near, far = level == 'near', level == 'far'; z = height - .37; q = Bag()
    g.tube([(0, 0, 0), (0, 0, height)], .030, pick(level, 10, 6, 3), 'plain', (.34, .35, .35)); g.box((.60, .022, .70), T((0, .042, z)), 'plain', BLUE, .004 if near else 0)
    if near: [g.box((.11, .075, .035), T((0, .005, z + d)), 'plain', (.30, .31, .31), .003) for d in (-.22, .22)]; g.lathe([(.075, 0), (.075, .012), (.032, .03)], (0, 0, 0), 'plain', (.30, .31, .31), 10)
    rect = lambda u0, v0, u1, v1, o, col, cell=None: q.quad([W3(u, z + v, o) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], col, cell)
    rect(-.24, -.22, .24, .22, .0545, WHITE)
    if far: rect(-.19, -.07, .19, .07, .062, (.10, .10, .10))
    else:
        h, t = .165, .030; wide = sum(STROKES[c][0] for c in text) + .022 * (len(text) - 1); k = min(1, .43 / wide); u = -wide * k / 2; o = .0565
        for c in text:
            for st in STROKES[c][1]: q.quad([W3(u + x * k, z - h / 2 + y * h, o) for x, y in st], (.012, .012, .014)); o += .0002
            u += (STROKES[c][0] + .022) * k
    if near: [rect(-.27, v - .006, .27, v + .006, .0545, WHITE) for v in (-.315, .315)]
    g.put(q, T((0, 0, 0)))
    if both: g.box((.60, .022, .70), T((0, -.042, z)), 'plain', BLUE, .004 if near else 0); g.put(q, Rot(180, 'Z'))
    return finish(g, 'taxi_sign', level, wear, seed)

# ---------------------------------------------------------------- by the water
EYE = .80      # height of the chain's eyes on the iron bollard
@piece
def bollard(kind='iron', colour=None, wear=.6, seed=0, level='near'):
    """'iron': cast iron, 0.99 m, with two eyes for a chain along x. 'drum': low mooring bollard at the edge of a quay, 0.64 m. 'slim': the avenue's thin steel post, 0.88 m."""
    near, far = level == 'near', level == 'far'
    if kind == 'slim': return finish(_theirs('bollard', not near), 'bollard_slim', level, wear, seed)
    g = Bag(); n = pick(level, 16, 8, 5)
    if kind == 'drum': g.lathe([(.25, 0), (.25, .03), (.19, .05), (.185, .42), (.23, .47), (.235, .60), (.20, .635), (0, .645)] if near else [(.21, 0), (.185, .42), (.235, .50), (.22, .63), (0, .645)] if not far else [(.20, 0), (.22, .63), (0, .645)], (0, 0, 0), 'plain', colour or YELLOW, n)
    else:
        assert kind == 'iron', kind; c = colour or (.030, .032, .034)
        g.lathe([(.125, 0), (.125, .05), (.105, .09), (.085, .30), (.072, .52), (.085, .54), (.085, .60), (.066, .63), (.060, .74), (.078, .76), (.078, .84), (.055, .86), (.078, .90), (.078, .93), (.055, .975), (0, .99)] if near else [(.125, 0), (.105, .09), (.070, .55), (.063, .74), (.078, .78), (.078, .92), (0, .99)] if not far else [(.115, 0), (.068, .6), (.072, .93), (0, .99)], (0, 0, 0), 'plain', c, n)
        if near:
            for s in (-1, 1): a = np.linspace(0, math.tau, 9); g.tube(np.stack([s * .098 + .024 * np.cos(a), 0 * a, EYE + .024 * np.sin(a)], 1), .007, 4, 'plain', c, caps=False)
    return finish(g, f'bollard_{kind}', level, wear, seed)

@piece
def chain(span=2.4, sag=.22, height=EYE, colour=(.045, .044, .042), wear=.5, seed=0, level='near'):
    """Chain between two iron bollards `span` apart, along x: origin on the ground in the middle between them."""
    g = Bag(); w = span / 2 - .115; z = lambda x: height - sag * (1 - (x / w) ** 2)
    if level != 'near': x = np.linspace(-w, w, pick(level, 0, 11, 5)); g.tube(np.stack([x, 0 * x, z(x)], 1), .012, 3, 'plain', colour, caps=False)
    else:
        x = np.linspace(-w, w, 200); L = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z(x))))]; n = round(L[-1] / .062); a = np.linspace(0, math.tau, 7)
        for i in range(n):      # every second link lies flat
            c = np.interp((i + .5) / n * L[-1], L, x); d = np.array((1, 0, 2 * sag * c / w ** 2)); d /= np.linalg.norm(d); e = np.array((0, 1., 0)) if i % 2 else np.array((-d[2], 0, d[0])); g.tube(np.array((c, 0, z(c))) + np.outer(np.cos(a) * .042, d) + np.outer(np.sin(a) * .021, e), .0065, 3, 'plain', colour, caps=False)
    lift = min(v[:, 2].min() for v in g.v); assert lift > .05, 'the chain drags on the ground'
    return finish(g, 'chain', level, 0, seed, settle=False)

@piece
def river_lamp(height=3.86, colour=(.020, .021, .022), wear=.5, seed=0, level='near'):
    """Black post with one milky globe, the lamp of the promenade at the docks."""
    g = Bag(); k = height / 3.86; near, far = level == 'near', level == 'far'
    g.lathe([(r, z * k) for r, z in ([(.17, 0), (.17, .05), (.12, .09), (.115, .42), (.075, .50), (.062, .55), (.055, 2.9), (.075, 2.93), (.075, 2.99), (.05, 3.02), (.05, 3.16), (.13, 3.22), (.13, 3.27), (.02, 3.3)] if near else [(.16, 0), (.115, .42), (.060, .55), (.052, 3.1), (.13, 3.25)] if not far else [(.10, 0), (.055, .6), (.055, 3.27)])], (0, 0, 0), 'plain', colour, pick(level, 12, 7, 4))
    t = np.linspace(-1.25, math.pi / 2, pick(level, 9, 5, 4)); g.lathe([(.29 * math.cos(q) if q < 1.57 else 0, 3.57 * k + .29 * math.sin(q)) for q in t], (0, 0, 0), 'gloss' if near else 'plain', (.74, .73, .68), pick(level, 16, 9, 6))
    return finish(g, 'river_lamp', level, wear, seed)

@piece
def lifebuoy_post(height=1.95, wear=.45, seed=0, level='near'):
    """Orange and white ring with its rope on a white board, on a steel post at the edge of the quay."""
    g = Bag(); near, far = level == 'near', level == 'far'; z, R, y = height - .47, .29, .105
    g.tube([(0, 0, 0), (0, 0, height)], .032, pick(level, 10, 6, 3), 'plain', (.36, .37, .37)); g.box((.80, .025, .90), T((0, .045, z)), 'plain', WHITE, .005 if near else 0)
    g.box((.84, .20, .025), T((0, .10, z + .465)) @ Rot(-8, 'X'), 'plain', ORANGE, .004 if near else 0)      # the roof, at every level
    if near: g.lathe([(.085, 0), (.085, .012), (.034, .03)], (0, 0, 0), 'plain', (.30, .31, .31), 10); g.box((.05, .13, .04), T((0, .10, z + R - .075)), 'plain', DARK, .004)      # small roof, foot, hook
    ring = lambda r, a: np.stack([r * np.cos(a), 0 * a + y, z + r * np.sin(a)], 1)
    for i in range(4):
        m = i * math.pi / 2 + math.pi / 4; w = .17      # white bands at 45 degrees, orange between
        for a0, a1, c in ((m - w, m + w, WHITE), (m + w, m + math.pi / 2 - w, ORANGE)): g.tube(ring(R, np.linspace(a0, a1, pick(level, 3 if c is WHITE else 6, 2 if c is WHITE else 4, 2))), .056, pick(level, 9, 5, 3), 'plain', c, caps=False)
        if near: a = np.linspace(m, m + math.pi / 2, 8); g.tube(ring(R + .060 + .035 * np.sin((a - m) * 2), a), .007, 4, 'plain', (.62, .58, .46), caps=False)
    if not far: a = np.linspace(0, 2 * math.tau, 30 if near else 9); g.tube(np.stack([.30 + (.055 + .012 * a / a[-1]) * np.cos(a), .085 + .03 * a / a[-1], z - .33 + .085 * np.sin(a)], 1), .010, 4 if near else 3, 'plain', (.62, .58, .46), caps=False)      # the coil
    return finish(g, 'lifebuoy_post', level, wear, seed)

@piece
def fishing_rods(n=2, rail=1.05, length=3.6, railing=True, bucket=True, wear=.4, seed=0, level='near'):
    """Rods leaning over a railing at y = 0, tips out over the water (-Y), a bucket beside them. railing=False: put it at your own rail, `rail` = height of its top. No line to the water."""
    g = Bag(); near, far = level == 'near', level == 'far'; r = random.Random(seed + 12); q = pick(level, 6, 4, 3)
    if railing:
        c = (.42, .43, .42); g.tube([(-1.2, 0, rail - .024), (1.2, 0, rail - .024)], .024, pick(level, 8, 5, 3), 'plain', c)
        for x in (-1.15, 0, 1.15) if not far else (-1.15, 1.15): g.box((.012 if near else .02, .065, rail - .03), T((x, 0, (rail - .03) / 2)), 'plain', c, 0)
        for i in range(4) if not far else (1,): h = (i + 1) / 5 * rail; g.tube([(-1.2, 0, h), (1.2, 0, h)], .009, q - 1 if near else 3, 'plain', c, caps=False)
    for i in range(n):
        x = (i - (n - 1) / 2) * .62 + r.uniform(-.08, .08); foot = Vector((x + r.uniform(-.12, .12), r.uniform(.42, .56), .015)); d = Vector((x, .034, rail + .012)) - foot; d.normalize(); K = length * r.uniform(.92, 1.06); at = lambda s, d=d, foot=foot, K=K: foot + d * s + Vector((0, -.16, -.10)) * (max(0, s - 1.3) / (K - 1.3)) ** 2
        col = ((.05, .05, .055), (.16, .02, .018), (.02, .05, .12))[(i + seed) % 3]
        for s0, s1, rad in ((.55, 1.5, .0095), (1.5, 2.6, .0065), (2.6, K, .0045)): g.tube([at(s) for s in np.linspace(s0, min(s1, K), 2 if s1 < 2 or not near else 4)], rad if not far else .010, q - 1 if near else 3, 'plain', col, caps=False)
        g.tube([at(0), at(.56)], .015, q, 'plain', (.40, .26, .13) if i % 2 == 0 else (.03, .03, .03))      # cork or foam grip
        if far: continue
        side = d.cross(Vector((1, 0, 0))).normalized(); side = side if side.y > 0 else -side; o = at(.42) + side * .075; g.tube([at(.42), o], .008, 4, 'plain', DARK); g.tube([o - d * .035, o + d * .045], .027, 9 if near else 5, 'plain', (.30, .30, .31))      # reel
        if near:
            g.tube([o, o + Vector((.055, 0, 0)), o + Vector((.06, 0, 0)) + side * .05], .005, 4, 'plain', STEEL)
            for s in (1.25, 1.8, 2.35, 2.9, K - .02): p = at(s) + side * .016; a = np.linspace(0, math.tau, 6); e = d.cross(side); g.tube([p + (side * math.cos(t) + e * math.sin(t)) * .012 for t in a], .002, 3, 'plain', STEEL, caps=False)      # rings
    if bucket:
        x = (n / 2) * .62 + .10; m = pick(level, 14, 8, 5); g.lathe([(0, .008), (.105, 0), (.135, .27), (.145, .27), (.145, .285), (.128, .285), (.118, .20), (0, .20)] if near else [(.105, 0), (.140, .285), (0, .22)], (x, .34, 0), 'plain', (.70, .70, .66), m)
        if near: a = np.linspace(0, math.pi, 9); g.tube(np.stack([x + .14 * np.cos(a), .34 + .13 * np.sin(a), .275 - .02 * np.sin(a)], 1), .004, 4, 'plain', STEEL, caps=False)
    return finish(g, 'fishing_rods', level, wear, seed)

@piece
def litter_bin(wear=.5, seed=0, level='near'):
    """Dark grey round bin with straight ribbed sides, a wide opening between two solid cheeks under a curved hood and a small pale plate, 1.15 m (photo 264)."""
    g = Bag(); near, far = level == 'near', level == 'far'; c = (.085, .092, .105); R = .235
    g.lathe([(0, 0), (R + .008, 0), (R + .008, .04), (R, .04), (R, .84), (R + .012, .84), (R + .012, .88), (0, .88)] if near else [(R + .006, 0), (R + .006, .88), (0, .88)], (0, 0, 0), 'plain', c, pick(level, 24, 12, 7))
    if near:
        for i in range(32): g.box((.010, .012, .78), Rot(i * 360 / 32, 'Z') @ T((R, 0, .44)), 'plain', np.array(c) * 1.15, 0)      # fine upright ribs
        g.quad([W3(u, v, R + .0075) for u, v in ((-.065, .53), (.065, .53), (.065, .66), (-.065, .66))], (.62, .56, .40))
    for x in (-1, 1): g.box((.075, .30, .16), T((x * .195, 0, .95)), 'plain', c, .012 if near else 0)      # cheeks
    arc = [(y, 1.02 + .13 * math.sin(a)) for a in np.linspace(0, math.pi, pick(level, 11, 6, 3)) for y in (-.245 * math.cos(a),)]
    q = Bag(); details.slab(q, [(y, z, .16) for y, z in arc], .32, c, sides=(1,)); g.put(q, Rot(90, 'Z'))      # hood
    return finish(g, 'litter_bin', level, wear, seed)

SET = {'iron_bench': iron_bench, 'stone_bench': stone_bench, 'flower_tub': flower_tub, 'bike_dock': bike_dock, 'taxi_sign': taxi_sign, 'bollard iron': functools.partial(bollard, 'iron'), 'bollard drum': functools.partial(bollard, 'drum'), 'bollard slim': functools.partial(bollard, 'slim'), 'chain': chain,
       'river_lamp': river_lamp, 'lifebuoy_post': lifebuoy_post, 'fishing_rods': fishing_rods, 'litter_bin': litter_bin}
