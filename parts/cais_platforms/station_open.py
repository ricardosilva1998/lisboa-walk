# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cais do Sodré railway station (Pardal Monteiro, 1928), OSM w285355889.
Everything is drawn in the frame of the front: (o out of the block fronts, y along the front from south to north with 0 in the middle, z height of the project). place() turns it into project metres.
Heights: laser 2024 and photo c15 (straight view, 38.5 px/m on the block fronts). Photos: c15 whole front, c16 north block, c17 south block and wing, c18 south relief, c19 big window, c20 hall."""
from base import *
import station_paint as ST
A, B = (-660.9, -705.9), (-674.1, -678.5); HALF = math.dist(A, B) / 2                                    # south and north end of the block fronts
FLOOR, SILL = -6.72, -6.30                                                                                # pavement in the middle of the front (-6.95 at its south end, -6.5 at the north end); floor of the hall
def world(o, y): d = ((B[0] - A[0]) / HALF / 2, (B[1] - A[1]) / HALF / 2); y += HALF; return (A[0] + d[0] * y + d[1] * o, A[1] + d[1] * y - d[0] * o)
FLOOR_AT = [world(*p) for p in ((-110, -60), (30, -60), (30, 85), (-110, 85))]
CREAM, PALE, DARK, ROOF, LINE = (.665, .645, .485), (.84, .795, .625), (.040, .044, .043), (.55, .54, .52), (.30, .27, .22)
IRON, GAP = (.0105, .0115, .0120), (.020, .019, .016)                                                     # black iron; the open joints between blocks, which no light reaches
STEP = (1.13, 1.0, .91)                                                                                  # warm cream pink stone of the stairs
# The walk lends the open sky to everything, also behind the doors: what must be dark mirrors less of it (SHINE = share of the usual 4 %). st_pit: rooms, no mirror at all; st_iron: black metal; st_pane: clear dark glass. st_...: own painted sheets, always with explicit uv (station_paint.py)
PICTURES.update(st_cast=('st_cast', .5, (.10, .11, .108)), st_scales=('st_scales', .5, (.10, .11, .108)), st_tiles=('st_tiles', .3, (.45, .42, .35)), st_glass=('st_glass', .2, (.12, .14, .135))); FLAT.update(stlamp=((1, .95, .85), .5), st_pit=((1, 1, 1), .95), st_iron=((1, 1, 1), .5), st_pane=((1, 1, 1), .04)); SHINE = dict(st_pit=0, st_iron=.35, st_pane=.8, st_glass=.5, st_scales=.35, st_cast=.7); TINTED.update(('st_pit', 'st_iron', 'st_pane', 'st_cast', 'st_scales', 'st_tiles', 'st_glass'))
def own(b):
    if FAR: return
    if '--paint' in sys.argv or not all((HERE / f'tex/st_{n}_c.webp').exists() for n in ('cast', 'scales', 'tiles', 'glass')): ST.everything(ST.tex.save)
    for n in ('st_cast', 'st_scales', 'st_tiles', 'st_glass'): b.M[n] = mats._material('cds_' + n, img=n, rough=PICTURES[n][1], tint=True, tex=HERE / 'tex')
    b.M['stlamp'] = mats._material('cds_stlamp', (1, .95, .85), .5, emit=(1, .93, .80, 2.5))
    for n, r_ in (('st_pit', .95), ('st_iron', .5), ('st_pane', .04)): b.M[n] = mats._material('cds_' + n, (1, 1, 1), r_, tint=True)
    for n, k in SHINE.items(): b.M[n].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = k / 2
def offset(path, d):
    """Plan line moved outwards by d (building on its left), corners mitred."""
    p = np.asarray(path, float); e = np.diff(p, axis=0); e /= np.hypot(*e.T)[:, None]; n = np.c_[e[:, 1], -e[:, 0]]; a, b = np.r_[n[:1], n], np.r_[n, n[-1:]]
    return p + d * (a + b) / (1 + (a * b).sum(1))[:, None]
def stain(m, path, lo, hi, tint, k, d=0., mat='plaster', lift=lambda y: 0, step=None, soot=0.):
    """Rain streaks: a skin 3 mm before the wall, darkest at the top in uneven runs, the colour of the wall at its foot. soot: black crust along the top edge."""
    if FAR: return
    step = step or (.085 if soot > .55 else .13); P = offset(path, d + .003); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; g = np.random.default_rng(int(abs(P[0]).sum() * 977 + hi * 131) % 9973); rand = lambda w: np.interp(q, np.arange(0, s[-1] + 2 * w, w) - w * g.random(), g.random(len(np.arange(0, s[-1] + 2 * w, w))))
    n = max(2, round(s[-1] / step) + 1); q = np.linspace(0, s[-1], n); q[1:-1] += g.uniform(-.4, .4, n - 2) * s[-1] / (n - 1); q = np.unique(np.r_[s, q]); run_ = np.clip(.5 * rand(.19) + .5 * rand(.7) + .5 * rand(2.3) - .38, 0, 1); far = .08 + .85 * rand(.27) ** 2 * rand(1.1); T = (0, .12, .3, .55, 1) if not soot else (0, .10, .24, .45, .7, 1); H = abs(hi - lo); l = len(q); V, C = [], []; crust = soot * np.clip(-.12 + 1.7 * rand(.33) * rand(1.7) + .40 * rand(.15), 0, 1); drip = soot * np.clip(3.6 * rand(.12) * rand(.9) - .45, 0, 1); long_ = .07 + .45 * rand(.21) ** 2
    for t in T:
        for i, a in enumerate(q):
            o, y = np.interp(a, s, P[:, 0]), np.interp(a, s, P[:, 1]); f = max(.12, (1 - 1.6 * k * (run_[i] * math.exp(-t / far[i]) + .25 * max(1 - t * 5, 0)) * (t < 1)) * (1 - .92 * min(1, crust[i] * math.exp(-(t * H / .055) ** 2) + drip[i] * math.exp(-t * H / long_[i])) * (1 - t) ** .5)); V.append((o, y, hi + (lo - hi) * t + lift(y))); C.append((tint[0] * f, tint[1] * (f + .012 * (1 - f)), tint[2] * (f + .07 * (1 - f))))
    m.add(V, [[(j + 1) * l + i, (j + 1) * l + i + 1, j * l + i + 1, j * l + i] for j in range(len(T) - 1) for i in range(l - 1)], mat, tint=C)
SPOTS = np.random.default_rng(77)
def blot(m, f, r0, tint, base, k=.8, mat='plaster', flat=1.):
    """Uneven patch in a plane, f(a, b) -> point: full colour in the middle, the wall's own at the rim. counterclockwise seen from outside."""
    if FAR: return
    n = 9; a = np.arange(n) * math.tau / n; q = r0 * SPOTS.uniform(.55, 1.1, n); t = tuple(b + (c - b) * k for c, b in zip(tint, base)); m.add([f(0, 0)] + [f(x * .6 * math.cos(b), x * .6 * flat * math.sin(b)) for x, b in zip(q, a)] + [f(x * math.cos(b), x * flat * math.sin(b)) for x, b in zip(q, a)], [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n] for i in range(n)], mat, tint=[t] * (n + 1) + [base] * n)
def patches(m, o, y0, y1, z0, z1, tint, n):
    """Paint that blistered and was painted over: low spots, a little lighter or darker."""
    done = []
    for _ in range(n * 3):
        r_ = SPOTS.uniform(.07, .22); y, z, e = SPOTS.uniform(y0 + r_ * 1.1, y1 - r_ * 1.1), z0 + (z1 - z0) * SPOTS.uniform(0, 1) ** 1.6, SPOTS.choice((.92, .96, 1.04, 1.07)); z = max(z, z0 + r_ * 1.4)
        if len(done) >= n or any(math.hypot(y - a, (z - b) / 1.25) < 1.15 * (r_ + c) for a, b, c in done): continue             # none on top of another, all before the skin of stain()
        done.append((y, z, r_)); blot(m, lambda a, b: (o + .0045, y + a, z + b), r_, tuple(c * e for c in tint), tint, 1., flat=1.25)
def clear(m, o, pts, seed, k=1.):
    """Clear dark pane, pts = [(y, z)...] from below left: it takes its picture from the sky of the walk; each hangs a little askew, so no two show the same."""
    g = np.random.default_rng(seed); a, b = g.normal(0, .011, 2); p = np.array(pts, float); c = p.mean(0); f = k * g.uniform(.7, 1.35); m.add([(o + a * (y - c[0]) + b * (z - c[1]), y, z) for y, z in pts], [list(range(len(pts)))], 'st_pane', tint=(.0085 * f, .0110 * f, .0105 * f))
def lite(m, o, pts, kind, seed, tint=(1, 1, 1)):
    """Pane that is not clear, pts = [(y, z)...]: its own piece of the painted dirt or of the curtains behind it (folds)."""
    g = np.random.default_rng(seed); u0, v0, u1, v1 = ST.GLASS[kind]; p = np.array(pts, float); a, b = p.min(0), p.max(0); w = np.maximum(b - a, 1e-3); t = (p - a) / w
    if kind == 'dirt': k = np.minimum(w / 1.6, .9); t = g.uniform(0, 1 - k) + t * k
    if g.random() < .5: t[:, 0] = 1 - t[:, 0]
    t = np.clip(t, .004, .996); m.add([(o, *q) for q in pts], [list(range(len(pts)))], 'st_glass', tint=tint, uv=[(u0 + (u1 - u0) * x, v0 + (v1 - v0) * y) for x, y in t])
def tiles(m, o, y0, y1, z0, z1, name, flip=False): m.add([(o, y, z) for y, z in rect(y0, y1, z0, z1)], [[0, 1, 2, 3]], 'st_tiles', uv=[ST.uv(name, 1 - u if flip else u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))])
def cbox(m, o0, o1, y0, y1, z0, z1, mat, tint=(1, 1, 1), step=.36):
    """Box standing on the wall, cut along y so that it can be bent."""
    n = max(1, round((y1 - y0) / L(step, 2.4))); ys = np.linspace(y0, y1, n + 1); R = [(o0, z0), (o1, z0), (o1, z1), (o0, z1)]; m.add([(o, y, z) for y in ys for o, z in R], [[4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j] for i in range(n) for j in range(3)] + [[3, 2, 1, 0], [4 * n + j for j in range(4)]], mat, tint=tint)
def smoothed(P, k=8):
    """Curve through all points of P."""
    P = np.array(P, float); Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; k = L(k, 1); t = np.arange(k)[:, None] / k
    return [tuple(q) for i in range(len(P) - 1) for q in .5 * (2 * Q[i + 1] + (Q[i + 2] - Q[i]) * t + (2 * Q[i] - 5 * Q[i + 1] + 4 * Q[i + 2] - Q[i + 3]) * t ** 2 + (3 * Q[i + 1] - Q[i] - 3 * Q[i + 2] + Q[i + 3]) * t ** 3)] + [tuple(P[-1])]
