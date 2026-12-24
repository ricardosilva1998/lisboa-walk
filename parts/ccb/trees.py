# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees and rose beds of the garden: a few shapes made of twigs and small leaf cards, set many times. Positions: study/trees.json (survey) and rows on the sunken floor."""
import json, math, pathlib
import bpy, numpy as np
import garden, plan
from planting import SIZE, ground, places
from mesh import Mesh, build, lathe, tube
HERE = pathlib.Path(__file__).resolve().parent
CELL = dict(olive=0, cypress=1, cycas=2, rose=3, plane=4, laurel=5, grass=6, dry=7)      # column of the leaf sheet (paint.leaves), eight in all
LEAF = {}
def cards(P, N, w, h, kind, r, up=.0, lean=.5, row=None):
    """Leaf cards at P, facing roughly N, rolled at random."""
    v, f, uv = LEAF.setdefault('v', []), LEAF.setdefault('f', []), LEAF.setdefault('uv', [])
    for p, n in zip(P, N):
        n = n + r.normal(0, lean, 3); n /= np.linalg.norm(n) + 1e-9; t = np.array([0, 0, 1.]) * up + r.normal(0, 1, 3) * (1 - up); t -= n * (t @ n); t /= np.linalg.norm(t) + 1e-9; s = np.cross(t, n); k = r.uniform(.8, 1.2); c = CELL[kind]; w_ = r.integers(0, 4) if row is None else row; a, b = s * w * k / 2, t * h * k; i = len(v); v += [p - a, p + a, p + a + b, p - a + b]; f.append((i, i + 1, i + 2, i + 3)); uv += [(c / 8, w_ / 4), ((c + 1) / 8, w_ / 4), ((c + 1) / 8, (w_ + 1) / 4), (c / 8, (w_ + 1) / 4)]
def leaf_mesh(name, mat):
    v, f, uv = np.array(LEAF['v']), LEAF['f'], LEAF['uv']; me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f); me.materials.append(mat); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(uv).ravel()); c = v.mean(0); d = v - [c[0], c[1], v[:, 2].min() + .35 * np.ptp(v[:, 2])]; d[:, 2] += .15 * np.ptp(v[:, 2]); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9      # normals of the whole crown, so it is lit as one round body
    me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set_from_vertices(d.tolist()); LEAF.clear(); return me
