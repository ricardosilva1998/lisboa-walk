# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Garden things of the palace and park zones. Kit pieces stand at the origin, front toward -y, for the zone to place:
  kit_garden.glb: hedge_1m, box_ball, stone_bench, garden_lamp, small_bollard, fence_2m, gate_2m, park_lamp, park_lamp_far, cypress, cypress_far
In place, project coordinates: hedges_parque.glb (hedges along data/plan.json), pergola_arte_antiga.glb, fig_estrela.glb.
  uv run -q --with numpy --with pillow --with rasterio --with pyproj python parts/trees_lamps/garden.py [--draw out.png]
For other lines of hedge: hedge([[x, y, ground_z], ...], height, width) -> shapes."""
import importlib.util, json, math, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; sys.dont_write_bytecode = True
def load(name, f): s = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
S = load('street_small', HERE / 'street_small.py'); Z, R_, G, H = S.Z, S.R_, S.G, S.H
box, cyl, tube = H.box, H.cyl, H.tube; join, ball = S.join, S.ball
J = lambda p: json.loads((PARTS / p).read_text())
GREEN, IRON, STONE, WHITE, PALE, BRONZE, GLASS, WOOD = S.GREEN, S.IRON, (.66, .63, .56), (.74, .74, .72), (.46, .44, .39), (.13, .085, .035), S.GLASS, (.12, .085, .055)
TILE = .8      # metres of hedge per picture

def hedge_picture():
    """Small box leaves on dark, repeating: our own drawing."""
    n = 512; R = np.random.default_rng(3); im = Image.new('RGB', (n, n), (16, 26, 9)); d = ImageDraw.Draw(im)
    for i in range(5200):
        x, y = R.uniform(0, n, 2); a = R.uniform(0, math.pi); l, w = R.uniform(7, 12), R.uniform(3.5, 6)
        k = (.45 + .55 * i / 5200) * R.uniform(.8, 1.25); col = tuple(int(c * k) for c in ((74, 108, 34) if R.random() < .9 else (138, 140, 60)))
        e = np.array((math.cos(a), math.sin(a))) * l; f = np.array((-math.sin(a), math.cos(a))) * w
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                if -20 < x + dx < n + 20 and -20 < y + dy < n + 20: c = np.array((x + dx, y + dy)); d.polygon([tuple(c + e), tuple(c + f), tuple(c - e), tuple(c - f)], fill=col)
    (HERE / 'tex').mkdir(exist_ok=True); im.save(HERE / 'tex/hedge_c.webp', quality=86)

def hedge(line, height, width, seed=0, gaps=True):
    """A clipped hedge along line [[x, y, ground_z], ...]: soft worn edges, a low place here and there. -> (T, UV, fringe cards)"""
    R = np.random.default_rng(seed); P = np.asarray(line, float); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]
    n = max(1, round(arc[-1] / .55)); s = np.linspace(0, arc[-1], n + 1); Q = np.stack([np.interp(s, arc, P[:, i]) for i in range(3)], 1)
    d = np.gradient(Q[:, :2], axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; side = np.stack([-d[:, 1], d[:, 0]], 1)
    w, h = width / 2, height; prof = np.array(((-w, -.08), (-w * 1.04, h * .55), (-w * .9, h - .07), (-w * .55, h), (w * .55, h), (w * .9, h - .07), (w * 1.04, h * .55), (w, -.08)))
    low = 1 - .25 * (R.random(n + 1) < .03) * gaps
    V = np.array([[(*(Q[i, :2] + side[i] * (u + R.normal(0, .022))), Q[i, 2] + v * (low[i] if v > 0 else 1) + R.normal(0, .02)) for u, v in prof] for i in range(n + 1)])
    girth = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    UVs = lambda i, j: (s[i] / TILE, girth[j] / TILE)
    T, UV = [], []
    for i in range(n):
        for j in range(len(prof) - 1):
            a, b, c, e = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
            for tri in ((a, b, c), (a, c, e)): T.append([V[k] for k in tri]); UV.append([UVs(*k) for k in tri])
    for i, (ring, sign) in enumerate(((V[0], 1), (V[-1], -1))):      # the two ends
        for t in H.fan(list(ring[::sign])): T.append(t); UV.append([((p[0] + p[1]) / TILE, p[2] / TILE) for p in t])
    m = int(arc[-1] * 3); at = R.uniform(0, arc[-1], m); q = np.stack([np.interp(at, arc, P[:, i]) for i in range(3)], 1); lr = R.uniform(-1, 1, m)
    nb = np.stack([np.interp(at, s, side[:, i]) for i in range(2)], 1)
    pts = [np.array((*(q[k, :2] + nb[k] * lr[k] * w), q[k, 2] + h - .02)) for k in range(m)]
    fringe = G.cards(pts, [np.array((*(nb[k] * lr[k]), .5)) / math.hypot(np.linalg.norm(nb[k] * lr[k]), .5) for k in range(m)], R.uniform(.14, .24, m), [np.array((.11, .19, .035)) * R.uniform(.7, 1.3) for _ in range(m)], R)
    return np.array(T), np.array(UV), fringe

def ball_leaves(c, r, n=14):
    T, UV = [], []
    P = lambda i, j: np.array(c) + r * np.array((math.cos(j / n * math.tau) * math.cos(i), math.sin(j / n * math.tau) * math.cos(i), math.sin(i)))
    lat = np.linspace(-1.2, math.pi / 2, 8)
    for a, b in zip(lat, lat[1:]):
        for j in range(n):
            q = [(a, j), (a, j + 1), (b, j + 1), (b, j)]
            for tri in ((0, 1, 2), (0, 2, 3)): T.append([P(*q[k]) for k in tri]); UV.append([(q[k][1] / n * math.tau * r / TILE, q[k][0] * r / TILE) for k in tri])
    return np.array(T), np.array(UV)

def glb():
    """A file with the leaf atlas (material 0) and the hedge picture (material 1)."""
    g = G.leafy(); g.J['materials'].append(dict(name='kit_hedge', pbrMetallicRoughness=dict(roughnessFactor=.9, metallicFactor=0, baseColorTexture=dict(index=picture_of(g, HERE / 'tex/hedge_c.webp')))))
    return g

def picture_of(g, path):
    old = G.H.G.TEX; G.H.G.TEX = path.parent; i = g.picture(path.stem); G.H.G.TEX = old; return i

def add_hedge(g, name, runs, at=None):
    T = np.concatenate([r[0] for r in runs]); UV = np.concatenate([r[1] for r in runs])
    g.mesh(name, T, (1., 1., 1.), 1, UV, at=at)
    f = [r[2] for r in runs if len(r) > 2]
    if f: G.add(g, name + '_fringe', f, at=at)

def plain(g, name, shapes, rough=.6, metal=0., at=None):
    T, C = join(shapes); g.mesh(name, T, C, g.material(f'kit_{rough}_{metal}', rough, metal=metal, double=True), at=at); return len(T)

# ---------- pieces
def stone_bench():
    """White stone, 1.8 m, carved back with an arched middle."""
    top = lambda x: .98 + .16 * math.cos(min(abs(x) / .55, 1) * math.pi / 2) + .03 * (abs(x) > .78)
    xs = np.linspace(-.9, .9, 19); back = [H.hull([(a, .17, .50), (b, .17, .50), (b, .27, .50), (a, .27, .50)], [(a, .2, top(a)), (b, .2, top(b)), (b, .29, top(b)), (a, .29, top(a))]) for a, b in zip(xs, xs[1:])]
    shapes = [H.flat(t, STONE) for t in back] + [box(-.94, .94, -.24, .26, .40, .50, STONE)]
    shapes += [tube([(x, .185, top(x) - .09) for x in xs[1:-1]], .022, STONE, 4), tube([(.22 * math.cos(a), .175, .76 + .15 * math.sin(a)) for a in np.linspace(0, math.tau, 13)], .025, STONE, 4)]
    for x in (-.78, .78): shapes += [box(x - .09, x + .09, -.2, .22, 0, .06, STONE), box(x - .055, x + .055, -.12, .16, .06, .40, STONE), cyl(x, -.15, .05, .40, .045, STONE, 8, .07), box(x - .06, x + .06, -.24, .2, .60, .66, STONE), box(x - .045, x + .045, -.21, -.15, .50, .60, STONE)]
    return shapes

def garden_lamp():
    return [cyl(0, 0, 0, .18, .16, GREEN, 10), cyl(0, 0, .18, .8, .09, GREEN, 10, .05), cyl(0, 0, .8, 2.75, .04, GREEN, 8, .032), cyl(0, 0, 2.75, 2.82, .11, GREEN, 8, .13)] + ball((0, 0, 3.02), .21, (.72, .70, .62), 10) + [cyl(0, 0, 3.21, 3.3, .12, GREEN, 8, .02)]

def small_bollard(): return [cyl(0, 0, 0, .46, .05, IRON, 8, .042), cyl(0, 0, .46, .52, .065, IRON, 8, .03)]

def fence_2m():
    """White wire mesh in a steel frame, posts at both ends; from x -1 to 1."""
    shapes = [box(x - .03, x + .03, -.03, .03, 0, 2.06, WHITE) for x in (-1., 1.)] + [box(-1, 1, -.02, .02, z, z + .04, WHITE) for z in (.12, 1.92)]
    return shapes + [tube([(x, 0, .14), (x, 0, 1.92)], .0045, WHITE, 3) for x in np.arange(-.9, .95, .1)] + [tube([(-1, 0, z), (1, 0, z)], .0045, WHITE, 3) for z in np.arange(.3, 1.9, .2)]

def gate_2m():
    """Two leaves in the fence's steel frame, closed; from x -1 to 1."""
    shapes = [box(x - .045, x + .045, -.045, .045, 0, 2.2, WHITE) for x in (-1.045, 1.045)]
    for a, b in ((-.98, -.02), (.02, .98)):
        shapes += [box(a, a + .04, -.025, .025, .08, 1.96, WHITE), box(b - .04, b, -.025, .025, .08, 1.96, WHITE)] + [box(a, b, -.025, .025, z, z + .05, WHITE) for z in (.08, .95, 1.91)]
        shapes += [tube([(a + .03, 0, .1), (b - .03, 0, .97)], .018, WHITE, 4)] + [tube([(x, 0, .1), (x, 0, 1.92)], .0045, WHITE, 3) for x in np.arange(a + .1, b - .05, .1)] + [tube([(a, 0, z), (b, 0, z)], .0045, WHITE, 3) for z in (.32, .54, .76, 1.19, 1.43, 1.67)]
    return shapes + [box(-.05, .05, -.05, .05, 1.0, 1.14, IRON)]

