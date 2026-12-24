# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared helpers of the small street things: mesh builder, materials, paving height. Copied from parts/signs/build.py (that part is not touched).
Meshes are modelled facing local -Y (reader's right is +X). Vertex colour `wear` multiplies the base colour."""
import math, pathlib, random
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Matrix, Vector, noise
D = pathlib.Path(__file__).resolve().parent; TEX = D / 'tex'; Z0 = .12          # layout.json: pavement and square level
T = Matrix.Translation
def turn(axis): return lambda d: Matrix.Rotation(math.radians(d), 4, axis)
Rx, Ry, Rz = turn('X'), turn('Y'), turn('Z')
MATS, KEYS, SIZE = {}, [], {}
top = None

# ---------- materials
def material(name, base, orm=None, nrm=None, emit=0, wear=True, rough=.5, blend=False, glow=None, cut=False):
    m = bpy.data.materials.new('street_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; m.use_backface_culling = blend
    def img(f, cs):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(TEX / f'{f}.webp'), check_existing=True); n.image.colorspace_settings.name = cs; return n
    if isinstance(base, str):
        c = img(base, 'sRGB'); out = c.outputs[0]
        if wear:
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'wear'
            col = [s for s in mx.inputs if s.type == 'RGBA']; nt.links.new(out, col[0]); nt.links.new(at.outputs[0], col[1]); out = [s for s in mx.outputs if s.type == 'RGBA'][0]
        nt.links.new(out, b.inputs['Base Color'])
        if emit: nt.links.new((img(glow, 'sRGB') if glow else c).outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
        if blend: nt.links.new(c.outputs[1], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
        if cut: g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; nt.links.new(c.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Alpha'])      # exported as alphaMode MASK
    else: b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Roughness'].default_value = rough
    if orm:
        s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(img(orm, 'Non-Color').outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
    if nrm: n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'UVMap'; nt.links.new(img(nrm, 'Non-Color').outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    return m
def start():
    """Empty file, the part's collection and the paint materials"""
    global top
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(1755); bpy.context.preferences.filepaths.save_version = 0
    top = bpy.data.collections.new('street'); bpy.context.scene.collection.children.link(top); MATS.clear(); KEYS.clear()
    P = dict(orm='paint_orm', nrm='paint_n')
    MATS.update({'light': material('paint_light', 'p_light', **P), 'green': material('paint_green', 'p_green', 'gloss_orm', 'paint_n'), 'dark': material('paint_dark', 'p_dark', **P),
                 'alu': material('aluminium', 'alu', 'alu_orm'), 'black': material('rubber', (.012, .012, .013), rough=.62)})
    KEYS.extend(MATS)

def atlas(cell, mat, u, v):
    """cell: atlas pixels (x0, y0, x1, y1), y down; u, v: 0..1 from the lower left"""
    W, H = SIZE.get(mat, (1024, 512)); x0, y0, x1, y1 = cell; return ((x0 + (x1 - x0) * u) / W, 1 - (y1 + (y0 - y1) * v) / H)
def flood(seeds):
    todo = [f for f in seeds if f.is_valid]; seen = set(todo)
    while todo:
        for e in todo.pop().edges:
            for g in e.link_faces:
                if g not in seen: seen.add(g); todo.append(g)
    return seen


# ---------- mesh builder
class B:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def v(s, *p): return s.bm.verts.new(p)
    def done(s, faces, mat, M=Matrix(), uv=True):
        """Material, smooth shading, box-projected paint UVs (1 x 2 m tile), then the transform"""
        faces = list(faces); o = (random.random(), random.random())
        for f in faces:
            f.material_index = KEYS.index(mat); f.smooth = True
            if uv:
                f.normal_update(); n = [abs(v) for v in f.normal]; a, b = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
                for l in f.loops: l[s.uv].uv = (l.vert.co[a] + o[0], l.vert.co[b] / 2 + o[1])
        for v in {v for f in faces for v in f.verts}: v.co = M @ v.co
        return faces
    def box(s, c, size, mat, bev=.003, M=Matrix()):
        vs = bmesh.ops.create_cube(s.bm, size=1, matrix=T(c) @ Matrix.Diagonal((*size, 1)))['verts']; fs = {f for v in vs for f in v.link_faces}
        if bev: rim = bmesh.ops.bevel(s.bm, geom=list({e for f in fs for e in f.edges}), offset=min(bev, min(size) * .45), segments=1, affect='EDGES', profile=.5, clamp_overlap=True)['faces']; fs = flood(rim)
        s.done(fs, mat, M)
    def sweep(s, path, radii, mat, seg=20, M=Matrix(), cuts=()):
        """Round capped tube through points. Seam at local +Y (the back). cuts: ring numbers where the mesh is split, so that lightmap islands stay short"""
        P3 = [Vector(p) for p in path]; n = len(P3); rings = []; up = None; L = 0; o = random.random(); fs = []; R = max(radii)
        for i, p in enumerate(P3):
            a = next((P3[j] for j in range(i - 1, -1, -1) if (P3[j] - p).length > 1e-6), None); b = next((P3[j] for j in range(i + 1, n) if (P3[j] - p).length > 1e-6), None)
            t = ((p - a).normalized() if a else Vector()) + ((b - p).normalized() if b else Vector()); t.normalize()
            if up is None: up = Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((0, 0, 1))
            up = (up - t * up.dot(t)).normalized(); sd = t.cross(up); L += (p - P3[i - 1]).length + abs(radii[i] - radii[i - 1]) if i else 0
            for _ in range(2 if i in cuts else 1): rings.append(([s.v(*(p + (up * math.cos(2 * math.pi * k / seg) + sd * math.sin(2 * math.pi * k / seg)) * radii[i])) for k in range(seg)], L))
        for (a, la), (b, lb) in zip(rings, rings[1:]):
            if la == lb: continue
            for k in range(seg):
                f = s.bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])); fs.append(f)
                for l, (u, v) in zip(f.loops, ((k, la), (k + 1, la), (k + 1, lb), (k, lb))): l[s.uv].uv = (u / seg * 2 * math.pi * R + o, v / 2 + o)
        s.done(fs + [s.bm.faces.new(rings[0][0][::-1]), s.bm.faces.new(rings[-1][0])], mat, M, uv=False)
    def lathe(s, prof, mat, seg=20, M=Matrix(), sx=1.0, cell=None):
        """Profile of (radius, z), rising z faces outwards; zero radius closes it. cell: planar atlas mapping seen from +Z"""
        rings = [[s.v(0, 0, z)] if r < 1e-6 else [s.v(r * math.cos(2 * math.pi * k / seg) * sx, r * math.sin(2 * math.pi * k / seg), z) for k in range(seg)] for r, z in prof]; fs = []; L = 0; o = random.random(); R = max(r for r, _ in prof)
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            l2 = L + math.dist(prof[i], prof[i + 1])
            for k in range(seg):
                u = []
                for t in ((a[k % len(a)], k, L), (a[(k + 1) % len(a)], k + 1, L), (b[(k + 1) % len(b)], k + 1, l2), (b[k % len(b)], k, l2)):
                    if t[0] not in [w[0] for w in u]: u.append(t)
                f = s.bm.faces.new([t[0] for t in u]); fs.append(f)
                for l, (v, uu, vv) in zip(f.loops, u): l[s.uv].uv = atlas(cell, mat, v.co.x / R / 2 + .5, v.co.y / R / 2 + .5) if cell else (uu / seg * 2 * math.pi * R + o, vv / 2 + o)
            L = l2
        s.done(fs, mat, M, uv=False)
    def quad(s, p, ux, uy, mat, cell=(0, 0, 1, 1), M=Matrix()):
        """One printed face: p lower left, ux to the reader's right, uy up"""
        p, ux, uy = Vector(p), Vector(ux), Vector(uy); f = s.bm.faces.new([s.v(*v) for v in (p, p + ux, p + ux + uy, p + uy)])
        for l, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[s.uv].uv = atlas(cell, mat, u, v)
        s.done([f], mat, M, uv=False)
    def prism(s, pts, y0, y1, mat, bev=.002, M=Matrix(), front=None, cell=None, lip=0):
        """Outline (x, z), counter-clockwise seen from -Y, from front y0 to back y1. lip: folded edge of that width with an open tray behind"""
        a = [s.v(x, y0, z) for x, z in pts]; b = [s.v(x, y1, z) for x, z in pts]; n = len(pts); fr = s.bm.faces.new(a); bk = s.bm.faces.new(b[::-1])
        fs = [fr, bk] + [s.bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n])) for k in range(n)]
        if lip:
            for th, dp in ((lip, 0), (.0005, -(y1 - y0 - .003))): fs += bmesh.ops.inset_region(s.bm, faces=[bk], thickness=th, depth=dp)['faces']
        s.done(fs, mat)
        if front:
            xs, zs = [p[0] for p in pts], [p[1] for p in pts]; fr.material_index = KEYS.index(front)
            for l in fr.loops: l[s.uv].uv = atlas(cell, front, (l.vert.co.x - min(xs)) / (max(xs) - min(xs)), (l.vert.co.z - min(zs)) / (max(zs) - min(zs)))
        if bev: fs = flood(bmesh.ops.bevel(s.bm, geom=list(fr.edges) + ([] if lip else list(bk.edges)), offset=bev, segments=1, affect='EDGES', profile=.5, material=KEYS.index(mat))['faces'])
        for f in fs: f.smooth = True
        for v in {v for f in fs for v in f.verts}: v.co = M @ v.co
    def bolt(s, p, d, r=.008, mat='alu', M=Matrix()):
        s.lathe([(r * 1.7, 0), (r * 1.7, .002), (r, .002), (r, r * .9), (r * .8, r * 1.1), (0, r * 1.1)], mat, 6, M @ T(p) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    def object(s, name, M=Matrix(), lightmap=True, dirt=.5, ground=0.0):
        """lightmap: big static mesh, transform applied and second UV layer. Without it the mesh is shared by copies"""
        left = set(s.bm.faces)                                                    # closed shells must face outwards
        while left:
            sh = flood([next(iter(left))]); left -= sh
            if all(len(e.link_faces) == 2 for f in sh for e in f.edges) and sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in sh if f.normal_update() is None) < 0: bmesh.ops.reverse_faces(s.bm, faces=list(sh))
        me = bpy.data.meshes.new('street_' + name); s.bm.to_mesh(me); s.bm.free(); ids = [p.material_index for p in me.polygons]; used = sorted(set(ids))
        for k in used: me.materials.append(MATS[KEYS[k]])
        me.polygons.foreach_set('material_index', [used.index(i) for i in ids])
        w = me.color_attributes.new('wear', 'FLOAT_COLOR', 'POINT'); off = Vector((random.random() * 50, 3, 7))
        for v in me.vertices:
            h = max(v.co.z - ground, 0); d = min(1, dirt * (1 + .5 * noise.noise(v.co * 6 + off)) * (math.exp(-h / .10) + .30 * math.exp(-h / .45))); k = 1 - .05 * (1 + noise.noise(v.co * 1.7 + off))
            w.data[v.index].color = (k * (1 - .42 * d), k * (1 - .50 * d), k * (1 - .60 * d), 1)
        ob = bpy.data.objects.new('street_' + name, me); top.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        me.set_sharp_from_angle(angle=math.radians(52)); mod = ob.modifiers.new('n', 'WEIGHTED_NORMAL'); mod.keep_sharp = True; mod.weight = 60; bpy.ops.object.modifier_apply(modifier='n')
        if lightmap:
            me.uv_layers.new(name='lightmap'); me.uv_layers.active = me.uv_layers['lightmap']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
            me.transform(M)
        ob.select_set(False); return ob
