# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quay edge as one light model -> dock.glb, in a second, without Blender and without the queue: uv run -q --with numpy --with pillow python parts/quay/build.py [quay_east]      (data/dock.json from plan.py; pictures from parts/cais_do_sodre/tex and parts/docas/tex, made by their build.py; file writer from parts/bica/glb.py)"""
import io, json, math, pathlib, random, sys
import numpy as np
from PIL import Image, ImageDraw
PARTS = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(PARTS / 'bica')); import glb
HERE = PARTS / (sys.argv[-1] if sys.argv[-1] == 'quay_east' else 'quay'); D = json.loads((HERE / 'data/dock.json').read_text()); SHIPS = D.get('style') == 'quay'; R = random.Random(7); N = np.random.default_rng(7); G_ = glb.Glb()
WATER = -10.
def picture(f):      # 512 px: about 1 cm a pixel here, and a place may weigh 3 MB
    if f not in G_.pic:
        b = io.BytesIO(); Image.open(PARTS / f).convert('RGB').resize((512, 512), Image.LANCZOS).save(b, 'webp', quality=80); J = G_.J; J.setdefault('images', []).append(dict(name=pathlib.Path(f).stem, bufferView=G_.view(b.getvalue()), mimeType='image/webp')); J['samplers'] = [dict(wrapS=10497, wrapT=10497, magFilter=9729, minFilter=9987)]
        J.setdefault('textures', []).append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); J['extensionsUsed'] = J['extensionsRequired'] = ['EXT_texture_webp']; G_.pic[f] = len(J['textures']) - 1
    return G_.pic[f]
def ears(f, V):      # paving cut along the edge can be hollow: cut off one free corner after the other
    f = [i for k, i in enumerate(f) if np.hypot(*(V[i] - V[f[k - 1]])[:2]) > .005]; out = []; turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(f) > 2:
        k = next((k for k in range(len(f)) if turn(*(V[f[(k + j) % len(f)]] for j in (-1, 0, 1))) > 1e-9 and not any(min(turn(V[f[k - 1]], V[f[k]], V[q]), turn(V[f[k]], V[f[(k + 1) % len(f)]], V[q]), turn(V[f[(k + 1) % len(f)]], V[f[k - 1]], V[q])) > 1e-9 for q in f)), None)
        if k is None: break      # only slivers in one line are left
        out.append((f[k - 1], f[k], f[(k + 1) % len(f)])); f.pop(k)
    return out
def slabs():      # 6 m of worn concrete: cast slabs of 6 by 3 m, tar in the joints, a few cracks
    r = np.random.default_rng(3); c = Image.open(PARTS / 'docas/tex/concrete_c.webp').convert('RGB').resize((512, 512)); im = Image.new('RGB', (1024, 1024)); [im.paste(c.transpose(k) if k is not None else c, p) for k, p in ((None, (0, 0)), (None, (512, 0)), (None, (0, 512)), (None, (512, 512)))]; a = np.asarray(im, float)
    slab = np.kron(r.uniform(.88, 1.08, (2, 1)), np.ones((512, 1024))); slab[512:] = np.roll(slab[512:], 0); im = Image.fromarray((a * slab[..., None]).clip(0, 255).astype('u1')); d = ImageDraw.Draw(im); w = lambda n, s: np.cumsum(r.normal(0, s, n)) * np.sin(np.linspace(0, np.pi, n))
    for y in (2, 514): d.line([(x, y + o) for x, o in zip(np.linspace(0, 1024, 60), w(60, .12))], (74, 71, 66), 3)
    for x, y0 in ((2, 0), (514, 512)): d.line([(x + o, y0 + y) for y, o in zip(np.linspace(0, 512, 40), w(40, .12))], (74, 71, 66), 3)
    for _ in range(4): x, y = r.uniform(100, 900), r.choice([60, 580]); d.line([(x + o, y + 90 * t) for t, o in zip(np.linspace(0, 4, 40), np.cumsum(r.normal(0, 4, 40)))], (120, 116, 108), 1)
    (PARTS / 'quay/tex').mkdir(exist_ok=True); im.save(PARTS / 'quay/tex/mole_c.webp', quality=88)
    g = np.asarray(Image.open(PARTS / 'docas/tex/plank_c.webp').convert('L'), float); Image.fromarray((200 + (g - g.mean()) * .8).clip(0, 255).astype('u1')).convert('RGB').save(PARTS / 'quay/tex/jetty_c.webp', quality=85)      # the same planks in light grey, coloured per face