def park_lamp(far):
    """Square pale mast 11 m with a crown of three upright bronze lanterns."""
    shapes = [box(-.11, .11, -.11, .11, 0, .9, PALE), box(-.075, .075, -.075, .075, .9, 10.2, PALE)]
    for k in range(3):
        a = k * math.tau / 3 + .5; x, y = .42 * math.cos(a), .42 * math.sin(a)
        shapes += [tube([(0, 0, 9.9), (x, y, 10.25)], .03, BRONZE, 3), cyl(x, y, 10.25, 10.85, .09, GLASS, 4, .16), cyl(x, y, 10.85, 11.02, .2, BRONZE, 4, .04)]
        if not far: shapes += [cyl(x, y, 10.18, 10.25, .1, BRONZE, 6), cyl(x, y, 11.02, 11.16, .025, BRONZE, 4, .004)]
    return shapes

def kit():
    g = glb()
    T, UV, fringe = hedge([[-.5, 0, 0], [.5, 0, 0]], .6, .5, seed=2, gaps=False); add_hedge(g, 'hedge_1m', [(T, UV, fringe)])
    add_hedge(g, 'box_ball', [ball_leaves((0, 0, .42), .45)])
    for name, shapes, r, m in (('stone_bench', stone_bench(), .85, 0.), ('garden_lamp', garden_lamp(), .45, .5), ('small_bollard', small_bollard(), .5, .5), ('fence_2m', fence_2m(), .5, .2), ('gate_2m', gate_2m(), .5, .2),
                               ('park_lamp', park_lamp(False), .55, .4), ('park_lamp_far', park_lamp(True), .55, .4)): plain(g, name, shapes, r, m)
    near, far, _ = Z.model('cypress')      # its own file: another leaf picture
    g.save(HERE / 'kit_garden.glb')
    c = H.G.Glb(); R_.atlas(); H.G.TEX = HERE / 'cache'
    c.J['materials'].append(dict(name='kit_leaves_zone', alphaMode='MASK', alphaCutoff=.42, doubleSided=True, extras=dict(leaf_light=[.75, .35, .42, .25]),
                                 pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0, baseColorTexture=dict(index=c.picture('river_atlas')))))
    G.put(c, 'cypress', *near); G.put(c, 'cypress_far', *far); c.save(HERE / 'kit_cypress.glb')

