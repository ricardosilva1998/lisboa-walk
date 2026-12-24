# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The floor of the place: small white stones with black and red inlay in the street, polished pink slabs before the church, drains. Meets Rossio at z .12 (place.py).
Pictures are Rossio's own (parts/calcada_square/tex). Sources: 42, 41, 56 slabs, slots, strips · 98, 69 strips in the small stones · 330, 349, 303 bands, triangles, drains · 333 motif before the Politeama.
Estimated: exact rhythm of the bands (9 m from drain to drain), number of strips, the plain floor north of the Coliseu (326 shows it plain)."""
import math
import bpy, numpy as np
from mathutils import noise, Vector
from mathutils.geometry import delaunay_2d_cdt
import base as B, place as P
from base import tex
PAVE = B.HERE.parent / 'calcada_square/tex'; BLACK, RED, WHITE, BED = (.17, .17, .18), (.50, .31, .27), (1.03, 1., .95), (.16, .15, .13)
SLABS = [(61.75, 93.4), (87.3, 89.4), (83.5, 65.1), (61.65, 67.35)]; OLIVE = (66.7, 84.2)
def fans(n=1024, seed=18):
    """The small stones laid in curved fans (photos 19, 98), 7.2 m to a side and repeating: tex/floor_fan_{c,n}.webp. Half the size of Rossio's field picture."""
    if (B.HERE / 'tex/floor_fan_c.webp').exists(): return
    g = np.random.default_rng(seed); y, x = (np.mgrid[0:n, 0:n] + .5) * 7.2 / n; W, H, R, S = 1.2, .6, .66, .072      # fans W wide, a row every H, stones S
    w = tex.fbm(n, n, 1.2, 40, seed=1); x, y = x + .009 * w, y + .009 * tex.fbm(n, n, 1.2, 40, seed=2)
    r, th, key = np.zeros_like(x), np.zeros_like(x), np.full(x.shape, -1)
    for j in range(math.floor(-R / H), math.ceil((7.2 + R) / H) + 1):          # lowest rows first: each fan lies on the ones above it
        cx = (np.floor((x - (j % 2) * W / 2) / W + .5)) * W + (j % 2) * W / 2; dx, dy = x - cx, y - j * H; d = np.hypot(dx, dy); take = (key < 0) & (d < R) & (dy > -R)
        r[take], th[take] = d[take], np.arctan2(dy, dx)[take]; key[take] = ((j % 12) * 97 + np.round(cx / (W / 2)).astype(int)[take] % 12) * 64
    ring = np.floor(r / S).astype(int); count = np.maximum(1, np.round((ring + .5) * 2 * math.pi)); a = (th + math.pi) / math.tau * count; i = np.floor(a).astype(int)
    edge = np.minimum(np.minimum(r / S % 1, 1 - r / S % 1) * S, np.minimum(a % 1, 1 - a % 1) * math.tau / count * np.maximum(r, S / 2))      # metres to the nearest joint
    cell = (key + ring * 1009 + i * 7919) % 4093; tone, warm = g.normal(1, .10, 4093)[cell] * g.normal(1, .06, 4096)[key // 64 % 4096], g.normal(0, .025, 4093)[cell]; stone = tex.smooth(.003, .010, edge)
    c = tex.hexc('cfc8b9')[None, None] * (tone * (1 + .07 * w))[..., None]; c[..., 0] *= 1 + warm; c[..., 2] *= 1 - warm; c = c * stone[..., None] + tex.hexc('726a5e') * (1 - stone[..., None])
    tex.save(c.astype('f4'), 'floor_fan_c', 86); tex.save(tex.normal((tex.smooth(.001, .022, edge) * 2.5 + .3 * w).astype('f4'), .9), 'floor_fan_n', 84)
def material(name, img, k=1.):
    """As parts/calcada/build.py material(): colour x vertex colour, roughness, relief."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m['tint'] = 1; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF'].inputs; p['Specular IOR Level'].default_value = .4
    def pic(s, data):
        t = n.new('ShaderNodeTexImage'); f = B.HERE / f'tex/floor_fan_{s[0]}.webp' if img == 'field' and s != 'rough' else PAVE / f'{img}_{s}.webp'; t.image = bpy.data.images.load(str(f), check_existing=True)
        if data: t.image.colorspace_settings.name = 'Non-Color'
        return t.outputs[0]
    x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; a = n.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; l.new(pic('color', False), x.inputs[6]); l.new(a.outputs[0], x.inputs[7]); l.new(x.outputs[2], p['Base Color'])
    s = n.new('ShaderNodeSeparateColor'); l.new(pic('rough', True), s.inputs[0]); l.new(s.outputs[1], p['Roughness']); l.new(s.outputs[2], p['Metallic']); q = n.new('ShaderNodeNormalMap'); q.inputs[0].default_value = k; l.new(pic('normal', True), q.inputs[1]); l.new(q.outputs[0], p['Normal']); return m
# ---- the street as a ribbon: s along it, t across it (to the west), 0 = middle
MID = np.array([(36.4, 131.), (32., 150.), (27., 168.), (22.4, 192.), (15.2, 212.), (6.5, 238.), (-1., 262.), (-7., 280.), (-11.6, 297.), (-18., 316.), (-25.6, 338.), (-31., 354.)]); _d = np.r_[0, np.cumsum(np.hypot(*np.diff(MID, axis=0).T))]
def ribbon(s, t):
    i = min(max(np.searchsorted(_d, s) - 1, 0), len(MID) - 2); u = (MID[i + 1] - MID[i]) / (_d[i + 1] - _d[i]); p = MID[i] + u * (s - _d[i]); return p[0] - u[1] * t, p[1] + u[0] * t
def band(line, w, a=0., b=0.):
    """Outline of a band along a line of (s, t) points; a, b slant its ends, as the pointed ends in 330."""
    p = np.array(line, float); e = np.diff(p, axis=0); e /= np.hypot(*e.T)[:, None]; n = np.c_[-e[:, 1], e[:, 0]]; l, r = [], []
    for i, q in enumerate(p):
        m = n[0] if i == 0 else n[-1] if i == len(p) - 1 else (n[i - 1] + n[i]) / (1 + n[i - 1] @ n[i]); k = e[0] * a if i == 0 else e[-1] * b if i == len(p) - 1 else 0; l.append(q + m * w / 2 + k); r.append(q - m * w / 2 - k)
    return l + r[::-1]
def motif():
    half = [(band([(1.25, 3.3), (1.25, -1.7), (3.3, -3.3)], .62, .3, .3), BLACK), (band([(2.35, 2.5), (2.35, -1.), (4.1, -2.4)], .5, .28, -.25), RED), ([(3.2, 2.4), (3.2, .5), (4.2, 1.6)], BLACK), ([(4.05, .9), (3.35, -.2), (4.25, -.6)], RED)]
    return half + [([(9 - s, -t) for s, t in p], c) for p, c in half]
def politeama():                                             # nested V, open towards the theatre (t > 0)
    V = lambda t0, a, w: band([(-a, t0 + a * .72), (0, t0), (a, t0 + a * .72)], w, 0, 0)
    return [(V(-3.4, 3.9, .75), BLACK), (V(-1.75, 2.6, .55), RED), ([(-.8, .1), (0, -.55), (.8, .1)], BLACK), (band([(-2.5, .75), (-1.1, 1.75), (0, 1.05), (1.1, 1.75), (2.5, .75)], .34), BLACK), (band([(-9, -.3), (-5.9, -.3), (-3., -3.6)], .62, .3, .3), BLACK), (band([(3., -3.6), (5.9, -.3), (9, -.3)], .62, .3, .3), BLACK)]
def inlay():
    """[(outline in metres, kind, tint, (origin, direction) for drains)] of everything laid into the small stones."""
    out = []; put = lambda q, s0, c: out.append(([ribbon(s0 + s, t) for s, t in q], 'field', c, None)); S = _d[np.argmin(np.hypot(*(MID - (-25.6, 338.)).T))] + 1.5
    def drain(s, half=4.6):
        q = lambda a, b: [ribbon(s + a, -half), ribbon(s + b, -half), ribbon(s + b, half), ribbon(s + a, half)]; out.append((q(-.42, .42), 'field', RED, None)); o, e = np.array(ribbon(s - .16, -half)), np.array(ribbon(s - .16, half)); out.append((q(-.16, .16), 'grate', (.6, .6, .6), (o, (e - o) / np.hypot(*(e - o)))))
    s = 4.
    while s < S - 20:
        drain(s); [put(q, s, c) for q, c in motif()]; s += 9.
    drain(s); drain(S - 10.6); drain(S + 10.6); [put(q, S, c) for q, c in politeama()]; return out
U = np.array([83.6 - 87.5, 64.7 - 89.3]) / np.hypot(3.9, 24.6); N = np.array([U[1], -U[0]]); AT = lambda u, v: np.array([87.5, 89.3]) + U * u + N * v          # along the church front (from its left corner) and out of it
def clip(poly, edge):
    """Part of a convex outline inside another, clockwise one."""
    for a, b in zip(edge, edge[1:] + edge[:1]):
        a, b = np.array(a), np.array(b); f = [((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) <= 0 for p in poly]; new = []; side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for i, p in enumerate(poly):
            q, k = poly[(i + 1) % len(poly)], (i + 1) % len(poly)
            if f[i]: new.append(p)
            if f[i] != f[k]: t = side(p) / (side(p) - side(q)); new.append(np.array(p) + (np.array(q) - p) * t)
        poly = new
        if len(poly) < 3: return []
    return poly
TONES = [((1.02, .97, .88), 5), ((.96, .90, .80), 4), ((.93, .82, .74), 3), ((.86, .70, .62), 3), ((.95, .84, .62), 1), ((.80, .74, .66), 1)]
def slabs(m, rnd):
    """Rows parallel to the church front, .68 deep, 1.1 to 1.75 long; drain slots as in 42; strips of slabs through the small stones."""
    tone = lambda: np.array(TONES[rnd.choice(len(TONES), p=np.array([w for _, w in TONES]) / 17)][0]) * rnd.uniform(.70, .98)
    def lay(q, edge=None, dark=1.):
        q = clip(q, edge) if edge else q
        if len(q) < 3: return
        c = np.mean(q, 0)
        if np.abs((c - OLIVE) @ U) < .9 and np.abs((c - OLIVE) @ N) < .9 and edge: return          # the bed of largo.py lies there, 1.28 each way
        q = [c + (p - c) * (1 - .005 / max(np.hypot(*(p - c)), .05)) for p in map(np.asarray, q)]; q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]; o = rnd.uniform(0, 1, 2)
        m.add([(*p, float(P.z('low', *p)) + .005) for p in q], [list(range(len(q)))], 'slab', tint=tuple(tone() * dark), uv=[(o[0] + (p - c) @ U / 2.4, o[1] + (p - c) @ N / 2.4) for p in q])
    v = -.4
    while v < 25:
        u = -1.5 - rnd.uniform(0, 1.2)
        while u < 27: w = rnd.uniform(1.1, 1.75); lay([AT(u, v), AT(u, v + .68), AT(u + w, v + .68), AT(u + w, v)], SLABS); u += w
        v += .68
    for a, b in STRIPS:
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); e = (b - a) / L; n = np.array([-e[1], e[0]]); t = 0.
        while t < L - .3: w = min(rnd.uniform(1.0, 1.5), L - t); lay([a + e * t - n * .45, a + e * t + n * .45, a + e * (t + w) + n * .45, a + e * (t + w) - n * .45], None, .74); t += w
    def slot(p, q):
        e = (q - p) / np.hypot(*(q - p)); n = np.array([-e[1], e[0]]) * .022; line = lambda k: [(*x, float(P.z('low', *x)) + .008) for x in (p + (q - p) * t + n * k for t in np.linspace(0, 1, 9))]; B.mesh.strip(m, line(-1), line(1), 'slot', tint=(.05, .05, .05))
    for u0, u1, v0, v1 in ((4.4, 23, 4.6, 17), (5., 22.4, 5.2, 16.4)): c = [AT(u0, v0), AT(u1, v0), AT(u1, v1), AT(u0, v1)]; [slot(a, b) for a, b in zip(c, c[1:] + c[:1])]
    slot(np.array((61.85, 93.45)), np.array((78.0, 90.95)))
STRIPS = [((78.4, 90.95), (78.7, 114.6))]          # the only one: photo 19 with its camera solved from the church; 51, 69 and 98 agree
def make(K):
    rnd = np.random.default_rng(1506); K.mats(); fans(); M = {'field': material('sd_field', 'field'), 'grate': material('sd_grate', 'grate'), 'slab': material('sd_slab', 'lioz', .7)}; M['slot'] = K.M['matte']; K.M.update(M); lay = inlay()
    seams = [P.EDGE, P.FIGUEIRA, [(31.3, 129.), P.WEST[1]], [P.WEST[-1], P.EAST[-1]], [(119.9, 96.3), P.SHOPS[-1]], [(60., 113.3), (60., 123.75)], *[[P.WEST[a], P.WEST[b]] for a, b in P.SIDES.values()]]
    for zone, line in P.ZONES.items():
        line = np.array(line, float); ring = np.concatenate([a + (b - a) * np.linspace(0, 1, max(1, math.ceil(np.hypot(*(b - a)) / 1.4)), endpoint=False)[:, None] for a, b in zip(line, np.roll(line, -1, 0))]); pts, edges, areas = [], [], []
        def loop(p): n = sum(map(len, pts)); pts.append(np.asarray(p, float)); edges.extend((n + i, n + (i + 1) % len(p)) for i in range(len(p)))
        loop(ring)
        if zone == 'low':
            for poly, kind, tint, way in lay + [(SLABS, 'slab', BED, None)] + [([np.array(a) + s * n * .45 for a, s, n in ((a, 1, n), (b, 1, n), (b, -1, n), (a, -1, n))], 'slab', BED, None) for a, b in STRIPS for n in [np.array([-(b[1] - a[1]), b[0] - a[0]]) / np.hypot(b[0] - a[0], b[1] - a[1])]]:
                p = np.asarray(poly, float); q = np.concatenate([a + (b - a) * np.linspace(0, 1, max(1, math.ceil(np.hypot(*(b - a)) / 2.)), endpoint=False)[:, None] for a, b in zip(p, np.roll(p, -1, 0))]); loop(q); areas.append((p, kind, tint, way))
        lo, hi = line.min(0), line.max(0); x, y = np.meshgrid(np.arange(lo[0], hi[0], 1.5) + .013, np.arange(lo[1], hi[1], 1.5) + .017); x, y = x.ravel(), y.ravel(); d = P.apart(list(line) + [line[0]], x, y); ok = P.inside(line, x, y) & (d > .7); pts.append(np.c_[x, y][ok])
        r2 = np.roll(ring, -1, 0) - np.roll(ring, 1, 0); r2 /= np.maximum(np.hypot(*r2.T), 1e-6)[:, None]; near = np.r_[ring + np.c_[-r2[:, 1], r2[:, 0]] * .5, ring - np.c_[-r2[:, 1], r2[:, 0]] * .5]; near = near[P.inside(line, *near.T) & (P.apart(list(line) + [line[0]], *near.T) > .35)]; pts.append(near)      # a row of corners half a metre from the walls carries the dirt line
        co, _, fa, *_ = delaunay_2d_cdt([tuple(p) for p in np.concatenate(pts)], edges, [], 0, 1e-4); co = np.array(co); fa = [f for f in map(list, fa) if abs(sum(co[a][0] * co[b][1] - co[b][0] * co[a][1] for a, b in zip(f, f[1:] + f[:1]))) > 2e-4]; mid = np.array([co[f].mean(0) for f in fa]); ok = P.inside(line, *mid.T); Z = P.z(zone, *co.T)
        kinds = np.zeros(len(fa), int)
        for i, (p, *_) in enumerate(areas): kinds[P.inside(p, *mid.T)] = i + 1
        wall = P.apart(list(line) + [line[0]], *co.T); wall = np.where(np.min([P.apart(s, *co.T) for s in seams], 0) < .3, 9., wall); grime = 1 - .38 * np.exp(-(wall / .33) ** 1.5); tone = np.array([1 + .07 * noise.noise(Vector((x / 7, y / 7, 3))) + .05 * noise.noise(Vector((x / 2.1, y / 2.1, 8))) for x, y in co]) * grime
        m = B.Mesh(); same = {}
        for f, k, g in zip(fa, kinds, ok):
            if g: a = areas[k - 1][1:] if k else ('field', WHITE, None); same.setdefault((a[0], a[1], k if a[2] else 0), []).append(f)
        for (kind, tint, k), fs in same.items():             # corners are shared inside one colour only, so inlay keeps a sharp edge
            v = np.unique(np.concatenate(fs)); at = {a: i for i, a in enumerate(v)}; way = areas[k - 1][3] if k else None; q = co[v]
            if way: r, e = q - way[0], way[1]; uv = np.c_[r @ e / .6, np.abs(r @ np.array([-e[1], e[0]])) / .32]
            else: uv = q / (7.2 if kind == 'field' else 2.4)
            m.add(np.c_[q, Z[v]], [[at[a] for a in f] for f in fs], kind, True, tint=np.array(tint) * tone[v][:, None], uv=uv.tolist())
        for a, b in zip(ring, np.roll(ring, -1, 0)):         # a hand's breadth on under the walls, so no slit shows
            if np.min([P.apart(s, *((a + b) / 2)) for s in seams]) < .05: continue
            e = (b - a) / np.hypot(*(b - a)); n = np.array([e[1], -e[0]]); n = n if not P.inside(line, *((a + b) / 2 + n * .1)) else -n; w = .2 if zone == 'low' else .04; q = [a, b, b + n * w, a + n * w]; za, zb = P.z(zone, *a), P.z(zone, *b); q = [(*q[0], za), (*q[1], zb), (*q[2], zb), (*q[3], za)]; c = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[2]; m.add(q, [[0, 1, 2, 3] if c > 0 else [3, 2, 1, 0]], 'field', tint=(.5, .48, .45), uv=[(p[0] / 7.2, p[1] / 7.2) for p in q])
        if zone == 'low': slabs(m, rnd)
        K.put(f'floor_{zone}', m)