slabs()
def material(name, img=None, normal=None, rough=.85): return dict(name=name, img=img, normal=normal, rough=rough)
C = 'cais_do_sodre/tex/'
MAT = dict(wall=material('wall', 'docas/tex/concrete_c.webp', None, .9) if SHIPS else material('wall', C + 'slabs_c.webp', C + 'slabs_n.webp', .85), coping=material('coping', C + 'dressed_c.webp', None, .8), floor=material('floor_concrete', 'docas/tex/concrete_c.webp', None, .9) if SHIPS else material('floor_calcada', C + 'paving_c.webp', C + 'paving_n.webp', .85),
           mole=material('floor_mole', 'quay/tex/mole_c.webp', None, .9), rock=material('rock', 'docas/tex/concrete_c.webp', None, .95), slope=material('slope', 'docas/tex/rubble_c.webp', 'docas/tex/rubble_n.webp', .9), paint=material('paint', None, None, .6), iron=material('iron', None, None, .55), jetty=material('jetty', 'quay/tex/jetty_c.webp', None, .85), plank=material('plank', 'docas/tex/plank_c.webp', None, .8))
class Mesh:
    def __init__(s): s.v, s.f, s.u, s.c = [], [], [], []
    def face(s, pts, uv, col): i = len(s.v); s.v += [tuple(map(float, p)) for p in pts]; s.f.append(tuple(range(i, i + len(pts)))); s.u += [tuple(map(float, q)) for q in uv]; s.c += [(*c, 1.) for c in (col if isinstance(col[0], (tuple, list, np.ndarray)) else [col] * len(pts))]
    def box(s, o, ex, ey, ez, col, k=.25, skip=()):      # corner and three edges; pictures in metres * k
        o, ex, ey, ez = (np.array(a, float) for a in (o, ex, ey, ez)); ex, ey = (ex, ey) if np.cross(ex, ey) @ ez > 0 else (ey, ex); l = [float(np.linalg.norm(a)) for a in (ex, ey, ez)]
        for n, (p, a, b, la, lb) in enumerate(((o + ez, ex, ey, l[0], l[1]), (o, ex, ez, l[0], l[2]), (o + ex, ey, ez, l[1], l[2]), (o + ex + ey, -ex, ez, l[0], l[2]), (o + ey, -ey, ez, l[1], l[2]), (o + ey, ex, -ey, l[0], l[1]))):
            if n not in skip: j = R.random(); s.face([p, p + a, p + a + b, p + b], [(j, j), (j + la * k, j), (j + la * k, j + lb * k), (j, j + lb * k)], col)
    def build(s, name, mat, smooth=False):
        look = MAT[mat]; V, U, C = np.array(s.v), np.array(s.u), np.array(s.c)[:, :3]; T = np.array([t for f in s.f for t in (ears(f, V) if name[:5] == 'floor' else [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)])]); P = V[T]
        if name[:5] == 'floor': up = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2]; whole = sum(np.dot(V[list(f), 0], np.roll(V[list(f), 1], -1)) - np.dot(V[list(f), 1], np.roll(V[list(f), 0], -1)) for f in s.f); assert up.min() > 0 and abs(up.sum() - whole) < 1, f'paving: {up.min()}, {up.sum() / 2} of {whole / 2} m2'
        n = G_.mesh('quay_' + name, P, C[T], 'quay_' + look['name'], look['rough'], uv=np.stack([U[T][..., 0], 1 - U[T][..., 1]], -1) if look['img'] else None, smooth=smooth); m = G_.J['materials'][-1]
        if look['img']: m['pbrMetallicRoughness']['baseColorTexture'] = dict(index=picture(look['img']))
        if look['normal']: m['normalTexture'] = dict(index=picture(look['normal']))
        print(name, n, 'triangles'); return n
blot = [(N.uniform(0, 6.3), *N.normal(0, 1 / l, 2)) for l in (3, 5, 9, 16, 30) for _ in range(5)]
def tone(x, y, k=.1): return 1 + k * sum(math.sin(a + bx * x + by * y) for a, bx, by in blot) / 5      # slow light and dark, no repeat
total = 0; posts = []      # what one bumps into: x, y, radius, from, to
def post(p, r, h): posts.append([round(float(v), 2) for v in (p[0], p[1], r, p[2] - .3, p[2] + h)])
m, top_ = Mesh(), Mesh()
def mole(c): x, y = np.mean([p[:2] for p in c], 0); return None if SHIPS else (.99, .137) if x > 364 and y < -879 else (.9789, .2046) if 530 < x < 648 and y < -845 else None      # the moles are concrete slabs laid along the mole, not setts (photos riverfront 2 and 6)
assert all(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) > 0 for c in D['cells']), 'paving faces down'
for c in D['cells']:
    if t := mole(c): top_.face(c, [((p[0] * t[0] + p[1] * t[1]) / 6, (p[1] * t[0] - p[0] * t[1]) / 6) for p in c], [(tone(p[0], p[1]) * .80, tone(p[0], p[1]) * .78, tone(p[0], p[1]) * .73) for p in c])
    else: m.face(c, [(p[0] / 3, p[1] / 3) for p in c], [(tone(p[0], p[1]) * (.72 if SHIPS else 1),) * 3 for p in c])