# ---------- in place
def pack(f):
    """Packed geometry (the page reads it): publishing copies a place's extra files as they are."""
    tmp = f.with_name(f.stem + '.tmp.glb'); subprocess.run([str(PARTS.parent / 'node_modules/.bin/gltf-transform'), 'meshopt', str(f), str(tmp), '--level', 'medium'], check=True, capture_output=True); tmp.replace(f)

def parque():
    height = load('height', PARTS.parent / 'tools/height.py').height; runs = []; total = 0.
    for i, item in enumerate(J('parque/data/plan.json')['hedge']):
        for k, part in enumerate(item['shape']):
            line = part.get('line') or part.get('ring') or part.get('outer')
            if not line or len(line) < 2: continue
            p = np.array(line, float)[:, :2]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
            if arc[-1] < 1: continue
            s = np.linspace(0, arc[-1], int(arc[-1] / 2) + 2); q = np.stack([np.interp(s, arc, p[:, j]) for j in (0, 1)], 1); z = height(*q.T)[0]; assert np.isfinite(z).all()
            wide = item['tags'].get('height') == '1'      # the edges of the walks are 1 m, the pattern inside 0.7 high and 0.8 wide
            runs.append(hedge(np.c_[q, z], 1.0 if wide else .7, .8, seed=i * 7 + k)[:2]); total += arc[-1]      # no loose sprays: black specks from 5 to 40 m (Parque, 23 Dec)
    g = glb(); add_hedge(g, 'hedges', runs); assert 3000 < total < 4500 and g.drawn <= 170000, (total, g.drawn)
    g.save(HERE / 'hedges_parque.glb'); pack(HERE / 'hedges_parque.glb'); print('parque hedges', round(total), 'm', g.drawn, 'triangles')