def bend(m, s, path):
    """Put a flat front (y along the path from its left end seen from outside) round a curve."""
    p = np.array(path, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; d = np.gradient(p, l, axis=0); d /= np.hypot(*d.T)[:, None]; v = np.array(s.v); I = lambda a: np.c_[np.interp(v[:, 1], l, a[:, 0]), np.interp(v[:, 1], l, a[:, 1])]; q, e = I(p), I(d); e /= np.hypot(*e.T)[:, None]; t = Mesh(); t.join(s); t.v = [tuple(x) for x in np.c_[q[:, 0] + e[:, 1] * v[:, 0], q[:, 1] - e[:, 0] * v[:, 0], v[:, 2]]]; m.join(t)
def place(f):
    def g(m): s = Mesh(); f(s); s.v = [(o, y + HALF, z) for o, y, z in s.v]; stand(m, s, A, B)
    return g
def rect(y0, y1, z0, z1): return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
def blocks(m, y0, y1, n, z0, z1, o0, o1, tint, gap=.05):
    """Row of blocks under a ledge with black joints between them."""
    p = (y1 - y0) / n; [bar(m, y0 + i * p + gap / 2, y0 + (i + 1) * p - gap / 2, z0, z1, o0, o1, 'plaster', tint) for i in range(n)]; FAR or bar(m, y0 + gap, y1 - gap, z0 + .012, z1, o0, o1 - .03, 'st_pit', GAP)
def bow(w, end, top, n=24):
    """Flat arch as a height for each y: end at +-w, top in the middle."""
    r = top - end; R = (w * w + r * r) / 2 / r; f = lambda y: end + math.sqrt(max(R * R - min(abs(y), w) ** 2, 0)) - R + r; return f, [(y, f(y)) for y in np.linspace(w, -w, L(n, 8) + 1)]
def bar(m, y0, y1, z0, z1, o0, o1, mat='st_iron', tint=IRON): box(m, o0, o1, y0, y1, z0, z1, mat, tint=tint)
def ribbon(m, pts, w, o, tint, mat='paint', thick=.018):
    """Flat metal band along points (y, z), with its lower edge."""
    p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]] * w / 2; a, b = p - n, p + n; k = len(p); m.add([(o, *q) for q in a] + [(o, *q) for q in b] + [(o - thick, *q) for q in a], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)] + [[2 * k + i, 2 * k + i + 1, i + 1, i] for i in range(k - 1)], mat, tint=tint)
def wave(m, y0, y1, z0, z1, o, n, tint=(.30, .33, .33)):
    """Cast band under the lights: one bold wave that fills it, half circles nested in every bay of it, above and below (photo 15)."""
    if FAR: return
    h, zm, p = z1 - z0, (z0 + z1) / 2, (y1 - y0) / n; ribbon(m, [(y, zm + h * .36 * math.cos((y - y0) / p * math.tau)) for y in np.linspace(y0, y1, n * 12 + 1)], h * .15, o + .012, tint)
    for i in range(2 * n + 1):
        c, up = y0 + i * p / 2, i % 2 == 0
        for r_ in (.27, .13): a = np.linspace(math.pi, 0, 7); q = [(c + p * r_ * math.cos(b), (z0 if up else z1) + (1 if up else -1) * h * r_ * 2.0 * math.sin(b)) for b in a]; q = [t for t in q if y0 - .001 <= t[0] <= y1 + .001]; len(q) > 2 and ribbon(m, q, h * .085, o + .006, tuple(c_ * .8 for c_ in tint))

# ---- the two corner blocks -------------------------------------------------------------------------------------------
BLOCK, W = 11.78, 3.42                                                                                    # middle of a block, half its width
def feathers(m, c, z0, z1, w, inner):
    """Dark cast strip beside the doors: three straight columns of scales, each leaning over the next, a knob where they meet, two rods with slanted bindings on the window side, three balls on top (photos 15, 17). inner: +1 when the window lies to the north."""
    top = z1 - .25; box(m, -.3, -.125, c - w / 2, c + w / 2, z0, z1, 'st_iron', tint=tuple(q * .6 for q in DARK))
    if FAR: return
    n = round((top - z0) / .343 / 2); h = (top - z0) / n / 2; Y = lambda x: c + inner * (x - .33) * w / .66; o = -.125; dk = lambda k: tuple(q * k for q in DARK); turn = lambda f: f if inner > 0 else f[::-1]
    for i in range(2 * n):
        Z = lambda q: z0 + (i + 1) * h - q * h / .343; vt = lambda q: 1 - (q + (0 if i % 2 else .343)) / .686                                     # the binding sits in the upper of the two rows of the sheet
        for x in (.072, .213, .354, .495):
            P = [(x + a, b) for a, b in ((-.057, .340), (.057, .340), (.057, .085), (.038, .045), (0, .016), (-.038, .045), (-.057, .085))]; F = [(o + .024, Y(a), Z(b)) for a, b in P]; k = len(P); uv = [(a / .66, vt(b)) for a, b in P]
            m.add(F, [turn(list(range(k)))], 'st_scales', uv=uv, tint=(1., 1., 1.)); m.add(F + [(o, *q[1:]) for q in F], [turn([k + j, k + (j + 1) % k, (j + 1) % k, j]) for j in range(k)], 'st_scales', uv=uv * 2, tint=(2.2, 2.2, 2.2))
        if i % 2 == 0:
            for j in range(3): b = .250 + .030 * j; tube(m, [(o + .02, Y(.566), Z(b - .006)), (o + .072, Y(.590), Z(b + .004)), (o + .076, Y(.636), Z(b + .018)), (o + .02, Y(.662), Z(b + .034))], .0145, 'st_iron', 5, tint=dk(1.8))
    for x in (.594, .638): tube(m, [(o + .032, Y(x), z0), (o + .032, Y(x), top)], .0215, 'st_iron', 8, tint=dk(1.5))
    box(m, -.3, -.045, c - w / 2, c + w / 2, top, top + .055, 'st_iron', .008, tint=dk(1.5))
    for i in range(3): ball(m, (-.13, c + (i - 1) * w / 3.05, z1 - .10), (.10, .098, .098), 'st_iron', 12, 7, dk(1.8))
PLATE = {}
def relief(m, c, north):
    """Work (south, photo 18) and transport (north, photo 16): the painted height field as a thinned mesh, about 8 cm deep; its fine forms are in the normal map."""
    z0, z1 = 1.20, 2.95; box(m, -.45, -.18, c - 1.85, c + 1.85, z0, z1, 'paint', tint=DARK)
    if FAR: return
    if not PLATE: PLATE['n'], PLATE['s'] = ST.cast()
    h = ST.lay(ST.blur(PLATE['n' if north else 's'], 2.)); H, W_ = h.shape; g = 5; h = h[::g, ::g]; a, b = h.shape; y, z = np.meshgrid(np.linspace(-1.85, 1.85, b), np.linspace(1.75, 0, a)); i = np.arange(a * b).reshape(a, b); q = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('f'); me.from_pydata(np.c_[h.ravel(), y.ravel(), z.ravel()].tolist(), [], q.tolist()); ob = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(ob); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = 10500 / 2 / len(q); r_ = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = np.array([v.co[:] for v in r_.vertices]); F = [list(p.vertices) for p in r_.polygons]; bpy.data.objects.remove(ob); part = H / ST.RH; m.add([(o - .165, c + y_, z0 + z_) for o, y_, z_ in V], F, 'st_cast', True, uv=[((y_ + 1.85) / 3.7, (1 - part if north else 0) + part * z_ / 1.75) for _, y_, z_ in V])
def mosaic(m):
    """Winged wheel over waves (photos 15, 17): one painted sheet. Drawn round (0, 0, 0), looking to +x."""
    w, h = 2.36, 1.46; tiles(m, 0, -w / 2, w / 2, -h / 2, h / 2, 'wings')
def block(m, c, north):
    lo, hi = c - 1.85, c + 1.85
    for y0, y1 in ((c - W, lo), (hi, c + W)):
        box(m, -.45, 0, y0, y1, -2.95, 3.20, 'plaster', tint=CREAM); box(m, -.45, .015, y0, y1, -5.92, -2.95, 'plaster', L(.01, 0), tint=PALE); FAR or box(m, -.1, .022, y0, y1, -2.962, -2.93, 'plaster', tint=tuple(q * .55 for q in CREAM)); box(m, -.45, .07, y0 - .05, y1 + .05, -7.5, -5.92, 'stone', L(.02, 0), tint=STEP)
        blocks(m, y0, y1, 3, 3.00, 3.20, 0, .34, CREAM)
        stain(m, [(0, y0), (0, y1)], 1.1, 2.97, CREAM, .32); stain(m, [(.015, y0), (.015, y1)], -5.9, -5.0, PALE, .10); patches(m, .015, y0, y1, -5.88, -4.3, PALE, 16)
        for a, b in ((y0, y0 + .06), (y1 - .06, y1)): stain(m, [(.07, a), (.07, b)], -6.6, -5.94, STEP, .35, mat='stone')
    n = L(18, 0)
    box(m, -.45, -.06, lo, hi, 3.05, 3.20, 'plaster', tint=CREAM)
    if n: blocks(m, lo, hi, n, 2.96, 3.20, -.30, .10, CREAM, .035); box(m, -.45, -.09, lo, hi, 2.925, 2.99, 'st_pit', tint=GAP)          # clean upper edge of the relief
    for s in (-1, 1):
        y = c + s * 1.51; feathers(m, y, -5.22, 1.05, .66, -s); box(m, -.3, -.085, y - .34, y + .34, -5.92, -5.22, 'st_iron', tint=(.0075, .008, .0085)); box(m, -.45, .03, y - .34, y + .34, -7.5, -5.92, 'stone', L(.02, 0), tint=STEP)
        if not FAR: ribbon(m, [(y - .31, -5.88), (y + .31, -5.26)], .010, -.082, (.05, .052, .052), 'st_iron')
    y0, y1 = c - 1.18, c + 1.18; box(m, -.5, -.05, lo, hi, 1.05, 1.20, 'stone', L(.015, 0), tint=STEP); box(m, -.5, -.08, y0, y1, -1.36, -1.20, 'stone', L(.015, 0), tint=STEP); relief(m, c, north); stain(m, [(-.05, lo), (-.05, hi)], 1.055, 1.195, STEP, .5, mat='stone', soot=.6)
    for i in range(L(9, 0)): bar(m, y0 + (i + .05) * 2.36 / 9, y0 + (i + .95) * 2.36 / 9, -1.44, -1.36, -.4, -.14, 'plaster', PALE)
    box(m, -.5, -.10, y0, y1, -2.95, -2.85, 'stone', tint=STEP); o = -.42
    # window: four lights over four, the cast wave between them; pale folded curtains behind some, half open
    for i in range(4):
        a, b = y0 + i * .59, y0 + (i + 1) * .59
        for k, (za, zb) in enumerate(((-1.2, -.02), (.30, 1.05))): sd = int(500 + c * 10 + i * 7 + k); lite(m, o, rect(a, b, za, zb), 'folds', sd, (.62, .64, .60)) if (north and (i, k) != (1, 0)) or (not north and (i in (1, 2) or (i, k) == (3, 1))) else clear(m, o, rect(a, b, za, zb), sd)
    bar(m, y0, y1, -.02, .30, o - .02, o + .01)
    if not FAR:
        for i in range(5):
            y = min(max(y0 + i * .59, y0 + .028), y1 - .028)
            for za, zb in ((-1.2, 0), (.28, 1.05)): bar(m, y - .028, y + .028, za, zb, o, o + .08)
        for z in (-1.18, -.02, .30, 1.02): bar(m, y0, y1, z - .025, z + .025, o, o + .10)
        wave(m, y0 + .03, y1 - .03, .01, .27, o + .02, 4, (.20, .215, .215))                             # one wave through all four lights (photo 17)
        for s in (-1, 1): box(m, -.5, -.12, c + s * 1.18 - .035, c + s * 1.18 + .035, -7.0, 1.05, 'stone', tint=STEP)
    door(m, y0, y1, -2.95, -.55, 4, int(abs(c) * 10) + north); steps(m, c - 2.25, c + 2.25, .55)