total += m.build('floor', 'floor')
if top_.f: total += top_.build('floor_mole', 'mole')
wall, cope, iron, paint, deck = Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
round_ = Mesh()
def lathe(m, p, prof, col, n=8):      # round things: a mesh of their own with soft normals
    m = round_ if m is iron else m
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for i in range(n): a, b = (2 * math.pi * k / n for k in (i, i + 1)); q = [(p[0] + r * math.cos(t), p[1] + r * math.sin(t), p[2] + z) for r, z, t in ((r0, z0, a), (r0, z0, b), (r1, z1, b), (r1, z1, a))]; m.face(q if r1 > 0 else q[:3], [(0, 0)] * (4 if r1 > 0 else 3), col)
for w_, line in enumerate(D['walls']):
    deep = 1.3 if w_ == 0 else .62      # the ferry station has broad slabs along the edge (photo praca-do-comercio 350), the dock an ordinary coping
    P = np.array(line); d = np.diff(P[:, :2], axis=0); L = np.hypot(*d.T); d /= L[:, None]; S = np.r_[0, np.cumsum(L)]; out = np.stack([d[:, 1], -d[:, 0]], 1)      # land on the left, water on the right
    nv = np.array([out[0], *[(a + b) / max(1 + a @ b, .4) for a, b in zip(out, out[1:])], out[-1]])
    def at(s, o): i = min(max(int(np.searchsorted(S, s, 'right')) - 1, 0), len(L) - 1); t = (s - S[i]) / L[i]; q = P[i] + (P[i + 1] - P[i]) * t; n = nv[i] + (nv[i + 1] - nv[i]) * t; return np.array([*(q[:2] + n * o), q[2]])
    if SHIPS:      # photos riverfront 64 and 65: a stained concrete beam, below it a dark gap with the heads of the piles, square fenders with a blue panel, a bollard between each two
        G = S; H = -1.75; turns = [S[k] for k in range(1, len(L)) if d[k - 1] @ d[k] < .97]
        for a, b in zip(G, G[1:]):
            q = lambda s, o, z: (*at(s, o)[:2], z if z < -9 else at(s, o)[2] + z); g0, g1 = (tone(k * 3, 5, .2) for k in (a, b)); uv = [(a / 3, 0), (b / 3, 0), (b / 3, .3), (a / 3, .3)]
            for z0, z1, c0, c1 in ((-.5, 0, .72, .95), (-1.3, -.5, .55, .72), (H, -1.3, .34, .55)): wall.face([q(a, 0, z0), q(b, 0, z0), q(b, 0, z1), q(a, 0, z1)], [(u, (z0 if v == 0 else z1) / 3) for u, v in uv], [(g * c, g * c * .97, g * c * .9) for g, c in ((g0, c0), (g1, c0), (g1, c1), (g0, c1))])
            paint.face([q(a, -1.6, -12), q(b, -1.6, -12), q(b, -1.6, H), q(a, -1.6, H)], [(0, 0)] * 4, (.016, .017, .016)); paint.face([q(a, -1.6, H), q(b, -1.6, H), q(b, 0, H), q(a, 0, H)], [(0, 0)] * 4, (.05, .048, .042))
        def block(m, s, w, o0, o1, z0, z1, col, skip=(0, 5)): p, e = at(s - w / 2, o0), at(s + w / 2, o0); n = at(s, o1)[:2] - at(s, o0)[:2]; m.box((*p[:2], z0), (*(e - p)[:2], 0), (*n, 0), (0, 0, z1 - z0), col, skip=skip)
        for s in np.arange(4, S[-1] - 2, 9.): block(wall, s, 1., -1.3, -.12, -12, at(s, 0)[2] + H, (.30, .28, .23))
        for s in (s for s in np.arange(8.5, S[-1] - 4, 18.) if all(abs(s - t) > 2.5 for t in turns)): z_ = at(s, 0)[2] - .95; block(paint, s, 1.15, .02, .85, -11, z_, (.018, .018, .02), (5,)); block(paint, s, 1.35, .85, 1., -10.6, z_ + .1, (.03, .09, .30), (5,))
        for s in np.arange(17.5, S[-1] - 4, 18.): lathe(iron, at(s, -.55), [(.3, 0), (.3, .05), (.17, .09), (.16, .34), (.36, .46), (.34, .6), (0, .66)], (.03, .031, .033), 7); post(at(s, -.55), .3, .66)
        for s in np.arange(32, S[-1] - 6, 72.):
            for o in (0, .5): block(paint, s + o, .09, .03, .13, -10.8, at(s, 0)[2] - .05, (.02, .02, .02))
            for z_ in np.arange(-10.6, at(s, 0)[2] - .2, .32): block(paint, s + .25, .42, .05, .1, z_, z_ + .04, (.02, .02, .02), (2, 4))
        continue
    rows = (-.28, -1.3, -2.3, -3.2)
    for i in range(len(L)):
        ends = [(P[i], nv[i], S[i]), (P[i + 1], nv[i + 1], S[i + 1])]; zs = [[p[2] + r for r in rows] + [-12.] for p, _, _ in ends]
        for a in range(len(rows)):
            q = [(*ends[e][0][:2], zs[e][a + b]) for e, b in ((0, 1), (1, 1), (1, 0), (0, 0))]
            wall.face(q, [((ends[e][2]) / 4, zs[e][a + b] / 4) for e, b in ((0, 1), (1, 1), (1, 0), (0, 0))], [tuple(tone(ends[e][2] * 1.5, zs[e][a + b] * 4, .16) * c for c in ((.80, .78, .73), (1.02, .99, .93), (.86, .80, .68), (.62, .58, .46), (.5, .48, .38))[a + b]) for e, b in ((0, 1), (1, 1), (1, 0), (0, 0))])
    s = 0.
    while s < S[-1] - .3:      # coping, one stone after the other
        e = min(s + R.uniform(1.2, 1.7) * (1.6 if w_ == 0 else 1), S[-1]); k = np.searchsorted(S, s + .02, 'right'); e = min(e, S[k]) if k < len(S) and S[k] - s > .5 else e; a0, b0, a1, b1 = at(s + .006, .07), at(e - .006, .07), at(s + .006, -deep), at(e - .006, -deep); h = np.array([0, 0, .025]); g = np.array([0, 0, -.32]); g_ = R.uniform(.86, 1.08); c = (g_, g_ * .985, g_ * .95)
        for q in ((a0 + h, b0 + h, b1 + h * .2, a1 + h * .2), (a0 + g, b0 + g, b0 + h, a0 + h)): j = R.random(); w = (e - s) / 2.5; cope.face(q, [(j, j), (j + w, j), (j + w, j + deep * .43), (j, j + deep * .43)], c)
        s = e
    for a, b in zip(S, S[1:]): q = [at(s, -deep - o) + (0, 0, .012) for s, o in ((a, -.01), (b, -.01), (b, .07), (a, .07))]; paint.face(q, [(0, 0)] * 4, (.035, .034, .033))      # tar in the joint behind the coping
    for s in np.arange(9, S[-1] - 4, 28.): p = at(s, -deep - .33); lathe(iron, p, [(.24, 0), (.15, .07), (.14, .36), (.25, .45), (0, .57)], (.028, .03, .031), 7); post(p, .24, .57)
    for s in np.arange(19, S[-1] - 6, 56.):      # ladders down to the water
        p, q = at(s, .16), at(s + .42, .16); t = q[:2] - p[:2]; t /= np.hypot(*t); n = np.array([t[1], -t[0]]) * .05; c = (.20, .17, .13)
        for a in (p, q): iron.box((*a[:2], -10.9), (*t * .05, 0), (*-n, 0), (0, 0, a[2] + 10.85), c)
        for z in np.arange(-10.7, p[2] - .15, .32): iron.box((*(p[:2] + t * .05), z), (*t * .37, 0), (*-n * .7, 0), (0, 0, .035), c, skip=(2, 4))