def pergola():
    x0, y0, z0 = -2261., -364., 14.2; R = np.random.default_rng(31); g = G.leafy(); iron = []
    posts = [(x0 + 4.2 * math.cos(a), y0 + 4.2 * math.sin(a)) for a in np.arange(8) * math.tau / 8]
    for i, (x, y) in enumerate(posts):
        nx, ny = posts[(i + 1) % 8]; iron += [cyl(x, y, z0, z0 + 2.7, .06, GREEN, 8), cyl(x, y, z0, z0 + .2, .1, GREEN, 8), tube([(x, y, z0 + 2.68), (nx, ny, z0 + 2.68)], .045, GREEN, 4), tube([(x, y, z0 + 2.68), (x0, y0, z0 + 2.95)], .035, GREEN, 4)]
    for r in (1.5, 2.9): iron += [tube([(x0 + r * math.cos(a), y0 + r * math.sin(a), z0 + 2.95 - .27 * r / 4.2) for a in np.arange(17) * math.tau / 16], .025, GREEN, 3)]
    trunk = []
    for k in range(3):      # three stems twisted round each other
        pts = [(x0 + (.2 - .08 * t) * math.cos(k * 2.1 + t * 4.2), y0 + (.2 - .08 * t) * math.sin(k * 2.1 + t * 4.2), z0 - .1 + 3.0 * t) for t in np.linspace(0, 1, 12)]
        trunk.append(tube(pts, .13, WOOD, 7))
    for i in range(10):
        a = i * math.tau / 10 + R.uniform(-.2, .2); trunk.append(tube([(x0, y0, z0 + 2.75), (x0 + 1.9 * math.cos(a), y0 + 1.9 * math.sin(a), z0 + 3.0), (x0 + 3.9 * math.cos(a + .2), y0 + 3.9 * math.sin(a + .2), z0 + 2.85)], .045, WOOD, 4))
    plain(g, 'pergola_iron', iron, .5, .4); plain(g, 'pergola_trunk', trunk, .9, 0.)
    n = 2400; a, r = R.uniform(0, math.tau, n), 4.7 * np.sqrt(R.uniform(0, 1, n))
    pts = [np.array((x0 + r[i] * math.cos(a[i]), y0 + r[i] * math.sin(a[i]), z0 + 3.05 + R.uniform(-.2, .35) + .5 * (1 - (r[i] / 4.7) ** 2) - (R.random() < .12) * (r[i] > 3.6) * R.uniform(.3, .9))) for i in range(n)]
    out = [np.array((math.cos(a[i]) * (r[i] / 4.7) ** 2, math.sin(a[i]) * (r[i] / 4.7) ** 2, .8)) for i in range(n)]; out = [v / np.linalg.norm(v) for v in out]
    G.add(g, 'pergola_vine', [G.cards(pts, out, R.uniform(.3, .55, n), [np.array((.12, .22, .04)) * R.uniform(.6, 1.35) for _ in range(n)], R)])
    g.save(HERE / 'pergola_arte_antiga.glb'); print('pergola', g.drawn, 'triangles')

