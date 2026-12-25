# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plane tree and short date palm for the riverside -> parts/trees_lamps/river_trees.glb (our own textures in parts/props/tex, embedded).
  uv run -q --with numpy --with pillow python parts/trees_lamps/river_trees.py [--draw out.png]
Nodes plane_0..2 (9 m high, crown radius 4, at most 850 triangles), plane_mid_0 (about 240), palm_0, palm_1 (trunk 1.4 m, at most 1,525).
Origin at the foot; the place scales copies (radius / 4, height / 9 for the planes). One picture and one material for bark and leaves: one draw a kind."""
import importlib.util, json, math, pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; PROPS = HERE.parent / 'props'; sys.dont_write_bytecode = True
def load(name, f): spec = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
H = load('station_hall', PROPS / 'station_hall.py'); ST = load('street_tree', HERE / 'street_tree.py')
UP = np.array((0., 0, 1))
unit = lambda v: v / (np.linalg.norm(v) + 1e-12)

class Tree:
    def __init__(s): s.m = {}
    def add(s, mat, T, UV, C, N): s.m.setdefault(mat, []).append((np.asarray(T, float), np.asarray(UV, float), np.broadcast_to(np.asarray(C, float), np.asarray(T).shape), np.asarray(N, float)))
    def count(s): return sum(len(q[0]) for l in s.m.values() for q in l)

def limb(t, mat, pts, radii, sides, col=(.62, .6, .52), tile=1.6):
    """A tapering branch through pts, its bark picture running up it."""
    pts = np.asarray(pts, float); d = unit(pts[-1] - pts[0]); u = unit(np.cross(d, UP if abs(d[2]) < .9 else (1., 0, 0))); v = np.cross(d, u); along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    ring = [math.cos(a) * u + math.sin(a) * v for a in np.arange(sides + 1) * math.tau / sides]; T, UV, N = [], [], []
    for k in range(len(pts) - 1):
        for i in range(sides):
            p, q = ring[i], ring[i + 1]; a, b, c, e = pts[k] + radii[k] * p, pts[k] + radii[k] * q, pts[k + 1] + radii[k + 1] * q, pts[k + 1] + radii[k + 1] * p
            x0, x1, y0, y1 = i / sides, (i + 1) / sides, -along[k] / tile, -along[k + 1] / tile
            T += [[a, b, c], [a, c, e]]; UV += [[(x0, y0), (x1, y0), (x1, y1)], [(x0, y0), (x1, y1), (x0, y1)]]; N += [[p, q, q], [p, q, p]]
    t.add(mat, T, UV, col, N)

def quad(t, mat, q, uv, col, n): t.add(mat, [[q[0], q[1], q[2]], [q[0], q[2], q[3]]], [[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]], col, [[n] * 3] * 2)

def plane(seed, cards=300, size=(1.15, 1.75), sides=8, branches=10, r=4., low=3., stem=2.5, tint=(.215, .32, .068)):      # the settings after branches: other species (zone_trees.py)
    R = np.random.default_rng([seed, cards]); t = Tree(); bark, leaf = 'kit_bark_plane', 'kit_leaves_plane'
    h, k_, fork = 9., r / 4., stem + R.uniform(-.15, .25); top = np.array((R.normal(0, .12), R.normal(0, .12), fork))
    limb(t, bark, [(0, 0, -.2), (0, 0, .35), top * (.5, .5, .55), top], [.30, .21, .18, .17], sides)
    ends = []
    for i in range(3):      # the forks
        a = i * math.tau / 3 + R.uniform(-.4, .4); mid = top + (math.cos(a) * .8 * k_, math.sin(a) * .8 * k_, 1.3); end = top + (math.cos(a) * 1.9 * k_, math.sin(a) * 1.9 * k_, R.uniform(3.1, 4.2))
        limb(t, bark, [top - (0, 0, .15), mid, end], [.13, .085, .035], max(4, sides - 3)); ends.append((mid, end))
    for i in range(branches):
        mid, end = ends[i % 3]; s = mid + (end - mid) * R.uniform(0, .7); a = R.uniform(0, math.tau)
        limb(t, bark, [s, s + (math.cos(a) * R.uniform(1, 2) * k_, math.sin(a) * R.uniform(1, 2) * k_, R.uniform(.3, 1.6))], [.045, .012], 3)
    centre = np.array((0, 0, (low + h) / 2)); half = (h - low) / 2; clumps = []
    for i in range(15):
        z = 1 - 2 * (i + .5) / 15; a = i * 2.39996 + R.uniform(-.5, .5); q = math.sqrt(1 - z * z)
        clumps.append(centre + np.array((q * math.cos(a) * r * .68, q * math.sin(a) * r * .68, z * half * .68)) * R.uniform(.8, 1.15))
    for i in range(cards):
        k = i % 18; c0 = clumps[k] if k < 15 else centre; v = unit(R.normal(size=3)); c = c0 + v * R.uniform(.35, 1.) ** .6 * np.array((1.15, 1.15, .85)); w = R.uniform(*size)
        out = unit((c - centre) * (1, 1, 1.3)); d = unit(np.cross(out, unit(R.normal(size=3)))); n = unit(out + (0, 0, .45)); u = unit(out * R.uniform(-.2, .7) + UP * R.uniform(.2, 1.)); u = unit(u - d * (u @ d))
        u0, v0 = .5 * R.integers(2), .0625 + .46875 * R.integers(2)
        deep = np.clip(np.linalg.norm((c - centre) / (r, r, half)), 0, 1); col = np.array(tint) * (.62 + .5 * deep + .08 * (c[2] - centre[2]) / half) * R.uniform(.85, 1.18)
        q = [c - (d + u) * w / 2, c + (d - u) * w / 2, c + (d + u) * w / 2, c - (d - u) * w / 2]
        quad(t, leaf, q, [(u0, 1 - v0), (u0 + .5, 1 - v0), (u0 + .5, 1 - v0 - .46875), (u0, 1 - v0 - .46875)], col, n)
    return t

def palm(seed, fronds=46, segments=5, h=None, up=(1.35, 1.6), bow=(.08, .09), long=(2.1, 2.7), green=(.15, .23, .085), aged=.35, brown=.9, rings=(.37, .02, .28, .015), bark_col=(.34, .22, .12), stubs=12):
    R = np.random.default_rng([seed, 7]); t = Tree(); bark, leaf = 'kit_bark_palm', 'kit_leaves_palm'; h = h or 1.8 + .15 * (seed % 2)
    zs, rr = [-.2], [.36]
    for i in range(5): zs += [h * i / 5 + .12, h * (i + 1) / 5 - .02]; rr += [rings[0] - rings[1] * i, rings[2] - rings[3] * i]      # rings of old leaf stumps
    limb(t, bark, [(0, 0, z) for z in zs + [h + .15, h + .45]], rr + [.38, .14], 10, col=bark_col, tile=.7)
    for i in range(stubs):      # cut leaf bases standing out under the crown
        a = i * 2.39996; o = np.array((math.cos(a), math.sin(a), 0)); z = h - .35 + .5 * (i / stubs)
        limb(t, bark, [o * .24 + (0, 0, z), o * .50 + (0, 0, z + .24)], [.07, .03], 4, col=(.45, .27, .1) if stubs == 12 else np.array(bark_col) * 1.5, tile=.5)
    for i in range(fronds):
        a = i * 2.39996 + R.uniform(-.2, .2); age = (i + .5) / fronds; e = up[0] - up[1] * age + R.uniform(-.15, .15); L = R.uniform(*long) * (.75 + .25 * min(1, age * 3))
        o = np.array((math.cos(a), math.sin(a), 0)); side = np.array((-o[1], o[0], 0)); p = np.array((0, 0, h + .3)) + o * .12; q = e; P, Ds = [p], []
        for k in range(segments): d = o * math.cos(q) + UP * math.sin(q); p = p + d * L / segments; P.append(p); Ds.append(d); q -= (bow[0] + bow[1] * k) * (1.1 - .3 * (e < .3))
        col = np.array(green) * R.uniform(.8, 1.2) * (1.12 - aged * age) if age < brown else np.array((.3, .2, .08))      # the oldest are brown
        row = int(R.integers(2)); rib, tips = (232 - 0) / 1024 if row == 0 else 475 / 1024, 10 / 1024 if row == 0 else 255 / 1024
        for k in range(segments):
            x0, x1 = k / segments, (k + 1) / segments
            for s in (-1, 1):      # the two rows of leaflets, folded up a little as on a date palm
                lift = lambda j: side * s * .64 * math.sin(math.pi * min(1, .22 + .74 * j / segments)) + unit(np.cross(side, Ds[min(j, segments - 1)])) * .13
                A, B = P[k], P[k + 1]; quad(t, leaf, [A, B, B + lift(k + 1), A + lift(k)], [(x0, rib), (x1, rib), (x1, tips), (x0, tips)], col, unit(UP + o * .5 + side * s * .25))
    return t

TEXTURES = dict(kit_bark_plane='trees_plane_bark', kit_leaves_plane='trees_plane_leaf', kit_bark_palm='trees_datepalm_bark', kit_leaves_palm='trees_palm_leaf')
YOUNG = dict(up=(1.4, 1.), bow=(.05, .055), long=(2.6, 3.2), green=(.26, .36, .10), aged=.2, brown=.957, rings=(.37, .01, .34, .01), bark_col=(.16, .12, .08), stubs=24)      # Belem's park, photos 1575 and 1763: green fountain on a short dark trunk
MODELS = dict(plane_0=lambda: plane(0), plane_1=lambda: plane(1), plane_2=lambda: plane(2), plane_mid_0=lambda: plane(0, 85, (2.1, 2.8), 5, 0), palm_0=lambda: palm(0, h=1.35, **YOUNG), palm_1=lambda: palm(1, h=1.5, **YOUNG))

ATLAS = dict(kit_bark_plane=(0, 0, 192, 1024), kit_bark_palm=(192, 0, 192, 1024), kit_leaves_plane=(384, 0, 640, 640), kit_leaves_palm=(384, 640, 640, 640))

def atlas():
    """Bark and leaves in one picture, so that each kind of tree is one draw. The barks run the whole height, so they can still repeat upward."""
    im = Image.new('RGBA', (1024, 1024))
    for mat, (x, y, w, h) in ATLAS.items():
        part = Image.open(PROPS / f'tex/{TEXTURES[mat]}.webp').convert('RGBA').resize((w, h), Image.LANCZOS)
        im.paste(part.crop((0, 0, w, min(h, 1024 - y))), (x, y))      # the palm picture's upper part only: the two date fronds
    (HERE / 'cache').mkdir(exist_ok=True); im.save(HERE / 'cache/river_atlas.webp', quality=88, exact=True)

def placed(mat, UV):
    x, y, w, h = ATLAS[mat]; u = (x + 3 + UV[..., 0] * (w - 6)) / 1024 if 'bark' in mat else (x + UV[..., 0] * w) / 1024
    return np.stack([u, UV[..., 1] if 'bark' in mat else (y + UV[..., 1] * h) / 1024], -1)

if __name__ == '__main__':
    g = H.G.Glb(); J = g.J; atlas(); H.G.TEX = HERE / 'cache'
    J['materials'].append(dict(name='kit_leaves_river', alphaMode='MASK', alphaCutoff=.42, doubleSided=True, extras=dict(leaf_light=[.75, .35, .42, .25]),      # "leaves": lit as foliage; less shines through, as trunks use it too
                               pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0, baseColorTexture=dict(index=g.picture('river_atlas')))))
    built = {n: f() for n, f in MODELS.items()}
    for name, t in built.items():
        T, UV, C, N = (np.concatenate([q[i] if i != 1 else placed(mat, q[1]) for mat, l in t.m.items() for q in l]) for i in range(4))
        g.mesh(name, T, C, 0, UV)      # the writer works out face normals: the crown's own ones are written over them below
        a = J['meshes'][-1]['primitives'][0]['attributes']; ix = J['accessors'][J['meshes'][-1]['primitives'][0]['indices']]
        view = J['bufferViews'][ix['bufferView']]; index = np.frombuffer(bytes(g.bin[view['byteOffset']:view['byteOffset'] + view['byteLength']]), 'u4' if ix['componentType'] == 5125 else 'u2')
        keep = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-7; own = np.zeros((J['accessors'][a['POSITION']]['count'], 4), 'i1'); own[index, :3] = np.round(H.G.turn(N[keep].reshape(-1, 3)) * 127)
        nv = J['bufferViews'][J['accessors'][a['NORMAL']]['bufferView']]; g.bin[nv['byteOffset']:nv['byteOffset'] + nv['byteLength']] = own.tobytes()
    counts = {n: t.count() for n, t in built.items()}
    assert all(counts[f'plane_{i}'] <= 850 for i in range(3)) and counts['plane_mid_0'] <= 300 and max(counts['palm_0'], counts['palm_1']) <= 1525, counts
    J['samplers'][0]['wrapS'] = 33071      # fronds and cards end at the picture's right edge; repeating it brought a line of bark there: dark bits floating beyond the tips
    g.save(HERE / 'river_trees.glb'); print(counts)
    if '--draw' in sys.argv:
        pics = {m: np.asarray(Image.open(PROPS / f'tex/{t}.webp').convert('RGBA'), float) for m, t in TEXTURES.items()}
        H.PIECES.clear()
        for n in ('plane_0', 'plane_1', 'plane_mid_0', 'palm_0'):
            H.PIECES[n] = {'paint': [(T[i:i + 1], C[i:i + 1, 0], UV[i:i + 1], pics[m]) for m, l in built[n].m.items() for T, UV, C, N in l for i in range(len(T))]}
        H.draw(sys.argv[sys.argv.index('--draw') + 1], Image.new('RGB', (8, 8)), dict(plane_0=5, plane_1=14.5, plane_mid_0=24, palm_0=32), k=42, H=520)
    __import__('noshine').main()      # leaf cards without specular