def shape(kind, seed, far):
    """Wood and leaves of one tree, 1 m high and crown radius 1 m before scaling is avoided: true sizes, scaled a little per tree."""
    r = np.random.default_rng(seed); m = Mesh(); n = 3 if far else 7
    if kind == 'umbrella':      # tree between the two western roads, 4.4 m: tall crooked stem, flat crown (photo 7)
        top = np.array([r.normal(0, .22), r.normal(0, .22), 2.75]); tube(m, [(0, 0, -.2), (top[0] * .2, top[1] * -.6, 1.1), (top[0] * 1.2, top[1] * .5, 2.0), top], [.13, .10, .085, .075], 'bark', n); tips = []
        limbs = int(r.integers(4, 7)); turn = r.uniform(0, math.tau)
        for i in range(limbs):
            a = turn + math.tau * (i + r.uniform(-.45, .45)) / 6.5; L = r.uniform(.7, 1.6); e = top + [math.cos(a) * L, math.sin(a) * L, r.uniform(.5, 1.3)]; k = top + (e - top) * [.5, .5, .35]; tube(m, [top, k, e], [.05, .035, .012], 'bark', 4); tips += [e, k * .35 + e * .65, e * [.75, .75, 1] + top * [.25, .25, 0] + [0, 0, .15]]
        tips = np.array(tips); q = 110 * limbs; P = tips[r.integers(0, len(tips), q)] + np.clip(r.normal(0, 1, (q, 3)), -1.5, 1.5) * [.21, .21, .10]; cards(P, P - top + [0, 0, .6], .27, .27, 'plane', r, .25)
    elif kind == 'young':      # slender street tree, 3.4 m: clear stem, small airy crown (photos 615, 645)
        tube(m, [(0, 0, -.2), (.03, .02, 1.2), (0, 0, 2.7)], [.05, .04, .015], 'bark', 3 if far else 5); tips = []
        for a in () if far else (.4, 2.5, 4.6): tube(m, [(.42 * math.cos(a), .42 * math.sin(a), -.1), (.36 * math.cos(a), .36 * math.sin(a), 1.65)], .032, 'bark', 5, tint=(3.0, 2.7, 2.1)); tube(m, [(.36 * math.cos(a), .36 * math.sin(a), 1.5), (.02, .02, 1.5)], .014, 'bark', 3, tint=(3.0, 2.7, 2.1))      # three light stakes (photo 645)
        for i in range(9): a = i * 2.4; z0 = 1.6 + i * .11; e = np.array([math.cos(a) * r.uniform(.5, .85), math.sin(a) * r.uniform(.5, .85), z0 + r.uniform(.3, .8)]); far or tube(m, [(0, 0, z0), e], [.016, .006], 'bark', 3); tips += [e, e * [.6, .6, 1]]
        tips = np.array(tips); q = 8 if far else 300; P = tips[r.integers(0, len(tips), q)] + np.clip(r.normal(0, .17, (q, 3)), -.27, .27); cards(P, P - [0, 0, 2.2], *((1.2, 1.2) if far else (.24, .24)), 'plane', r, .2)
    elif kind == 'olive':      # 4.4 m, crown 2.2 m: short leaning trunk, three to five limbs, loose grey-green crown
        limbs = r.integers(3, 6); fork = np.array([r.normal(0, .12), r.normal(0, .12), r.uniform(1.0, 1.4)]); tube(m, [(0, 0, -.3), (fork[0] * .3, fork[1] * .7, .5), fork], [.20, .15, .13], 'bark', n); tips = []
        for i in range(limbs):
            a = math.tau * (i + r.uniform(-.25, .25)) / limbs; e = fork + [math.cos(a) * r.uniform(.8, 1.3), math.sin(a) * r.uniform(.8, 1.3), r.uniform(1.0, 1.9)]; k = (fork + e) / 2 + [math.cos(a) * .15, math.sin(a) * .15, -.1]; far or tube(m, [fork, k, e], [.09, .06, .035], 'bark', max(4, n - 2)); tips += [e, (k + e) / 2]
            for _ in range(0 if far else 5): b = e + np.clip(r.normal(0, .55, 3), -.9, .9) + [0, 0, .25]; tube(m, [k * .4 + e * .6, b], [.025, .01], 'bark', 3); tips.append(b)
        tips = np.array(tips); q = 12 if far else 850; i = r.integers(0, len(tips), q); d = r.normal(0, 1, (q, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P = tips[i] + d * (r.uniform(.10, 1, q) ** .6)[:, None] * [.58, .58, .42]; P = P[P[:, 2] > 1.75]; c = np.array([0, 0, 2.6]); cards(P, P - c, *((2.6, 2.6) if far else (.33, .33)), 'olive', r, .1, .8)
    elif far and kind in ('cypress', 'broad', 'cedar'):      # closed body: a few big leaf cards tear the outline, and this is one draw instead of two
        H, R = dict(cypress=(8.5, .75), broad=(8.5, 1.05)).get(kind, (6.0, 1.15)); lathe(m, [(.05, .2)] + [(R * k, H * z) for z, k in ((.10, .78), (.36, 1.), (.72, .64))] + [(.02, H)], (0, 0, 0), 'green', 5)
    elif kind in ('cypress', 'broad', 'cedar'):      # one flame-shaped body; the cedar is broader and shorter
        var = seed // 100 % 4; H, R = dict(cypress=(8.5, .76), broad=(8.5, (.85, 1.20, 1.0, 1.55)[var])).get(kind, (6.0, 1.05)); wild = dict(cypress=.4).get(kind, (.5, .9, .7, 1.4)[var]); bend = r.normal(0, .35, 2) * wild; tube(m, [(0, 0, -.3), (0, 0, H * .8)], [.16, .04], 'bark', n); q = 1500; t = r.uniform(0, 1, q) ** .8; prof = np.sin(np.pi * np.clip(t * .86 + .14, 0, 1) ** .75) ** .8; a = r.uniform(0, math.tau, q); lump = 1 + wild * (.10 * np.sin(3 * a + 5 * t + seed) + .07 * np.sin(5 * a - 13 * t + 2) + .05 * np.sin(2 * a + 21 * t)); rad = R * prof * lump * r.uniform(.72, 1.02, q); P = np.stack([rad * np.cos(a) + bend[0] * t ** 2, rad * np.sin(a) + bend[1] * t ** 2, .25 + t * (H - .6)], 1); N = np.stack([np.cos(a), np.sin(a), np.full(q, .15)], 1); cards(P, N, .32, .46, 'cypress', r, .95, .30)
    elif kind == 'laurel':      # dense dark tree of the terraces, 6 m, crown of several round masses (photos 9, 10, 11, 12)
        tube(m, [(0, 0, -.4), (.1, .05, 1.4), (0, 0, 3.4)], [.19, .15, .08], 'bark', n); B = [(0, 0, 3.7, 1.7)] + [(1.35 * math.cos(b), 1.35 * math.sin(b), r.uniform(2.3, 4.3), r.uniform(1.0, 1.45)) for b in np.arange(6) * math.tau / 6 + r.uniform(0, 1)] + [(r.normal(0, .5), r.normal(0, .5), 5.0, 1.05)]
        for bx, by, bz, br in B: q = 3 if far else int(125 * br ** 2); d = r.normal(0, 1, (q, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; cards(np.array([bx, by, bz]) + d * (br * r.uniform(.72, 1.05, q))[:, None], d, *((1.9, 1.9) if far else (.38, .38)), 'laurel', r, .2, .5)
    elif kind == 'cone':      # clipped cypress, 1.9 m
        q = 10 if far else 150; t = r.uniform(0, 1, q) ** 1.3; a = np.arange(q) * 2.39996; k = .34 * np.minimum(1, (1.02 - t) * 1.5); P = np.stack([k * np.cos(a), k * np.sin(a), .05 + 1.6 * t], 1); tube(m, [(0, 0, -.1), (0, 0, 1.6)], [.10, .02], 'bark', n); cards(P, np.stack([np.cos(a), np.sin(a), np.full(q, .2)], 1), *((.5, .7) if far else (.20, .30)), 'cypress', r, .9, .2)
    elif kind in ('cycas', 'palm'):      # rosette of stiff feathers, arching over, on a short or a 5.5 m trunk
        T = .9 if kind == 'cycas' else 5.5 + r.normal(0, .5); N_ = 14 if far else 46; tube(m, [(0, 0, -.1), (.12 * (T > 2), 0, T * .5), (0, 0, T)], [.34, .30, .30] if T < 2 else [.21, .17, .20], 'bark', n); v, f, uv = LEAF.setdefault('v', []), LEAF.setdefault('f', []), LEAF.setdefault('uv', [])
        for i in range(N_):
            a = i * 2.39996; e = 1.45 - 1.75 * i / N_ + r.normal(0, .08); L = r.uniform(1.4, 1.9); p = np.array([0, 0, T - .05]); s = np.array([-math.sin(a), math.cos(a), 0]) * .17; row = 3 if i > .82 * N_ else r.integers(0, 3); k = 2 if far else 4      # the lowest feathers are dry
            for j in range(k):
                d = e - 1.3 * j / k; q = p + np.array([math.cos(a) * math.cos(d), math.sin(a) * math.cos(d), math.sin(d)]) * L / k; b = len(v); v += [p - s, p + s, q + s, q - s]; f.append((b, b + 1, b + 2, b + 3)); u0, u1, w0, w1 = 2 / 8, 3 / 8, (row + j / k) / 4, (row + (j + 1) / k) / 4; uv += [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]; p = q
    elif kind == 'shrub':      # evergreen bush, 1.3 m, closed down to the ground
        q = 5 if far else 95; d = r.normal(0, 1, (q, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = abs(d[:, 2]); P = d * r.uniform(.6, 1, (q, 1)) * [.8, .8, 1.0] + [0, 0, .1]; cards(P, d, *((1.4, 1.2) if far else (.42, .42)), 'laurel', r, .3, .5)
    else:      # rose bush, 0.8 m
        q = 26 if far else 90; P = r.uniform(-1, 1, (q, 3)) * [.42, .42, .3] + [0, 0, .42]; cards(P, P - [0, 0, .2], *((.42, .42) if far else (.24, .24)), 'rose', r, .4)
    return m
SHAPES = dict(umbrella=5, young=3, olive=4, cypress=2, laurel=3, broad=4, cedar=2, cycas=2, rose=3, shrub=2, cone=2, palm=2)
def leafy(mk, name):
    leaf = mk(name, img='leaves', rough=.9); nt = leaf.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image.name.startswith('leaves_c')); p = nt.nodes['Principled BSDF']; k = nt.nodes.new('ShaderNodeMath'); k.operation = 'GREATER_THAN'; k.inputs[1].default_value = .42; nt.links.new(t.outputs['Alpha'], k.inputs[0]); nt.links.new(k.outputs[0], p.inputs['Alpha']); leaf.use_backface_culling = False; return leaf
def fringe(col, mat):
    """Blades along the open edges of the lawns and loose twigs along the tops of the clipped hedges, so that neither ends in a knife edge (photos 162, 645). No shadows."""
    r = np.random.default_rng(3); E = []; C = np.array([garden.CX, garden.CY])
    for k in range(4):      # foot of the four banks round the sunken square
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]; P = lambda u: (garden.CX + garden.R0 * c - u * s, garden.CY + garden.R0 * s + u * c)
        for b in (-1, 1): E.append((P(b * 10.6), P(b * garden.R0)))
    E += [((-6450.4, -121.6), (-6370, -121.6)), ((-6450.4, -146.4), (-6370, -146.4)), ((-6370.1, -146.4), (-6370.1, -121.6))]
    for x0, x1, y in ((-6199, -6174, -165.5), (-6143, -6034, -161)): f = lambda x: garden.road(x, -174.); E += [((x0, y), (x1, y)), ((x0, f(x0)), (x1, f(x1))), ((x0, y), (x0, f(x0))), ((x1, y), (x1, f(x1)))]
    for a, b in E:
        a, b = np.array(a), np.array(b); q = int(np.linalg.norm(b - a) / .13); t = r.uniform(0, 1, q)[:, None]; P = a + (b - a) * t + r.normal(0, .018, (q, 2)); d = (b - a) / np.linalg.norm(b - a); o = np.array([-d[1], d[0], 0]); z = [ground(*p) for p in P]; cards(np.c_[P, np.array(z) - .015], np.tile(o, (q, 1)), .26, .085, 'grass', r, .93, .5)
    for x0, x1, y0, y1, z0, kind, z1, ax in plan.B:
        if kind != 'hedge' or x0 < -6230: continue
        long_x = x1 - x0 > y1 - y0
        for e in (0, 1):
            a, b = ((x0, (y0, y1)[e]), (x1, (y0, y1)[e])) if long_x else (((x0, x1)[e], y0), ((x0, x1)[e], y1)); a, b = np.array(a), np.array(b); q = int(np.linalg.norm(b - a) / .42); t = r.uniform(0, 1, q)[:, None]; P = a + (b - a) * t; m_ = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); P += (m_ - P) * ([0, .12] if long_x else [.12, 0]); z = z0 + (z1 - z0) * ((P[:, 1] - y0) / (y1 - y0) if ax == 'y' else 0)
            cards(np.c_[P, z - r.uniform(.02, .15, q)], np.tile([0, 0, .6], (q, 1)) + r.normal(0, .35, (q, 3)), .18, .16, 'plane', r, .6, .25)
    v, f, uv = LEAF['v'], LEAF['f'], LEAF['uv']; me = bpy.data.meshes.new('fringe'); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(mat); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(uv).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set_from_vertices([(0, 0, 1)] * len(v)); LEAF.clear(); col.objects.link(bpy.data.objects.new('fringe', me)); print('fringe', len(f) * 2, 'triangles')
def plant(col, far, mk, green):
    leaf = leafy(mk, 'leaf'); grass = leaf.copy(); grass.name = 'grass'; far or fringe(col, grass)      # one picture for both
    bark = mk('bark', rough=.95, tint=True); made = {}
    for kind, n in SHAPES.items():
        for i in range(1 if far else n):
            m = shape(kind, 100 * len(made) + 7, far); m.t = [tuple(np.multiply(t, (.20, .165, .13))) for t in m.t]; wood = build(m, f'{kind}{i}_wood', col, dict(bark=bark, green=green), lambda mat: (lambda c, q: np.stack([c[:, 0] + c[:, 1], c[:, 2]], 1) / 2) if mat == 'green' else (lambda c, q: c[:, :2]), lightmap=False) if m.f else None
            made[kind, i] = (leaf_mesh(f'{kind}{i}_leaf', leaf) if LEAF else None, wood.data if wood else None)
            if wood: bpy.data.objects.remove(wood)
    P = places()
    LESS = dict(umbrella=('young', 1.25), cedar=('broad', .72)) if far else {}      # one shape less is a draw or two less
    P = [(LESS.get(k, (k,))[0], x, y, s * LESS.get(k, (k, 1))[1], a) for k, x, y, s, a in P]
    if far: P = [q for j, q in enumerate(P) if (q[0] != 'shrub' or j % 6 == 0) and q[0] in ('shrub', 'laurel', 'young', 'olive', 'cypress', 'broad', 'cedar')]
    if far: P = [q for j, q in enumerate(P) if not (q[0] == 'olive' and q[1] > -6075 and -95 < q[2] < 0 and j % 4)]      # the light model has 30,000 triangles: a quarter of the thick east group is enough from afar
    root = bpy.data.objects.new('plants', None); col.objects.link(root); groups = {}
    for j, (kind, x, y, s, a) in enumerate(P):
        i = 0 if far else j % SHAPES[kind]; z = ground(x, y)
        for part, me in zip(('leaf', 'wood'), made[kind, i]):
            if me is None or far and (kind, part) == ('laurel', 'wood'): continue
            if (kind, i, part) not in groups: e = bpy.data.objects.new(f'{kind}{i}_{part}s', None); col.objects.link(e); e.parent = root; groups[kind, i, part] = e
            o = bpy.data.objects.new(f'{kind}_{j}_{part}', me); o.parent = groups[kind, i, part]; o.location = (x, y, z); o.rotation_euler = (0, 0, a); wide = 1.45 if x > -6105 and kind in ('cypress', 'broad', 'olive') else 1.; o.scale = (s * wide, s * wide, s); col.objects.link(o)
    print('plants', len(P), 'of', len(made), 'shapes')