if 'slope' in D:
    # the dock's east side leans: rough stones from the water up to a long dark steel edge (photo riverfront 1)
    P = np.array(D['slope']); d = np.gradient(P[:, :2], axis=0); d /= np.hypot(*d.T)[:, None]; out = np.stack([d[:, 1], -d[:, 0]], 1); S = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; lean = Mesh(); T_ = np.linspace(0, 1, 7)
    def slant(i, t): n = .10 * tone(P[i, 0] * 9 + t * 5, P[i, 1] * 9) - .10; return (*(P[i, :2] + out[i] * (5.2 * t + n)), P[i, 2] + (-11.6 - P[i, 2]) * t + n)
    for i in range(len(P) - 1):
        for a, b in zip(T_, T_[1:]): lean.face([slant(i, b), slant(i + 1, b), slant(i + 1, a), slant(i, a)], [(S[k] / 5, -t * 7 / 5) for k, t in ((i, b), (i + 1, b), (i + 1, a), (i, a))], [(tone(P[k, 0], P[k, 1] + 9 * t, .2) * 1.1,) * 3 for k, t in ((i, b), (i + 1, b), (i + 1, a), (i, a))])
    a, b = P[0], P[-1]; t = b - a; paint.box((*(a[:2] - out[0] * .55), a[2] - .3), t * .985, (*out[0] * .6, 0), (0, 0, .72), (.045, .047, .05))
    for p, q in zip(P, P[1:]): cope.face([p, q, q - (*out[1] * .7, 0), p - (*out[1] * .7, 0)], [(0, 0), (1, 0), (1, .3), (0, .3)], (.6, .59, .56))
    # lights at the mouth: green on the east mole's head, red on the west mole's; slim square steel towers, one side dark, stickers up to a man's reach, a small lamp on top (photo riverfront 0)
    for x, y, col, z in ((488.5, -888.2, (.45, .03, .035), -7.07), (537., -879.2, (.02, .30, .10), -7.15)):      # 7.8 m: nine times a seated person
        paint.box((x - .28, y - .28, z), (.56, 0, 0), (0, .4, 0), (0, 0, 7.8), col, skip=(5,)); paint.box((x - .28, y + .12, z), (.56, 0, 0), (0, .16, 0), (0, 0, 7.8), (.085, .088, .095), skip=(5,)); post((x, y, z), .36, 7.8)
        paint.box((x - .5, y - .5, z - .1), (1, 0, 0), (0, 1, 0), (0, 0, .15), (.30, .29, .27), skip=(5,)); lathe(iron, (x, y, z + 7.8), [(.09, 0), (.09, .16), (.12, .16), (.12, .34), (0, .38)], (.16, .17, .17), 7)
        for _ in range(16): u, h = R.uniform(-.26, -.04), R.uniform(.4, 1.) ** 1.5 * 2.5; a, b = R.uniform(.05, .15), R.uniform(.05, .3); g = R.choice(((.6, .6, .57), (.05, .05, .05), tuple(v * .6 for v in col), tuple(v * 1.5 + .05 for v in col), tuple(v * .75 + .03 for v in col))); e = R.choice((-1, 1)); q = [(x + e * .284, y + u, z + h), (x + e * .284, y + u + a, z + h), (x + e * .284, y + u + a, z + h + b), (x + e * .284, y + u, z + h + b)]; paint.face(q if e > 0 else q[::-1], [(0, 0)] * 4, g)
        for k in (0, .62): lathe(iron, (x - 3.2 + k, y + .9, z), [(.24, 0), (.24, .04), (.13, .05), (.13, .52), (.18, .55), (.17, .62), (0, .63)], (.022, .023, .025), 7); post((x - 3.2 + k, y + .9, z), .2, .63)
    # along the dock's side of both moles: lamp columns with a pale head, wavy loungers of dark slats (riverfront 6), steel guide piles (0 and 6)
    WAVE = np.array([(0, .42), (.9, .52), (1.9, .40), (2.3, 1.18), (2.52, 1.43), (2.74, 1.49), (2.96, 1.40), (3.8, .42), (4.4, .62), (5.2, .40)])
    def side(line, a, b): L = np.array(line); i, j = (int(np.argmin(np.hypot(*(L[:, :2] - p).T))) for p in (a, b)); return L[i:j + 1]
    for line, seats in ((side(D['walls'][1], (487.8, -883.2), (371.3, -899.7)), (1, 3, 5)), (side(D['walls'][2], (640., -853.3), (533.6, -875.5)), (2, 4))):
        S_ = np.r_[0, np.cumsum(np.hypot(*np.diff(line[:, :2], axis=0).T))]; on = lambda s, o: (lambda p, t: np.array([p[0] + t[1] * o, p[1] - t[0] * o, p[2]]))(np.array([np.interp(s, S_, line[:, k]) for k in range(3)]), (lambda t: t / np.hypot(*t))(np.array([np.interp(s + .5, S_, line[:, k]) - np.interp(s - .5, S_, line[:, k]) for k in range(2)])))
        for n_, s in enumerate(np.arange(8., S_[-1] - 2, 15.)):
            p = on(s, -1.5); [lathe(iron, p, q, c, 10) for q, c in (([(.17, 0), (.17, 1.75)], (.13, .137, .14)), ([(.175, 1.75), (.175, 1.87)], (.03, .03, .032)), ([(.17, 1.87), (.17, 2.6)], (.52, .52, .49)), ([(.18, 2.6), (.18, 2.72), (0, 2.75)], (.05, .05, .055)))]; post(p, .2, 2.7)
            if n_ in seats:
                a = on(s + 5, -1.); e = on(s + 10.2, -1.) - a; e[2] = 0; e /= np.linalg.norm(e); w = np.array([e[1], -e[0], 0]) * -1.3; slats = np.r_[0, np.cumsum(np.hypot(*np.diff(WAVE, axis=0).T))]; k_ = np.linspace(0, slats[-1], 38); u = np.sort(np.r_[k_, k_[1:-1] - .035]); X, H_ = (np.interp(u, slats, WAVE[:, k]) for k in (0, 1)); at_ = lambda k, o, dz=0.: a + e * X[k] + w * o + (0, 0, H_[k] + dz)
                for k in range(0, len(u) - 1): g = .22 + .12 * R.random(); j = R.random(); (deck.face([at_(k, 1), at_(k, 0), at_(k + 1, 0), at_(k + 1, 1)], [(j, 0), (j, .5), (j + .04, .5), (j + .04, 0)], (g * .92, g * .9, g * .9)) if k % 2 == 0 else paint.face([at_(k, 1, -.02), at_(k, 0, -.02), at_(k + 1, 0, -.02), at_(k + 1, 1, -.02)], [(0, 0)] * 4, (.008, .008, .008)))
                for k in range(0, len(u) - 6, 6): paint.face([at_(k, 0, -.05), at_(k, 1, -.05), at_(k + 6, 1, -.05), at_(k + 6, 0, -.05)], [(0, 0)] * 4, (.02, .019, .018)); [paint.face([at_(k, o, -.05), at_(k + 6, o, -.05), at_(k + 6, o), at_(k, o)][::1 if o == 0 else -1], [(0, 0)] * 4, (.03, .028, .026)) for o in (0, 1)]
                for x in (.6, 1.5, 3.55, 4.75):
                    for o in (.1, .84): paint.box(a + e * x + w * o - (0, 0, .05), e * .08, w * .06, (0, 0, np.interp(x, WAVE[:, 0], WAVE[:, 1]) + .02), (.03, .03, .032), skip=(0, 5))
                for x in (.7, 2.6, 4.5): post(a + e * x + w * .5, .7, 1.4)
        for s in np.arange(3., S_[-1] - 1, 6.5): p = on(s, .12); t = on(s + .36, .12) - p; t[2] = 0; n = np.array([t[1], -t[0], 0]); h_ = p[2] + .55; g = R.uniform(.85, 1.15); paint.box((*p[:2], -8.6), t, n * .8, (0, 0, h_ + 8.6), tuple(g * v for v in (.17, .18, .185)), skip=(5,)); paint.box((*p[:2], -11.5), t, n * .8, (0, 0, 2.9), (.10, .095, .085), skip=(0, 5)); q = p[:2] + t[:2] * .3 + n[:2] * .81; w = t[:2] * .4; paint.face([(*q, -11), (*(q + w), -11), (*(q + w), h_ - .02), (*q, h_ - .02)], [(0, 0)] * 4, (.035, .036, .038)); [paint.face([(*(a + n[:2] * .25), -11), (*(a + n[:2] * .55), -11), (*(a + n[:2] * .55), h_ - .02), (*(a + n[:2] * .25), h_ - .02)][::e], [(0, 0)] * 4, (.035, .036, .038)) for a, e in ((p[:2] - t[:2] * .012, -1), (p[:2] + t[:2] * 1.012, 1))]
    # the black gate at the dock's corner and its ramp down to the pontoon (riverfront 0 and 1)
    line = side(D['walls'][2], (647.19, -851.8), (610., -859.4)); o = line[0]; t = line[-1] - o; t[2] = 0; t /= np.linalg.norm(t); n = np.array([t[1], -t[0], 0]); BLACK = (.028, .029, .031); z = o[2]
    paint.box(o + t * .6 + n * .02 - (0, 0, .25), t * 2.4, n * 2.6, (0, 0, .28), BLACK)
    for k in (.05, 2.5): paint.box(o + t * .6 + n * k, t * 2.4, n * .1, (0, 0, 2.35), BLACK, skip=(5,))
    paint.box(o + t * .6 + n * .02 + (0, 0, 2.25), t * 2.4, n * 2.6, (0, 0, .1), BLACK)
    a, b = o + t * 3. + n * .75, o + t * 19. + n * .75; b[2] = WATER + .52; a[2] += .03
    paint.face([a, b, b + n * 1.5, a + n * 1.5], [(0, 0)] * 4, (.13, .13, .13)); paint.face([a + n * 1.5 - (0, 0, .2), b + n * 1.5 - (0, 0, .2), b - (0, 0, .2), a - (0, 0, .2)], [(0, 0)] * 4, BLACK)
    for k in (0, 1.46):
        for h in (-.2, .5, 1.02): paint.box(a + n * k + (0, 0, h), b - a, n * .05, (0, 0, .2 if h < 0 else .05), BLACK, skip=(2, 4))
        for i in range(1, 9): q = a + (b - a) * i / 8.5 + n * k; paint.box(q, t * .05, n * .05, (0, 0, 1.05), BLACK, skip=(0, 5))
    total += lean.build('slope', 'slope')