def plate2(m, o0, o1, y0, y1, z, mat, tint, down=False): v = [(o0, y0, z), (o1, y0, z), (o1, y1, z), (o0, y1, z)]; m.add(v, [[3, 2, 1, 0] if down else [0, 1, 2, 3]], mat, tint=tint)
def tread(m, back, nose, z, h, seed):
    """One step along two plan lines (back and nose edge, same number of points): slabs of about 1.4 m with open joints, worn edge, chips, dirt at the foot of the riser."""
    g = np.random.default_rng(seed); B, N = np.array(back, float), np.array(nose, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(N, axis=0).T))]; at = lambda P, t: np.array([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]); cuts = [0.]
    if FAR: k = len(N); m.add([(*p, z) for p in B] + [(*p, z) for p in N] + [(*p, z - h) for p in N], [f for i in range(k - 1) for f in ([i, k + i, k + i + 1, i + 1], [k + i, 2 * k + i, 2 * k + i + 1, k + i + 1])], 'stone', tint=STEP); return
    while cuts[-1] < s[-1] - 2.0: cuts.append(cuts[-1] + g.uniform(1.1, 1.75))
    cuts.append(s[-1])
    for a, b in zip(cuts, cuts[1:]):
        n = max(2, round((b - a) / .30)); T = np.linspace(a + .004, b - .004, n + 1); e = STEP * np.array(g.uniform(.90, 1.08)); V, C = [], []
        for t in T:
            p, q = at(B, t), at(N, t); d = (q - p) / np.hypot(*(q - p)); w = g.uniform(.008, .020) + (.035 if g.random() < .07 else 0); f = g.uniform(.92, 1.06); V += [(*p, z), (*(q - d * w), z - .002), (*(q - d * .002), z - w * .9), (*(q - d * .002), z - h * .55), (*q, z - h - .02)]; C += [e * .80 * f, e * 1.05, e * 1.02 * f, e * .92, e * (.52 + .2 * g.random())]
        m.add(V, [[5 * i + j, 5 * i + j + 1, 5 * i + 6 + j, 5 * i + 5 + j] for i in range(n) for j in range(4)], 'stone', tint=[tuple(c) for c in C])
def steps(m, y0, y1, o, side=.34):
    """Stairs down to the lowest pavement; the ground covers those it does not need."""
    for i in range(L(5, 2)): h, t = L((.16, .34), (.4, .6)); z = SILL - i * h; a, b, e = y0 - i * side, y1 + i * side, o + i * t; back = -1.6 if i == 0 else e - t - .05; k = ([(back, a), (e, a)], [(back, b), (e, b)]); tread(m, [(back, a), (back, b)], [(e, a), (e, b)], z, h, int(1e3 + y0 * 31 + i)); [m.add([(*p, z), (*q, z), (*q, z - h - .02), (*p, z - h - .02)], [[0, 1, 2, 3] if j else [0, 3, 2, 1]], 'stone', tint=STEP) for j, (p, q) in enumerate(k)]
def door(m, y0, y1, top, o, n, seed, gone=()):
    """Black iron front: fanlights over a transom, glazed leaves with one low bar and a riveted closed foot. o: depth of the glass; gone: leaves that stand open (nothing drawn there)."""
    if FAR: clear(m, o, rect(y0, y1, SILL, top), seed); return
    w = (y1 - y0) / n; tr = top - .62; foot = SILL + .62
    for i in range(n + 1): r = .045 if i in (0, n) else .030; y = min(max(y0 + i * w, y0 + r), y1 - r); bar(m, y - r, y + r, SILL if not {i - 1, i} <= set(gone) else tr, top, o - .04, o + .07)
    for z, r in ((top - .03, .035), (tr, .045)): bar(m, y0, y1, z - r, z + r, o - .04, o + .08)
    for i in range(n):
        a, b = y0 + i * w, y0 + (i + 1) * w; clear(m, o, rect(a, b, tr, top), seed * 17 + i, 1.3)
        if i in gone: continue
        clear(m, o, rect(a, b, SILL + 1.30, tr), seed * 17 + i + 40); clear(m, o, rect(a, b, foot, SILL + 1.30), seed * 17 + i + 80, .8); bar(m, a, b, SILL + 1.285, SILL + 1.315, o, o + .05); bar(m, a, b, SILL, foot, o - .02, o + .045); bar(m, a + .06, b - .06, SILL + .14, foot - .10, o + .045, o + .055, 'st_iron', tuple(1.25 * q for q in IRON))
        for z in (SILL + .07, foot - .05):
            for k in range(4): y = a + (k + .5) * w / 4; e = .013; m.add([(o + .045, y - e, z), (o + .045, y, z - e), (o + .045, y + e, z), (o + .045, y, z + e), (o + .057, y, z)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'st_iron', tint=(.022, .024, .025))

# ---- the middle: big window, canopy, five doors ----------------------------------------------------------------------
G, HW = -.75, 7.35; HEAD, ARCH = bow(HW, 1.48, 3.2, 30); COR, CORN = bow(8.2, 3.5, 5.12, 36)              # wall plane; half width and head of the big window; top edge of the wall under the cornice
PIERS = (-4.72, -1.57, 1.57, 4.72); CAN = -1.95                                                           # middles of the door piers; top of the canopy
def middle(m):
    holes = [[(HW, CAN - .02), *ARCH, (-HW, CAN - .02)]]; e = [-7.42] + [p + s * .33 for p in PIERS for s in (-1, 1)] + [7.84]; e[0] = -7.84; bays = [(e[i], e[i + 1]) for i in range(0, 10, 2)]; F0, F1, DT = -2.98, -2.37, -3.00       # frieze, top of the doors
    slab(m, [(-8.2, CAN - .5), (8.2, CAN - .5), *CORN], holes, G - .5, G, 'plaster', CREAM, back=False)
    for a, b in [(p - .33, p + .33) for p in PIERS]: box(m, G - .9, G, a, b, -3.0, CAN - .45, 'plaster', L(.012, 0), tint=CREAM); box(m, G - .9, G + .012, a, b, -5.75, -3.0, 'plaster', L(.012, 0), tint=PALE); FAR or box(m, G - .1, G + .02, a, b, -3.012, -2.98, 'plaster', tint=tuple(q * .55 for q in CREAM)); box(m, G - .9, G + .05, a - .03, b + .03, -7.0, -5.75, 'stone', L(.02, 0), tint=STEP); patches(m, G + .012, a, b, -5.7, -3.8, PALE, 9); stain(m, [(G + .012, a), (G + .012, b)], -5.74, -5.1, PALE, .12)
    for a, b in ((-8.36, e[0]), (e[-1], 8.36)): box(m, G - .9, G, a, b, -5.75, CAN - .45, 'plaster', tint=CREAM); box(m, G - .9, G + .03, a, b, -7.0, -5.75, 'stone', tint=STEP)
    for k, (a, b) in enumerate(bays):
        out = {0: -1, 4: 1}.get(k, 0); c, d = a + .10, b - .10; o = G - .55
        if out: c, d = (c, c + 2.23) if out > 0 else (d - 2.23, d)                                          # outer doors as wide as the others, then a plain panel up to the block (photos 15, 17)
        box(m, G - .75, G - .30, a, b, DT, CAN - .45, 'plaster', tint=CREAM)
        for y0, y1 in ((a, c), (d, b)): box(m, G - .75, G - .34, y0, y1, -7.0, DT, 'plaster', L(.01, 0), tint=CREAM); box(m, G - .75, G - .31, y0, y1, -7.0, -5.75, 'stone', tint=STEP)
        f0, f1 = a, b; n = max(1, round((f1 - f0) / .57)); p = (f1 - f0) / n; [tiles(m, G - .294, f0 + i * p, f0 + (i + 1) * p, F0, F1, 'frieze') for i in range(n)]
        if out and not FAR: y = (d if out > 0 else c) + out * .17; bar(m, y - .006, y + .006, -5.75, DT - .02, G - .345, G - .337, 'plaster', tuple(.35 * q for q in CREAM)); stain(m, [(G - .34, min(y, y + out * .3)), (G - .34, max(y, y + out * .3))], -5.74, -4.9, CREAM, .2)
        if k in (0, 4) or FAR: door(m, c, d, DT, o, 4, 200 + k); continue
        door(m, c, d, DT, o, 4, 200 + k, (0, 1, 2, 3)); s = 1 if k != 3 else -1; tr = DT - .62                          # open: the hall behind is parts/cais_platforms/pf_vest.py
        y = c + .05 if s > 0 else d - .05
        for t in (0, 1): y_ = y + s * .07 * t; box(m, o - .78, o - .02, y_ - .02, y_ + .02, SILL, tr, 'st_iron', tint=IRON)
        m.add([(o - .74, y + s * .095, z) if i in (0, 3) else (o - .08, y + s * .095, z) for i, z in enumerate((SILL + .65, SILL + .65, tr - .08, tr - .08))], [[1, 0, 3, 2] if s > 0 else [0, 1, 2, 3]], 'st_pit', tint=(.009, .010, .010))          # open leaf: seen this flat, glass would mirror the bright sky into the dark hall
    if FAR: [m.add([(G - .9, y, z) for y, z in rect(-7.42, 7.42, SILL, DT)], [[0, 1, 2, 3]], 'room')]
    steps(m, -8.12, 8.12, .30, 0)
    bigwindow(m); crown(m); canopy(m)
RIB, BEIGE, BLUE = (.215, .240, .262), (.27, .245, .20), (.026, .034, .056)
POST, ROW = .355, .905                                                                                    # half width of a post (photo 15: 22 % of a bay); height of a row of panes
def loft(m, o, k, y0, y1, z0, z1):
    """What an open light shows (photo 15): the black loft, the slope of the hall roof and, in the three middle bays, the inner window. k: bay 0 to 4."""
    if k > 2: v = Mesh(); loft(v, 0, 4 - k, 0, y1 - y0, z0, z1); m.add([(o + a, y1 - b, c) for a, b, c in v.v], [f[::-1] for f in v.f], 'st_pit', tint=list(v.t)); return
    P = lambda u, w: (o, y0 + u * (y1 - y0), z0 + w * (z1 - z0)); add = lambda q, t, d=0.: m.add([(a + d, b, c) for a, b, c in (P(*k_) for k_ in ccw(q))], [list(range(len(q)))], 'st_pit', tint=t)
    if k == 0: add([(-.1, 1.02), (-.1, .80), (1.1, .02), (1.1, .44)], (.016, .012, .008), .004); add([(.30, 1.15), (1.1, .60), (1.1, 1.15)], (.022, .018, .013), .004); add([(.30, -.1), (.30, .22), (.62, .14), (.70, -.1)], (.018, .014, .010), .006); return
    line = (lambda u: .34 + .40 * u) if k == 1 else (lambda u: 1.25); a = .06 if k == 1 else .02; add([(a, -.1), (1.1, -.1), (1.1, line(1.1)), (a, line(a))], (.042, .024, .011), .004); g = np.random.default_rng(k); w = .94 / 3
    for i in range(3):
        u0, u1 = a + .02 + i * w, a + i * w + w - .05
        for z_ in (-.18, .25, .68, 1.10):
            t = lambda u: min(z_ + .37, line(u) - .04)
            if t(u0) > z_ + .03: f = g.uniform(.7, 1.15); add([(u0, z_), (u1, z_), (u1, t(u1)), (u0, t(u0))], (.085 * f, .090 * f, .084 * f), .008); add([((u0 + u1) / 2 - .012, z_), ((u0 + u1) / 2 + .012, z_), ((u0 + u1) / 2 + .012, t((u0 + u1) / 2)), ((u0 + u1) / 2 - .012, t((u0 + u1) / 2))], (.030, .018, .009), .010)
def bigwindow(m):
    o = G - .42; g = np.random.default_rng(6); tone = lambda c, a=.88, b=1.14: (lambda k: tuple(q * k for q in c))(g.uniform(a, b)); IR = 'st_iron'
    if FAR:
        pane(m, [(HW, CAN), *ARCH, (-HW, CAN)], [], o, 'gloss', (.10, .115, .11))
        for y in PIERS: bar(m, y - POST, y + POST, CAN, HEAD(y), o, o + .08, 'paint', (.10, .115, .135))
        return
    bot, z0 = .58, .20; pane(m, [(HW, z0), *ARCH, (-HW, z0)], [], o - .02, 'st_pit', GAP); bar(m, -HW, HW, CAN - .3, z0 + 1.6, o - .60, o - .55, 'st_pit', (.0035, .003, .0025)); seed = 900
    for y in PIERS:                                                            # riveted uprights; between them a chain of discs and hourglass links on dark blue, a pane below
        t = min(HEAD(y - POST), HEAD(y + POST)) - .02; up = [(y - POST, t), (y + POST, t), *[(q, HEAD(q) - .01) for q in np.linspace(y + POST, y - POST, 5)]]; bar(m, y - .27, y + .27, bot, t, o, o + .04, IR, BLUE); prism(m, up, o, o + .06, IR, 0, tuple(q * .8 for q in RIB)); seed += 1; lite(m, o + .004, rect(y - .27, y + .27, CAN, z0), 'dirt', seed, (.50, .55, .54))
        for q in (-.19, .19): bar(m, y + q - .013, y + q + .013, CAN, z0, o, o + .04, IR, tone(RIB, .5, .7))
        for s in (-1, 1):
            for za, zb in zip(np.linspace(CAN, t, 9), np.linspace(CAN, t, 9)[1:]): bar(m, y + s * .312 - .043, y + s * .312 + .043, za, zb, o, o + .13, IR, tone(RIB, .72, 1.18))
            bar(m, y + s * .252 - .010, y + s * .252 + .010, bot, t, o, o + .07, IR, tone(RIB, .3, .4)); bar(m, y + s * .205 - .008, y + s * .205 + .008, bot, t, o, o + .055, IR, tone(RIB, .5, .6))
            for z in np.arange(CAN + .08, t, .15): e = .012; Y = y + s * .312; m.add([(o + .13, Y - e, z), (o + .13, Y, z - e), (o + .13, Y + e, z), (o + .13, Y, z + e), (o + .142, Y, z)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], IR, tint=tuple(q * 1.5 for q in RIB))
        N = round((t - bot - .28) / .39); p = (t - bot - .28) / max(N, 1); oval = lambda a, b, z: [(y + a * math.cos(q), z + b * math.sin(q)) for q in np.arange(14) * math.tau / 14]
        for i in range(N + 1):
            z = bot + .15 + i * p; prism(m, oval(.158, .108, z), o + .04, o + .075, IR, 0, tone((.33, .36, .38))); prism(m, oval(.128, .080, z + .008), o + .075, o + .079, IR, 0, tone((.150, .165, .168)))
            if i == N: continue
            for a, b in ((z + .075, z + p / 2), (z + p - .075, z + p / 2)): prism(m, ccw([(y - .115, a), (y + .115, a), (y + .017, b), (y - .017, b)]), o + .04, o + .068, IR, 0, tone((.30, .33, .35)))
        bar(m, y - .27, y + .27, z0, bot, o, o + .05, IR, tuple(q * .35 for q in RIB)); [bar(m, y + (i - 3) * .072 - .015, y + (i - 3) * .072 + .015, z0 + .05, bot - .05, o + .05, o + .10, IR, tone((.24, .27, .285))) for i in range(7)]
        for z in (z0, bot): bar(m, y - .27, y + .27, z - .035, z + .035, o, o + .11, IR, tone(RIB, .7, .9))
    e = [-HW] + [p + s * POST for p in PIERS for s in (-1, 1)] + [HW]
    for k in range(0, 10, 2):
        a, b = e[k], e[k + 1]; n = 4; w = (b - a) / n; bar(m, a, b, z0, bot, o, o + .02, IR, (.012, .013, .014)); wave(m, a + .02, b - .02, z0 + .04, bot - .04, o + .025, 4, (.25, .28, .295))
        for z in (z0, bot): bar(m, a, b, z - .035, z + .035, o, o + .11, IR, tone(RIB, .7, .9))
        for i in range(n):
            for j in range(3):                                                 # panes: each its own dirt
                za, zb = bot + j * ROW, bot + (j + 1) * ROW; y0, y1 = a + i * w, a + (i + 1) * w; ys = np.linspace(y1, y0, 6); hd = lambda y: min(zb, HEAD(y) - .005); seed += 1
                if max(HEAD(y0), HEAD(y1)) <= za + .02: continue
                ys = [y for y in ys if HEAD(y) > za + .01]; pts = [(min(ys), za), (max(ys), za)] + [(y, hd(y)) for y in ys]; lite(m, o, pts, 'dirt', seed, tuple(q * f for q, f in zip((.56, .62, .605), [g.uniform(.62, 1.2)] * 3)))
        thin = lambda y, z1: bar(m, y - .017, y + .017, bot, z1, o, o + .05, IR, tone(BEIGE, .55, 1.25))
        for i in range(n + 1):                                                 # double bars with a dark strip between them
            y = a + i * w
            if 0 < i < n: bar(m, y - .09, y + .09, bot, HEAD(abs(y) + .09) - .01, o, o + .008, IR, (.050, .053, .050)); [thin(y + d, HEAD(y + d) - .01) for d in (-.092, .092)]
            else: thin(a + .02 if i == 0 else b - .02, HEAD(a + .02 if i == 0 else b - .02) - .01)
        for z in (bot + ROW, bot + 2 * ROW):
            for d in (-.085, 0, .085):
                ys = [y for y in np.linspace(a, b, 40) if HEAD(y) > z + d + .02]
                if len(ys) > 1: bar(m, ys[0], ys[-1], z + d - (.075 if d == 0 else .015), z + d + (.075 if d == 0 else .015), o, o + (.0075 if d == 0 else .045), IR, (.050, .053, .050) if d == 0 else tone(BEIGE, .55, 1.25))
        for i, j in ((0, .24), (.76, 1)): seed += 1; lite(m, o + .004, rect(a + i * (b - a), a + j * (b - a), CAN, z0), 'dirt', seed, tuple(q * g.uniform(.8, 1.1) for q in (.47, .53, .52)))
        loft(m, o - .50, k // 2, a + .24 * (b - a), a + .76 * (b - a), CAN, z0)
        for y in (a + .025, a + .24 * (b - a), a + .76 * (b - a), b - .025): bar(m, y - .025, y + .025, CAN, z0, o - (.10 if a + .1 < y < b - .1 else 0), o + .08, IR, tone(RIB, .6, .85))
    sweep(m, [(HW, CAN), *ARCH, (-HW, CAN)], [(-.07, -.42 + G), (.0, -.42 + G), (.0, -.30 + G), (-.07, -.30 + G)][::-1], IR, tuple(q * .5 for q in RIB))
def crown(m):
    """Zigzag over the window, arched cornice with teeth, arched parapet."""
    if not FAR:                                                                # one band that climbs over the arch in 18 peaks, square to it, fan strokes in the triangles (photo 15)
        A_ = np.array(ARCH[::-1]); d = np.gradient(A_, axis=0); d /= np.hypot(*d.T)[:, None]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(A_, axis=0).T))]; N = 19; h = l[-1] / N / 2
        def at(q, g): f = [np.interp(q, l, c) for c in (*A_.T, *d.T)]; return (f[0] - f[3] * g, f[1] + f[2] * g)
        Q = [(-HW, HEAD(-HW) + .02), (-HW, HEAD(-HW) + .60), *[at(i * h, .20 if i % 2 else .52) for i in range(1, 2 * N)], (HW, HEAD(HW) + .60), (HW, HEAD(HW) + .02)]
        def between(a, b, oa, ob, t): U, V_ = offset(Q, a), offset(Q, b); strip(m, [(ob, *q) for q in V_], [(oa, *q) for q in U], 'plaster', tint=t)
        ink = tuple(c * .16 for c in CREAM); between(-.020, .004, G + .008, G + .008, ink); between(.0, .012, G, G + .050, CREAM); between(.012, .108, G + .050, G + .050, tuple(c * 1.04 for c in CREAM)); between(.108, .120, G + .050, G, CREAM); between(.112, .142, G + .008, G + .008, ink)
        for i in range(2, 2 * N, 2):
            top_ = np.array(at(i * h, .36))
            for k in (-.62, 0, .62): b = np.array(at(i * h + k * h, .035)); n = np.array((-(b - top_)[1], (b - top_)[0])); n *= .007 / np.hypot(*n); a = top_ + (b - top_) * .12; m.add([(G + .007, *q) for q in ccw([tuple(a - n), tuple(a + n), tuple(b + n), tuple(b - n)])], [[0, 1, 2, 3]], 'plaster', tint=tuple(c * .30 for c in CREAM))
    lift = lambda g: [(y, z + g) for y, z in CORN]; t = tuple(c * .97 for c in CREAM)
    sweep(m, lift(0), [(0, G - .3), (0, G + .46), (.03, G + .50), (.24, G + .50), (.30, G + .42), (.30, G - .3)][::-1], 'plaster', CREAM)
    ys = np.linspace(-8.38, 8.38, L(61, 13)); bot, top = lambda y: COR(y) + .28, lambda y: max(COR(y) + 1.0, 4.58)                      # tall plain parapet, runs into the towers
    rows = [[(o, y, f(y) + d) for y in ys] for o, f, d in ((G + .16, bot, 0), (G + .16, top, -.10), (G + .20, top, -.10), (G + .20, top, 0), (G - .25, top, 0), (G - .25, bot, 0))]; [strip(m, a, b, 'plaster', tint=c) for a, b, c in zip(rows, rows[1:], (t, t, t, (.30, .28, .24), t))]
    P = [(G + .16, y) for y in ys]; lift_ = lambda y: top(y); stain(m, P, -.68, -.10, t, .42, lift=lift_, soot=.5); stain(m, [(G + .20, y) for y in ys], -.10, 0, t, .4, lift=lift_, soot=.9); stain(m, [(G + .50, y) for y in ys if abs(y) < 8.2], .03, .24, CREAM, .35, lift=COR, soot=.95); stain(m, [(G, y) for y in ys if abs(y) < 8.2], -.95, -.20, CREAM, .16, lift=COR)
    n = L(38, 0)
    for i in range(n):
        y = -8.0 + (i + .5) * 16 / n; w = .185; prism(m, [(y - w, COR(y - w) - .17), (y + w, COR(y + w) - .17), (y + w, COR(y + w) + .01), (y - w, COR(y - w) + .01)], G, G + .40, 'plaster', 0, CREAM)
        if i < n - 1: a, b = y + w - .01, y + 16 / n - w + .01; prism(m, [(a, COR(a) - .158), (b, COR(b) - .158), (b, COR(b) + .01), (a, COR(a) + .01)], G, G + .37, 'st_pit', 0, GAP)
