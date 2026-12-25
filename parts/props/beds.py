# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plants for beds and terraces, on one leaf picture (one material, one draw a kind when copied instanced).

    import sys; sys.path.insert(0, '<repo>/parts/props'); import beds
    me = beds.strap(seed=1); me = beds.strap(far=True)      # or beds.glb, nodes <name> and <name>_far (terrace_kit_build.py -- beds)

Origin on the ground, metres. Photos: docs/city/photos avenida 267 (bright strap leaves in rows about .6 m apart, brown earth, fallen leaves), 282 (dark ones), 405 (flax, spider plants, giant strelitzia), 264 (mound).
Earth under them: tex/beds_soil.webp and beds_soil_n.webp, 1024 px = 2 m, repeats, roughness .95. litter() lies on the earth or on paving."""
import functools, math
import numpy as np
import trees
from trees import Quads, unit
UP = np.array((0., 0, 1)); BRIGHT, DARK, PALE, WHITE = (4, 60), (68, 124), (132, 188), (1, 1, 1)
cell = lambda x0, x1, y0, y1: (x0 / 1024, x1 / 1024, 1 - y1 / 512, 1 - y0 / 512)      # u0, u1, v foot, v top
PADDLE, STALK, TUFT, SPRIG, FALLEN = cell(200, 376, 4, 508), cell(390, 498, 6, 430), cell(386, 510, 444, 508), [cell(516 + 254 * k, 768 + 254 * k, 6, 248) for k in (0, 1)], [cell(518 + 254 * k, 768 + 254 * k, 260, 510) for k in (0, 1)]
def outward(q):
    """Corner order follows the normal: the viewer turns the normal of a face seen from behind"""
    for i, V in enumerate(q.v):
        back = (np.cross(V[:, 1] - V[:, 0], V[:, 3] - V[:, 0]) * q.n[i].mean(1)).sum(-1) < 0
        for a in (q.v, q.n, q.uv, q.c): a[i] = np.where(back[:, None, None], a[i][:, ::-1], a[i])
def piece(f):
    store = {}
    @functools.wraps(f)
    def g(seed=0, far=False, **k):
        key = (seed, far, *sorted(k.items()))
        if key not in store: q = Quads(); f(q, np.random.default_rng([seed, 77]), far, **k); outward(q); store[key] = q.mesh(f'bed_{f.__name__}_{seed}_{"far" if far else "near"}', 'leaf_beds')
        return store[key]
    return g
def blade(q, foot, a, rise, bend, L, w, steps, uv, tint, shade=.55, up=.75):
    """Leaf from foot in direction a, starting at angle rise, turning down by bend over its length; darker at the foot. No steps: a leaf the far form leaves out"""
    if not steps: return
    o, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); u0, u1, v0, v1 = uv; t = np.linspace(0, 1, steps + 1); p = np.asarray(foot, float); P = [p]; D = []
    for k in range(steps + 1): e = rise - bend * ((k + .5) / steps) ** 1.4; D.append(o * math.cos(e) + UP * math.sin(e)); p = p + D[-1] * L / steps; p[2] = max(p[2], .006); P.append(p)
    for k in range(steps):
        A, B = P[k], P[k + 1]; n = [unit(unit(np.cross(s, -D[min(j, steps)])) * (1 - up) + UP * up + o * .2) for j in (k, k + 1)]; c = [np.array(tint) * (shade + (1 - shade) * min(1, 1.6 * t[j])) for j in (k, k + 1)]; V = [v0 + (v1 - v0) * t[j] for j in (k, k + 1)]
        q.add([A - s * w / 2, A + s * w / 2, B + s * w / 2, B - s * w / 2], [n[0], n[0], n[1], n[1]], [(u0, V[0]), (u1, V[0]), (u1, V[1]), (u0, V[1])], [c[0], c[0], c[1], c[1]])
strip = lambda x: cell(*x, 4, 508)

@piece
def strap(q, r, far, dark=False):
    """One strap-leaved plant, .45 m high, .8 m wide (clivia, agapanthus): rows about .6 m apart. dark: the drooping ones of photo 282."""
    n = 13      # far: 10 of the same 13 leaves, a little wider
    for i in range(n): a = i * 2.39996 + r.uniform(-.25, .25); inner = 1 - (i + .5) / n; blade(q, (.03 * math.cos(a), .03 * math.sin(a), 0), a, .75 + .65 * inner, (1.5 if dark else 1.05) * r.uniform(.8, 1.2), r.uniform(.48, .62), .07 if far else .055, (2 if i % 4 != 3 else 0) if far else 5, strip(DARK if dark else BRIGHT), np.array((.62, .66, .62) if dark else (.92, .95, .80)) * r.uniform(.8, 1.1))
@piece
def spider(q, r, far):
    """Low patch of pale-edged tufts, 1 m across, .2 m high: ground cover, patches may overlap"""
    for i in range(11):
        d, w = .44 * math.sqrt((i + .5) / 11), i * 2.39996; foot = np.array((d * math.cos(w), d * math.sin(w), 0))
        if far:      # two crossed pictures of a whole tuft
            for b in (w, w + 1.57): x = np.array((math.cos(b), math.sin(b), 0)) * .31; u0, u1, v0, v1 = TUFT; c = np.array((.86, .86, .77)); q.add([foot - x, foot + x, foot + x + UP * .32, foot - x + UP * .32], UP, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [c * .6, c * .6, c, c])
            continue
        for j in range(9): blade(q, foot, r.uniform(0, 6.28), r.uniform(.6, 1.3), r.uniform(1.3, 1.9), r.uniform(.24, .36), .030, 3, strip(PALE), np.array((.95, .95, .85)) * r.uniform(.75, 1.05))
@piece
def flax(q, r, far):
    """Tall clump, 1.4 m high, 1.7 m wide, dark sword leaves"""
    for i in range(44): a = i * 2.39996 + r.uniform(-.2, .2); inner = 1 - i / 44; b = .14 * (1 - inner) + .02; blade(q, (b * math.cos(a), b * math.sin(a), 0), a, 1.0 + .5 * inner, r.uniform(.45, 1.15) * (1.25 - .7 * inner), r.uniform(1.05, 1.5), .095 if far else .062, ((1 if i < 22 else 2) if i % 2 else 0) if far else 6, strip(DARK), np.array((.66, .74, .62)) * r.uniform(.7, 1.15), .35)
@piece
def mound(q, r, far):
    """Dense leafy cushion, 1.4 m across, .5 m high: put them .9 m apart for a closed cover"""
    for k in range(0 if far else 4):      # dark core: no earth shows through the leaves
        A, B = (np.array((math.cos(w), math.sin(w), 0)) * .5 for w in (k * math.tau / 4, (k + 1) * math.tau / 4)); q.add([A, B, B * .4 + UP * .3, A * .4 + UP * .3], unit(A + B + UP), [(96 / 1024, 1 - 300 / 512)] * 4, (.16, .20, .12))
    for i in range(58):
        n = 58; z = 1 - (i + .5) / n; a = i * 2.39996; f = math.sqrt(1 - z * z); out = np.array((f * math.cos(a), f * math.sin(a), z)); p = out * (.52, .52, .30) * r.uniform(.85, 1.05); d = unit(out * (.7, .7, .35) + UP * .55 + r.normal(0, .25, 3)); s = unit(np.cross(d, unit(r.normal(size=3)) + out)); L = (.44 if far else .33) * r.uniform(.85, 1.15); w = L * .52
        if far and i % 5 not in (0, 2): continue
        p = p - d * L * .45; p[2] = max(p[2], .0); u0, u1, v0, v1 = SPRIG[i % 2]; c = np.array((.74, .82, .60)) * r.uniform(.8, 1.1); k = .55 + .45 * z; N = unit(out + UP * .5)
        q.add([p - s * w, p + s * w, p + s * w + d * L, p - s * w + d * L], N, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], np.stack([c * k * .55, c * k * .55, c * (.6 + .4 * k), c * (.6 + .4 * k)]))
@piece
def strelitzia(q, r, far, height=4.6):
    """Giant strelitzia: three leaning stems, fans of torn paddle leaves"""
    for k in range(3):
        a0 = k * 2.1 + r.uniform(-.3, .3); h = height * (.42, .30, .20)[k]; foot = np.array((.22 * math.cos(a0), .22 * math.sin(a0), 0)); lean = np.array((math.cos(a0), math.sin(a0), 0)) * h * .16; plane = r.uniform(0, 3.14); u0, u1, v0, v1 = STALK
        side = 3 if far else 6; m = 1 if far else 3; ring = np.arange(side + 1) * math.tau / side; row = lambda t: np.array([foot + lean * t * t + UP * h * t + np.array((math.cos(w), math.sin(w), 0)) * (.10 - .025 * t if t < 1 or far else .03) for w in ring])
        for j in range(m): A, B = row(j / m), row((j + 1) / m); [q.add([A[i], A[i + 1], B[i + 1], B[i]], [[math.cos(ring[x]), math.sin(ring[x]), .3] for x in (i, i + 1, i + 1, i)], [(u0 + (u1 - u0) * i / side, v0 + (v1 - v0) * j / m), (u0 + (u1 - u0) * (i + 1) / side, v0 + (v1 - v0) * j / m), (u0 + (u1 - u0) * (i + 1) / side, v0 + (v1 - v0) * (j + 1) / m), (u0 + (u1 - u0) * i / side, v0 + (v1 - v0) * (j + 1) / m)], (.72, .66, .55)) for i in range(side)]
        top = foot + lean + UP * h; n = 7
        for i in range(n):      # the fan: leaf stalks in one plane, the outer ones lie lower
            s = (i + .5) / n * 2 - 1; a = plane + (0 if s > 0 else math.pi) + r.uniform(-.25, .25); rise = 1.5 - 1.05 * abs(s); l1 = height * r.uniform(.16, .23); o = np.array((math.cos(a), math.sin(a), 0)); d = o * math.cos(rise) + UP * math.sin(rise); mid = top - UP * .1 + d * l1
            blade(q, top - UP * .15, a, rise, .0, l1 + .15, .085 if not far else .12, 1, cell(20, 40, 200, 400), (.62, .70, .55), 1.)
            e = np.cross(np.cross(o, UP), d); b = top - UP * .15; q.add([b - e * .045, b + e * .045, b + e * .03 + d * (l1 + .15), b - e * .03 + d * (l1 + .15)], unit(np.cross(o, UP) + UP), [(20 / 1024, .3), (40 / 1024, .3), (40 / 1024, .6), (20 / 1024, .6)], (.55, .62, .48))      # the stalk seen from the side
            blade(q, mid, a + r.uniform(-.2, .2), rise - .15, r.uniform(.9, 1.5), height * r.uniform(.31, .39), height * .155, 2 if far else 5, PADDLE, np.array((.72, .80, .62)) * r.uniform(.75, 1.12), .8, .6)
@piece
def litter(q, r, far):
    """Fallen plane leaves, patch of 1.3 m, some curled up a little"""
    for i in range(3 if far else 7):
        a, d, w = i * 2.39996, .42 * math.sqrt((i + .5) / (3 if far else 7)), r.uniform(0, 6.28); s = .33 if far else .24; c, z = np.array((d * math.cos(a), d * math.sin(a), .012 + .004 * i)), r.uniform(.0, .025, 4); x, y = np.array((math.cos(w), math.sin(w), 0)) * s, np.array((-math.sin(w), math.cos(w), 0)) * s; u0, u1, v0, v1 = FALLEN[i % 2]
        q.add([c - x - y + UP * z[0], c + x - y + UP * z[1], c + x + y + UP * z[2], c - x + y + UP * z[3]], UP, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], np.array(((.86, .74, .66), (.70, .58, .50), (.95, .90, .72))[r.integers(3)]) * r.uniform(.8, 1.))

def scatter(corners, gap, seed=0, gaps=.12, sizes=(.6, 1.2), edge=.3):
    """Places for plants inside a polygon [(x, y), ...]: [(x, y, turn, scale)]. Never a row: random spots at least gap apart (closer in tufts, wider elsewhere), sizes mixed, a share of bare spots about two plants wide. edge: free strip along the border (strap, spider .3, mound .6, flax 1)."""
    r = np.random.default_rng([seed, 5]); C = np.array(corners, float); lo, hi = C.min(0), C.max(0); D = np.roll(C, -1, 0); out = []; area = np.prod(hi - lo)
    bare = r.uniform(lo, hi, (max(1, round(area * gaps / (2.5 * gap * gap))), 2)) if gaps else np.zeros((0, 2)); f = r.uniform(0, 6.28, 2)
    for p in r.uniform(lo, hi, (int(14 * area / gap ** 2) + 20, 2)):
        if np.sum(((C[:, 1] > p[1]) != (D[:, 1] > p[1])) & (p[0] < (D[:, 0] - C[:, 0]) * (p[1] - C[:, 1]) / np.where(D[:, 1] == C[:, 1], 1e-9, D[:, 1] - C[:, 1]) + C[:, 0])) % 2 == 0: continue
        t = np.clip(((p - C) * (D - C)).sum(1) / np.maximum(((D - C) ** 2).sum(1), 1e-9), 0, 1)[:, None]
        if np.hypot(*(C + (D - C) * t - p).T).min() < edge: continue
        if len(bare) and np.hypot(*(bare - p).T).min() < gap * .9: continue
        k = float(np.clip(r.normal(.92, .18), *sizes)); g = gap * (.72 + .28 * k) * (1 + .22 * math.sin(p[0] * 1.1 / gap * .5 + f[0]) * math.sin(p[1] * .5 / gap + f[1]))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > g for q in out): out.append((float(p[0]), float(p[1]), float(r.uniform(0, math.tau)), k))
    return out

SET = {f'{n}_{s}': functools.partial(f, seed=s, **k) for n, f, k, c in (('strap', strap, {}, 3), ('strap_dark', strap, dict(dark=True), 3), ('spider', spider, {}, 2), ('flax', flax, {}, 2), ('mound', mound, {}, 2), ('strelitzia', strelitzia, {}, 2), ('litter', litter, {}, 2)) for s in range(c)}