total += wall.build('wall', 'wall')
if cope.f: total += cope.build('coping', 'coping')
# rocks: a dark bed from the laser and boulders lying on it
g_ = (1 + 5 ** .5) / 2; IV = np.array([v for a in (-1, 1) for b in (-g_, g_) for v in ((0, a, b), (a, b, 0), (b, 0, a))]) / math.hypot(1, g_)
IF = [f if np.cross(IV[f[1]] - IV[f[0]], IV[f[2]] - IV[f[0]]) @ IV[list(f)].sum(0) > 0 else f[::-1] for f in [(i, j, k) for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12) if all(np.linalg.norm(IV[p] - IV[q]) < 1.1 for p, q in ((i, j), (j, k), (i, k)))]]
bed, rock = Mesh(), Mesh()
for rows in D.get('banks', []):
    G = np.array(rows)
    for i in range(len(G) - 1):
        for j in range(G.shape[1] - 1):
            q = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]
            if min(p[2] for p in q) < -7.46 and max(p[2] for p in q) > -10.9: bed.face([p - (0, 0, .12) for p in q], [(p[0] / 3, p[1] / 3) for p in q], (.52, .49, .43))
            for _ in range(2):
                h = [p[2] for p in q]
                if not (-10.5 < min(h) and max(h) < -7.75 and R.random() < .13): continue
                u, v = R.random(), R.random(); p = (1 - u) * (1 - v) * q[0] + u * (1 - v) * q[1] + u * v * q[2] + (1 - u) * v * q[3]; r = R.uniform(.6, 1.3); Q = np.linalg.qr(N.normal(size=(3, 3)))[0]; Q = Q if np.linalg.det(Q) > 0 else -Q; V = IV * N.uniform(.72, 1.18, (12, 1)) * (r, r * .8, r * .62); V = V @ Q.T + p + (0, 0, r * .1); g = R.uniform(.24, .46); c = (g, g * .94, g * .83)
                for f in IF: rock.face(V[list(f)], [((v[0] + v[1] * .6) / 2, (v[2] + v[1] * .4) / 2) for v in V[list(f)]], [tuple(k * (.72 + .28 * min(1, max(0, (v[2] - p[2]) / r + .6))) for k in c) for v in V[list(f)]])