def canopy(m):
    r, w, o1 = .42, 8.95, 2.38; q = [(o1, w - r), (o1 - r, w)]; path = [(G, -w)] + [(o, -y) for o, y in q[::-1]] + q + [(G, w)]; c = tuple(k * .98 for k in CREAM)
    skirt(m, path, [(-.12, CAN - .42), (-.03, CAN - .40), (0, CAN - .34), (0, CAN - .03), (-.03, CAN), (-.5, CAN)], 'plaster', c); plate(m, path, CAN - .015, 'concrete', (.42, .40, .35))
    stain(m, path, CAN - .33, CAN - .03, c, .45, soot=.95)
    v = Mesh(); pane(v, ccw(path), [], 0, 'plaster', tuple(k * .80 for k in c), True); m.join(moved(v, CAN - .42))
    if FAR: return
    for o0, o_1, z in ((G, 1.75, .07), (G, 1.68, .12), (G, 1.02, .19), (G, .95, .24)): box(m, o0, o_1, -w + .30, w - .30, CAN - .42 - z, CAN - .41, 'plaster', .012, tint=tuple(k * .90 for k in c))           # underside: two deep steps, each with a small one before it
    for y in (-w + .02, w - .34): box(m, G, o1 - r - .02, y, y + .32, CAN - .42 - .26, CAN - .41, 'plaster', .015, tint=c)                                                                    # beam along each end (photo 17)
    d = np.array(path); s = np.r_[0, np.cumsum(np.hypot(*np.diff(d, axis=0).T))]; n = int(s[-1] / .125)
    for a in (np.arange(n) + .5) * s[-1] / n: ball(m, (np.interp(a, s, d[:, 0]) - .015, np.interp(a, s, d[:, 1]), CAN - .385), (.055, .055, .05), 'plaster', 6, 4, c)
    for p in PIERS:                                                                                  # curved brackets: they taper straight on to a small row of beads; ribbed edge, carved fan on the sides
        T = np.linspace(1, 0, 14)[:, None]; C_ = (1 - T) ** 3 * (1.92, -2.44) + 3 * T * (1 - T) ** 2 * (.62, -2.60) + 3 * T ** 2 * (1 - T) * (G + .46, -3.02) + T ** 3 * (G + .15, -3.62); edge = lambda z: np.interp(z, C_[:, 1], C_[:, 0]); k = [(G - .01, -3.68), (G + .20, -3.68), *map(tuple, C_), (1.92, CAN - .46), (G - .01, CAN - .46)]
        run(m, k, p - .19, p + .19, 'plaster', c); E_ = C_[4:-1]; R_ = [(o + .028, z - .024) for o, z in E_] + [(o - .02, z + .05) for o, z in E_][::-1]; [run(m, R_ + R_[:1], p + s * .12 - .045, p + s * .12 + .045, 'plaster', c) for s in (-1, 1)]
        for s, (o_, h) in ((s, q_) for s in (-1, 1) for q_ in ((1.75, .07), (1.02, .19))):          # contact shade beside each bracket
            y = [p + s * v for v in (.19, .27, .50)]; z = CAN - .42 - h - .002; m.add([(o, v, z) for v in y for o in (G, o_)], [[0, 1, 3, 2][::-s], [2, 3, 5, 4][::-s]], 'plaster', tint=[tuple(k * f for k in c) for f in (.50, .50, .70, .70, .90, .90)])
        for j in range(7): ball(m, (G + .11, p - .165 + j * .055, -3.715), (.075, .026, .036), 'plaster', 6, 4, c)
        for s in (-1, 1):
            Y = p + s * .19; oc, zc = G + .36, -2.92
            for i in range(3): ribbon_side(m, [(oc + (.08 + .08 * i) * math.cos(a), zc + (.08 + .08 * i) * math.sin(a)) for a in np.linspace(0, math.tau, 15)], .030, Y + s * .012, s, tuple(q * .80 for q in c))
            for a in np.linspace(math.radians(100), math.radians(345), 11):
                q = [(oc + v * math.cos(a), zc + v * math.sin(a)) for v in (.29, .36, .44, .52)]; q = [v for v in q if G + .03 < v[0] < edge(v[1]) - .05 and v[1] > -3.55]
                if len(q) > 1: ribbon_side(m, q, .045, Y + s * .012, s, tuple(v * .78 for v in c))
