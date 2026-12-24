# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Orders of Terreiro do Trigo (young street trees, bougainvillea on the terrace) and Lavra (lift posts, green hanging over the garden walls).
  uv run -q --with numpy --with scipy --with shapely --with pillow --with mapbox_earcut --with triangle python parts/trees_lamps/lavra_trigo.py
-> trigo_green.glb (young_0..3, young_far_0..3 instanced, bougain), lavra_kit.glb (posts, posts_far, ivy). Project coordinates, add as they are."""
import importlib.util, json, math, pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE))
def load(name, path): s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
H = load('station_hall', PARTS / 'props/station_hall.py'); import street_tree as ST
UP = np.array((0, 0, 1.)); GREEN_IRON, GREY = (.018, .045, .032), (.22, .23, .24)

def atlas():
    """The leaf picture with a white strip at its right, so that bark and leaves are one draw."""
    im = Image.new('RGBA', (1024, 1024), (255, 255, 255, 255)); im.paste(Image.open(ST.LEAF).convert('RGBA').resize((960, 1024), Image.LANCZOS), (0, 0))
    (HERE / 'cache').mkdir(exist_ok=True); im.save(HERE / 'cache/leaf_atlas.webp', quality=88, exact=True)

def leafy():
    atlas(); g = H.G.Glb(); H.G.TEX = HERE / 'cache'
    g.J['materials'].append(dict(name='kit_leaves_zone', alphaMode='MASK', alphaCutoff=.42, doubleSided=True, extras=dict(leaf_light=[.75, .35, .42, .25]),
                                 pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0, baseColorTexture=dict(index=g.picture('leaf_atlas')))))
    return g

def add(g, name, parts, at=None):
    """parts as street_tree.tree gives them (v = 0 at the picture's foot). Their own normals are written over the face ones."""
    T = np.concatenate([p[1] for p in parts]); C = np.concatenate([p[3] for p in parts]); N = np.concatenate([p[4] for p in parts])
    UV = np.concatenate([np.full((len(p[1]), 3, 2), (992 / 1024, .5)) if p[2] is None else np.stack([p[2][..., 0] * 960 / 1024, 1 - p[2][..., 1]], -1) for p in parts])
    put(g, name, T, UV, C, N, at)

def put(g, name, T, UV, C, N, at=None):
    """A mesh of material 0 with normals of our own."""
    g.mesh(name, T, C, 0, UV, at=at)
    prim = g.J['meshes'][-1]['primitives'][0]; J = g.J; ix = J['accessors'][prim['indices']]; view = J['bufferViews'][ix['bufferView']]
    index = np.frombuffer(bytes(g.bin[view['byteOffset']:view['byteOffset'] + view['byteLength']]), 'u4' if ix['componentType'] == 5125 else 'u2')
    keep = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-7; own = np.zeros((J['accessors'][prim['attributes']['POSITION']]['count'], 4), 'i1'); own[index, :3] = np.round(H.G.turn(N[keep].reshape(-1, 3)) * 127)
    nv = J['bufferViews'][J['accessors'][prim['attributes']['NORMAL']]['bufferView']]; g.bin[nv['byteOffset']:nv['byteOffset'] + nv['byteLength']] = own.tobytes()

def cards(points, outs, sizes, colours, R):
    """Leaf sprig cards at points, turned every way about their outward direction."""
    T, UV, C, N = [], [], [], []
    for c, out, w, col in zip(points, outs, sizes, colours):
        d = np.cross(UP, out); d /= np.linalg.norm(d); u = UP * R.uniform(.5, 1.) + out * R.uniform(-.1, .7); u -= d * (u @ d); u /= np.linalg.norm(u)
        a = R.uniform(-1, 1); d, u = d * math.cos(a) + u * math.sin(a), u * math.cos(a) - d * math.sin(a)
        quad = [c - (d + u) * w / 2, c + (d - u) * w / 2, c + (d + u) * w / 2, c - (d - u) * w / 2]
        u0, v0 = .5 * R.integers(2), .0625 + .46875 * R.integers(2); uv = [(u0, v0), (u0 + .5, v0), (u0 + .5, v0 + .46875), (u0, v0 + .46875)]
        n = out + UP * .6; n /= np.linalg.norm(n)
        for i in ((0, 1, 2), (0, 2, 3)): T.append([quad[j] for j in i]); UV.append([uv[j] for j in i]); C.append(col); N.append([n] * 3)
    return ('leaves', np.array(T), np.array(UV), np.array(C), np.array(N))

def hanging(a, b, out, drop, per_m, palette, R, crown=.35):
    """A curtain of growth over a wall's edge from a to b (both at the top), falling `drop` = (least, most) metres in uneven tongues; out: from the wall toward the street."""
    a, b, out = (np.asarray(v, float) for v in (a, b, out)); L = np.linalg.norm(b - a); u = (b - a) / L; n = max(1, int(L * per_m))
    s = R.uniform(0, L, n); ph = R.uniform(0, 6.28, 2)
    fall = drop[0] + (drop[1] - drop[0]) * np.clip(.5 + .35 * np.sin(s * 1.9 + ph[0]) + .25 * np.sin(s * 4.3 + ph[1]), 0, 1)
    t = R.uniform(0, 1, n) ** 1.6      # thick at the top
    deep = (.08 + .40 * (1 - t)) * R.uniform(.3, 1, n)
    pts = [a + u * s[i] + out * deep[i] + UP * (crown * R.uniform(-.2, 1) * (t[i] < .12) - fall[i] * t[i]) for i in range(n)]
    pick = R.choice(len(palette), n, p=np.array([p for p, _ in palette]))
    col = [np.array(palette[k][1]) * R.uniform(.7, 1.2) * (1 - .35 * t[i]) for i, k in enumerate(pick)]
    return cards(pts, [out] * n, R.uniform(.28, .52, n), col, R)

# ---------- Terreiro do Trigo
def trigo():
    data = np.array([t for t in json.loads((PARTS / 'terreiro_do_trigo/data/trees.json').read_text()) if t[4] < 2.2], float)
    ratio = data[:, 4] / data[:, 3]; q = np.quantile(ratio, [.125, .375, .625, .875]); tall = float(np.median(data[:, 3]))
    kind = np.argmin(np.abs(ratio[:, None] - q), axis=1); g = leafy()
    for k in range(4):
        rows = np.where(kind == k)[0]; at = np.array([(*data[i, :3], i * 2.39996, data[i, 3] / tall) for i in rows])
        for suffix, far in (('', False), ('_far', True)):
            parts = ST.tree(0, 0, 0, tall, .85 * float(q[k]) * tall, seed=k + 3, far=far, thick=.62)      # photo trigo-39: thin trunks, narrow crowns
            add(g, f'young{suffix}_{k}', parts, at=at)
    a, b = np.array((667.2, -703.2, 6.3)), np.array((687.4, -694.1, 6.3)); out = np.array((.41, -.91, 0)); R = np.random.default_rng(14)
    red = [(.34, (.55, .015, .16)), (.30, (.42, .01, .05)), (.10, (.62, .10, .28)), (.26, (.07, .15, .03))]
    add(g, 'bougain', [hanging(a, b, out, (.7, 2.0), 75, red, R, crown=.45)])
    assert len(data) == 323 and g.drawn <= 110000, (len(data), g.drawn)
    g.save(HERE / 'trigo_green.glb'); print('trigo', len(data), 'young trees', g.drawn, 'triangles', (HERE / 'trigo_green.glb').stat().st_size // 1024, 'KB')

# ---------- Lavra
def post(foot, to, reach, far):
    """Green iron post 6.6 m with a cross arm toward `to` over both tracks, a grey fuse box."""
    x, y, z = foot; d = np.asarray(to, float) - (x, y); d /= np.linalg.norm(d); n = 4 if far else 8
    end = lambda s, h: (x + d[0] * s, y + d[1] * s, z + h)
    shapes = [H.cyl(x, y, z - .1, z + 6.6, .08, GREEN_IRON, n, .06), H.tube([end(0, 6.2), end(reach, 6.2)], .035, GREEN_IRON, 3 if far else 5)]
    if not far:
        shapes += [H.cyl(x, y, z - .1, z + .18, .17, GREEN_IRON, 8), H.cyl(x, y, z + .18, z + 1.05, .12, GREEN_IRON, 8, .10), H.cyl(x, y, z + 6.6, z + 6.72, .09, GREEN_IRON, 8, .02),
                   H.tube([end(0, 5.55), end(1.1, 6.18)], .022, GREEN_IRON, 4), H.tube([end(0, 6.55), end(reach * .8, 6.22)], .01, GREEN_IRON, 3)]
        bx, by = x - d[0] * .14, y - d[1] * .14; shapes.append(H.box(bx - .13, bx + .13, by - .10, by + .10, z + 1.45, z + 1.9, GREY))
    return shapes

def lavra():
    sys.path.insert(0, str(PARTS / 'lavra')); B = load('lavra_build', PARTS / 'lavra/build.py'); import shapely; V = B.V
    _, net = B.ground(B.ZONES, False); bush = B.things(net)[3]
    arm = [5., 27., 49., 71., 88., 106., 124., 142., 158., 172.]      # as build.py things()
    near, far = [], []
    for s in arm:
        c = V.LANE.at(np.array([s]))[0]; d = max(abs(float(V.TN.find(*c)[1])), .3); side = d + 1.32; foot = V.LANE.at(np.array([s]), np.array([side]))[0]
        if not B.FLOOR.buffer(-.2).contains(shapely.Point(foot)): foot = V.LANE.at(np.array([s]), np.array([-side]))[0]
        p = (float(foot[0]), float(foot[1]), float(np.ravel(V.z(*foot))[0]))
        near += post(p, c, side + d + .35, False); far += post(p, c, side + d + .35, True)
    g = leafy()
    for name, shapes in (('posts', near), ('posts_far', far)):
        T = np.concatenate([q[0] for q in shapes]); C = np.concatenate([q[1] for q in shapes])
        g.mesh(name, T, C, g.material('kit_post_iron', .5, metal=.5))
    R = np.random.default_rng(8); green = [(.55, (.06, .13, .025)), (.30, (.10, .19, .035)), (.15, (.16, .20, .05))]; parts = []
    for x, y, top, k in bush:      # bush spots stand behind the wall's face; the growth hangs in front of it
        a, b = V_P(B, k); u = (b - a) / np.linalg.norm(b - a); out = np.array([-u[1], u[0]]); c = np.array((x, y)) - out * .84
        parts.append(hanging((*(c - u * 1.4), top + .05), (*(c + u * 1.4), top + .05), (*-out, 0), (.8, 2.5), R.uniform(30, 75), green, R))
    add(g, 'ivy', parts)
    assert len(near) and bush and g.drawn <= 60000, (len(bush), g.drawn)
    g.save(HERE / 'lavra_kit.glb'); print('lavra', len(arm), 'posts', len(bush), 'bush spots', g.drawn, 'triangles', (HERE / 'lavra_kit.glb').stat().st_size // 1024, 'KB')

def V_P(B, k):
    """The two ends of wall piece k, as build.py's things() takes them."""
    return np.asarray(B.P[k], float), np.asarray(B.Q[k], float)

if __name__ == '__main__':
    trigo(); lavra()
    __import__('noshine').main()      # leaf cards without specular