if bed.f: total += bed.build('bed', 'slope') + rock.build('rocks', 'rock')
jetty = Mesh()
WHITE, HULL = (.72, .73, .73), (.055, .06, .065)
def beam(a, b, w, col): a, b = np.array(a, float), np.array(b, float); t = b - a; n = np.cross((0, 0, 1), t); n = n / np.linalg.norm(n) if np.linalg.norm(n) > .01 else np.array([1., 0, 0]); u = np.cross(t, n); u /= np.linalg.norm(u); paint.box(a - n * w / 2 - u * w / 2, t, n * w, u * w, col, skip=(2, 4))
def rail(pts):      # white railing, 1.05 m
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float); k = max(1, round(np.linalg.norm(b - a) / 2.4))
        for z_ in (1.05, .55): beam(a + (0, 0, z_), b + (0, 0, z_), .05, WHITE)
        for i in range(k + 1): q = a + (b - a) * i / k; beam(q, q + (0, 0, 1.05), .05, WHITE)
for l_ in D.get('landings', []):
    for part, top in ((l_['body'], -9.1), (l_['rim'], -9.25)):      # black hull, wooden deck
        if not part: continue
        a, b, w = np.array(part[0]), np.array(part[1]), part[2]; t = b - a; n = np.array([-t[1], t[0]]) / np.hypot(*t) * w; paint.box((*(a - n), -10.6), (*t, 0), (*n * 2, 0), (0, 0, top + 10.6), HULL, skip=(0, 5)); k = 1 / 2.4
        deck.face([(*(a - n), top), (*(b - n), top), (*(b + n), top), (*(a + n), top)], [(0, 0), (0, np.hypot(*t) * k), (2 * w * k, np.hypot(*t) * k), (2 * w * k, 0)], (.62, .61, .58))
        if part is l_['body']:
            m_ = np.array(l_['way'][1]); far = 1 if (m_ - a) @ n < 0 else -1; e = far * n * .97      # railing on the river side and the two ends, open towards the shore
            rail([(*(a + t * .003 - e), top), (*(a + t * .003 + e), top), (*(b - t * .003 + e), top), (*(b - t * .003 - e), top)])
            for s in (.12, .88): lathe(iron, (*(a + t * s + n * far * 1.06), -12), [(.28, 0), (.28, 6.), (0, 6.15)], (.10, .105, .11), 8)
    a, b, w, roof = l_['way']; a, b = np.array(a), np.array(b); t = b - a; L_ = np.hypot(*t); n = np.array([-t[1], t[0]]) / L_ * w / 2; A, B_ = np.array([*a, -6.98]), np.array([*b, -8.95]); f = lambda k, side, up: A + (B_ - A) * k + (*n * side, up); m_ = 2 * max(2, round(L_ / 5.6))
    deck.face([f(0, -1, 0), f(1, -1, 0), f(1, 1, 0), f(0, 1, 0)], [(0, 0), (0, L_ / 2.4), (w / 2.4, L_ / 2.4), (w / 2.4, 0)], (.55, .55, .54)); paint.face([f(0, 1, -.3), f(1, 1, -.3), f(1, -1, -.3), f(0, -1, -.3)], [(0, 0)] * 4, HULL)
    for side in (-1, 1):      # the white lattice bridge (photo praca-do-comercio 396)
        h_ = 2.3 if w > 4 else 1.2
        for up, e in ((-.15, 0), (h_, 1 / m_)): beam(f(e, side, up), f(1 - e, side, up), .22 if up < 0 else .16, WHITE)      # the upper beam is shorter, the end bars lean outwards (396, 350)
        for i in range(m_): beam(f(i / m_, side, h_ if i % 2 else -.1), f((i + 1) / m_, side, -.1 if i % 2 else h_), .11, WHITE)
        if h_ > 2: beam(f(0, side, 1.05), f(1, side, 1.05), .05, WHITE)
        paint.box(np.array([*(a + t * .02 + n * side * 1.12), -7.25]), (*(-t / L_ * 3.2), 0), (*(n / np.hypot(*n) * .12 * side), 0), (0, 0, 1.4), (.50, .51, .52), skip=(5,))      # grey gate panels on the quay
    if roof: k = roof / L_; paint.box(f(0, -1.05, 2.5), f(k, 0, 2.5) - f(0, 0, 2.5), (*n * 2.1, 0), (0, 0, .14), (.33, .35, .36))