def ribbon_side(m, pts, w, y, s, tint):
    """Low carving on a cheek that looks along the front."""
    p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]] * w / 2; k = len(p); V = [(q[0], y, q[1]) for q in p - n] + [(q[0], y, q[1]) for q in p + n]; m.add(V, [[i, i + 1, k + i + 1, k + i][::-s] for i in range(k - 1)], 'plaster', tint=tint)
def moved(v, z): v.v = [(y, w, z) for o, y, w in v.v]; return v

# ---- cornice, roofs ----------------------------------------------------------------------------------------------------
def tops(m):
    t = tuple(c * .97 for c in CREAM); rust = (.42, .20, .075)
    for s in (-1, 1):
        path = [(-11.4, s * 15.2), (0, s * 15.2), (0, s * 8.36), (G - .3, s * 8.36)]; path = path if s < 0 else path[::-1]; S = lambda a, b: sorted((s * a, s * b))
        skirt(m, path, [(-.2, 3.16), (.36, 3.20), (.46, 3.26), (.46, 3.50), (.36, 3.60), (-.15, 3.62)], 'plaster', CREAM); skirt(m, path, [(-.10, 3.60), (-.10, 4.38), (-.03, 4.42), (-.03, 4.60), (-.08, 4.65), (-.40, 4.65), (-.40, 3.9)], 'plaster', t)
        for i in range(L(15, 0)): y = s * BLOCK - 1.95 + (i + .5) * 3.9 / 15; prism(m, [(y + .105 * math.cos(a), 4.42 + .15 * math.sin(a)) for a in np.linspace(math.pi, math.tau, 8)], -.10, -.035, 'plaster', 0, t)          # half round teeth under the coping
        for y0, y1, z in ((8.36, 8.95, 4.65), (8.95, BLOCK - 1.95, 4.74), (BLOCK + 1.95, 14.42, 4.74), (14.47, 15.18, 4.50)): bar(m, *S(y0, y1), 3.61, z, -.5, -.02, 'plaster', t); e = [(-.02, y) for y in S(y0, y1)]; stain(m, e, 3.62, z - .004, t, .32, soot=.8)
        bar(m, *S(14.42, 14.47), 3.61, 4.45, -.5, -.12, 'dark')
        stain(m, [(-.10, s * BLOCK - 1.95), (-.10, s * BLOCK + 1.95)], 3.62, 4.30, t, .30); stain(m, [(-.035, s * BLOCK - 1.95), (-.035, s * BLOCK + 1.95)], 4.43, 4.60, t, .3, soot=.9); k = [(-11.4, -15.2), (-.55, -15.2)]; k = k if s < 0 else [(o, -y) for o, y in k[::-1]]; stain(m, k, 3.62, 4.42, t, .32, -.10, soot=.6)
        stain(m, path, 3.27, 3.497, CREAM, .38, .46, soot=1.); skirt(m, path, [(.462, 3.497), (.362, 3.603)], 'plaster', (.26, .245, .21)); stain(m, k, 1.5, 3.16, CREAM, .20)
        g = np.random.default_rng(5 + s); [blot(m, lambda a, b: (.469, s * (8.55 + 1.1 * u) + a, 3.44 - .10 * v + b), .055 + .06 * v, rust, tuple(.62 * q for q in CREAM), .30 + .3 * v, flat=.5 + 1.2 * v) for u, v in g.random((9, 2))]          # rust runs in many small spots
        if not FAR:                                                             # the blocks go round to the side, flat strips on the wall there (photo 60)
            Y = lambda d0, d1: sorted((s * (15.2 + d0), s * (15.2 + d1))); [box(m, -.62 - i * .52, -.15 - i * .52, *Y(0, .32), 3.0, 3.19, 'plaster', tint=CREAM) for i in range(21)]; box(m, -11.0, -.2, *Y(0, .29), 3.012, 3.19, 'st_pit', tint=GAP)
            for a, b, z in ((-1.05, -.45, 3.0), (-2.35, -1.75, 3.0), (-2.95, -2.80, 1.45), (-4.10, -3.95, 1.45)): box(m, a, b, *Y(0, .10), -7.5, z, 'plaster', L(.01, 0), tint=CREAM); box(m, a - .02, b + .02, *Y(0, .13), -7.5, -5.92, 'stone', tint=STEP); q = [(a, s * 15.3), (b, s * 15.3)]; stain(m, q if s < 0 else q[::-1], z - 1.1, z, CREAM, .22)
            box(m, -4.10, -2.80, *Y(0, .10), 1.45, 1.60, 'plaster', tint=CREAM)
        bar(m, *S(8.38, 7.82), -7.0, 3.42, G - .2, -.38, 'plaster', CREAM)
        facade(m, *[(o, s * 15.2) for o in ((-4.4, 0) if s < 0 else (0, -4.4))], 'side', 3.3, .95 if s < 0 else 3.45); a, b = ((-11.4, s * 15.2), (-4.4, s * 15.2)); a, b = (a, b) if s < 0 else (b, a); m.add([(*a, -7.5), (*b, -7.5), (*b, 3.3), (*a, 3.3)], [[0, 1, 2, 3]], 'plaster', tint=CREAM)
        m.add([(0, s * 8.36, -7.5), (G - .9, s * 8.36, -7.5), (G - .9, s * 8.36, 3.4), (0, s * 8.36, 3.4)], [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]], 'plaster', tint=CREAM)
    f, _ = bow(9., 3.9, 5.1); ys = [-14.9, *np.linspace(-9, 9, L(13, 5)), 14.9]; strip(m, [(-11.4, y, f(y)) for y in ys], [(-1., y, f(y)) for y in ys], 'concrete', tint=ROOF)
    slabs_ = lambda o0, o1, w, z, t: box(m, o0, o1, -w, w, -7.5 if FAR else 3.82, z, 'plaster', back=True, tint=t); box(m, -13., -11.4, -14, 14, 4., 6.25, 'seam', back=True, tint=(.40, .41, .42)); slabs_(-13., -11.4, 14., 4.0, CREAM); slabs_(-20.6, -13., 14., 4.7, CREAM)
    if not FAR:                                                                 # below 3.82 only the outsides: the entrance hall of parts/cais_platforms stands in there
        for y in (-14., 14.): q = [(-20.6, y, -7.5), (-11.4, y, -7.5), (-11.4, y, 3.82), (-20.6, y, 3.82)]; m.add(q, [[0, 1, 2, 3][::1 if y < 0 else -1]], 'plaster', tint=CREAM)
        w, r = 7.4, (7.35 ** 2 + 1.72 ** 2) / 2 / 1.72; head = lambda y: 3.25 - r + math.sqrt(r * r - min(abs(y), 7.35) ** 2); ys = np.linspace(-w, w, 25)      # the arch of the hall's stained glass stays open (HEAD in parts/cais_platforms/pf_vest.py), 5 cm wider
        for y0, y1, a, b in ((-14., -w, -.6, -.6), (w, 14., -.6, -.6), *((u, v, head(u), head(v)) for u, v in zip(ys, ys[1:]))): m.add([(-20.6, y0, a), (-20.6, y1, b), (-20.6, y1, 3.82), (-20.6, y0, 3.82)], [[3, 2, 1, 0]], 'plaster', tint=CREAM)
def hipped(m, pts, eave, ridge, mat='tile', tint=(.78, .70, .64)):
    """Roof over a strip: pts = [(outer point, inner point)...] along its length."""
    out_, in_ = [(*a, eave) for a, b in pts], [(*b, eave) for a, b in pts]; mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ridge) for a, b in pts]
    for i, j in ((0, 1), (-1, -2)): v = np.array(mid[j]) - mid[i]; k = min(1, 3.4 / np.hypot(*v[:2])); mid[i] = tuple(np.array(mid[i]) + v * k)
    n = len(pts); 
    for a, b in ((out_, mid), (mid, in_)): m.add([*a, *b], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], mat, tint=tint)
    m.add([in_[0], out_[0], mid[0]], [[0, 1, 2]], mat, tint=tint); m.add([out_[-1], in_[-1], mid[-1]], [[0, 1, 2]], mat, tint=tint)
def facade(m, a, b, kind, eave, mid=None):
    """One straight stretch of a wing seen from outside, a = left end. 'long' = row of windows, 'side' = one, 'plain'."""
    s = Mesh(); w = math.dist(a, b); n = 1 if kind == 'side' else max(1, round(w / 2.75)); p = w / n; up, lo = (.42, .42) if mid else (.58, .62); holes = []
    if kind != 'plain':
        for i in range(n): c = mid or (i + .5) * p; holes += [rect(c - up, c + up, -1.35, .95), rect(c - lo, c + lo, -5.55, -3.0)]
    pane(s, rect(0, w, -7.6, eave), holes, 0, 'plaster', CREAM)
    if kind == 'plain': stand(m, s, a, b); return
    for i in range(n):
        c = mid or (i + .5) * p
        for j_, ((y0, z0), (y1, _), (_, z1), _) in enumerate(holes[i * 2:i * 2 + 2]):
            d = -.28; sd = int(abs(a[0]) * 13 + abs(a[1]) * 7 + i * 5 + j_)
            for q in (((0, y0, z0), (0, y0, z1), (d, y0, z1), (d, y0, z0)), ((0, y1, z1), (0, y1, z0), (d, y1, z0), (d, y1, z1)), ((0, y0, z1), (0, y1, z1), (d, y1, z1), (d, y0, z1)), ((0, y1, z0), (0, y0, z0), (d, y0, z0), (d, y1, z0))): s.add(q, [[0, 1, 2, 3]], 'plaster', tint=CREAM)
            zt, ym = z0 + (z1 - z0) * .70, (y0 + y1) / 2; folds = j_ == 0 and sd % 3 != 1
            if FAR: clear(s, d, rect(y0, y1, z0, z1), sd); continue
            for k, q in enumerate((rect(y0, ym, z0, zt), rect(ym, y1, z0, zt), rect(y0, ym, zt, z1), rect(ym, y1, zt, z1))): lite(s, d, q, 'folds', sd * 4 + k, (.55, .57, .53)) if folds and k % 2 == sd % 2 else clear(s, d, q, sd * 4 + k)
            for y in (y0 + .03, ym, y1 - .03): bar(s, y - .03, y + .03, z0, z1, d, d + .06)
            for z in (z0 + .03, zt, z1 - .03): bar(s, y0, y1, z - .03, z + .03, d, d + .07)
        if FAR: continue
        bar(s, c - up - .08, c + up + .08, -1.47, -1.35, -.05, .09, 'stone', STEP); bar(s, c - lo - .08, c + lo + .08, -5.69, -5.55, -.05, .09, 'stone', STEP)
        q = min(up, .56); bar(s, c - q - .05, c + q + .05, -2.75, -1.75, 0, .025, 'plaster', tuple(k * 1.05 for k in CREAM)); tiles(s, .027, c - q, c + q, -2.70, -1.80, 'panel'); stain(s, [(0, c - up - .08), (0, c + up + .08)], -1.75, -1.48, CREAM, .25) if kind == 'long' else None
    if kind == 'long' and not FAR:
        for i in range(n + 1): y = min(max(i * p, .22), w - .22); bar(s, y - .2, y + .2, -5.9, 1.25, 0, .10, 'plaster', CREAM); stain(s, [(.10, y - .2), (.10, y + .2)], -5.88, -5.2, CREAM, .12)
    stand(m, s, a, b)
