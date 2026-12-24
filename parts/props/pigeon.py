# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The pigeon boss of the loading page: builds parts/props/pigeon.blend (collection `pigeon_boss`), all textures made here and packed.

    ... blender -b --factory-startup -P parts/props/pigeon.py -- [--shot NAME] [--res 1100] [--samples 96] [--crop x0 y0 x1 y1]

Metres, z up, origin under the middle of the feet. Built in centimetres in the bird's own frame (forward +x, its left +y),
the model faces +x exactly (his left side is +y): the menu turns him. A last warp puts the chest out and the head back and high.
The test lights and camera are added after the .blend is saved: the file holds the model only."""
import argparse, math, pathlib, random, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

D = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument('--shot'); ap.add_argument('--res', type=int, default=1100); ap.add_argument('--samples', type=int, default=96); ap.add_argument('--crop', type=float, nargs=4)
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
random.seed(7); rng = np.random.default_rng(7)
YAW = 0.; R = Matrix.Rotation(YAW, 3, 'Z'); Rn = np.array(R)
V = Vector
UP = V((0, 0, 1))

bpy.ops.wm.read_factory_settings(use_empty=True)
ROOTC = bpy.data.collections.new('pigeon_boss'); bpy.context.scene.collection.children.link(ROOTC)
COLL = {}
for n in ('body', 'feathers', 'head', 'feet', 'chain'):
    COLL[n] = bpy.data.collections.new('pigeon_' + n); ROOTC.children.link(COLL[n])

def lin(r, g, b):
    return tuple(((c / 255) / 12.92 if c / 255 <= .04045 else (((c / 255) + .055) / 1.055) ** 2.4) for c in (r, g, b))
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ textures (made by code, packed)
def image(name, rgba, data=False):
    h, w = rgba.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.ascontiguousarray(rgba, np.float32).ravel()); im.update(); im.pack(); return im

def vnoise(h, w, cell, seed):
    g = np.random.default_rng(seed).random((h // cell + 3, w // cell + 3))
    y, x = np.mgrid[0:h, 0:w] / cell; i, j = y.astype(int), x.astype(int); fy, fx = y - i, x - j
    return (g[i, j] * (1 - fy) * (1 - fx) + g[i + 1, j] * fy * (1 - fx) + g[i, j + 1] * (1 - fy) * fx + g[i + 1, j + 1] * fy * fx)

def feather_atlas():
    """4 feathers side by side: 0 and 1 round contour feathers, 2 pointed hackle (neck), 3 long flight feather. R=G=B multiplies the colour, A the shape"""
    W, H = 192, 384; out = []
    for k in range(4):
        u = (np.arange(W) + .5) / W * 2 - 1; v = (np.arange(H) + .5) / H; U, Vv = np.meshgrid(u, v)
        au = np.abs(U)
        slant = Vv * (60 if k == 3 else 34) - au * (15 if k == 3 else 11)           # barbs leave the shaft towards the tip
        side = np.where(U < 0, 0, 1)
        jit = vnoise(H, W, 9, 11 + k) * 1.3 + side * .5
        barb = .5 + .5 * np.sin((slant + jit) * math.tau)
        lum = .80 + .22 * barb ** .7 + .16 * (vnoise(H, W, 26, 40 + k) - .5) + .10 * (vnoise(H, W, 5, 70 + k) - .5)
        lum *= (.84 if k < 2 else .72) + (.22 if k < 2 else .36) * np.clip(Vv * 1.5, 0, 1)                                   # darker towards the root, where the next feather lies over it
        if k == 3: lum *= 1 - .10 * (U > 0)
        shaft = np.exp(-(U / (.035 + .045 * (1 - Vv))) ** 2) * (Vv < .9)
        lum = lum * (1 - shaft) + shaft * (.55 if k == 3 else 1.05)
        rim = {0: .93, 1: .90, 2: .97, 3: .95}[k]
        if k == 2: edge = np.where(Vv < .45, 1.0, np.clip(1 - (Vv - .45) / .56, 0, 1) ** .8)
        else: edge = np.where(Vv < rim - .3, 1.0, np.sqrt(np.clip(1 - ((Vv - (rim - .3)) / .3) ** 2, 0, 1)))
        fray = (vnoise(H, W, 7, 90 + k) - .5) * .22 + (barb - .5) * .20
        a = np.clip((edge * (1 + fray * (.5 if k == 3 else 1.5 if k < 2 else 1)) - au) * (5 if k < 2 else 9), 0, 1)
        if k < 2: lum += .025 * smooth_np(.55, .95, au / (edge + 1e-3))              # pale fringe
        lum = np.clip(lum * .92, 0, 1)
        out.append(np.dstack([lum, lum, lum, a]))
    return image('pigeon_feathers', np.concatenate(out, 1), data=True)
def smooth_np(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def wing_paint():
    """colour of the folded wing over (s along, t from top to bottom): pale blue-grey, two dark bars, dark flight feathers"""
    W, H = 1024, 384; s, t = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    n1, n2 = vnoise(H, W, 14, 3) - .5, vnoise(H, W, 40, 5) - .5
    C = np.empty((H, W, 3)); C[:] = np.array((150, 159, 172))
    C += (n1 * 16 + n2 * 22)[..., None]
    C = blend(C, (112, 122, 140), smooth_np(.22, 0, s))                              # shoulder darker
    C = blend(C, (124, 132, 148), smooth_np(.18, 0, t) * .8)
    flight = smooth_np(.66, .75, s + n1 * .03)
    C = blend(C, (70, 74, 86), flight); C = blend(C, (38, 39, 47), smooth_np(.80, .90, s))
    for c0, k, half in ((.275, .15, .042), (.485, .16, .055)):
        dist = np.abs(s - (c0 + k * t) + n1 * .022 + n2 * .012)
        m = smooth_np(half + .006, half - .006, dist) * smooth_np(.14, .30, t + n2 * .1)
        C = blend(C, (40, 42, 53), m * .97)
        C = blend(C, (182, 188, 198), smooth_np(.022, .006, np.abs(dist - half - .016)) * smooth_np(.2, .4, t) * .45)
    return image('pigeon_wing', np.dstack([np.clip(C, 0, 255) / 255, np.ones((H, W))]))
def blend(C, col, m): return C + (np.array(col, float) - C) * np.clip(m, 0, 1)[..., None]

def iris_tex():
    N = 512; y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; r = np.hypot(x, y); a = np.arctan2(y, x)
    fib = vnoise(N, N, 6, 8) - .5; rad = vnoise(64, 720, 4, 9)[((r * 40).astype(int) % 60), ((a + math.pi) / math.tau * 700).astype(int)] - .5
    C = np.empty((N, N, 3)); C[:] = (232, 108, 16)
    C = blend(C, (250, 165, 30), smooth_np(.62, .40, r)); C = blend(C, (176, 46, 12), smooth_np(.62, .88, r))
    C += (rad * 90 + fib * 45)[..., None]
    C = blend(C, (60, 20, 12), smooth_np(.86, .94, r))
    C = blend(C, (255, 196, 70), smooth_np(.035, 0, np.abs(r - .40)) * .7)
    C = blend(C, (5, 3, 3), smooth_np(.385, .355, r + fib * .02))
    return image('pigeon_iris', np.dstack([np.clip(C, 0, 255) / 255, np.ones((N, N))]))

# ------------------------------------------------------------------ materials
def mat(name, rough=.5, metal=0., col=None, attr=True, tex=None, tex_uv='UVMap', mul=None, alpha=False, coat=0., sheen=0., irid=False, spec=.5, bump=None, sss=0.):
    m = bpy.data.materials.new('pigeon_' + name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .03
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .45; b.inputs['Sheen Tint'].default_value = (.55, .65, .9, 1)
    def node(t, **kw):
        n = N.new(t); [setattr(n, k, v) for k, v in kw.items()]; return n
    def times(a, c):
        x = node('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); x.inputs[0].default_value = 1; L.new(a, x.inputs[6]); L.new(c, x.inputs[7]); return x.outputs[2]
    def tx(img, uv):
        t = node('ShaderNodeTexImage', image=img, extension='EXTEND'); u = node('ShaderNodeUVMap', uv_map=uv); L.new(u.outputs[0], t.inputs[0]); return t
    out = None
    if attr:
        out = node('ShaderNodeAttribute', attribute_name='col').outputs['Color']
        if irid:        # the colour turns with the viewing angle, as on a real neck
            o2 = node('ShaderNodeAttribute', attribute_name='col2').outputs['Color']
            lw = node('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
            r = node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); r.inputs[1].default_value = .12; r.inputs[2].default_value = .62; L.new(lw.outputs['Facing'], r.inputs[0])
            x = node('ShaderNodeMix', data_type='RGBA'); L.new(r.outputs[0], x.inputs[0]); L.new(out, x.inputs[6]); L.new(o2, x.inputs[7]); out = x.outputs[2]
    if tex:
        t = tx(tex, tex_uv); out = times(out, t.outputs['Color']) if out else t.outputs['Color']
    if mul:
        t = tx(mul, 'UVMap'); out = times(out, t.outputs['Color'])
        if alpha: L.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if out: L.new(out, b.inputs['Base Color'])
    elif col: b.inputs['Base Color'].default_value = (*col, 1)
    if bump:
        scale, strength, dist = bump
        no = node('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 3
        L.new(node('ShaderNodeTexCoord').outputs['Object'], no.inputs['Vector'])
        bp = node('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist; L.new(no.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m

# ------------------------------------------------------------------ mesh helper (cm, bird frame) -> metres, world
WARP = True
def warp(P):
    """the proud pose, applied to everything but the chain (which is fitted to the warped body): chest out, head back and high"""
    x, z = P[:, 0].copy(), P[:, 2].copy(); k = smooth_np(14, 23, z)
    P[:, 0] += -.8 * k + 1.0 * np.exp(-((z - 12.3) / 3.0) ** 2) * smooth_np(0, 4.5, x); P[:, 2] += 1.1 * k
    return P

HINT = {}
def facing(P, faces, ref):
    """per face: how far its own normal (area weighted) goes along ref(face index, centre)"""
    out = np.empty(len(faces))
    for i, f in enumerate(faces):
        q = P[list(f)]; c = q.mean(0)
        n = np.cross(q[2] - q[0], q[-1] - q[1]) if len(f) < 5 else np.cross(q - c, np.roll(q, -1, 0) - c).sum(0)
        out[i] = n @ ref(f, c)
    return out

def mk(name, coll, verts, faces, m, col=None, col2=None, uvs=None, normals=None, smooth_=True, out=None):
    P = np.array(verts, float); faces = [tuple(f) for f in faces]
    if normals is not None:                                 # cards: each face must look the way of its normals
        N = np.asarray(normals, float)
        faces = [f[::-1] if d < 0 else f for f, d in zip(faces, facing(P, faces, lambda f, c: N[list(f)].sum(0)))]
    else:                                                   # solids (and open shells with `out`): all one way, outwards
        mid = P.mean(0); ref = (lambda f, c: out(c)) if out else (lambda f, c: c - mid)
        if facing(P, faces, ref).sum() < 0: faces = [f[::-1] for f in faces]
    refs = {frozenset(f): out(P[list(f)].mean(0)) for f in faces} if out else None     # taken before the warp moves the shell
    if WARP: P = warp(P)
    P = (P @ Rn.T) * .01
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], faces); me.update()
    for an, c in (('col', col), ('col2', col2)):
        if c is None: continue
        c = np.broadcast_to(np.asarray(c, float), (len(P), 3)); at = me.color_attributes.new(an, 'FLOAT_COLOR', 'POINT')
        at.data.foreach_set('color', np.c_[c, np.ones(len(P))].astype(np.float32).ravel())
    if uvs:
        li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        for un, u in uvs.items(): me.uv_layers.new(name=un).data.foreach_set('uv', np.asarray(u, np.float32)[li].ravel())
    if smooth_: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if normals is not None:
        n = np.asarray(normals, float) @ Rn.T; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        me.normals_split_custom_set_from_vertices(n.tolist())
    me.materials.append(m); o = bpy.data.objects.new(name, me); COLL[coll].objects.link(o)
    if refs: HINT[o.name] = refs
    return o

def catmull(pts, n):
    P = [np.array(p, float) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; k = len(pts) - 1; out = []
    for i in range(n):
        x = i / (n - 1) * k; j = min(int(x), k - 1); t = x - j; a, b, c, d = P[j:j + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)

def loft(path, ry, rz, sides=24, mod=None, caps=True, side_hint=(0, 1, 0)):
    """tube with elliptic section along path; ry across, rz in the other direction. mod(i, a) scales the radius. returns verts, faces, (i, a) per vertex"""
    P = np.asarray(path, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    Vs, F, ids = [], [], []; prev = np.array(side_hint, float)
    for i in range(n):
        s = prev - T[i] * (prev @ T[i]); s /= np.linalg.norm(s); prev = s; u = np.cross(T[i], s)
        for j in range(sides):
            a = j / sides * math.tau; k = mod(i, a) if mod else 1
            Vs.append(P[i] + (s * math.cos(a) * ry[i] + u * math.sin(a) * rz[i]) * k); ids.append((i, a))
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides; F.append((a, b, b + sides, a + sides))
    if caps:
        F.append(tuple(range(sides))[::-1]); F.append(tuple((n - 1) * sides + j for j in range(sides)))
    return np.array(Vs), F, ids

# ------------------------------------------------------------------ the body under the feathers
#          x      z    radius  width
SPINE = [(-9.2, 5.6, 1.1, 1.5), (-6.4, 6.9, 2.7, 1.15), (-3.0, 8.8, 4.5, 1.05), (.2, 10.4, 5.35, 1.0), (2.3, 12.4, 5.15, .97), (3.0, 15.4, 3.75, .95),
         (3.3, 18.3, 2.6, .96), (3.5, 21.0, 2.1, .96), (4.0, 23.3, 2.32, .93), (5.3, 23.8, 1.95, .90), (6.5, 23.55, 1.12, .86)]
EYE_X, EYE_Z = 5.25, 24.05

def make_skin():
    bm = bmesh.new()
    def ball(c, r):
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*r, 1)))
    for i in range(len(SPINE) - 1):
        a, b = np.array(SPINE[i]), np.array(SPINE[i + 1]); k = int(np.hypot(*(b - a)[:2]) / .35) + 1
        for j in range(k + 1):
            x, z, r, w = a + (b - a) * j / k; ball((x, 0, z), (r, r * w, r))
    for sy in (-1, 1):
        ball((-.2, sy * 2.5, 6.4), (2.0, 1.5, 2.2))                # thighs
        ball((3.7, sy * .9, 11.6), (3.6, 3.4, 3.7))                # full breast: chest out
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .2
    s = o.modifiers.new('s', 'SMOOTH'); s.iterations = 14; s.factor = .6
    e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    e.calc_loop_triangles()
    Vs = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', Vs); Vs = Vs.reshape(-1, 3)
    faces = [tuple(p.vertices) for p in e.polygons]
    tris = np.array([t.vertices[:] for t in e.loop_triangles]); nor = np.array([v.normal[:] for v in e.vertices])
    return Vs, faces, tris, nor

SKIN_V, SKIN_F, SKIN_T, SKIN_N = make_skin()
BVH = BVHTree.FromPolygons(SKIN_V.tolist(), SKIN_F)
def onto(q):
    """nearest point of the skin with a smooth normal"""
    loc, n, fi, _ = BVH.find_nearest(q)
    ids = SKIN_F[fi]; w = [1 / ((V(SKIN_V[i]) - loc).length + .02) for i in ids]
    nn = V((0, 0, 0))
    for i, k in zip(ids, w): nn += V(SKIN_N[i]) * k
    return loc, nn.normalized()

GREEN, TEAL, VIOLET, PURPLE = lin(30, 122, 86), lin(22, 92, 112), lin(104, 46, 128), lin(128, 48, 108)
def region(p, n):
    """-> colour, second colour (seen at a slant), iridescent?, feather length, width, atlas column"""
    x, y, z = p; nz = noise.noise(V((x * .9, y * .9, z * .9))); zz = z + nz * .9
    head = smooth(21.4, 22.6, zz + max(0, x - 4.5) * .5)
    grey = lin(118, 128, 148)
    if z < 11.5: grey = mix(mix(lin(172, 174, 182), grey, smooth(7, 11.5, z)), grey, smooth(-2, -6, x))
    if x < -2: grey = mix(grey, lin(150, 158, 172), smooth(-2, -6, x) * smooth(6, 9, z) * .8)     # pale rump
    if x < -5: grey = mix(grey, lin(78, 86, 104), smooth(-5, -8, x))
    back = smooth(.35, .9, n[2]) * smooth(2, -1, x)
    grey = mix(grey, lin(100, 110, 130), back)
    grey = mix(grey, lin(94, 92, 116), smooth(10.5, 14.2, zz) * .75)
    headc = mix(lin(88, 100, 126), lin(66, 76, 100), smooth(23.4, 25.4, z))
    nk = smooth(13.2, 15.6, zz + (x - 3) * .12) * (1 - head)
    if nk > .5 + .35 * noise.noise(V((x * 3, y * 3, z * 3))):
        g = smooth(16.8, 18.6, zz)
        c = mix(mix(PURPLE, VIOLET, smooth(14.5, 17, zz)), GREEN, g); c2 = mix(mix(TEAL, GREEN, smooth(14.5, 17, zz)), VIOLET, g)
        if zz > 20.7: c = mix(c, headc, smooth(20.7, 22.4, zz)); c2 = mix(c2, headc, smooth(20.7, 22.4, zz))
        if zz < 14.8: c = mix(grey, c, .6); c2 = mix(grey, c2, .6)
        return c, c2, True, 1.55, .50, 2
    c = mix(grey, headc, head)
    if head > .5:
        near = smooth(2.3, 1.0, math.dist((x, z), (EYE_X, EYE_Z)))
        ln = max(.52, .85 - near * .3 - smooth(5.2, 7.2, x) * .3)
        return c, c, False, ln, ln * .46, 2 if ln > .5 else 0
    soft = smooth(-1, -4, x) * smooth(9, 6, z)
    ln = 1.9 + soft * .8 - smooth(12.5, 14.5, z) * .5
    return c, c, False, ln * 1.1, ln * (.44 - soft * .08), 0 if random.random() < .5 else 1

def poisson():
    a, b, c = SKIN_V[SKIN_T[:, 0]], SKIN_V[SKIN_T[:, 1]], SKIN_V[SKIN_T[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1); n = 150000
    idx = rng.choice(len(area), n, p=area / area.sum()); u, v = rng.random(n), rng.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    P = a[idx] + (b - a)[idx] * u[:, None] + (c - a)[idx] * v[:, None]
    z, x = P[:, 2], P[:, 0]
    rad = np.where(z > 22, np.where(x > 5.6, .12, .17), np.where(z > 14.2, .22, np.where(z > 12, .30, .37)))
    grid, keep, cell = {}, [], .45
    for p, r in zip(P.tolist(), rad.tolist()):
        k = (int(p[0] // cell), int(p[1] // cell), int(p[2] // cell)); ok = True
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for l in (-1, 0, 1):
                    for q in grid.get((k[0] + i, k[1] + j, k[2] + l), ()):
                        if (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2 < r * r: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok: grid.setdefault(k, []).append(p); keep.append(p)
    return keep

class Cards:
    def __init__(s): s.v, s.f, s.uv, s.uvw, s.c, s.c2, s.n = [], [], [], [], [], [], []
    def card(s, rows, col, col2, column, uvw=None):
        """rows: list of (left, mid, right, normal_l, normal_m, normal_r) from root to tip"""
        k0 = len(s.v); n = len(rows)
        for i, row in enumerate(rows):
            for j in range(3):
                s.v.append(row[j]); s.n.append(row[3 + j]); s.uv.append(((column + .02 + .48 * j) / 4, i / (n - 1)))
                s.c.append(col(i / (n - 1)) if callable(col) else col); s.c2.append(col2(i / (n - 1)) if callable(col2) else col2)
                if uvw: s.uvw.append(uvw[i][j])
        for i in range(n - 1):
            for j in range(2):
                a = k0 + i * 3 + j; s.f.append((a, a + 3, a + 4, a + 1))
    def obj(s, name, m, uvw=False, col=True):
        uvs = {'UVMap': s.uv}
        if uvw: uvs['wing'] = s.uvw
        return mk(name, 'feathers', s.v, s.f, m, col=s.c if col else None, col2=s.c2 if col else None, uvs=uvs, normals=s.n)

PROFILE = [.5, .85, 1.0, .85, .42]

def body_feathers(plain, neck):
    eyes = [onto(V((EYE_X, s * 2.4, EYE_Z)))[0] for s in (-1, 1)]
    cnt = 0
    for p in poisson():
        p, nrm = onto(V(p))
        if min((p - e).length for e in eyes) < .84: continue
        if p.x > 6.75 and 22.6 < p.z < 24.6: continue              # the beak starts here
        col, col2, irid, ln, wd, column = region(p, nrm)
        if p.z > 22: d = p - V((7.6, p.y * .25, 23.6))                  # head: away from the beak
        else:
            k = smooth(13.0, 17.0, p.z); d = V((-1, 0, -.55)).normalized() * (1 - k) + V((-.2, 0, -1)).normalized() * k
            d += V((0, -p.y * .02, 0))
        d = d - nrm * d.dot(nrm)
        if d.length < .08: d = V((0, 0, -1)) - nrm * (-nrm.z)
        d.normalize(); d.rotate(Matrix.Rotation(random.gauss(0, .09 if p.z > 14 else .16), 3, nrm))
        side = d.cross(nrm).normalized()
        ln *= random.uniform(.85, 1.18); wd *= random.uniform(.85, 1.15)
        lift = ln * (.07 if irid else .05 if p.z > 22 else .075) * random.uniform(.5, 1.6)
        if p.x < -2 and p.z < 9: lift *= 1.6
        if p.z > 23.5:
            bx, bz = 4.3, 25.55; ex, ez = 6.3, 24.75; k = min(1, max(0, ((p.x - bx) * (ex - bx) + (p.z - bz) * (ez - bz)) / ((ex - bx) ** 2 + (ez - bz) ** 2)))
            brow = smooth(.50, .12, math.hypot(p.x - bx - k * (ex - bx), p.z - bz - k * (ez - bz))) * smooth(.9, 1.4, abs(p.y))
            col = mix(col, lin(34, 38, 54), brow * .85); col2 = col; lift += brow * .22; wd *= 1 + brow * .2
        tone = random.gauss(1, .045) * (1 + .13 * noise.noise(p * .55)); col = tuple(c * tone for c in col); col2 = tuple(c * tone for c in col2)
        rows = []; layer = random.uniform(0, .05)
        for i, prof in enumerate(PROFILE):
            t = i / 4; mid = p + d * (t - .35) * ln; h = .015 + lift * t ** 1.3 + layer
            row, ns = [], []
            for j in (-1, 0, 1):
                q, qn = onto(mid + side * (j * prof * wd * .5))
                row.append(q + qn * (h - (.035 if j else 0))); ns.append((qn + side * j * .22 - d * .08).normalized())
            rows.append((*row, *ns))
        (neck if irid else plain).card(rows, col, col2, column); cnt += 1
    return cnt

def skin_object(m):
    col = [tuple(c * .92 for c in region(V(p), n)[0]) for p, n in zip(SKIN_V, SKIN_N)]
    mk('pigeon_skin', 'body', SKIN_V, SKIN_F, m, col=col)

# ------------------------------------------------------------------ wings and tail
TOP = [(3.4, 15.3), (.2, 15.4), (-3.6, 13.6), (-7.4, 10.8), (-11.4, 7.6), (-14.8, 5.2), (-17.4, 3.9)]
BOT = [(4.7, 12.6), (2.9, 8.7), (-.8, 6.8), (-5.0, 5.6), (-9.6, 4.7), (-14.0, 3.9), (-17.4, 3.5)]
NS, NT = 44, 16
def wing_grid(sg):
    top, bot = catmull(TOP, NS), catmull(BOT, NS); G = np.zeros((NS, NT, 3))
    for i in range(NS):
        s = i / (NS - 1)
        for j in range(NT):
            t = j / (NT - 1); x, z = top[i] + (bot[i] - top[i]) * t
            hit = BVH.ray_cast(V((x, sg * 30, z)), V((0, -sg, 0)))[0]
            over = .25 + .55 * math.sin(math.pi * min(t, .9)) ** .6 * smooth(0, .12, s)
            base = abs(hit.y) + over if hit else 0
            tail = 2.5 - 2.0 * smooth(.6, 1, s) + .35 * math.sin(math.pi * t)
            w = smooth(.55, .8, s)
            G[i, j] = (x, max(base * (1 - w) + tail * w, tail * w, 0 if hit else tail), z)
    y = G[:, :, 1].copy()
    y[0] *= .7; y[:, 0] -= .12                                   # front and top edge tuck into the body
    for _ in range(3):
        y[1:-1] = (y[:-2] + 2 * y[1:-1] + y[2:]) / 4; y[:, 1:-1] = (y[:, :-2] + 2 * y[:, 1:-1] + y[:, 2:]) / 4
    G[:, :, 1] = y * sg; return G

def wing(sg, cards, skin_m, back):
    G = wing_grid(sg)
    def S(s, t):
        s = min(1, max(0, s)) * (NS - 1); t = min(1.06, max(-.03, t)) * (NT - 1)
        i = min(int(s), NS - 2); j = max(0, min(int(t), NT - 2)); a, b = s - i, t - j
        return V((G[i, j] * (1 - a) * (1 - b) + G[i + 1, j] * a * (1 - b) + G[i, j + 1] * (1 - a) * b + G[i + 1, j + 1] * a * b).tolist())
    def N(s, t):
        n = (S(s + .02, t) - S(s - .02, t)).cross(S(s, t + .04) - S(s, t - .04)).normalized()
        return n * -sg                       # one sign per wing: the top edge curls over, where n.y says nothing
    Vs = [S(i / (NS - 1), j / (NT - 1)) for i in range(NS) for j in range(NT)]
    F = [(i * NT + j, i * NT + j + 1, (i + 1) * NT + j + 1, (i + 1) * NT + j) for i in range(NS - 1) for j in range(NT - 1)]
    def seam(cards):            # long back feathers that lie across the join of back and wing
        for layer in range(3):
            for i in range(44):
                s = .09 + (i + layer * .37) / 58 + random.uniform(-.006, .006)
                r, rn = onto(S(s, 0) + V((.5, -sg * .1, .7 - .35 * layer)))
                a = r + rn * (.16 + .08 * layer)
                t1 = random.uniform(.08, .2) + .07 * layer; bn = N(min(1, s + .09), t1)
                b = S(s + .09 + random.uniform(-.01, .02), t1) + bn * (.62 * max(0, 1 - s) + .14 + .06 * layer)
                rows = []
                for k in range(8):
                    q = k / 7; nn = rn.lerp(bn, q).normalized(); mid = a.lerp(b, q) + nn * (.3 * math.sin(math.pi * q))
                    side = (b - a).cross(nn).normalized(); w = 1.45 * PROFILE[min(4, int(q * 4 + .5))]
                    ns = [(nn + side * j * .22).normalized() for j in (-1, 0, 1)]
                    rows.append((*(mid + side * (j * w * .5) - nn * (.05 if j else 0) for j in (-1, 0, 1)), *ns))
                tone = random.gauss(1, .05); col = tuple(c * tone for c in mix(lin(112, 121, 140), lin(146, 154, 168), smooth(0, .5, s)))
                cards.card(rows, col, col, i % 2)
    mk('pigeon_wing_base', 'body', Vs, F, skin_m, out=lambda c, sg=sg: np.array((0, sg, 0)), uvs={'wing': [(i / (NS - 1), j / (NT - 1)) for i in range(NS) for j in range(NT)]})
    def feather(s0, t0, s1, t1, wd, off, lift, column, nrow=9, profile=None):
        rows, uvw = [], []
        a, b = S(s0, t0), S(s1, t1)
        across_t = (S((s0 + s1) / 2, (t0 + t1) / 2 + .05) - S((s0 + s1) / 2, (t0 + t1) / 2 - .05)).length / .1     # cm per unit of t
        for i in range(nrow):
            k = i / (nrow - 1); s, t = s0 + (s1 - s0) * k, t0 + (t1 - t0) * k
            prof = profile(k) if profile else float(np.interp(k, [0, .25, .5, .75, 1], PROFILE))
            dt = prof * wd * .5 / max(across_t, 1)
            row, ns, uu = [], [], []
            for j in (-1, 0, 1):
                tt = t + j * dt; n = N(s, t)
                row.append(S(s, tt) + n * (off + lift * k - (.04 if j else 0) - j * .03))
                side = (S(s, t + .05) - S(s, t - .05)).normalized()
                ns.append((n + side * j * .25).normalized()); uu.append((min(1, max(0, s)), min(1, max(0, tt))))
            rows.append((*row, *ns)); uvw.append(uu)
        tone = random.gauss(1, .05)
        cards.card(rows, (tone, tone, tone), (tone, tone, tone), column, uvw=uvw)
    # primaries: long, dark, cross over the tail
    for i in range(8):
        k = i / 7; feather(.46 + .04 * k, .92 - .50 * k, 1.04 - .20 * k, .62 - .15 * k + .25 * k * k, 1.35, .03 + .035 * i, .08, 3, 14)
    # secondaries, then the long ones on top (tertials)
    for i in range(9):
        k = i / 8; feather(.30 + .07 * k, 1.0 - .72 * k, .66 + .07 * math.sin(k * 2.6), .98 - .62 * k, 1.7, .20 + .022 * i, .08, 3, 12)
    for i in range(3):
        feather(.33 + .02 * i, .22 - .07 * i, .76 - .03 * i, .34 - .12 * i, 1.75, .40 + .03 * i, .08, 3, 12)
    # coverts: rows from the trailing ones (long, underneath) to the shoulder (small, on top)
    for row, (s0, ln, wd, off, n) in enumerate(((.31, .17, 1.15, .50, 11), (.25, .14, 1.15, .60, 10), (.19, .12, 1.05, .68, 10), (.135, .105, .95, .75, 10),
                                                (.085, .095, .85, .81, 10), (.04, .085, .80, .86, 10), (0, .08, .75, .90, 9), (-.02, .07, .7, .93, 8))):
        for j in range(n + 1):
            t = j / n + random.uniform(-.03, .03)
            s = s0 + .085 * t + random.uniform(-.012, .012) - .02
            feather(s, t * (1.0 if row < 5 else .9), s + ln, t * (1.02 if row < 5 else .93) + .04, wd * random.uniform(.9, 1.15), off - .42, .10 + random.uniform(0, .07), random.choice((0, 1)), 8)
    # top edge, so the wing rolls into the back
    for i in range(30):
        s = i / 40 + random.uniform(-.01, .01); feather(s, .015, s + .11, random.uniform(-.02, .05), .9, .62 * (1 - s), .1, random.choice((0, 1)), 7)
    for i in range(22):
        s = i / 36; feather(s, random.uniform(.93, 1.0), s + .09, random.uniform(.95, 1.02), .9, .2, .1, random.choice((0, 1)), 7)
    seam(back)

def tail(cards):
    for layer in range(2):
        n = 12 if layer == 0 else 7
        for i in range(n):
            k = i / (n - 1) * 2 - 1
            a = V((-7.2, k * 1.6, 7.0 - abs(k) * .5 + layer * .45))
            b = V((-17.2 + abs(k) * .7 + layer * 4.0, k * 2.5, 2.2 - abs(k) * .25 + layer * 2.0 + .02 * i))
            d = b - a; side = d.cross(UP).normalized(); up = side.cross(d).normalized()
            if up.z < 0: up = -up
            rows = []
            for r in range(14):
                t = r / 13; w = 1.75 * float(np.interp(t, [0, .2, .7, .9, 1], [.45, .85, 1.0, .9, .55]))
                mid = a + d * t + up * (.35 * math.sin(math.pi * t) + .008 * i)
                rows.append((*(mid + side * (j * w * .5) - up * (.08 if j else 0) for j in (-1, 0, 1)), *((up + side * j * .3).normalized() for j in (-1, 0, 1))))
            base = lin(92, 102, 122); tone = random.gauss(1, .06)
            def col(t, base=base, tone=tone, layer=layer):
                c = mix(base, lin(30, 32, 40), smooth(.68, .76, t) if not layer else 0)
                return tuple(x * tone for x in mix(c, lin(70, 74, 86), smooth(.93, .99, t) if not layer else 0))
            cards.card(rows, col, col, 3)

# ------------------------------------------------------------------ head: eyes, lids, beak
def eyes(M):
    for sg in (-1, 1):
        hit, n = onto(V((EYE_X, sg * 2.6, EYE_Z)))
        fwd = (n * .55 + V((.42, sg * .72, 0))).normalized()
        u = V((1, 0, 0)) - fwd * fwd.x; u.normalize(); w = fwd.cross(u); w = w if w.z > 0 else -w
        Rr = .76; c = hit - fwd * (Rr - .40)
        def sph(a, b, r):                     # a: across (towards the beak), b: up
            return c + (fwd * math.cos(a) * math.cos(b) + u * math.sin(a) * math.cos(b) + w * math.sin(b)) * r
        def grid(na, nb, fn):
            Vs = [fn(i / na, j / nb) for i in range(na + 1) for j in range(nb + 1)]
            F = [(i * (nb + 1) + j, (i + 1) * (nb + 1) + j, (i + 1) * (nb + 1) + j + 1, i * (nb + 1) + j + 1) for i in range(na) for j in range(nb)]
            return Vs, F
        # eyeball with the iris painted flat onto its front
        Vs, F, uv = [], [], []
        nr, na = 24, 48
        for i in range(nr + 1):
            th = i / nr * math.radians(115)
            for j in range(na):
                ph = j / na * math.tau
                p = c + (fwd * math.cos(th) + (u * math.cos(ph) + w * math.sin(ph)) * math.sin(th)) * Rr
                Vs.append(p); rr = math.sin(min(th, math.pi / 2)) / .80 if th < math.pi / 2 else 1.3
                uv.append((.5 + .5 * rr * math.cos(ph), .5 + .5 * rr * math.sin(ph)))
        for i in range(nr):
            for j in range(na):
                a, b = i * na + j, i * na + (j + 1) % na; F.append((a, a + na, b + na, b))
        mk('pigeon_eye', 'head', Vs, F, M['iris'], uvs={'UVMap': uv}, out=lambda p, c=c: p - np.array(c))
        # heavy upper lid: lower towards the beak, so he looks bored and cross at once
        edge = lambda a: .23 - .44 * a + .07 * a * a
        def upper(s, t):
            a = (s * 2 - 1) * 1.45; b0 = edge(a); b = b0 + (1.45 - b0) * t
            return sph(a, b, Rr * (1.075 + .06 * math.exp(-((t - .28) / .12) ** 2) - .02 * math.exp(-((t - .5) / .08) ** 2) - .11 * smooth(.7, 1, t) - .09 * smooth(.75, 1, abs(s * 2 - 1))))
        Vs, F = grid(40, 24, upper); mk('pigeon_lid_up', 'head', Vs, F, M['skin'], out=lambda p, c=c: p - np.array(c), col=[mix(lin(128, 122, 136), lin(78, 86, 108), smooth(.35, .8, (i % 25) / 24)) for i in range(len(Vs))])
        low = lambda a: -.60 - .05 * a + .12 * a * a
        def lower(s, t):
            a = (s * 2 - 1) * 1.4; b0 = low(a); b = b0 - (b0 + 1.35) * t
            return sph(a, b, Rr * (1.07 - .12 * smooth(.6, 1, t) - .08 * smooth(.75, 1, abs(s * 2 - 1))))
        Vs, F = grid(32, 12, lower); mk('pigeon_lid_low', 'head', Vs, F, M['skin'], out=lambda p, c=c: p - np.array(c), col=lin(150, 130, 138))
        for fn, a1, rad, col in ((edge, 1.42, .065, lin(52, 40, 48)), (low, 1.35, .045, lin(140, 104, 108))):
            path = [sph(a, fn(a), Rr * 1.07) for a in np.linspace(-a1, a1, 30)]
            r = [rad * (1 - .6 * abs(k) ** 4) for k in np.linspace(-1, 1, 30)]
            Vs, F, _ = loft(path, r, r, 10, side_hint=tuple(fwd)); mk('pigeon_lid_edge', 'head', Vs, F, M['skin'], col=col)
        # bare skin ring round the eye
        path = [c + fwd * (.34 - .03 * math.cos(2 * t)) + (u * math.cos(t) * .80 + w * math.sin(t) * .72) for t in np.linspace(0, math.tau, 61)]
        r = [.055 + .006 * math.sin(i * 2.1) for i in range(61)]
        Vs, F, _ = loft(path, r, r, 10, caps=False, side_hint=tuple(fwd)); mk('pigeon_eyering', 'head', Vs, F, M['skin'], col=lin(112, 108, 124))

def beak(M):
    def part(name, pts, ry, rz, col, m, mod=None, sides=28):
        n = 30; path = catmull([(x, 0, z) for x, z in pts], n)
        a = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(ry)), ry); b = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rz)), rz)
        Vs, F, ids = loft(path, a, b, sides, mod)
        mk(name, 'head', Vs, F, m, col=[col(i / (n - 1), t) for i, t in ids])
    horn = lambda s, a: mix(mix(lin(58, 52, 58), lin(30, 29, 34), smooth(.15, .6, s)), lin(92, 82, 76), smooth(.86, 1, s))
    part('pigeon_beak_up', [(6.0, 23.75), (7.3, 23.82), (8.5, 23.55), (9.2, 23.12), (9.36, 22.82)], [.72, .50, .31, .17, .03], [.60, .42, .29, .17, .03], horn, M['beak'])
    part('pigeon_beak_low', [(5.9, 23.15), (7.3, 23.14), (8.4, 23.04), (8.95, 22.96)], [.62, .38, .20, .03], [.34, .24, .14, .03], lambda s, a: lin(52, 44, 50), M['beak'])
    for sg in (-1, 1):                                      # mouth line: the corner pulled down
        corner = [tuple(q + n * .12) for q, n in (onto(V((5.0, sg * 2.2, 22.75))), onto(V((5.8, sg * 1.6, 23.2))))]
        path = catmull([*corner, (6.9, sg * .56, 23.40), (8.1, sg * .31, 23.27), (9.0, sg * .13, 22.99)], 30)
        r = np.interp(np.linspace(0, 1, 30), [0, .2, .9, 1], [.03, .065, .045, .015])
        Vs, F, _ = loft(path, r, r, 8); mk('pigeon_mouth', 'head', Vs, F, M['beak'], col=lin(22, 14, 18))
        # the pale cere: two soft swellings over the nostrils
        def lumpy(i, a, sg=sg): return 1 + .10 * noise.noise(V((i * .33, a * 2.3 + sg * 4, 0)))
        path = catmull([(6.3, sg * .42, 24.28), (7.0, sg * .30, 24.30), (7.75, sg * .15, 24.04)], 24)
        r = [.50 * math.sin(math.pi * (.06 + .9 * i / 23)) ** .6 * (1 - .35 * i / 23) for i in range(24)]
        Vs, F, ids = loft(path, r, [x * .72 for x in r], 24, lumpy)
        mk('pigeon_cere', 'head', Vs, F, M['cere'], col=[mix(lin(214, 204, 204), lin(170, 148, 152), smooth(.35, -.6, math.sin(a))) for i, a in ids])
        path = catmull([(6.75, sg * .59, 23.93), (7.35, sg * .43, 23.90), (7.85, sg * .29, 23.79)], 12)
        r = np.interp(np.linspace(0, 1, 12), [0, .5, 1], [.02, .055, .012])
        Vs, F, _ = loft(path, r, r, 8); mk('pigeon_nostril', 'head', Vs, F, M['beak'], col=lin(16, 10, 14))

# ------------------------------------------------------------------ feet
def feet(M):
    pink, dark = lin(194, 94, 106), lin(126, 58, 76)
    def scaly(name, ctrl, radii, seg, sides=36, scute=.30):
        path = catmull(ctrl, seg); r = np.interp(np.linspace(0, 1, seg), np.linspace(0, 1, len(radii)), radii)
        length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        info = {}
        def mod(i, a):
            top = math.sin(a)                          # which side is up depends on the loft; scutes wrap the front half anyway
            wob = noise.noise(V((length[i] * 2.0, a * 1.7, 3.1))) * .35
            ring = (length[i] / scute + wob) % 1; big = 1 - ring ** 6 - (1 - ring) ** 10
            cell = noise.voronoi(V((length[i] * 6.2, math.cos(a) * r[i] * 6.2, math.sin(a) * r[i] * 6.2)))[0]; small = min(1, (cell[1] - cell[0]) * 2.4)
            k = smooth(-.15, .45, top)
            h = big * k + small * (1 - k)
            info[i, a] = h
            pad = 1 + .10 * max(0, math.sin(length[i] * 5.2)) * (1 - k)
            return (1 + .11 * (h - .7)) * pad
        Vs, F, ids = loft(path, r, r, sides, mod, side_hint=(0, 1, .02))
        col = [mix(dark, pink, min(1, max(0, info[i, a] * 1.15 + .25 * noise.noise(V(tuple(Vs[n] * 3)))))) for n, (i, a) in enumerate(ids)]
        Vs[:, 2] = np.maximum(Vs[:, 2], 0)
        mk(name, 'feet', Vs, F, M['leg'], col=col)
        return path, r
    for sg, x0, y0 in ((1, -.1, 2.75), (-1, -.9, 2.6)):               # the near (left) foot a step forward
        y = sg * y0; ank = np.array((x0, y, 1.05))
        scaly('pigeon_leg', [(x0 - .9, sg * 2.3, 6.2), (x0 - .45, sg * 2.45, 3.6), (x0 - .1, y, 2.0), ank - (0, 0, .25)], [.78, .50, .42, .50], 90)
        for ang, ln, rad in ((-44, 2.7, .37), (-1, 3.5, .41), (40, 2.9, .37), (184, 1.9, .39)):
            a = math.radians(ang) * -sg + sg * math.radians(6)
            d = np.array((math.cos(a), math.sin(a), 0))
            ctrl = [ank + (0, 0, -.18), ank + d * ln * .30 + (0, 0, -.42), ank + d * ln * .65, ank + d * ln]
            ctrl[2][2] = .38; ctrl[3][2] = .30
            path, r = scaly('pigeon_toe', ctrl, [rad * 1.15, rad, rad * .86, rad * .68], 80)
            e = path[-1]; t = d
            claw = catmull([e - t * .12 + (0, 0, .03), e + t * .38 + (0, 0, .09), e + t * .72 + (0, 0, -.08), e + t * .88 + (0, 0, -e[2] + .02)], 18)
            cr = np.interp(np.linspace(0, 1, 18), [0, .4, 1], [rad * .50, rad * .34, .015])
            Vs, F, ids = loft(claw, cr * .8, cr, 14); Vs[:, 2] = np.maximum(Vs[:, 2], 0)
            mk('pigeon_claw', 'feet', Vs, F, M['claw'], col=[mix(lin(86, 62, 58), lin(34, 27, 28), i / 17) for i, a in ids])

# ------------------------------------------------------------------ the chain and the custard tart
def tart(centre, ex, ey, face, k):
    """the surface of the tart on its plate (nata.blend, read only): custard, flaky cup and rim. Its up becomes `face`,
    the cup below the rim is pressed flatter, meshes are thinned and textures brought to 1024"""
    keep = {'nata_cup': .06, 'nata_base': 1, 'nata_custard': .07, **{f'nata_rim_{i}': .22 for i in range(5)}, **{f'nata_tuft_{i}': 1 for i in range(34)}}
    with bpy.data.libraries.load(str(D / 'nata.blend'), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in keep]
    assert len(dst.objects) == len(keep), sorted(set(keep) - {o.name for o in dst.objects})
    for o in dst.objects:
        COLL['chain'].objects.link(o)
        if keep[o.name] < 1:
            m = o.modifiers.new('d', 'DECIMATE'); m.ratio = keep[o.name]
    dg = bpy.context.evaluated_depsgraph_get()
    done = [(o, bpy.data.meshes.new_from_object(o.evaluated_get(dg))) for o in dst.objects]
    for o, me in done:
        name = o.name; o.modifiers.clear(); o.data = me; o.name = 'pigeon_medal_' + name[5:]
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) * 100
        h = co[:, 2] - 3.05
        if name == 'nata_custard': co[:, :2] *= .87; h -= .20
        if name.startswith(('nata_rim', 'nata_tuft')):
            r = np.hypot(co[:, 0], co[:, 1]); co[:, :2] *= (np.maximum(3.02 + (r - 3.34) * 1.9, 2.9) / r)[:, None]; h = h * 1.25 + .08
        h = np.where(h < -.55, -.55 + (h + .55) * .6, h)
        Q = centre + (np.outer(co[:, 0], ex) + np.outer(co[:, 1], ey) + np.outer(h, face)) * k
        me.vertices.foreach_set('co', (Q * .01).astype(np.float32).ravel()); me.update()
        axis = lambda p, c=centre, f=face: (p - c) - f * ((p - c) @ f)
        hint = (lambda p, f=face: f) if name == 'nata_custard' else (lambda p, f=face: -f) if name == 'nata_base' else axis if name == 'nata_cup' else None
        if hint: HINT[o.name] = {frozenset(f): hint(Q[list(f)].mean(0)) for f in (tuple(p.vertices) for p in me.polygons)}
        F = [tuple(p.vertices) for p in me.polygons]; mid = Q.mean(0)
        if facing(Q, F, (lambda f, c: hint(c)) if hint else (lambda f, c: c - mid)).sum() < 0: me.flip_normals()
    for n in bpy.data.materials['nata_custard'].node_tree.nodes:      # grazing sun on the full bumps reads as a biscuit
        if n.type == 'BUMP': n.inputs['Strength'].default_value *= .4
    for im in bpy.data.images:
        if im.name.startswith(('custard', 'pastry')):
            w, h_ = im.size; f = min(1, (2048 if w > 2 * h_ else 1024) / w); im.scale(int(w * f), int(h_ * f)); im.pack()

def chain(M):
    trees = []
    dg = bpy.context.evaluated_depsgraph_get(); inv = np.array(R.transposed())
    for o in [*COLL['feathers'].objects, *COLL['body'].objects]:
        me = o.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3) @ inv.T * 100
        trees.append(BVHTree.FromPolygons(co.tolist(), [tuple(p.vertices) for p in me.polygons]))
    def reach(origin, d):
        """distance along d of the outermost surface, looking inwards from far away"""
        best = 0
        for t in trees:
            h = t.ray_cast(origin + d * 20, -d, 20)[0]
            if h is not None: best = max(best, (h - origin).dot(d))
        return best
    TH0 = math.radians(30)
    n = 144
    th = np.array([i / n * math.tau for i in range(n)])
    low = ((1 + np.cos(th - TH0)) / 2) ** 2.2
    zs = 19.3 - 1.4 * (1 - np.cos(th - TH0)) * 0 - 6.0 * low - .9 * ((1 + np.cos(th - TH0)) / 2) ** .7
    pts = []
    for t, z in zip(th, zs):
        o = V((3.2, 0, z)); d = V((math.cos(t), math.sin(t), 0))
        pts.append((o, d, max(reach(o + V((0, 0, dz)), d) for dz in (-.45, 0, .45))))
    r = np.array([p[2] for p in pts])
    r = np.max([np.roll(r, k) for k in range(-2, 3)], axis=0)
    for _ in range(5): r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
    path = np.array([np.array(o + d * (rr + .36)) for (o, d, _), rr in zip(pts, r)])
    path = np.vstack([path, path[:1]])
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1); L = np.r_[0, np.cumsum(seg)]
    total = L[-1]; LL, LW, WR = 1.62, 1.22, .235
    count = int(round(total / (LL - 2 * WR - .06) / 2)) * 2; pitch = total / count
    at = lambda l: np.array([np.interp(l % total, L, path[:, k]) for k in range(3)])
    def torus(c, t, side, up, half_l, half_w, wr, name, ns=44, nw=14):
        Vs, F = [], []
        hs = half_l - half_w
        for i in range(ns):
            a = i / ns * math.tau; ca, sa = math.cos(a), math.sin(a)
            centre = c + t * (half_w * ca + math.copysign(hs, ca) * min(1, abs(ca) * 4)) + side * (half_w * sa)
            out = (t * ca + side * sa)
            for j in range(nw):
                b = j / nw * math.tau; Vs.append(centre + out * (wr * math.cos(b)) + up * (wr * math.sin(b) * .86))
        for i in range(ns):
            for j in range(nw):
                a, b = i * nw + j, ((i + 1) % ns) * nw + j; a2, b2 = i * nw + (j + 1) % nw, ((i + 1) % ns) * nw + (j + 1) % nw; F.append((a, b, b2, a2))
        mk(name, 'chain', Vs, F, M['gold'], col=lin(255, 196, 82))
    for i in range(count):
        l = (i + .5) * pitch; p = V(at(l).tolist()); t = (V(at(l + .5).tolist()) - V(at(l - .5).tolist())).normalized()
        outw = p - V((3.2, 0, p.z)); outw = (outw - t * outw.dot(t)).normalized(); side = t.cross(outw).normalized()
        q = Matrix.Rotation(math.radians(33 if i % 2 else -48), 3, t)
        torus(p + outw * (.06 if i % 2 else .14), t, q @ side, q @ outw, LL / 2, LW / 2, WR, 'pigeon_link')
    # --- medal: hangs from the lowest link
    k = int(np.argmin(path[:-1, 2])); bottom = V(path[k].tolist())
    d = V((math.cos(TH0), math.sin(TH0), 0))
    RM = 2.6
    zc = bottom.z - RM - .70
    depth = max(reach(V((3.2, 0, zc + dz)), d) for dz in (-1.6, -.8, 0, .8, 1.6))
    depth_top = reach(V((3.2, 0, zc + RM)), d)
    centre = V((3.2, 0, zc)) + d * (max(depth, depth_top - .3) + 1.05)
    face = (d + V((0, .10, .30))).normalized()
    ex = UP.cross(face).normalized(); ey = face.cross(ex)
    P = lambda x, y, z: centre + ex * x + ey * y + face * z
    tart(np.array(centre), np.array(ex), np.array(ey), np.array(face), RM / 3.72)
    # a gold ring behind the pastry rim, and the bail
    ring = [P(RM * .90 * math.cos(a), RM * .90 * math.sin(a), -.42) for a in np.linspace(0, math.tau, 64)]
    Vs, F, _ = loft(ring, [.2] * 64, [.2] * 64, 12, caps=False, side_hint=tuple(face)); mk('pigeon_tart_bezel', 'chain', Vs, F, M['gold'], col=lin(255, 196, 82))
    top = P(0, RM * .97, -.05)
    bail = (bottom - top); bl = bail.length; bd = bail.normalized()
    s = bd.cross(face).normalized(); up = s.cross(bd).normalized()
    torus(top + bd * (bl * .5 - .05), bd, s, up, bl * .5 + .28, .48, .17, 'pigeon_bail')
    torus(top + bd * .05, face, ex, ey, .46, .46, .17, 'pigeon_bail_ring')

# ------------------------------------------------------------------ build
atlas = feather_atlas(); wingim = wing_paint()
M = dict(
    skin=mat('skin', rough=.62, bump=(900, .25, .0006)),
    feather=mat('feather', rough=.50, mul=atlas, alpha=True, sheen=.25, spec=.38),
    neck=mat('neck', rough=.30, metal=.72, mul=atlas, alpha=True, irid=True, coat=.15),
    wing=mat('wing_feather', rough=.50, tex=wingim, tex_uv='wing', mul=atlas, alpha=True, sheen=.2, spec=.38),
    wingbase=mat('wing_base', rough=.6, attr=False, tex=wingim, tex_uv='wing'),
    iris=mat('eye', rough=.035, attr=False, tex=iris_tex(), coat=1.0, spec=.6),
    beak=mat('beak', rough=.33, bump=(700, .35, .0005)),
    cere=mat('cere', rough=.66, bump=(650, .9, .0008)),
    leg=mat('leg', rough=.40, bump=(1100, .35, .0004), coat=.12),
    claw=mat('claw', rough=.25),
    gold=mat('gold', rough=.20, metal=1.0, bump=(500, .06, .0005)),
)
skin_object(M['skin'])
plain, neck = Cards(), Cards()
count = body_feathers(plain, neck)
for sg, side in ((-1, 'right'), (1, 'left')):
    w = Cards(); wing(sg, w, M['wingbase'], plain)
    w.obj(f'pigeon_wing_{side}', M['wing'], uvw=True)
plain.obj('pigeon_body_feathers', M['feather']); neck.obj('pigeon_neck_feathers', M['neck'])
tc = Cards(); tail(tc); tc.obj('pigeon_tail', M['feather'])
eyes(M); beak(M); feet(M); WARP = False; chain(M)

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in ROOTC.all_objects)
lo = min((o.matrix_world @ v.co).z for o in ROOTC.all_objects for v in o.data.vertices)
hi = max((o.matrix_world @ v.co).z for o in ROOTC.all_objects for v in o.data.vertices)
print(f'PIGEON body feathers {count}, objects {len(ROOTC.all_objects)}, triangles {tris}, z {lo:.4f}..{hi:.4f} m')
for o in ROOTC.all_objects:          # every mesh faces outwards, or it renders black
    me = o.data; P = np.array([v.co[:] for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]
    if me.has_custom_normals:
        cn = np.array([c.vector[:] for c in me.corner_normals]); li = [p.loop_start for p in me.polygons]
        share = np.mean([cn[a:a + len(f)].sum(0) @ np.array(p.normal) > 0 for a, f, p in zip(li, F, me.polygons)])
        assert share > .99, (o.name, share)
    else:
        hint = HINT.get(o.name); mid = P.mean(0)
        assert facing(P, F, (lambda f, c: hint[frozenset(f)]) if hint else (lambda f, c: c - mid)).sum() > 0, o.name
assert abs(lo) < .002 and .2 < hi < .4 and all(i.packed_file for i in bpy.data.images)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.transparent_max_bounces = 48
bpy.ops.wm.save_as_mainfile(filepath=str(D / 'pigeon.blend'), compress=True)

# ------------------------------------------------------------------ test picture: the page's evening light
if A.shot:
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; N, L = nt.nodes, nt.links
    tc_ = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc_.outputs['Generated'], sep.inputs[0])
    def ramp(stops, lo_, hi_):
        mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = lo_; mr.inputs[2].default_value = hi_; L.new(sep.outputs['Z'], mr.inputs[0])
        r = N.new('ShaderNodeValToRGB'); L.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
        e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, c in stops[1:-1]: e.new(p).color = (*c, 1)
        return r.outputs[0]
    fill = ramp([(0, lin(110, 92, 84)), (.45, lin(150, 130, 135)), (.6, lin(130, 158, 208)), (1, lin(90, 122, 196))], -1, 1)
    back = ramp([(0, lin(30, 30, 38)), (1, lin(36, 42, 60))], -.1, .14)
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(fill, mx.inputs[6]); L.new(back, mx.inputs[7])
    bg = N['Background']; L.new(mx.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
    def sun(name, d, col, e, ang):
        l = bpy.data.lights.new(name, 'SUN'); l.color = col; l.energy = e; l.angle = math.radians(ang)
        o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.rotation_euler = V(d).normalized().to_track_quat('Z', 'Y').to_euler()
    a = math.radians(55)                                   # the camera: 35 degrees from his pure left side towards his front
    cdir = V((math.cos(a), math.sin(a), 0)); left = V((math.sin(a), -math.cos(a), 0))
    sun('sun', left * .80 + cdir * .60 + V((0, 0, .36)), (1.0, .62, .33), 5.0, 6)
    sun('rim', -left * .5 - cdir * .8 + V((0, 0, .45)), (.55, .70, 1.0), 2.0, 10)
    slab = bmesh.new(); bmesh.ops.create_cube(slab, size=1, matrix=Matrix.Translation((-.008, 0, -.015)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z') @ Matrix.Diagonal((.29, .23, .03, 1)))
    me = bpy.data.meshes.new('slab'); slab.to_mesh(me); slab.free(); me.materials.append(mat('slab', rough=.75, attr=False, col=lin(128, 116, 104), bump=(260, .5, .001)))
    sc.collection.objects.link(bpy.data.objects.new('slab', me))
    cam = bpy.data.cameras.new('c'); cam.lens = 135; o = bpy.data.objects.new('c', cam); sc.collection.objects.link(o); sc.camera = o
    target = V((-.030, 0, .130)); o.location = target + cdir * 1.42; o.location.z = .058; o.rotation_euler = (o.location - target).to_track_quat('Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = int(A.res * .80), A.res
    sc.cycles.samples = A.samples; sc.cycles.use_denoising = True
    pr = bpy.context.preferences.addons['cycles'].preferences
    try:
        pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', True) for d in pr.devices]; sc.cycles.device = 'GPU'
    except Exception as ex: print('no GPU', ex)
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    if A.crop:
        sc.render.use_border = sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = A.crop
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    sc.render.filepath = str(D / 'shots' / f'pigeon-{A.shot}.jpg')
    bpy.ops.render.render(write_still=True)