def fig():
    """The big fig of the Estrela garden: folded trunk, roots above ground 5 m round, wide dark crown to walk under, 21 m."""
    x0, y0, z0 = -1601.7, 568., 65.7; R = np.random.default_rng(17); t = R_.Tree(); bark = 'kit_bark_plane'; col = (.42, .40, .36)
    at = lambda dx, dy, z: (dx, dy, z)
    for k in range(11):      # the folds: thick stems side by side, flaring at the foot
        a = k * math.tau / 11 + R.uniform(-.2, .2); c, s = math.cos(a), math.sin(a); r = R.uniform(.55, .95)
        R_.limb(t, bark, [at(c * (r + .9), s * (r + .9), -.2), at(c * r, s * r, 1.1), at(c * r * .7, s * r * .7, 3.4), at(c * r * 1.1, s * r * 1.1, 5.0)], [.42, .36, .3, .24], 8, col=col)
    for k in range(10):      # roots
        a = k * math.tau / 10 + R.uniform(-.3, .3); L = R.uniform(3.2, 5.0); c, s = math.cos(a), math.sin(a); bend = R.uniform(-.7, .7)
        R_.limb(t, bark, [at(c * 1.2, s * 1.2, .7), at(c * 2.2 - s * bend, s * 2.2 + c * bend, .25), at(c * L, s * L, -.1)], [.28, .16, .04], 6, col=col)
    ends = []
    for k in range(9):      # limbs, nearly level
        a = k * math.tau / 9 + R.uniform(-.25, .25); c, s = math.cos(a), math.sin(a); far = R.uniform(8, 11)
        pts = [at(c * .6, s * .6, 4.2), at(c * far * .45, s * far * .45, 6.6 + R.uniform(-.6, 1)), at(c * far, s * far, 7.8 + R.uniform(-1, 1.5))]; R_.limb(t, bark, pts, [.42, .22, .06], 7, col=col); ends.append(np.array(pts[-1]))
    for k in range(5): a = k * 1.3; R_.limb(t, bark, [at(0, 0, 4.8), at(2.5 * math.cos(a), 2.5 * math.sin(a), 11), at(4.5 * math.cos(a + .3), 4.5 * math.sin(a + .3), 15.5)], [.34, .18, .04], 6, col=col)
    n = 2600; v = R.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * .45, v[:, 2])
    clumps = np.array([(0, 0, 14.5)] + [(*(e[:2] * .9), e[2] + 1.8) for e in ends] + [(6 * math.cos(k * 1.05), 6 * math.sin(k * 1.05), 13 + R.uniform(-1, 2)) for k in range(6)] + [(3 * math.cos(k * 2.1), 3 * math.sin(k * 2.1), 17.5) for k in range(3)])
    k = R.integers(len(clumps), size=n); pts = clumps[k] + v * R.uniform(.5, 1, n)[:, None] ** .5 * (4.3, 4.3, 3.2); out = v + (0, 0, .4); out /= np.linalg.norm(out, axis=1)[:, None]
    for i in range(n):
        c_, w = pts[i], R.uniform(1.0, 1.6); d = R_.unit(np.cross(out[i], R_.unit(R.normal(size=3)))); u = R_.unit(out[i] * R.uniform(-.2, .7) + R_.UP * R.uniform(.2, 1.)); u = R_.unit(u - d * (u @ d))
        u0, v0 = .5 * R.integers(2), .0625 + .46875 * R.integers(2); q = [c_ - (d + u) * w / 2, c_ + (d - u) * w / 2, c_ + (d + u) * w / 2, c_ - (d - u) * w / 2]
        R_.quad(t, 'kit_leaves_plane', q, [(u0, 1 - v0), (u0 + .5, 1 - v0), (u0 + .5, 1 - v0 - .46875), (u0, 1 - v0 - .46875)], np.array((.075, .14, .032)) * R.uniform(.7, 1.3) * (.75 + .35 * (c_[2] - 8) / 12), out[i])
    T, UV, C, N = (np.concatenate([q[i] if i != 1 else R_.placed(m, q[1]) for m, l in t.m.items() for q in l]) for i in range(4))
    g = H.G.Glb(); R_.atlas(); H.G.TEX = HERE / 'cache'
    g.J['materials'].append(dict(name='kit_leaves_zone', alphaMode='MASK', alphaCutoff=.42, doubleSided=True, extras=dict(leaf_light=[.75, .35, .42, .25]),
                                 pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0, baseColorTexture=dict(index=g.picture('river_atlas')))))
    G.put(g, 'fig', T + (x0, y0, z0), UV, C, N); assert g.drawn < 16000 and abs(T[..., 2].max() - 21) < 2.5, (g.drawn, T[..., 2].max())
    g.save(HERE / 'fig_estrela.glb'); print('fig', g.drawn, 'triangles, top', round(float(T[..., 2].max()), 1))