def curve(m, path, e, seed):
    """Glazed round corner between front and wing, path = its line (o, y) from the left end seen from outside, e = top (photos 17, 60): three wide doors, tile band, six windows, plain frieze."""
    s = Mesh(); T = float(np.hypot(*np.diff(np.array(path), axis=0).T).sum()); p = T / 3; c = CREAM; B = -.45; DT, S0, S1, W0, W1 = -2.78, -1.20, -1.03, -1.03, .73                    # top of the doors, sill, upper windows (heights by the shares of photo 60)
    for i in range(4):
        y0, y1 = max(i * p - .15, 0), min(i * p + .15, T); cbox(s, B, 0, y0, y1, -7.6, DT, 'plaster', c); cbox(s, B, .05, max(y0 - .035, 0), min(y1 + .035, T), -7.6, -5.65, 'stone', STEP)
        if not FAR: [bar(s, y - .022, y + .022, DT - .22, DT - .02, 0, .03, 'plaster', c) for y in np.linspace(y0 + .05, y1 - .05, 3 if y1 - y0 > .2 else 2)]; stain(s, [(0, y0), (0, y1)], -5.64, -4.9, c, .14)
    cbox(s, B, 0, 0, T, DT, e if FAR else S0 - .02, 'plaster', c)
    for i in range(3): door(s, i * p + .15, (i + 1) * p - .15, DT, -.34, 4, seed + i, (2, 3) if i == 1 else ()); s.add([(-.40, y, z) for y, z in rect(i * p + .13, (i + 1) * p - .13, -7.0, DT + .08)], [[0, 1, 2, 3]], 'st_pit', tint=(.022, .019, .016))
    if not FAR:                                                                # the open leaves of the middle door: a floor and a jointed panel behind, nothing pure black
        a, b = 1.5 * p, 2 * p - .17
        for o_, z0, z1, t in ((-.398, SILL, SILL + .22, (.085, .078, .065)), (-.398, SILL + .55, SILL + 2.0, (.060, .050, .037)), *[(-.396, z, z + .012, (.022, .019, .015)) for z in (SILL + .11, SILL + 1.03, SILL + 1.51)]): s.add([(o_, y, z) for y, z in rect(a, b, z0, z1)], [[0, 1, 2, 3]], 'st_pit', tint=t)
    if FAR:
        for i in range(6): clear(s, .02, rect(i * p / 2 + .19, (i + 1) * p / 2 - .19, W0, W1), i)
        s.add([(.02, y, z) for z in (-2.62, -1.38) for y in np.linspace(.05, T - .05, 4)], [[i, i + 1, i + 5, i + 4] for i in range(3)], 'st_tiles', tint=(.95, .95, .95)); cbox(s, B, .07, 0, T, e - .13, e, 'plaster', (.45, .42, .36)); bend(m, s, path); return
    z0, z1, x0, x1 = -2.62, -1.38, .06, T - .06; n = round((x1 - x0) / .70) - 1; k = (x1 - x0) / (n + 1); o = .012; tiles(s, o, x0, x0 + k / 2, z0, z1, 'end'); tiles(s, o, x1 - k / 2, x1, z0, z1, 'end', True)
    for i in range(n): a = x0 + k * (i + .5); t = lambda y, z: ST.uv('band', (y - a) / k, (z - z0) / (z1 - z0)); q = np.linspace(a, a + k, 3); s.add([(o, y, z) for z in (z0, z1) for y in q], [[0, 1, 4, 3], [1, 2, 5, 4]], 'st_tiles', uv=[t(y, z) for z in (z0, z1) for y in q])
    cbox(s, 0, .045, 0, T, z0 - .07, z0, 'plaster', c); [cbox(s, 0, .045, a, a + .06, z0, z1, 'plaster', c) for a in (0, T - .06)]; N = round(T / .135)
    for i in range(N): bar(s, (i + .14) * T / N, (i + .86) * T / N, z1, z1 + .13, 0, .075, 'plaster', c)
    cbox(s, 0, .05, .02, T - .02, z1 + .01, z1 + .13, 'st_pit', GAP)
    cbox(s, B, .13, 0, T, z1 + .13, W0, 'stone', STEP); stain(s, [(.13, 0), (.13, T)], z1 + .135, W0 - .005, STEP, .4, mat='stone', soot=.6)
    for j in range(7):
        y = j * p / 2; y0, y1 = max(y - .19, 0), min(y + .19, T); cbox(s, -.34, 0, y0, y1, W0, W1, 'plaster', c); [bar(s, q - .018, q + .018, W1 - .40, W1 - .03, 0, .03, 'plaster', c) for q in np.linspace(y0 + .05, y1 - .05, 4)]
        if j == 6: continue
        a, b = y + .19, y + p / 2 - .19; d = -.41; zt = W1 - .47; g = (a + b) / 2
        for i, q in enumerate((rect(a, g, W0, zt), rect(g, b, W0, zt), rect(a, g, zt, W1), rect(g, b, zt, W1))): lite(s, d, q, 'dirt', seed * 9 + j * 4 + i, (.55, .62, .64)) if i < 2 else clear(s, d, q, seed * 9 + j * 4 + i, 1.3)
        for q in (a + .03, g, b - .03): bar(s, q - .03, q + .03, W0, W1, d, d + .06)
        for z in (W0 + .03, zt, W1 - .03): bar(s, a, b, z - .028, z + .028, d, d + .07)
    cbox(s, B, 0, 0, T, W1, e - .13, 'plaster', c); cbox(s, 0, .035, 0, T, W1 + .30, W1 + .40, 'plaster', c); stain(s, [(.035, 0), (.035, T)], W1 + .302, W1 + .398, c, .3, soot=.3); cbox(s, B, .07, 0, T, e - .13, e, 'plaster', (.40, .375, .32)); bend(m, s, path); stain(m, path, e - .95, e - .13, c, .26, soot=.35, step=.16); stain(m, path, e - .13, e - .005, c, .3, .07, soot=1., step=.16)
S_ARC = [(-15.2, -4.2), (-17.8, -4.6), (-20.1, -5.35), (-22.1, -6.5)]; S_END, S_BACK = (-39.1, -23.5), (-18.8, -43.8); N_ARC = [(15.2, -4.5), (17.9, -4.85), (20.4, -5.8), (22.5, -7.1)]; N_END = (50.8, -35.1)
def wings(m):
    sw = lambda P: [(o, y) for y, o in P]
    def body(arc, rest, arc_in, inner, eave, ridge, flip, seed):
        """Round corner, then straight stretches. rest, inner: plan points from the corner outwards."""
        turn = lambda P: P if flip else P[::-1]; A = smoothed(sw(arc)); R = sw([arc[-1], *rest]); I = sw(inner); curve(m, turn(A), eave, seed); P = turn(R)
        for a, b in zip(P, P[1:]): facade(m, a, b, 'long', eave)
        prof = [(-.1, eave - .62), (.05, eave - .60), (.05, eave - .34), (.30, eave - .30), (.36, eave - .24), (.36, eave - .08), (.28, eave), (-.3, eave)]
        stain(m, P, eave - 1.02, eave - .63, CREAM, .25); skirt(m, P, prof, 'plaster', CREAM); stain(m, P, eave - .24, eave - .085, CREAM, .35, .36, soot=1.); skirt(m, P, [(0, -7.6), (.07, -7.6), (.07, -5.92), (0, -5.88)], 'stone', STEP)
        a, b = np.array(R[0]), np.array(R[1]); d = (b - a) / np.hypot(*(b - a)); n = np.array((d[1], -d[0])) * (1 if flip else -1); m.add([(*(a + n * o), z) for o, z in prof], [list(range(8)) if flip else list(range(8))[::-1]], 'plaster', tint=CREAM)                 # end of the eave beside the curve
        J = [*sw(arc_in), *I]; K_ = turn(J); [facade(m, b, a, 'plain', eave) for a, b in zip(K_, K_[1:])]; hipped(m, list(zip(turn(R), turn(I))), eave - .02, ridge); plate(m, ccw([*A, *J[:len(arc_in) + 1][::-1]]), eave - .12, 'concrete', tuple(k * .8 for k in ROOF))
        # cheek of the round steps, at the foot of the straight wing (photo 17)
        q = Mesh(); box(q, -.2, 1.95, -.36, 0, -7.6, SILL + .16, 'stone', L(.02, 0), tint=STEP); a_, b_ = (a - d * .0, a + d) if flip else (a - d, a); t = Mesh(); t.join(q, (0, .36 if flip else 1.0, 0)); stand(m, t, tuple(a_), tuple(b_))
    # south wing: from the front round the corner to the west; inner side towards the yard
    body(S_ARC, [S_END, S_BACK], [(-15.2, -11.4), (-15.5, -11.5), (-15.9, -11.7)], [(-16.5, -12.2), (-28.0, -23.5), (-13.3, -38.5)], 2.05, 3.45, False, 300)
    body(N_ARC, [N_END], [(15.2, -11.4), (15.6, -11.5), (16.1, -11.8)], [(16.9, -12.5), (45.0, -40.4)], 2.25, 3.75, True, 320)
    facade(m, *sw([N_END, (45.0, -40.4)]), 'long', 2.25); facade(m, *sw([(-13.3, -38.5), S_BACK]), 'long', 2.05)
    for arc, s, e in ((S_ARC, -1, 2.05), (N_ARC, 1, 2.25)):                   # steel slats on slim posts over the curve, sky between them (photos 17, 60)
        q = [(o - .45, y) for y, o in arc]; q = smoothed(q, 5); d = np.array(q[-1]) - q[-2]; d /= np.hypot(*d); g = np.array((-1., s * .15)); q += [tuple(np.array(q[-1]) + d * a + g * b) for a, b in ((.35, .12), (.55, .45), (.65, 1.0), (.7, 2.6))]; q = q[::-1] if s < 0 else q
        for i in range(L(12, 1)):
            z = e + .10 + i * .125; h = L(.106, 1.5); prof = [(0, z), (.018, z + .004), (.030, z + h * .5), (.018, z + h), (0, z + h)]
            for p in (prof if not FAR else [(0, z), (0, z + h)],): skirt(m, q, p, 'seam', (.60, .62, .645) if i % 5 else (.54, .56, .59)); skirt(m, [(o, y) for o, y in q][::-1], [(0, z), (0, z + h)], 'seam', (.36, .375, .40))
        if not FAR:
            l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(q), axis=0).T))]
            for a in np.linspace(.3, l[-1] - .3, 7): o, y = (np.interp(a, l, np.array(q)[:, k]) for k in (0, 1)); tube(m, [(o - .05, y, e - .1), (o - .05, y, e + 1.5 + .22)], .022, 'paint', 5, True, tint=(.10, .105, .115))
    for arc, s in ((S_ARC, -1), (N_ARC, 1)):                                   # round steps before the curves (photo 17)
        for i in range(L(5, 1)):
            z = SILL - i * .16; g = .55 + i * .34; edge = lambda g: smoothed([(o + g * .92 * (1 if j < 3 else .72), y + s * g * (0 if j == 0 else .38 if j < 3 else .72)) for j, (y, o) in enumerate(arc)], 5); v = edge(g); u = smoothed(sw(arc), 5) if i == 0 else edge(g - .39); u, v = (u, v) if s > 0 else (u[::-1], v[::-1]); tread(m, u, v, z, .16, 700 + i + s)
            k = [(u[0], v[0]), (u[-1], v[-1])]; [m.add([(*p, z), (*q_, z), (*q_, z - .18), (*p, z - .18)], [[0, 1, 2, 3] if j else [0, 3, 2, 1]], 'stone', tint=STEP) for j, (p, q_) in enumerate(k)]
