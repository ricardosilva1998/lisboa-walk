# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two rocky seats at the north ends of the ponds of Avenida da Liberdade, one stone river god on each (photos avenida-405 west pond, avenida-257 east pond).
Own space in metres: 0 = middle of the rock at ground height, water side towards -Y, +X the god's left (picture right in 405). Sizes from 405, scaled by the 0.78 m fence.
Without Blender, with its python (numpy, openvdb):  PY parts/avenida_water/grotto.py west|east <out.png> az,el ..."""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE.parent / 'statues'))      # the statues session's kit, read only
if 'bpy' not in sys.modules: import cap      # memory guard
from sdf import Field, ell, unit, V
SEAT = 3.0                                    # top of the rock, where the god sits
LIP = V(.42, -1.42, 3.42)                     # mouth of the west god's urn (405). East: no photo shows water, so there is none
AT = {'east': (-197.48, 591.64, 9.21), 'west': (-237.10, 578.44, 10.15)}; TURN = 1.85 - math.pi / 2      # project metres and turn, from parts/avenida/data/things.json (their rocks: water side -x, turn 1.85)
RX, RY = 2.9, 2.35                            # half width and half depth at the ground

def boulder(c, r, R, rng, cuts=15):
    """A broken stone: an ellipsoid with flat faces cut off, a little worn."""
    n = rng.normal(size=(cuts, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; o = rng.uniform(.42, .80, cuts); r = np.asarray(r, float); lo, hi, base = ell(c, r, R); m = r.min(); N = (n / r) @ np.asarray(R).T; L = np.linalg.norm(N, axis=1)
    def fn(X, Y, Z):
        d = base(X, Y, Z)
        for a, l, k in zip(N, L, o):
            e = ((X - np.float32(c[0])) * np.float32(a[0]) + (Y - np.float32(c[1])) * np.float32(a[1]) + (Z - np.float32(c[2])) * np.float32(a[2]) - np.float32(k)) / np.float32(l); q = np.float32(.05 * m); h = np.maximum(q - np.abs(d - e), 0) / q; d = np.maximum(d, e) + h * h * q / 4
        return d
    return lo, hi, fn
def slab(c, r):
    c, r = np.asarray(c, float), np.asarray(r, float)
    return c - r, c + r, lambda X, Y, Z: np.maximum(np.maximum(np.abs(X - np.float32(c[0])) - np.float32(r[0]), np.abs(Y - np.float32(c[1])) - np.float32(r[1])), np.abs(Z - np.float32(c[2])) - np.float32(r[2]))
def craggy(rng):
    """Weathered surface: ridges and pits from a few octaves of folded waves."""
    W = [(rng.normal(size=(3, 3)) * k, rng.uniform(0, 6.28, 3), a) for k, a in ((3.2, .050), (7., .030), (15., .016), (29., .008))]
    def d(X, Y, Z, _):
        o = 0
        for m, p, a in W: q = [np.sin(np.float32(m[i, 0]) * X + np.float32(m[i, 1]) * Y + np.float32(m[i, 2]) * Z + np.float32(p[i])) for i in range(3)]; o = o + np.float32(a) * (np.abs(q[0] * q[1]) + np.abs(q[1] * q[2]) - np.float32(.8))
        return o
    return d
def turned(rng, flat=.35):
    a, b, c = rng.uniform(0, 2 * np.pi), rng.normal(0, flat), rng.normal(0, flat); z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); x = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); y = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]]); return z @ x @ y
def outline(a, z):
    """How far the heap reaches in direction a at height z (share of the top): steep over the water, sloping at the sides and behind."""
    front = .5 + .5 * math.cos(a + math.pi / 2); t = min(max(z / SEAT, 0), 1); return (1 - t) ** (.65 + .35 * (1 - front)) * (.72 - .12 * front) + .28 + .06 * front * t
def on_rim(name, p, r):
    """Would a stone of radius r at p lie on the pond's rim? Outlines: data/ponds.json (ponds.py)."""
    c, s = math.cos(TURN), math.sin(TURN); q = np.array([AT[name][0] + c * p[0] - s * p[1], AT[name][1] + s * p[0] + c * p[1]]); near = 9.
    for o in json.loads((HERE / 'data/ponds.json').read_text()): a = np.array(o['outline']); e = np.roll(a, -1, 0) - a; k = np.clip(((q - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-9), 0, 1); near = min(near, np.linalg.norm(a + e * k[:, None] - q, axis=1).min())
    return near < r + .3
def rocks(name, h=.04):
    rng = np.random.default_rng(405 if name == 'west' else 257); crag = craggy(rng); f = Field((-3.9, -3.3, -.35), (3.9, 3.5, SEAT + .5), h)
    for i in range(9): z = i / 8 * (SEAT - .35); f.add(ell((0, .12, z), (RX * .86 * outline(0, z), RY * .88 * outline(math.pi / 2, z), .55)), .25, m=.3, disp=crag)      # core, so that no gap goes through
    for row in range(11):      # stones of 30 to 90 cm, most of them small (405)
        z = (row + .35) / 11 * SEAT; n = int(31 - 1.7 * row)
        for i in range(n):
            a = (i + rng.uniform(-.25, .25) + .5 * (row % 2)) / n * 2 * math.pi; o = outline(a, z) * rng.uniform(.84, .99); s = rng.choice([rng.uniform(.17, .28), rng.uniform(.20, .34), rng.uniform(.32, .52)]) * (1.1 - .035 * row)
            f.add(boulder((RX * o * math.cos(a), RY * o * math.sin(a), z + rng.uniform(-.08, .08)), s * np.array([rng.uniform(1.0, 1.45), rng.uniform(.8, 1.1), rng.uniform(.62, .85)]), turned(rng), rng), .025, disp=crag)
    for i in range(20):      # loose stones at the foot, beside the water (405); the fence stands 3.2 m from the middle
        a = rng.uniform(0, 2 * math.pi); s = rng.uniform(.16, .30); at = (RX * rng.uniform(.96, 1.05) * math.cos(a), RY * rng.uniform(.98, 1.10) * math.sin(a), -.02)
        if on_rim(name, at, 1.3 * s + .1): continue
        f.add(boulder(at, s * np.array([1.3, 1, .7]), turned(rng), rng), .02)
    if name == 'west':
        for z in np.arange(.0, LIP[2] - .35, .16): f.add(ell((LIP[0] + .10 * math.sin(3 * z), -RY * outline(-math.pi / 2, z) - .22, z), (.27, .30, .2)), .06, sub=True)      # the gully of the water
        for i in range(7): s = rng.uniform(.10, .17); f.add(boulder((LIP[0] + rng.uniform(-.16, .16), -RY * outline(-math.pi / 2, .4 + .32 * i) - .02, .4 + .32 * i), s * np.array([1.4, 1.1, .6]), turned(rng, .2), rng), .02)      # ledges it breaks on
        # low iron gate in the dark, left of the water (405)
        f.add(slab((-.72, -RY * .95, .47), (.25, .75, .45)), .03, sub=True)
    f.add(ell((0, .05, SEAT + .42), (.95, .75, .45)), .10, sub=True)      # a worn place to sit
    return f

POND = -.10                                   # water of the pond against the ground, to be read from avenida's floor at the build
def runs(f, rng, n):
    """Paths of falling water that really meet the rock: a drop falls, slides along the stone it hits, jumps off at the next edge. Returns (points, seconds, share of the time spent on stone)."""
    out = []
    for i in range(n):
        p = LIP + V(rng.normal(0, .035), rng.normal(0, .02), rng.normal(0, .02)); v = V(rng.normal(0, .05), -.45 + rng.normal(0, .06), 0); P = [p]; wet = 0; dt = .02
        while p[2] > POND and len(P) < 180:
            v = v + V(0, 0, -9.81 * dt); p = p + v * dt; d = float(f.at(p[None])[0])
            if d < .03:
                g = f.grad(p[None])[0]; p = p + g * (.03 - d); v = v - g * min(v @ g, 0) * rng.uniform(1.0, 1.1); v = v * (.5, .8, .95) + V(rng.normal(0, .07) + (LIP[0] - p[0]) * .8, -.03, 0); wet += 1
            P.append(p)
        if p[2] <= POND: out.append((np.array(P), np.arange(len(P)) * dt, wet / len(P)))      # one that stays in a hollow is dropped
    return out
def ground_plants(name, f, v, rng):
    """Where ferns and ivy root: points of the rock with the way it faces there. West (405): thick on both flanks and behind, the front beside the water bare. East (257): ferns in front too."""
    p = v[rng.permutation(len(v))[:9000]]; g = f.grad(p); front = np.clip(-p[:, 1] / RY, 0, 1) * np.exp(-(p[:, 0] / (1.25 if name == 'west' else .45)) ** 2)
    keep = (p[:, 2] > .10) & (p[:, 2] < SEAT - .15) & (g[:, 2] > -.15) & ((name == 'east') | (np.abs(p[:, 0] - LIP[0]) > .42) | (p[:, 1] > -.6)) & ((name == 'east') | (np.abs(p[:, 0] + .72) > .36) | (p[:, 1] > -.6) | (p[:, 2] > 1.05)) & (rng.random(len(p)) > front * 1.3); return p[keep], g[keep]
def spaced(p, r, n):
    out = []
    for i in range(len(p)):
        if len(out) == n: break
        if not out or np.linalg.norm(p[out] - p[i], axis=1).min() > r: out.append(i)
    return np.array(out)

if __name__ == '__main__':
    import women as w
    f = rocks(sys.argv[1]); v, q = f.mesh(); print(f.n, len(q), 'quads', v.min(0).round(2), v.max(0).round(2)); im = []
    for s in sys.argv[3:]:
        az, el = (math.radians(float(x)) for x in s.split(',')); at = V(0, 0, 1.6); d = V(math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)); px = 640; c = w.aimed(at + d * 14, at, 14 * px / 7.2, px, px)
        im.append(w.draw(v, q, c, (0, 0, px, px), 1, unit(V(-.45 * math.cos(az) + .55 * math.sin(az), -.55 * math.cos(az) - .45 * math.sin(az), .7)))[..., :3])
    from seated import save_img; save_img(sys.argv[2], (np.hstack(im) / 255.) ** 1.2)