def copy(ob, name, M):
    o = bpy.data.objects.new('street_' + name, ob.data); top.objects.link(o); o.matrix_world = M; return o

def paving(points):
    """Function (x, y) -> height and object name of calcada's paving near the points (z .12 and None where there is none)"""
    f = D.parent / 'calcada' / 'part.blend'; V, F, names = [], [], []
    if f.exists():
        with bpy.data.libraries.load(str(f), link=True) as (src, dst): dst.objects = src.objects
        for o in dst.objects:
            if not o or o.type != 'MESH' or 'blots' in o.name: continue
            me = o.data; W = np.array(o.matrix_world); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
            near = np.zeros(len(co), bool)
            for x, y in points: near |= np.hypot(co[:, 0] - x, co[:, 1] - y) < 5
            for p in me.polygons if near.any() else ():
                if near[p.vertices[0]]: names.append(o.name.removeprefix('calcada_')); F.append(range(len(V), len(V) + len(p.vertices))); V += [tuple(co[i]) for i in p.vertices]
        for l in list(bpy.data.libraries): bpy.data.libraries.remove(l)
    tree = BVHTree.FromPolygons(V, [list(p) for p in F]) if F else None
    def at(x, y): hit, _, i, _ = tree.ray_cast(Vector((x, y, .5)), Vector((0, 0, -1)), 1) if tree else (None,) * 4; return (hit.z, names[i]) if hit else (Z0, None)
    return at

def overlap(me, n=2048):
    """Lightmap: share of the square used, share of it covered twice (texel centres inside more than one triangle)"""
    me.calc_loop_triangles(); uv = np.array([u.vector[:] for u in me.uv_layers['lightmap'].uv]) * n; hit = np.zeros((n + 1, n + 1), np.uint8)
    for t in me.loop_triangles:
        p = uv[list(t.loops)]; lo, up_ = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int) + 1; X, Y = np.meshgrid(np.arange(lo[0], up_[0]) + .5, np.arange(lo[1], up_[1]) + .5); d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0])
        if abs(d) < 1e-9: continue
        w = [((p[j, 0] - p[i, 0]) * (Y - p[i, 1]) - (p[j, 1] - p[i, 1]) * (X - p[i, 0])) / d for i, j in ((0, 1), (1, 2), (2, 0))]; hit[lo[1]:up_[1], lo[0]:up_[0]][(np.minimum(np.minimum(*w[:2]), w[2]) > 1e-6)[:hit.shape[0] - lo[1], :hit.shape[1] - lo[0]]] += 1
    return (hit > 0).mean(), (hit > 1).sum() / max((hit > 0).sum(), 1)