def ashlar(m, o, y0, y1, top, tint, row=.62, long=1.25, seed=3, z0=-7.6):
    """Wall of sawn slabs with straight open joints; top(y) = its upper edge (photo 28)."""
    g = np.random.default_rng(seed); T = max(top(y0), top(y1)); m.add([(o - .012, *q) for q in ((y0, z0), (y1, z0), (y1, top(y1)), (y0, top(y0)))], [[0, 1, 2, 3]], 'st_pit', tint=(.10, .092, .075)); n = max(1, round((y1 - y0) / long)); w = (y1 - y0) / n; j = .005
    for i in range(math.ceil((T - z0) / row)):
        a, b = z0 + i * row, z0 + (i + 1) * row - 2 * j; cuts = [y0 + k * w for k in range(n + 1)] if i % 2 == 0 or n == 1 else [y0, *[y0 + (k + .5) * w for k in range(n)], y1]
        for ya, yb in zip(cuts, cuts[1:]):
            ya, yb = ya + (j if ya > y0 else 0), yb - (j if yb < y1 else 0); ta, tb = min(b, top(ya)), min(b, top(yb)); f = g.uniform(.90, 1.08); h = g.uniform(-.02, .02)
            if ta > a + .01 or tb > a + .01: m.add([(o, ya, a), (o, yb, a), (o, yb, max(tb, a)), (o, ya, max(ta, a))], [[0, 1, 2, 3]], 'stone', tint=tuple(c * f * (1 + k * h) for c, k in zip(tint, (1, 0, -1))))
def halls(m):
    """Train hall and low side halls behind; seen only from the west, the south lane and from above."""
    low = [(-14.0, -38.0), (-17.2, -45.3), (21.5, -83.9), (16.9, -88.5), (23.3, -95.8), (54.9, -64.5), (51.6, -47.7), (49.45, -49.65), (42.85, -42.35), (45.0, -40.4), (16.9, -12.6), (14., -12.6), (14., -20.6), (-14, -20.6), (-14.0, -12.5), (-15.2, -11.5), (-27.5, -23.5)]; q = [(o, y) for y, o in low]
    south, north = [*low[:5], (39.9, -79.3), (-3., -36.), (-9.5, -28.5), (-9.5, -20.6), *low[-4:]], [(11., -20.6), (54.6, -64.8), *low[5:12], (14., -20.6)]      # near: two plates, open over the concourse (parts/cais_platforms/pf_hall.py), which is higher; one C-shaped plate crossed itself at (40.5, -79.3) and was filled as a lid
    for r in [q] if FAR else [[(o, y) for y, o in part] for part in (south, north)]: plate(m, r, -.58, 'concrete', ROOF)
    wall_ = lambda a, b, z0, z1, mat='concrete', t=(.78, .76, .70): m.add([(a[1], a[0], z0), (b[1], b[0], z0), (b[1], b[0], z1), (a[1], a[0], z1)], [[0, 1, 2, 3]], mat, tint=t)
    big = [(-9.5, -20.6), (-9.5, -28.5), (-3.0, -36.0), (40.5, -79.3), (54.6, -64.8), (11.0, -20.6)]
    lou = [(0, -.6)] + [q for k in range(L(13, 0)) for z in [-.52 + k * .215] for q in ((0, z), (.09, z + .02), (.09, z + .11), (0, z + .13))] + [(0, 2.3), (.12, 2.3), (.12, 2.42), (-.3, 2.42)]          # steel louvres (c28, c215)
    ring = [(o, y) for y, o in big[::-1]]; skirt(m, ring, lou, 'paint', (.42, .43, .44), closed=FAR)                      # near: no gable towards the front, it would stand in the entrance hall's window
    c = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in (((-9.5, -20.6), (11., -20.6)), ((-3.0, -36.0), (24., -33.8)), ((40.5, -79.3), (54.6, -64.8)))]
    V = [(o, y, 2.3) for y, o in big] + [(o, y, 2.85) for y, o in c]; m.add(V, [[0, 6, 7, 2, 1][::-1], [2, 7, 8, 3][::-1], [3, 8, 4][::-1], [4, 8, 7, 5][::-1], [5, 7, 6][::-1], *([[5, 6, 0][::-1]] if FAR else [])], 'seam', tint=(.62, .62, .60))
    def side(a, b, z1, n, glass=(-6.2, -3.2), mat='glass'):                    # a = left end seen from outside
        s = Mesh(); w = math.dist(a, b); p = w / n; H = [rect(i * p + .35, (i + 1) * p - .35, *glass) for i in range(n)]; pane(s, rect(0, w, -7.7, z1), H, 0, 'concrete', (.78, .76, .70))
        for h in H:
            s.add([(-.3, *q) for q in h], [[0, 1, 2, 3]], mat)
            for i in range(4): u, v = h[i], h[(i + 1) % 4]; s.add([(0, *v), (0, *u), (-.3, *u), (-.3, *v)], [[0, 1, 2, 3]], 'concrete', tint=(.7, .68, .62))
            if mat == 'glass' and not FAR: [bar(s, y - .03, y + .03, h[0][1], h[2][1], -.3, -.2) for y in np.linspace(h[0][0], h[1][0], 4)]
        bar(s, 0, w, z1 - .35, z1, 0, .18, 'concrete', (.70, .68, .62)); t = Mesh(); t.join(s); a_, b_ = (a[1], a[0]), (b[1], b[0]); stand(m, t, a_, b_)
    side((21.5, -83.9), (-17.2, -45.3), -.45, 12); side((23.3, -95.8), (16.9, -88.5), -.45, 2); side((16.9, -88.5), (21.5, -83.9), -.45, 1); side((-17.2, -45.3), (-13.3, -38.5), -.45, 1)
    # entrance between the north wing and the metro (photos 28, 215): wide and dark under a concrete beam
    e = Mesh(); w = math.dist((45.0, -40.4), (51.6, -47.7)); wall_t, beam_t = (.80, .775, .71), (.70, .68, .61)
    box(e, -3.4, -2.9, -.5, w + .5, -2.6, -.58, 'concrete', tint=wall_t); box(e, -.5, .9, 0, w, -3.30, -2.62, 'concrete', L(.015, 0), tint=beam_t); box(e, -2.9, 1.0, -.02, w + .02, -2.62, -2.50, 'seam', tint=(.55, .56, .57)); [e.add([(0, y, -2.5), (-2.9, y, -2.5), (-2.9, y, -.58), (0, y, -.58)], [[0, 1, 2, 3][::1 if y == 0 else -1]], 'concrete', tint=wall_t) for y in (0, w)]; 
    for y0, y1, t in ((-1, .30 * w, .075), (.30 * w, .42 * w, .115), (.42 * w, .75 * w, .055), (.75 * w, w + 1, .095)): e.add([(-7, y, z) for y, z in rect(y0, y1, -7.6, -2.6)], [[0, 1, 2, 3]], 'st_pit', tint=[(t * .55, t * .54, t * .50)] * 2 + [(t, t * .98, t * .92)] * 2)          # back of the hall: panels, paler under the lights
    plate2(e, -7, .9, -.5, w + .5, -3.29, 'concrete', (.16, .16, .152), True); [e.add([(0, y, -7.6), (-7, y, -7.6), (-7, y, -2.6), (0, y, -2.6)], [[0, 1, 2, 3][::1 if y == 0 else -1]], 'concrete', tint=[(.34, .33, .30), (.13, .127, .118), (.13, .127, .118), (.34, .33, .30)]) for y in (0, w)]
    if FAR: [box(e, -.3, .1, y, y + .4, -7.5, -3.2, 'concrete', tint=beam_t) for y in (.42 * w, .92 * w)]
    else:
        line = (.45, .43, .38); stain(e, [(-2.9, 0), (-2.9, w)], -2.0, -.60, wall_t, .20, mat='concrete', soot=.4); stain(e, [(.9, 0), (.9, w)], -3.28, -2.63, beam_t, .5, mat='concrete', soot=.5); blot(e, lambda a, b: (.905, .27 * w + a, -2.90 + b), .10, (.24, .26, .13), tuple(.86 * c for c in beam_t), .6, 'concrete', 2.4)
        for y in np.arange(.25 * w / 2, w, w / 4): bar(e, y - .010, y + .010, -2.5, -.6, -2.9, -2.894, 'concrete', line); [bar(e, y + d - .022, y + d + .022, z - .022, z + .022, -2.9, -2.893, 'concrete', (.22, .21, .19)) for d in (.55, 1.85) for z in (-2.12, -.98)]
        bar(e, 0, w, -1.56, -1.54, -2.9, -2.894, 'concrete', line); y = .39 * w; box(e, -2.9, -2.62, y - .15, y + .15, -.92, -.60, 'metal', .02); tube(e, [(-2.78, y, -.9), (-2.78, y, -2.5)], .06, 'metal', 10)
        tube(e, [(.25, y - .05, -7.5), (.25, y - .05, -3.3)], .10, 'paint', 14, tint=(.16, .16, .165)); [box(e, -.35, .25, a, a + .36, -7.5, -3.3, 'concrete', .02, tint=beam_t) for a in (y + .12, .90 * w)]; tube(e, [(.25, .90 * w - .22, -7.5), (.25, .90 * w - .22, -3.3)], .10, 'paint', 14, tint=(.16, .16, .165))
        for o in (-.8, -2.9, -5.0):
            for k in range(5): c_ = (.12 + .19 * k) * w; e.add([(o + .09 * math.cos(a), c_ + .09 * math.sin(a), -3.31) for a in np.arange(8) * -math.tau / 8], [list(range(8))], 'stlamp')
        for a in np.linspace(.2, 3.9, 25): box(e, .85 - a - .014, .85 - a + .014, .33, .36, -7.4, -4.55, 'paint', tint=(.34, .345, .36))                   # bar gate along the wing
        for z in (-7.2, -4.7): box(e, -3.1, .75, .325, .365, z, z + .05, 'paint', tint=(.34, .345, .36))
        for a, b in ((.44, .515), (.525, .60), (.61, .685), (.695, .77)):                                                   # glazed doors to the platforms, daylight behind them, a dark train shed roof above
            u, v = a * w, b * w; e.add([(-6.95, *q) for q in rect(u, v, -7.3, -4.05)], [[0, 1, 2, 3]], 'st_pit', tint=[(.24, .23, .21), (.24, .23, .21), (.62, .64, .66), (.62, .64, .66)]); [bar(e, y - .035, y + .035, -7.3, -4.0, -6.95, -6.88) for y in (u, (u + v) / 2, v)]; [bar(e, u, v, z - .03, z + .03, -6.95, -6.88) for z in (-5.2, -4.75, -4.05)]
            bar(e, u, v, -6.2, -5.62, -6.945, -6.94, 'st_pit', (.10, .098, .092))
        for a, b, z0, z1, t in ((.05, .36, -6.2, -5.15, (.030, .029, .028)), (.05, .36, -5.15, -5.09, (.20, .20, .19)), (.07, .17, -4.9, -3.75, (.16, .175, .18)), (.19, .34, -4.9, -3.75, (.045, .05, .055)), (.80, .93, -5.6, -4.1, (.14, .13, .11)), (.83, .90, -5.45, -4.25, (.05, .06, .07))): bar(e, a * w, b * w, -7.5 if z0 == -6.2 else z0, z1, -6.95, -6.3 if z0 <= -5.15 and z0 != -5.6 else -6.9, 'st_pit', t)          # counter, lit window, notice boards without writing
        box(e, -4.6, -4.5, .42 * w, .82 * w, -3.95, -3.62, 'st_pit', tint=(.075, .080, .086)); [box(e, -4.5, -4.49, (.45 + .09 * i) * w, (.45 + .09 * i) * w + .22, -3.87, -3.70, 'st_pit', tint=(.42, .43, .43)) for i in range(4)]
        for o in (-2.6, -4.7): box(e, o - .15, o + .15, -.4, w + .4, -3.42, -3.28, 'concrete', tint=(.13, .13, .124)); [tube(e, [(o, a * w, -7.5), (o, a * w, -3.3)], .16, 'st_pit', 12, tint=(.17, .165, .15)) for a in (.40, .86)]
    stand(m, e, (-40.4, 45.0), (-47.7, 51.6))
    side(*((54.9, -64.5), (23.3, -95.8), -.45, 7) if FAR else ((40.57, -79.01), (23.3, -95.8), -.45, 4), (-7.3, -1.6), 'room')          # towards the platforms: wide dark bays; near: only south of the gates
    for x0, x1, y0, y1, z in ((-26, -21, -14, -9, 3.0),): box(m, x0, x1, y0, y1, -.6, z, 'seam', tint=(.7, .7, .7), back=True)            # stair head beside the hall (laser)