def belem():
    """Belém palace square: stone benches on data/spots.json, the box hedge along its own metre-by-metre places."""
    spots = J('belem_palace/data/spots.json'); runs = []
    for x, y, z, deg, length in spots['hedges']:      # join the metres back into lines
        d = np.array((math.cos(math.radians(deg)), math.sin(math.radians(deg)))) * length / 2; a, b = [x - d[0], y - d[1], z], [x + d[0], y + d[1], z]
        if runs and math.dist(runs[-1][-1][:2], a[:2]) < .25: runs[-1].append(b)
        else: runs.append([a, b])
    g = glb(); add_hedge(g, 'hedges', [hedge(r, .55, .6, seed=i, gaps=False) for i, r in enumerate(runs)])
    T, C = join(stone_bench()); at = np.array([(x, y, z, math.radians(deg)) for x, y, z, deg in spots['benches']])      # the front looks in at the monument
    g.mesh('stone_bench', T, C, g.material('kit_0.85_0.0', .85, double=True), at=at)
    assert len(at) == 8 and g.drawn < 60000, (len(at), g.drawn)
    g.save(HERE / 'belem_square.glb'); print('belem', len(runs), 'hedge lines', g.drawn, 'triangles')

def congressos_fence():
    """The mesh fence behind the canopy, on the zone's own line (data/spots.json 'fence'); gates are the kit piece gate_2m."""
    shapes = []; lines = J('congressos/data/spots.json')['fence']
    for line in lines:
        for a, b in zip(line, line[1:]):
            a, b = np.array(a, float), np.array(b, float); d = b - a; L = math.hypot(*d[:2])
            if L < .05: continue
            at = lambda t, z: tuple(a + d * t + (0, 0, z)); n = math.ceil(L / 2)
            shapes += [tube([at(i / n, -.05), at(i / n, 2.06)], .032, WHITE, 4) for i in range(n + 1)]
            shapes += [tube([at(0, z), at(1, z)], .02 if z in (.14, 1.93) else .0045, WHITE, 3) for z in (.14, .3, .5, .7, .9, 1.1, 1.3, 1.5, 1.7, 1.93)]
            shapes += [tube([at(t, .14), at(t, 1.93)], .0045, WHITE, 3) for t in np.arange(.1, L, .1) / L]
    T, C = join(shapes); g = H.G.Glb(); g.mesh('fence', T, C, g.material('kit_0.5_0.2', .5, metal=.2, double=True))
    assert 3000 < g.drawn < 40000, g.drawn
    g.save(HERE / 'fence_congressos.glb'); print('congressos fence', len(lines), 'lines', g.drawn, 'triangles')

if __name__ == '__main__':
    hedge_picture(); kit(); parque(); pergola(); fig(); belem(); congressos_fence()
    if '--draw' in sys.argv:
        H.PIECES.clear(); flat = lambda shapes: {'p': [(T[i:i + 1], C[i:i + 1], None) for T, C, *_ in shapes for i in range(len(T))]}
        for k, v in dict(bench=stone_bench(), lamp=garden_lamp(), bollard=small_bollard(), fence=fence_2m(), park=park_lamp(False)).items(): H.PIECES[k] = flat(v)
        pic = np.asarray(Image.open(HERE / 'tex/hedge_c.webp').convert('RGBA'), float); T, UV, _ = hedge([[-1.2, 0, 0], [1.2, 0, 0]], .7, .7, seed=2); B, BU = ball_leaves((0, 0, .42), .45)
        H.PIECES['hedge'] = {'p': [(T[i:i + 1], np.ones((1, 3)), UV[i:i + 1], pic) for i in range(len(T))]}; H.PIECES['ball'] = {'p': [(B[i:i + 1], np.ones((1, 3)), BU[i:i + 1], pic) for i in range(len(B))]}
        H.draw(sys.argv[sys.argv.index('--draw') + 1], Image.new('RGB', (8, 8)), dict(bench=1.3, hedge=4.2, ball=6.4, lamp=7.6, bollard=8.3, fence=10, park=12.5), k=115, H=720)
    __import__('noshine').main()      # leaf cards without specular