for line in D.get('piers', {}).values():      # floating pontoons and the piles that hold them
    for a, b in zip(line, line[1:]):
        a, b = np.array(a), np.array(b); l = float(np.hypot(*(b - a))); t = (b - a) / l; n = np.array([-t[1], t[0]]); w = 1.2 if l > 20 else .9; o = a - n * w
        for i in range(k := max(1, round(l / 8))): s_ = l * i / k; jetty.box((*(o + t * (s_ + .03)), WATER + .36), (*t * (l / k - .06), 0), (*n * 2 * w, 0), (0, 0, .14), (.80, .81, .80), skip=(0, 5)); jetty.box((*(o + n * .09 + t * (s_ + .09)), WATER - .2), (*t * (l / k - .18), 0), (*n * (2 * w - .18), 0), (0, 0, .28), (.07, .085, .035), k=0, skip=(0, 5)); jetty.box((*(o + n * .08 + t * (s_ + .03)), WATER + .36), (*t * (l / k - .06), 0), (*n * (2 * w - .16), 0), (0, 0, .145), (.19, .195, .20), k=.4, skip=(1, 2, 3, 4, 5)); [jetty.box((*(o + n * .1 + t * (s_ + .1 + c * l / k / 3)), WATER - .3), (*t * (l / k / 3 - .2), 0), (*n * (2 * w - .2), 0), (0, 0, .66), (.52, .53, .53), k=0, skip=(0, 5)) for c in range(3)]
        for s in np.arange(4, l, 16.): lathe(iron, (*(a + t * s + n * (w + .32)), -12), [(.3, 0), (.3, 5.45)], (.075, .078, .082)); lathe(iron, (*(a + t * s + n * (w + .32)), -6.55), [(.33, 0), (.33, .2), (0, .5)], (.012, .012, .013))
if deck.f: total += deck.build('pontoons', 'plank')
if jetty.f: total += jetty.build('jetty', 'jetty')
total += paint.build('paint', 'paint') + round_.build('round', 'iron', True) + (iron.build('iron', 'iron') if iron.f else 0)
print('TOTAL', total, 'triangles'); assert total < 30000
(HERE / 'data/posts.json').write_text(json.dumps(posts))
out = HERE / 'dock.glb'; G_.save(out); mb = out.stat().st_size / 1e6; print('GLB', round(mb, 2), 'MB'); assert mb < 3, 'over the light budget of 3 MB (parts/sky/NOTES.md)'