METRO = [(75.7, -43.6), (73.1, -41.4), (71.4, -40.5), (68.9, -39.7), (66.5, -39.5), (64.1, -39.6), (62.1, -40.1), (60.7, -40.6), (58.2, -41.8), (56.6, -42.8), (51.6, -47.7)]
def metro(m):
    """Quarter-round entrance of the metro: glass front under a metal roof that climbs to the train hall."""
    P = [(o, y) for y, o in METRO][::-1]; apex = np.array((-59., 57.)); ring = lambda k, z: [(*(np.array(p) * (1 - k) + apex * k), z) for p in P]; R = [ring(0, -3.35), ring(.35, -2.35), ring(.8, -1.55), ring(1, -1.3)]
    for a, b in zip(R, R[1:]): strip(m, b, a, 'seam', tint=(.62, .63, .64)) 
    back = [(-47.7, 51.6), (-64.5, 54.9), (-43.6, 75.7)]; m.add([(-64.5, 54.9, -7.6), (-43.6, 75.7, -7.6), (-43.6, 75.7, -3.35), (*apex, -1.3), (-64.5, 54.9, -.6)], [[0, 1, 2, 3, 4][::-1]], 'concrete', tint=(.78, .76, .70)); m.add([(*apex, -1.3), (-64.5, 54.9, -.6), (-47.7, 51.6, -.6), (-47.7, 51.6, -3.35)], [[0, 1, 2, 3]], 'seam', tint=(.62, .63, .64))
    rim = [(-.05, -3.75), (.55, -3.70), (.62, -3.55), (.62, -3.30), (0, -3.22)]; skirt(m, P[1:], rim, 'concrete', (.80, .79, .75)); a, b = np.array(P[1]), np.array(P[2]); d = (b - a) / np.hypot(*(b - a)); m.add([(*(a + np.array((d[1], -d[0])) * o), z) for o, z in rim], [list(range(5))[::-1]], 'concrete', tint=(.70, .69, .65));          # the canopy ends against the stone wall
    skirt(m, P, [(0, -7.7), (.05, -7.7), (.05, -6.25), (0, -6.25)], 'stone')
    for i, (a, b) in enumerate(zip(P, P[1:])): m.add([(*a, -6.3), (*b, -6.3), (*b, -3.7), (*a, -3.7)], [[0, 1, 2, 3]], 'glass' if 1 <= i <= 6 else 'concrete', tint=(.80, .78, .72))
    q = Mesh(); l = math.dist(P[0], P[1]); zt = lambda y: -1.0 - 1.1 * y / l; ashlar(q, .62, 0, l, zt, (1.12, 1.04, .90))
    for far_ in (0, 1): v = Mesh(); ashlar(v, 0, 0, .92, lambda _: zt(l * far_), (1.06, .98, .85), long=.92, seed=5); v.v = [(.62 - b, l + a, c) if far_ else (b - .3, -a, c) for a, b, c in v.v]; q.join(v)
    q.add([(-.32, -.04, zt(0) + .05), (.70, -.04, zt(0) + .05), (.70, l + .04, zt(l) + .05), (-.32, l + .04, zt(l) + .05), (.70, -.04, zt(0) - .03), (.70, l + .04, zt(l) - .03)], [[0, 1, 2, 3], [4, 5, 2, 1]], 'seam', tint=(.5, .51, .52)); stand(m, q, P[0], P[1])                                   # stone wall beside the way in, its top falls towards the street (photo 28)
    if not FAR:
        for a, b in list(zip(P, P[1:]))[1:7]:
            n = max(1, round(math.dist(a, b) / 1.3))
            for i in range(n): q = np.array(a) + (np.array(b) - a) * i / n; tube(m, [(q[0], q[1], -6.3), (q[0], q[1], -3.7)], .05, 'metal', 6)
        for z in (-5.2, -4.2): tube(m, [(*p, z) for p in P[1:8]], .03, 'metal', 5)
def poles(m):
    """Black flagpoles on small brackets either side of the big window, flags hanging still (photo 15)."""
    k = (.022, .023, .025)
    for s in (-1, 1):
        y = s * 7.78; a, b = np.array((G + .16, y, CAN + .55)), np.array((G + .42, y, 2.35)); tube(m, [tuple(a), tuple(b)], [.032, .022], 'paint', 7, True, tint=k); ball(m, tuple(b + (0, 0, .04)), .045, 'paint', 8, 5, k)
        for z in (.0, .45): c = a + (b - a) * z / 4; box(m, G, c[0], y - .02, y + .02, c[2] - .02, c[2] + .02, 'paint', tint=k); box(m, G, G + .02, y - .05, y + .05, c[2] - .07, c[2] + .07, 'paint', tint=k)
        n, w = 13, .40; V, C = [], []
        for j, t in enumerate(np.linspace(0, 1, 9)):
            top = b + (a - b) * (.04 + .30 * t)
            for i in range(n): u = i / (n - 1); V.append((top[0] + .03 + .045 * math.sin(u * 17 + 1.3 * t) * (.4 + u), top[1] + s * -1 * u * w * (.45 + .25 * t), top[2] - .55 * u ** .7 - .12 * u * t)); f = .78 + .35 * math.cos(u * 17 + 1.3 * t); C.append(tuple(q * f for q in ((.62, .64, .66) if s < 0 else (.035, .17, .06) if u < .42 else (.42, .025, .030))))
        F = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(8) for i in range(n - 1)]; m.add(V, F, 'paint', True, C); m.add(V, [f[::-1] for f in F], 'paint', True, C)
def age(ob, cell, grime=()):
    """Quieter than the ruin's weathering: smooth old plaster with slow clouds; the rain streaks are stain(). grime: bands (from z, to z, strength) under ledges, darkest at the top (market.py)."""
    from mathutils import Vector, noise
    if FAR: return
    keep, carmo.noise = carmo.noise, type('N', (), dict(noise=staticmethod(lambda p: 0)))             # its cutting of big faces without its clouds
    try: carmo.weather(ob, cell)
    finally: carmo.noise = keep
    me = ob.data; a = me.color_attributes['Col']; c = np.empty(len(me.vertices) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); n = noise.noise
    for i, v in enumerate(me.vertices):
        p = v.co; k = 1 + .07 * n(p * .23) + .05 * n(p * .8 + Vector((3, 1, 7))); k *= 1 - .16 * max(0, 1 - (p.z + 7.) / .9) * (1 + n(p * 1.7)) if p.z < -6. else 1
        for z0, z1, g in grime:
            if z0 < p.z <= z1 + .01: k *= 1 - g * (p.z - z0) / (z1 - z0) * min(1, max(0, .6 + .8 * n(p * 1.9)))
        c[i, :3] *= (k, k * (1 - .02 * (1 - k)), k * (1 - .10 * max(1 - k, 0)))
    a.data.foreach_set('color', np.clip(c, 0, 1.15).ravel())
def outline():
    """Building edge at door level, anticlockwise from above."""
    return [world(o, y) for y, o in [*[(-15.2, -.0), (-15.2, -4.2)], *S_ARC[1:], S_END, S_BACK, (-17.2, -45.3), (21.5, -83.9), (16.9, -88.5), (23.3, -95.8), (54.9, -64.5), *METRO, (45.0, -40.4), N_END, *N_ARC[::-1], (15.2, -4.5), (15.2, 0), (8.36, 0), (8.36, -.38), (7.82, -.38), (7.82, G), (-7.82, G), (-7.82, -.38), (-8.36, -.38), (-8.36, 0)]]
def walls():
    p = outline(); a = sum(q[0] * r[1] - r[0] * q[1] for q, r in zip(p, p[1:] + p[:1])); p = p if a < 0 else p[::-1]                     # clockwise: the free side lies on the left
    r = []; gate = [(54.87, -64.6), (41.77, -77.81)]; gates = {((-7.82, G), (7.82, G)): [(-4.39, G), (-1.90, G), (-1.24, G), (1.24, G), (1.90, G), (4.39, G)], ((54.9, -64.5), (23.3, -95.8)): gate}          # open: the three middle doors, the gates to the platforms (y, o)
    ends = {frozenset(tuple(round(c, 3) for c in world(o, y)) for y, o in k): [world(o, y) for y, o in v] for k, v in gates.items()}
    for a_, b_ in zip(p, p[1:] + p[:1]):
        if math.dist(a_, b_) <= .05: continue
        q = sorted([a_, b_, *ends.pop(frozenset(tuple(round(c, 3) for c in e) for e in (a_, b_)), [])], key=lambda e: math.dist(a_, e)); r += [(*q[i], *q[i + 1], -8., 2.) for i in range(0, len(q), 2)]
    assert not ends, ends; return r
def cheeks():
    """The low stone cheeks beside the round steps (wings, photo 17): 2.15 m out from the wall, 36 cm thick."""
    r = []
    for arc, end, flip in ((S_ARC, S_END, False), (N_ARC, N_END, True)):
        a, b = np.array(arc[-1][::-1]), np.array(end[::-1]); d = (b - a) / np.hypot(*(b - a)); n = np.array((d[1], -d[0])) * (1 if flip else -1); t0, t1 = (0, .36) if flip else (-.36, 0)
        q = [world(*(a + n * o + d * t)) for o, t in ((-.2, t0), (1.95, t0), (1.95, t1), (-.2, t1))]; w = sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(q, q[1:] + q[:1])); q = q if w < 0 else q[::-1]; r += [(*u, *v, -8., SILL + .16) for u, v in zip(q, q[1:] + q[:1])]
    return r
WALLS = walls() + cheeks()
def pieces(b):
    own(b)
    for n, fs, cell in (('front', (middle, tops), .9), ('blocks', (lambda m: block(m, -BLOCK, False), lambda m: block(m, BLOCK, True)), 1.), ('wings', (wings,), 1.6)): age(b.piece('station_' + n, *map(place, fs), weather=False), cell)
    b.piece('station_halls', place(halls), place(metro), cell=6.)
    if not FAR: b.piece('station_poles', place(poles), cell=0, lightmap=False)
    w = math.degrees(math.atan2(-(B[0] - A[0]), B[1] - A[1])); b.copies('station_mosaic', mosaic, [(*world(-.22, s * BLOCK), -2.095, w) for s in (-1, 1)], weather=False)
