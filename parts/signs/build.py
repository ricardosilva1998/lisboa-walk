# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rossio test corner: bus stop, traffic signals, tsunami meeting point sign, tip of the traffic island.
blender -b --factory-startup -P parts/signs/build.py [-- --textures]     (textures: tex.py through uv, remade when missing or asked for)
Assemblies are modelled facing local -Y (reader's right is +X) and turned into place. Vertex colour `wear` multiplies the base colour."""
import json, math, pathlib, random, struct, subprocess, sys
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Matrix, Vector, noise
AIR = .003      # a sticker or label over what carries it; .0008 broke into black triangles from 25 m (the page's depth)
D = pathlib.Path(__file__).resolve().parent; TEX = D / 'tex'; Z0 = .12          # layout.json: pavement and square level
PLACE = {                # one line per kerbside object: x, y, ground z, heading (degrees about Z), lean (degrees). Everything mounted on it moves along
    'shelter':     (-36.30, -41.42, Z0,   0, .3),      # south end of the back wall; ad panel, glass, bench, line signs
    'trams_pole': (-35.15, -35.05, Z0,   0, .9),
    'arm':         (-26.55, -75.95, Z0, 180, .4),      # arm runs towards -X, heads face +Y (heading 0: arm to +X, heads face -Y); stands on `island`
    'west':        (-34.05, -76.35, Z0, 180, .5),      # crossing signals: heading of the vehicle head, 0 faces -Y, 90 faces +X; bin and pedestrian head follow
    'south':       ( 13.60, -73.85, Z0, -90, 1.2),
    'tsunami':     ( 11.20, -73.45, Z0,   9, 1.4),
    'bin_lamp':    (-20.50, -25.90, .004, 90, 0)}      # axis of the ornate lamp of trees_lamps, bin towards +Y; hung 12 cm lower than on the signal poles
if '--textures' in sys.argv or len(list(TEX.glob('*.webp'))) < 27: subprocess.run(['uv', 'run', '-q', '--with', 'numpy', '--with', 'pillow', 'python', str(D / 'tex.py')], check=True)
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(1755); bpy.context.preferences.filepaths.save_version = 0
top = bpy.data.collections.new('signs'); bpy.context.scene.collection.children.link(top)
T = Matrix.Translation
def turn(axis): return lambda d: Matrix.Rotation(math.radians(d), 4, axis)
Rx, Ry, Rz = turn('X'), turn('Y'), turn('Z')

# ---------- materials
def material(name, base, orm=None, nrm=None, emit=0, wear=True, rough=.5, blend=False, glow=None, cut=False):
    m = bpy.data.materials.new('signs_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; m.use_backface_culling = blend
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
    if name == 'glass': b.inputs['IOR'].default_value = 2.4                        # Blender only: 17 % head-on, because its blending multiplies the reflection by the alpha. app/shaders.js undoes that itself for GLASS, so the GLB must keep the plain 1.5
    return m
P = dict(orm='paint_orm', nrm='paint_n')
MATS = {'grey': material('paint_grey', 'p_grey', **P), 'light': material('paint_light', 'p_light', **P), 'green': material('paint_green', 'p_green', 'gloss_orm', 'paint_n'), 'yellow': material('paint_yellow', 'p_yellow', **P), 'dark': material('paint_dark', 'p_dark', **P),
        'alu': material('aluminium', 'alu', 'alu_orm'), 'black': material('rubber', (.012, .012, .013), rough=.62), 'worn': material('frame_worn', 'worn', rough=.36), 'dust': material('frame_dust', 'dust', rough=.85), 'sheet': material('panel_back', (.52, .53, .52), rough=.45), 'joint': material('joint', 'joint', wear=False, rough=.95, blend=True), 'perf': material('perforated', 'perf', rough=.42), 'info': material('info', 'info', wear=False, rough=.10), 'poster': material('poster', 'posters', wear=False, rough=.10, emit=.25),
        'print': material('print', 'posters', wear=False, rough=.32), 'sign': material('sign_face', 'signs', 'signs_orm', wear=False), 'glass': material('glass', 'glass', 'glass_orm', wear=False, blend=True), 'cover': material('cover_sheet', 'cover', wear=False, rough=.06, blend=True),
        'led': material('led', 'posters', wear=False, rough=.25, emit=1.6), 'edge': material('glass_edge', (.10, .30, .21), rough=.12), 'pave': material('pave', 'pave', 'pave_orm', 'pave_n'), 'kerb': material('kerb', 'kerb', rough=.62)}
# signal lamps: every group has its own objects and materials, all named signs_<group>_<lamp>. ON: emission strength when lit; START: what is lit in the files
ON = {'red': 3.2, 'amber': 2.6, 'green': 2.4, 'ped_red': 1.2, 'ped_green': 1.0, 'ped_count': 1.0}
START = ['arm_red', 'west_red', 'west_ped_green', 'west_ped_count', 'south_red', 'south_ped_green', 'south_ped_count']
for g_, ks in (('arm', list(ON)[:3]), ('west', ON), ('south', ON)):
    for k_ in ks: MATS[f'{g_}_{k_}'] = material(f'{g_}_{k_}', 'lens', wear=False, rough=.16, emit=ON[k_], glow='lens_on', cut=k_ == 'ped_count')
KEYS = list(MATS); SIZE = {'info': (2048, 2048), 'led': (2048, 2048), 'poster': (2048, 2048), 'print': (2048, 2048), 'sign': (1024, 2048), 'glass': (1, 1), 'joint': (1, 1), 'cover': (1, 1)}      # anything else is a lamp: 1024 x 512
LENS = {k: (x + 2, y + 2, x + 254, y + 254) for k, (x, y) in {'red': (0, 0), 'amber': (256, 0), 'green': (512, 0), 'ped_red': (0, 256), 'ped_green': (256, 256), 'ped_count': (512, 256)}.items()}
RADIO, ROOM, FISH = (2, 1514, 216, 1766), (232, 1514, 446, 1766), (462, 1514, 676, 1766)
BINLABEL, DANGER, PARTY, TORN = (266, 1778, 442, 2030), (454, 1778, 630, 2030), (642, 1778, 818, 2030), (830, 1778, 1006, 2030)
def atlas(cell, mat, u, v):
    """cell: atlas pixels (x0, y0, x1, y1), y down; u, v: 0..1 from the lower left"""
    W, H = SIZE.get(mat, (1024, 512)); x0, y0, x1, y1 = cell; return ((x0 + (x1 - x0) * u) / W, 1 - (y1 + (y0 - y1) * v) / H)
def rounded(x0, z0, x1, z1, r, n=6):
    """Counter-clockwise seen from -Y (x right, z up)"""
    return [(cx + r * math.cos(math.radians(a + 90 * i / n)), cz + r * math.sin(math.radians(a + 90 * i / n))) for cx, cz, a in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)) for i in range(n + 1)]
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
        faces = list(faces); o = (random.random(), random.random()); k2 = .8333 if mat == 'pave' else 1
        for f in faces:
            f.material_index = KEYS.index(mat); f.smooth = True
            if uv:
                f.normal_update(); n = [abs(v) for v in f.normal]; a, b = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
                for l in f.loops: l[s.uv].uv = (l.vert.co[a] * k2 + o[0], l.vert.co[b] * k2 / (1 if mat in ('pave', 'kerb') else 2) + o[1])
        for v in {v for f in faces for v in f.verts}: v.co = M @ v.co
        return faces
    def box(s, c, size, mat, bev=.003, M=Matrix()):
        vs = bmesh.ops.create_cube(s.bm, size=1, matrix=T(c) @ Matrix.Diagonal((*size, 1)))['verts']; fs = {f for v in vs for f in v.link_faces}
        if bev: rim = bmesh.ops.bevel(s.bm, geom=list({e for f in fs for e in f.edges}), offset=min(bev, min(size) * .45), segments=1, affect='EDGES', profile=.5, clamp_overlap=True)['faces']; fs = flood(rim)
        s.done(fs, mat, M)
        if mat == 'dark' and bev:                                                # rubbed edges, dust on what faces up
            rim = set(rim)
            for f in fs: f.normal_update(); f.material_index = KEYS.index('worn' if f in rim else 'dust' if f.normal.z > .9 else 'dark')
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
    def wrap(s, r, a0, a1, z0, z1, cell, n=6):
        """Sticker round a pole; degrees, -90 is the front"""
        for k in range(n):
            f = s.bm.faces.new([s.v(math.cos(a) * r, math.sin(a) * r, z) for a, z in ((math.radians(a0 + (a1 - a0) * (k + j) / n), z0 + (z1 - z0) * v) for j, v in ((0, 0), (1, 0), (1, 1), (0, 1)))])
            for l, (j, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[s.uv].uv = atlas(cell, 'sign', (k + j) / n, v)
            s.done([f], 'sign', uv=False)
    def object(s, name, M=Matrix(), lightmap=True, dirt=.5, ground=0.0):
        """lightmap: big static mesh, transform applied and second UV layer. Without it the mesh is shared by copies"""
        left = set(s.bm.faces)                                                    # closed shells must face outwards
        while left:
            sh = flood([next(iter(left))]); left -= sh
            if all(len(e.link_faces) == 2 for f in sh for e in f.edges) and sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in sh if f.normal_update() is None) < 0: bmesh.ops.reverse_faces(s.bm, faces=list(sh))
        me = bpy.data.meshes.new('signs_' + name); s.bm.to_mesh(me); s.bm.free(); ids = [p.material_index for p in me.polygons]; used = sorted(set(ids))
        for k in used: me.materials.append(MATS[KEYS[k]])
        me.polygons.foreach_set('material_index', [used.index(i) for i in ids])
        w = me.color_attributes.new('wear', 'FLOAT_COLOR', 'POINT'); off = Vector((random.random() * 50, 3, 7))
        for v in me.vertices:
            h = max(v.co.z - ground, 0); d = min(1, dirt * (1 + .5 * noise.noise(v.co * 6 + off)) * (math.exp(-h / .10) + .30 * math.exp(-h / .45))); k = 1 - .05 * (1 + noise.noise(v.co * 1.7 + off))
            w.data[v.index].color = (k * (1 - .42 * d), k * (1 - .50 * d), k * (1 - .60 * d), 1)
        ob = bpy.data.objects.new('signs_' + name, me); top.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        me.set_sharp_from_angle(angle=math.radians(52)); mod = ob.modifiers.new('n', 'WEIGHTED_NORMAL'); mod.keep_sharp = True; mod.weight = 60; bpy.ops.object.modifier_apply(modifier='n')
        if lightmap:
            me.uv_layers.new(name='lightmap'); me.uv_layers.active = me.uv_layers['lightmap']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
            me.transform(M)
        ob.select_set(False); return ob
def copy(ob, name, M): o = bpy.data.objects.new('signs_' + name, ob.data); top.objects.link(o); o.matrix_world = M
def place(k): x, y, z, h, tilt = PLACE[k]; return T((x, y, z - .004)) @ (lean(tilt) if tilt else Matrix()) @ Rz(h)
def lean(deg): return Matrix.Rotation(math.radians(deg), 4, Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0)).normalized())

# ---------- signal heads: origin under the middle of the housing, lamps towards -Y
def head3(mat):
    b = B(); S = .262
    for i in range(3):
        z = .018 + S * (i + .5); b.box((0, .012, z), (.262, .175, S - .003), mat, .014); b.box((0, .108, z), (.19, .03, .20), mat, .012)
        M = T((0, -.075, z)) @ Rx(90); b.lathe([(.124, -.002), (.124, .012), (.119, .017), (.108, .017), (.105, .004)], 'black', 28, M)
        for sx in (-1, 1):
            for dz in (-.06, .06): b.box((sx * .133, -.045, z + dz), (.010, .035, .03), mat, .003)
            b.bolt((sx * .137, -.045, z + .06), (sx, 0, 0), .005)
        n = 22; arc = 138; lay = []                                            # visor: open below, cut back towards the bottom
        for r in (.117, .1145):
            row = []
            for k in range(n + 1):
                a = math.radians(-arc + 2 * arc * k / n); ln = .045 + .19 * ((1 + math.cos(a)) / 2) ** .8
                row.append([b.v(math.sin(a) * r * w, -.088 - ln * t, z + math.cos(a) * r * w - .012 * t * t) for t, w in ((0, 1), (.5, .995), (1, .975))])
            lay.append(row)
        O, I = lay
        b.done([b.bm.faces.new((O[k][j], O[k + 1][j], O[k + 1][j + 1], O[k][j + 1])) for k in range(n) for j in (0, 1)] + [b.bm.faces.new((O[k][2], O[k + 1][2], I[k + 1][2], I[k][2])) for k in range(n)]
               + [b.bm.faces.new((I[0][j], O[0][j], O[0][j + 1], I[0][j + 1])) for j in (0, 1)] + [b.bm.faces.new((O[n][j], I[n][j], I[n][j + 1], O[n][j + 1])) for j in (0, 1)], mat)
        b.done([b.bm.faces.new((I[k][j + 1], I[k + 1][j + 1], I[k + 1][j], I[k][j])) for k in range(n) for j in (0, 1)], 'black')
    H = .018 + 3 * S; b.box((0, .012, H + .006), (.20, .14, .014), mat, .005); b.lathe([(.03, 0), (.03, .012), (.022, .02), (0, .02)], 'black', 12, T((0, .012, H + .012)))
    b.lathe([(.062, -.03), (.062, .012), (.052, .02)], 'black', 20); return b.object('head3_' + mat, lightmap=False, dirt=0)
def headped():
    b = B(); S = .272
    for i in range(2):
        z = S * (i + .5); b.box((0, .02, z), (.268, .17, S - .003), 'dark', .012); b.box((0, .112, z), (.20, .03, .21), 'dark', .012)
        for x, zz, w, h in ((0, .115, .25, .018), (0, -.115, .25, .018), (.115, 0, .018, .212), (-.115, 0, .018, .212)): b.box((x, -.068, z + zz), (w, .012, h), 'black', .002)
        for sx in (-1, 1):                                                      # hood: flat top, sides cut back
            b.done(b_hex(b, [[(sx * .127 + d, y, z + q) for y, q in ((-.072, .124), (-.245, .112), (-.150, -.118), (-.072, -.124))] for d in (-.0015, .0015)]), 'dark')
            b.box((sx * .137, 0, z), (.008, .05, .04), 'dark', .002); b.bolt((sx * .141, 0, z), (sx, 0, 0), .005)
        b.done(b_hex(b, [[(x, y, z + q + d) for x, y, q in ((-.1285, -.072, .124), (.1285, -.072, .124), (.1285, -.245, .112), (-.1285, -.245, .112))] for d in (0, .003)]), 'dark')
    b.lathe([(.028, -.03), (.028, 0)], 'black', 14, T((0, .02, 0))); return b.object('headped', lightmap=False, dirt=0)
def lamps(group, heads, peds=()):
    """One object per lamp colour of a signal group, in world space, so that each can be switched on its own"""
    for i, c in enumerate(('green', 'amber', 'red')):
        b = B(); [b.lathe([(.106, .004), (.095, .011), (.075, .018), (.045, .024), (0, .027)], f'{group}_{c}', 28, M @ T((0, -.075, .018 + .262 * (i + .5))) @ Rx(90), cell=LENS[c]) for M in heads]; b.object(f'{group}_{c}', lightmap=group == 'arm', dirt=0)
    for c, z, y in (('ped_green', .136, 0), ('ped_red', .408, 0), ('ped_count', .408, .0012)) if peds else ():
        b = B(); [b.quad((-.108, -.0665 - y, z - .108), (.216, 0, 0), (0, 0, .216), f'{group}_{c}', LENS[c], M) for M in peds]; b.object(f'{group}_{c}', lightmap=group == 'arm', dirt=0)
def b_hex(b, two):
    """Sheet between two four-cornered outlines"""
    a, c = [[b.v(*p) for p in q] for q in two]; return [b.bm.faces.new(a[::-1]), b.bm.faces.new(c)] + [b.bm.faces.new((a[k], a[(k + 1) % 4], c[(k + 1) % 4], c[k])) for k in range(4)]
def straps(b, rp, zs, M=Matrix()):
    for z in zs: b.lathe([(rp + .0015, -.018), (rp + .005, -.018), (rp + .005, .018), (rp + .0015, .018)], 'alu', 32, M @ T((0, 0, z))); b.box((-rp - .011, 0, z), (.02, .03, .026), 'alu', .002, M); b.bolt((-rp - .011, -.015, z), (0, -1, 0), .006, M=M)
def litter():
    """Bin, the same mesh on every pole: origin on the pole's surface at ground level, bin towards +X"""
    b = B(); ox = .211; C = T((ox, 0, 0)); r = .175
    b.lathe([(0, .40), (r * .80, .40), (r * .84, .412), (r * .90, .62), (r * .985, 1.06), (r, 1.075), (r * 1.02, 1.08), (r * 1.02, 1.092), (r * .96, 1.092), (r * .95, 1.05), (r * .86, .62), (r * .8, .45), (0, .45)], 'dark', 32, C, 1.06)
    b.lathe([(0, 1.18), (r * .97, 1.18), (r * 1.02, 1.188), (r * 1.03, 1.22), (r * .98, 1.242), (r * .80, 1.256), (r * .4, 1.265), (0, 1.267)], 'grey', 32, C, 1.06)
    b.box((.027, 0, .915), (.035, .13, .65), 'dark', .006); b.box((.054, 0, 1.205), (.05, .10, .035), 'dark', .005)      # 188: 7 to 9 cm between rim and lid
    n = 8; R = lambda z: r * (.90 + .085 * (z - .62) / .44) * 1.006
    for k in range(n):                                                          # label on the curved side
        q = [(math.radians(-62 + 40 * (k + j) / n), z, (k + j) / n, v) for j, z, v in ((0, .78, 0), (1, .78, 0), (1, .95, 1), (0, .95, 1))]; f = b.bm.faces.new([b.v(ox + math.cos(a) * R(z) * 1.06, math.sin(a) * R(z), z) for a, z, _, _ in q])
        for l, (_, _, u, v) in zip(f.loops, q): l[b.uv].uv = atlas(BINLABEL, 'sign', u, v)
        b.done([f], 'sign', uv=False)
    ob = b.object('bin', lightmap=False, dirt=.25, ground=.35); w = ob.data.color_attributes['wear'].data
    for v in ob.data.vertices:
        if v.co.z > 1.17: w[v.index].color = (*[c * .5 for c in w[v.index].color[:3]], 1)      # 188: the lid is 1.4 times as bright as the body, not 2.6
    return ob

# ---------- pole parts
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
def joint(name, r, z):
    """Dirty joint and stain round the foot of a pole, 3 mm above the stones"""
    b = B(); x, y = PLACE[name][:2]; n, D_ = 48, (0, .012, .024, .036, .055, .08, .11, .145, .18)
    ring = [[(x + (r - .004 + d) * math.cos(a), y + (r - .004 + d) * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))] for d in D_]; vs = [[b.v(*p, z(*p)[0] + .003) for p in q] for q in ring]
    for i in range(len(D_) - 1):
        for k in range(n):
            q = (vs[i][k], vs[i + 1][k], vs[i + 1][(k + 1) % n], vs[i][(k + 1) % n])
            if max(v.co.z for v in q) - min(v.co.z for v in q) > .02: continue            # the edge of a kerb step
            f = b.bm.faces.new(q); b.done([f], 'joint', uv=False)
            for l, (u, d) in zip(f.loops, ((k, i), (k, i + 1), (k + 1, i + 1), (k + 1, i))): l[b.uv].uv = (u / n, 1 - D_[d] / .18)
    b.object('joint_' + name, lightmap=False, dirt=0)
def footing(b, r, mat, sleeve, deep=.06, flange=False):
    """Foot of a pole, returns its profile. sleeve: height of the thicker foot with a rolled edge (0: the pole goes straight in, photos 187 and 17). deep: how far it runs into the ground. flange: photos 21 and 82"""
    if not sleeve: return [(r, -deep), (r, 0), (r, .04), (r, .15)]
    up_ = [(r + .009, .10), (r + .009, sleeve - .006), (r + .012, sleeve), (r + .012, sleeve + .012), (r, sleeve + .02)]
    if not flange: return [(r + .009, -deep), (r + .009, 0), (r + .009, .04)] + up_
    for k in range(4): b.bolt((math.cos(k * math.pi / 2 + .8) * (r + .024), math.sin(k * math.pi / 2 + .8) * (r + .024), .034), (0, 0, 1), .007)
    f = r + .036; return [(f, -.04), (f, .030), (f - .004, .035), (r + .014, .037), (r + .009, .044)] + up_
def pole(b, prof, mat): b.sweep([(0, 0, z) for _, z in prof], [q for q, _ in prof], mat, 24, cuts=[k for k, (_, z) in enumerate(prof) if z in (.70, 1.70)])
def clamp(b, r, z, h, mat, M=Matrix()): b.lathe([(r + .0005, -h), (r + .005, -h), (r + .005, h), (r + .0005, h)], mat, 24, M @ T((0, 0, z)))
def cap(b, r, z): b.lathe([(r + .003, -.02), (r + .003, .004), (r * .8, .013), (0, .017)], 'black', 20, T((0, 0, z)))
def door(b, r, z, mat):
    """Curved inspection door with its lock"""
    A = [math.radians(-128 + 76 * k / 6) for k in range(7)]; vs = [[b.v(math.cos(a) * q, math.sin(a) * q, zz) for q, zz in ((r, z), (r + .004, z + .003), (r + .004, z + .297), (r, z + .30))] for a in A]
    b.done([b.bm.faces.new((vs[k][j], vs[k + 1][j], vs[k + 1][j + 1], vs[k][j + 1])) for k in range(6) for j in range(3)] + [b.bm.faces.new(vs[0]), b.bm.faces.new(vs[-1][::-1])], mat); b.lathe([(.011, 0), (.011, .004), (.006, .004), (.006, .001), (0, .001)], 'alu', 10, T((0, -r - .003, z + .24)) @ Rx(90))
HEAD, PED, BIN = head3('grey'), headped(), litter(); [top.objects.unlink(o) for o in (HEAD, PED, BIN)]

# ---------- crossing signals: vehicle head on top, pedestrian head on a bracket, bin (photos 21, 189, 17)
def signal_pole(mat, pz, foot, stickers, bin_at):
    b = B(); r = .051; H = 2.42; pole(b, footing(b, r, mat, .27, **foot) + [(r, z) for z in (.32, .45, .70, 1.1, 1.70, H)], mat)
    door(b, r, .34, mat); straps(b, r, (.68, 1.11), Rz(bin_at)); [b.wrap(r + (.0045 if c is DANGER else AIR), *q, c) for *q, c in stickers]
    clamp(b, r, 2.36, .02, mat); clamp(b, r, pz - .06, .03, mat); b.sweep([(.05, 0, pz - .06), (.16, 0, pz - .065), (.25, 0, pz - .045), (.28, 0, pz - .02)], [.02] * 4, mat, 12)
    b.sweep([(.045, .012, pz + .16), (.085, .06, pz + .13), (.13, .10, pz + .14), (.17, .10, pz + .16)], [.007] * 4, 'black', 8); return b
def crossing(name, ped, side, bin_at, mat, pz, stickers, **foot):
    """Angles relative to the vehicle head's heading in PLACE. side, bin_at: 0 hangs towards local +X. pz: foot of the pedestrian head"""
    M = place(name); signal_pole(mat, pz, foot, stickers, bin_at - side).object('pole_' + name, M @ Rz(side), dirt=.9); V, W = M @ T((0, 0, 2.42)), M @ Rz(side) @ T((.28, 0, pz)) @ Rz(ped - side)
    copy(HEAD, 'head_' + name, V); copy(PED, 'ped_' + name, W); copy(BIN, 'bin_' + name, M @ Rz(bin_at) @ T((.051, 0, 0))); lamps(name, [V], [W])
crossing('west', -90, 90, 90, 'grey', 1.87, [(-150, -60, 1.42, 1.56, TORN), (-118, -62, 1.60, 1.69, PARTY), (-118, -62, .44, .52, DANGER)], deep=.15); crossing('south', 90, 90, -90, 'green', 2.26, [(-70, -8, 1.78, 1.87, RADIO), (-190, -128, 1.30, 1.39, FISH), (150, 215, 1.94, 2.05, TORN), (-104, -48, .50, .58, DANGER)], flange=True)      # 189: heads one above the other; 21: side by side, dark green pole. West: the paving drops to about z .05 there (calcada's dropped kerb)
copy(BIN, 'bin_lamp', place('bin_lamp') @ T((.176, 0, 0))); b = B(); straps(b, .176, (.66, 1.20)); b.object('straps_lamp', lightmap=False, dirt=0).matrix_world = place('bin_lamp')      # photo 180: north side of the ornate lamp (fluted shaft, radius .165)

# ---------- arm signal on the island (shape: photo 184; grey-green paint: 1193, April 2022): 6.9 m high, 6.4 m reach, the bend starts 2.3 m below the arm and runs 2.9 m
AX, AZ, HA = (4.12, 6.28), lambda x: 6.90 + .010 * (x - 2.9), .32                  # upper heads: x, arm height, housing below the arm (59 % from the top in 184)
def arm_signal():
    b = B(); lo, hi, bx, bz = .073, .057, 2.9, 2.3                                   # arm runs to local +X, lamps look to -Y
    pr = footing(b, lo, 'grey', .34) + [(lo, z) for z in (.4, .6, .9, 1.6, 2.4, 3.42)] + [(lo - .004, 3.44), (hi + .004, 3.52), (hi, 3.55), (hi, 4.1)]
    path = [(0, 0, z) for _, z in pr]; rad = [q for q, _ in pr]; n0 = len(path)
    for k in range(19): a = math.radians(90 * k / 18); path.append((bx * (1 - math.cos(a)), 0, 6.90 - bz * (1 - math.sin(a)))); rad.append(hi - .008 * k / 18)
    n1 = len(path); xs = (3.3, 3.9, 4.6, 5.2, 5.8, 6.40)
    for x in xs: path.append((x, 0, AZ(x))); rad.append(hi - .008 - .004 * (x - bx) / 3.5)
    b.sweep(path, rad, 'grey', 24, cuts=[n0 - 8, n0 - 6, n0 - 1, n0 + 6, n0 + 11, n0 + 15, n1 + 1, n1 + 3]); b.lathe([(.047, 0), (.047, .02), (.032, .03), (0, .032)], 'black', 20, T((6.40, 0, AZ(6.40))) @ Ry(90)); door(b, lo, .55, 'grey')
    b.wrap(lo + AIR, -140, -70, 1.45, 1.62, TORN); b.wrap(lo + AIR, -80, -20, 1.72, 1.83, ROOM); b.wrap(lo + .0045, -115, -65, .66, .76, DANGER)
    for x in AX:                                                                  # clamp, back plate, cable loop
        z = AZ(x); b.sweep([(x - .04, 0, z), (x + .04, 0, z)], [.054, .054], 'alu', 20); b.box((x, -.075, z), (.09, .06, .10), 'grey', .004); b.box((x, -.105, z + .08), (.05, .012, .66), 'alu', .002); [b.bolt((x + s * .032, .04, z + t * .03), (0, 1, 0), .006) for s in (-1, 1) for t in (-1, 1)]
        b.sweep([(x + .09, .03, z - .03), (x + .12, .02, z - .16), (x + .10, -.06, z - .26), (x + .06, -.12, z - .22)], [.007] * 4, 'black', 8)
    for z in (2.67, 3.17): clamp(b, lo, z, .02, 'alu'); b.box((0, -.10, z), (.06, .08, .035), 'grey', .003)
    b.sweep([(.05, -.05, 3.44), (.09, -.10, 3.46), (.08, -.17, 3.43), (.04, -.19, 3.36)], [.008] * 4, 'black', 8); return b
MA = place('arm'); arm_signal().object('arm_signal', MA, dirt=.9)
HW = [MA @ T(p) @ Rz(random.uniform(-4, 4)) @ Rx(random.uniform(1, 3)) for p in [(x, -.235, AZ(x) - HA) for x in AX] + [(0, -.255, 2.55)]]
for i, M in enumerate(HW): copy(HEAD, f'head_arm{i}', M)
lamps('arm', HW)

# ---------- tsunami meeting point sign (photos 20, 17): plate 2 : 3, as the round heads in 20 give it; bottom edge 3.08
def tsunami():
    b = B(); r = .038; pole(b, footing(b, r, 'green', 0) + [(r, z) for z in (.3, .5, .70, .9, 1.70, 2.4, 3.3, 4.25)], 'green'); cap(b, r, 4.25)
    b.prism(rounded(-.38, 3.08, .38, 4.22, .062, 8), -.092, -.052, 'alu', .0022, front='sign', cell=(1, 1, 999, 1499), lip=.016)
    for z in (3.32, 3.98):                                                       # stiffener channel, clamp, bolts
        for dz in (-.018, .018): b.box((0, -.066, z + dz), (.70, .028, .003), 'alu', .0008)
        b.box((0, -.0525, z), (.70, .003, .036), 'alu', .0008); clamp(b, r, z, .016, 'alu')
        for sx in (-1, 1): b.box((sx * .053, -.022, z), (.028, .058, .030), 'alu', .002); b.bolt((sx * .053, .007, z), (0, 1, 0), .006)
    b.wrap(r + AIR, 40, 130, 1.45, 1.57, TORN); return b
tsunami().object('tsunami', place('tsunami'), dirt=.9)

# ---------- bus stop: x from the back wall to the road, y from the ad panel to the north end (photos 187, 180)
LEN = 4.70
def mupi():
    b = B(); W, H, Dp = 1.42, 2.27, .20; b.box((W / 2, 0, .02), (W - .10, .13, .18), 'black', .004); b.box((W / 2, 0, .09 + (H - .09) / 2), (W, .132, H - .09), 'dark', .012)
    y, ow, z0, z1 = -Dp / 2, 1.19, .42, 2.155; zm, zh = (z0 + z1) / 2, z1 - z0
    for s, cell in ((1, (0, 0, 1024, 1493)), (-1, (1024, 0, 2048, 1493))):            # first face looks north into the shelter
        M = T((W / 2, 0, 0)) @ Rz(180 if s > 0 else 0)                             # door frame 34 mm deep: poster at the bottom, glazing near the front
        for x, z, w, h in ((0, (z1 + H - .003) / 2, W - .006, H - .003 - z1), (0, (z0 + .093) / 2, W - .006, z0 - .093), (-(ow / 2 + .0555), zm, .111, zh - .002), (ow / 2 + .0555, zm, .111, zh - .002)): b.box((x, y + .017, z), (w, .034, h), 'dark', .005, M)
        for x, z, w, h in ((0, z1 - .005, ow, .010), (0, z0 + .005, ow, .010), (-ow / 2 + .005, zm, .010, zh), (ow / 2 - .005, zm, .010, zh)): b.box((x, y + .007, z), (w, .008, h), 'black', .001, M)
        b.quad((-ow / 2, y + .030, z0), (ow, 0, 0), (0, 0, zh), 'poster', cell, M); b.quad((-ow / 2, y + .010, z0), (ow, 0, 0), (0, 0, zh), 'cover', M=M)
        for i in range(5): b.box((0, y - .001, .135 + i * .04), (1.30, .012, .026), 'dark', .004, M)
        for x in (-.45, .45): b.lathe([(.012, 0), (.012, .003), (.006, .003), (.006, 0), (0, 0)], 'alu', 12, M @ T((x, y - .0002, z0 - .05)) @ Rx(90))
        b.quad((.40, y - AIR, 2.185), (.16, 0, 0), (0, 0, .032), 'print', (740, 1925, 1010, 1976), M)
        for x, c, z, w in ((-.52, PARTY, 2.172, .045), (-.44, TORN, 2.172, .045), (-.655, ROOM, 1.30, .058), (.645, TORN, 1.62, .07)) if s > 0 else ((-.12, FISH, 2.170, .048), (.655, RADIO, .94, .056), (-.645, TORN, .66, .075)): b.quad((x - (0 if z > 2 else w / 2), y - AIR, z), (w, 0, 0), (0, 0, w * 1.33), 'sign', c, M)
    for q, c, z, w in ((-.045, RADIO, 1.42, .09), (.02, TORN, 1.20, .075), (-.03, FISH, .78, .07)): b.quad((W + AIR, q, z), (0, w, 0), (0, 0, w * 1.18), 'sign', c)      # stickers on the end facing the road
    b.sweep([(1.33, 0, 2.2), (1.33, 0, 2.6), (1.33, 0, 3.02)], [.024] * 3, 'dark', 16)      # two line signs on their post
    for sx, c in ((-1, (730, 1500, 1370, 1910)), (1, (1385, 1500, 2025, 1910))):
        for M, o in ((Matrix(), 1.33 + sx * .305), (Rz(180), -1.33 - sx * .305)): b.prism(rounded(o - .25, 2.62, o + .25, 2.94, .012, 2), -.016, .0005, 'yellow', .0015, M, 'print', c)
        for z in (2.68, 2.88): b.box((1.33 + sx * .045, 0, z), (.05, .034, .024), 'dark', .002)
    return b
YP = (.17, 2.36, LEN - .12)                                                       # posts of the back wall
def shelter():
    b = B(); Y = YP; xf = 1.22; HT = 2.33; ym = (Y[0] + Y[2]) / 2
    for y in Y: b.box((0, y, HT / 2), (.055, .07, HT), 'dark', .006); b.box((0, y, -.009), (.15, .15, .042), 'dark', .002); [b.bolt((dx, y + dy, .012), (0, 0, 1), .007) for dx in (-.055, .055) for dy in (-.055, .055)]
    for z in (.10, 2.19): b.box((0, ym, z), (.04, Y[2] - Y[0], .05), 'dark'); b.box((xf / 2, Y[2], z), (xf, .04, .05), 'dark')
    b.box((xf, Y[2], 1.145), (.026, .044, 2.14), 'dark', .004)                      # 180: the end pane hangs off the back post, only a thin stile in front
    b.sweep([(.085, Y[0] + .06, .83), (.085, Y[2] - .05, .83)], [.024, .024], 'dark', 14); [b.box((.05, y, .83), (.07, .03, .035), 'dark', .002) for y in (Y[0] + .1, Y[1], Y[2] - .1)]      # leaning rail
    for z in (.19, 1.12, 2.08):                                                  # glass clamps, both sides of the pane
        for y in (Y[0] + .075, Y[1] - .075, Y[1] + .075, Y[2] - .075): b.box((0, y, z), (.036, .085, .060), 'alu', .005); [b.bolt((sx * .018, y, z), (sx, 0, 0), .010) for sx in (-1, 1)]
        for x in (.075, xf - .055): b.box((x, Y[2], z), (.085, .036, .060), 'alu', .005); [b.bolt((x, Y[2] + sx * .018, z), (0, sx, 0), .010) for sx in (-1, 1)]
    yc, w, z0, h = Y[1], 1.17, 1.20, .86; zc = z0 + h / 2; fx = .072                 # map and timetable, hung on the middle post: size against the ad panel in 180
    b.box((fx, yc, zc), (.030, w + .01, h + .01), 'sheet', .003); b.quad((fx + .0156, yc - w / 2, z0), (0, w, 0), (0, 0, h), 'info', (0, 0, 2048, 2048)); b.quad((fx + .024, yc - w / 2, z0), (0, w, 0), (0, 0, h), 'cover')
    for s in (-1, 1): b.box((fx + .004, yc + s * (w / 2 + .014), zc), (.052, .032, h + .060), 'dark', .004); b.box((fx + .004, yc, zc + s * (h / 2 + .014)), (.052, w - .004, .032), 'dark', .004)
    for z in (z0 + .16, z0 + h - .16): b.box((fx - .024, yc, z), (.020, w - .02, .045), 'alu', .003); [b.bolt((fx - .034, yc + s, z), (-1, 0, 0), .008) for s in (-.5, -.2, .2, .5)]      # back: grey sheet, two rails, screws
    b.quad((fx - .0156, yc - .40, z0 + .30), (0, -.09, 0), (0, 0, .12), 'sign', TORN); b.quad((fx - .0156, yc + .47, z0 + .36), (0, -.085, 0), (0, 0, .10), 'sign', ROOM)
    pf = [(.115, .69), (.13, .56), (.165, .492), (.24, .465), (.42, .461), (.50, .455), (.535, .435), (.54, .408)]; a, c = 1.35, LEN - .24; n = len(pf); br = (a + .22, (a + c) / 2, c - .22)      # 187: bent perforated sheet on brackets
    rows = [[(b.v(x, y, z), b.v(x - .003, y, z - .006)) for x, z in pf] for y in (a, (a + c) / 2, c)]; fs = []; L = [0]
    for p, q in zip(pf, pf[1:]): L.append(L[-1] + math.dist(p, q))
    for p, q in zip(rows, rows[1:]):
        for k in range(n - 1): fs += [b.bm.faces.new((p[k][0], p[k + 1][0], q[k + 1][0], q[k][0])), b.bm.faces.new((q[k][1], q[k + 1][1], p[k + 1][1], p[k][1]))]
        fs += [b.bm.faces.new((p[0][0], q[0][0], q[0][1], p[0][1])), b.bm.faces.new((p[-1][1], q[-1][1], q[-1][0], p[-1][0]))]
    at = {v: (p[0][0].co.y / .12, L[k] / .12) for p in rows for k in range(n) for v in p[k]}; b.done(fs, 'perf')
    for f in fs:
        for l in f.loops: l[b.uv].uv = at[l.vert]
    b.sweep([(.545, a, .428), (.545, c, .428)], [.011, .011], 'dark', 10)            # rolled front edge
    for y, d in ((a - .004, -1), (c + .004, 1)): b.prism([(.09, .47), (.20, .40), (.545, .395), (.558, .43), (.53, .475), (.18, .505), (.135, .70), (.09, .70)], -.004, .004, 'dark', .001, T((0, y, 0))); b.lathe([(.013, 0), (.013, .003), (0, .003)], 'print', 14, T((.47, y + d * .0042, .437)) @ Vector((0, d, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4(), cell=(760, 1922, 762, 1924))
    for y in br: b.prism([(.02, .30), (.05, .30), (.50, .415), (.50, .447), (.02, .447)], -.004, .004, 'dark', .001, T((0, y, 0))); b.box((.03, y, .37), (.012, .07, .17), 'dark', .002); b.box((.26, y, .449), (.46, .045, .006), 'dark', .001); [b.bolt((.036, y + s * .022, z), (1, 0, 0), .007) for s in (-1, 1) for z in (.32, .425)]
    b.box((0, (a + c) / 2, .37), (.045, c - a + .1, .05), 'dark', .004)               # beam the brackets sit on
    x0, x1, y0, y1 = -.16, 1.62, -.12, LEN + .02; xm, ymm = (x0 + x1) / 2, (y0 + y1) / 2; b.box((xm, ymm, HT + .072), (x1 - x0, y1 - y0, .016), 'dark', .004)      # roof tray 5 cm at the edge, ribs, cantilever beams; 0.2 m past the ad panel's road edge (187, 180)
    for x in (x0 + .015, x1 - .015): b.box((x, ymm, HT + .0465), (.03, y1 - y0 - .002, .035), 'dark', .004)
    for y in (y0 + .015, y1 - .015): b.box((xm, y, HT + .0465), (x1 - x0 - .002, .03, .035), 'dark', .004)
    for i in range(10): b.box((x0 + .11 + i * .173, ymm, HT + .054), (.05, y1 - y0 - .06, .020), 'dark', .006)
    for y in Y: b.prism([(-.10, HT - .06), (.30, HT - .06), (x1 - .05, HT + .030), (x1 - .05, HT + .045), (-.10, HT + .045)], -.02, .02, 'dark', .003, T((0, y, 0)))
    for x, y, z, w, c in ((.0283, Y[0] - .03, 1.46, .055, FISH), (.0283, Y[2] - .028, 1.55, .05, RADIO), (.0283, Y[2] - .025, 1.38, .05, TORN), (.0283, Y[1] - .03, .95, .058, PARTY)): b.quad((x, y, z), (0, w, 0), (0, 0, w * 1.25), 'sign', c)
    for x in (x0, x1): b.box((x, ymm, HT + .075), (.05, y1 - y0 + .05, .11), 'grey', .008)      # the thick grey roof edge (Figueira 91, 92)
    for y in (y0, y1): b.box((xm, y, HT + .075), (x1 - x0 - .05, .05, .11), 'grey', .008)
    b.quad((x1 + .0256, .55, HT + .045), (0, .64, 0), (0, 0, .049), 'print', (730, 1920, 1370, 1980)); b.box((.95, 2.3, HT + .036), (.09, 1.3, .030), 'alu', .006); return b
def panes():
    b = B(); Y = YP; up = Vector((0, 0, 2.02))
    for (p, u), o in zip([((0, y0 + .045, .135), (0, y1 - y0 - .09, 0)) for y0, y1 in zip(Y, Y[1:])] + [((.035, Y[2], .135), (1.165, 0, 0))], (0, .04, .49)):
        p, u = Vector(p), Vector(u); n = u.cross(up).normalized() * .005; k = min(u.length / 2.3, 1 - o); b.quad(p + n, u, up, 'glass', (o, 0, o + k, 1)); b.quad(p + u - n, -u, up, 'glass', (o + k, 0, o, 1))      # same dirt on both faces
        for q, a in ((p, up), (p + u, up), (p, u), (p + up, u)): b.done([b.bm.faces.new([b.v(*v) for v in (q - n, q + n, q + n + a, q - n + a)])], 'edge')
    return b
MS = place('shelter'); shelter().object('shelter', MS, dirt=.8); panes().object('shelter_glass', MS); mupi().object('mupi', MS, dirt=.8)

# ---------- yellow Trams pole (photo 187, sizes scaled from the 2.27 m ad panel): thick foot, flag box towards the road
def trams():
    b = B(); lo, hi = .062, .045; pole(b, footing(b, lo, 'yellow', 0) + [(lo, z) for z in (.2, .45, .70, .8, 1.02)] + [(lo + .006, 1.025), (lo + .006, 1.06), (lo, 1.065), (hi + .004, 1.10)] + [(hi, z) for z in (1.11, 1.4, 1.7, 2.1, 2.54)], 'yellow'); cap(b, hi, 2.54)
    for M, xa in ((Matrix(), .085), (Rz(180), -.745)): b.prism(rounded(xa, 2.13, xa + .66, 2.631, .020, 4), -.055, .0005, 'yellow', .004, M, 'print', (3, 1503, 717, 2044)); b.quad((xa + .039, -.0556, 2.329), (.583, 0, 0), (0, 0, .102), 'led', (45, 1719, 676, 1827), M)
    for z in (2.24, 2.46): b.box((.066, 0, z), (.06, .045, .045), 'yellow', .004); clamp(b, hi, z, .022, 'yellow')
    [b.bolt((x, 0, 2.13), (0, 0, -1), .006) for x in (.18, .42, .66)]; b.sweep([(.040, .02, 2.34), (.068, .035, 2.32), (.09, .02, 2.34)], [.008] * 3, 'black', 8)
    b.wrap(hi + AIR, 200, 290, 1.62, 1.76, TORN); b.wrap(hi + AIR, -40, 40, 1.50, 1.62, PARTY); return b
trams().object('trams_pole', place('trams_pole'), dirt=.8)

# ---------- tip of the island the arm signal stands on (OSM way 1304323353; pale raised ground in photo 184)
def island():
    b = B(); pts = [Vector(p) for p in [(-29.21, -84), (-28.1, -79.7), (-26.9, -75.1), (-26.7, -74.8), (-26.3, -74.6), (-25.8, -74.7), (-25.5, -75.0), (-24.5, -76.5), (-23.0, -78.0), (-21.6, -79.2), (-19.9, -80.3), (-18.1, -81.2), (-16.3, -81.8), (-12.4, -82.3)]]
    nrm = [Vector((t.y, -t.x)) for t in ((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts)))]; L = [0]
    for p, q in zip(pts, pts[1:]): L.append(L[-1] + (q - p).length)
    def at(s, d):
        i = next(i for i in range(len(L) - 1) if s <= L[i + 1] + 1e-6); t = (s - L[i]) / (L[i + 1] - L[i]); return tuple(pts[i].lerp(pts[i + 1], t) + nrm[i].lerp(nrm[i + 1], t).normalized() * d)
    def end(s, sign):                                                            # both stones at a joint are cut along the same line, 4 mm either side of it
        p, q = Vector(at(s, 0)), Vector(at(s, .30)); u = (q - p).normalized(); t = Vector((-u.y, u.x)) * sign * .004; t = t if t.dot(Vector(at(min(s + .01, L[-1]), 0)) - Vector(at(max(s - .01, 0), 0))) * sign > 0 else -t; return tuple(p + t), tuple(q + t)
    s = 0; cut = [(-28.92 + 16.4 * k / 96, -83.95 + 1.15 * k / 96 + (.09 if k % 2 else 0) + random.uniform(-.05, .05)) for k in range(97)]
    f = b.bm.faces.new([b.v(*at(L[-1] * k / 300, .26), Z0 - .005) for k in range(4, 297)][::-1] + [b.v(*p, Z0 - .005) for p in cut]); b.done([f], 'pave')
    top_, low_ = [b.v(*p, Z0 - .005) for p in cut], [b.v(x + .05, y - .55 + random.uniform(-.12, .12), -.03) for x, y in cut]; b.done([b.bm.faces.new((low_[k], low_[k + 1], top_[k + 1], top_[k])) for k in range(96)], 'pave')
    while s < L[-1] - .3:                                                        # kerb stones, short ones round the nose
        e = min(s + (random.uniform(.45, .6) if 8.5 < s < 12 else random.uniform(.8, 1.2)), L[-1]); dz = random.uniform(-.004, .003); m = (s + e) / 2; (a, d), (c, f) = end(s, 1), end(e, -1)
        q = [a, at(m, 0), c, f, at(m, .30), d]; b.prism(q[::-1], -Z0 - dz, .08, 'kerb', .010, Rx(-90)); s = e
    return b
island().object('island', dirt=0)
# pole feet: radius at the ground, how deep the foot goes, calcada object it must stand on, clear distance to any other object. shelter: post plates and ad panel
FEET = {'trams_pole': (.062, .06, 'pavement_c', .30), 'west': (.060, .15, 'pavement_c', .15), 'south': (.087, .04, 'kerb_square_inner', 0), 'tsunami': (.038, .06, 'square', .30)}
up = paving([PLACE[k][:2] for k in FEET] + [(MS @ Vector((0, y, 0)))[:2] for y in YP]); disc = lambda x, y, r: [up(x + r * q * math.cos(a), y + r * q * math.sin(a)) for q in (0, .5, 1) for a in (math.pi * k / 24 for k in range(48))]
for k, (r, deep, on, free) in FEET.items():
    x, y, z = PLACE[k][:3]; g = disc(x, y, r); lo, hi = min(g)[0], max(g)[0]; wide = {n for _, n in disc(x, y, r + free)}; print(f'foot {k:12s} on {sorted(map(str, wide))} {lo:.3f} to {hi:.3f}, bottom {z - .004 - deep:.3f}')
    if wide != {None}: assert wide == {on} and hi - lo < .012 and z - .004 - deep < lo - .01, (k, wide, lo, hi)        # after a new calcada: move the pole in PLACE
    joint(k, r, up)
for q in [Vector((dx, y + dy, 0)) for y in YP for dx in (-.075, .075) for dy in (-.075, .075)]: g = up(*(MS @ q)[:2])[0]; assert Z0 - .034 < g - .005 and g < Z0 + .008, ('shelter foot', q, g)
joint('arm', .073 + .009, lambda x, y: (Z0 - .005, None))

# ---------- save, export, check
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(D / 'part.glb'), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_attributes=False)
LAMP = [k for k in KEYS if any(k == f'{g}_{c}' for g in ('arm', 'west', 'south') for c in ON)]
def chunk(raw): n = struct.unpack('<I', raw[12:16])[0]; return json.loads(raw[20:20 + n]), raw[20 + n:]
js, rest = chunk((D / 'part.glb').read_bytes())                                   # lamps that are off keep their glow map and white factor: only emissive strength has to change at run time
for m in js['materials']:
    k = m['name'].removeprefix('signs_')
    if k in LAMP: m['emissiveFactor'] = [1, 1, 1]; m.setdefault('extensions', {})['KHR_materials_emissive_strength'] = {'emissiveStrength': ON[k.split('_', 1)[1]] if k in START else 0.0}
txt = json.dumps(js, separators=(',', ':'), ensure_ascii=False).encode(); txt += b' ' * (-len(txt) % 4); (D / 'part.glb').write_bytes(b'glTF' + struct.pack('<II', 2, 20 + len(txt) + len(rest)) + struct.pack('<I', len(txt)) + b'JSON' + txt + rest)
for k in LAMP: MATS[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = ON[k.split('_', 1)[1]] if k in START else 0
bpy.ops.wm.save_as_mainfile(filepath=str(D / 'part.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
def overlap(me, n=2048):
    """Lightmap: share of the square used, share of it covered twice (texel centres inside more than one triangle)"""
    me.calc_loop_triangles(); uv = np.array([u.vector[:] for u in me.uv_layers['lightmap'].uv]) * n; hit = np.zeros((n + 1, n + 1), np.uint8)
    for t in me.loop_triangles:
        p = uv[list(t.loops)]; lo, up_ = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int) + 1; X, Y = np.meshgrid(np.arange(lo[0], up_[0]) + .5, np.arange(lo[1], up_[1]) + .5); d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0])
        if abs(d) < 1e-9: continue
        w = [((p[j, 0] - p[i, 0]) * (Y - p[i, 1]) - (p[j, 1] - p[i, 1]) * (X - p[i, 0])) / d for i, j in ((0, 1), (1, 2), (2, 0))]; hit[lo[1]:up_[1], lo[0]:up_[0]][(np.minimum(np.minimum(*w[:2]), w[2]) > 1e-6)[:hit.shape[0] - lo[1], :hit.shape[1] - lo[0]]] += 1
    return (hit > 0).mean(), (hit > 1).sum() / max((hit > 0).sum(), 1)
tris = 0
for ob in top.objects:
    me = ob.data; me.calc_loop_triangles(); tris += len(me.loop_triangles); big = max(ob.dimensions) > 1; print(f'{ob.name:24s} {len(me.loop_triangles):6d} tris  {max(ob.dimensions):.2f} m')
    assert all(abs(s - 1) < 1e-3 for s in ob.scale) and (not big or 'lightmap' in me.uv_layers), ob.name
    if big: assert all(-1e-4 <= c <= 1.0001 for u in me.uv_layers['lightmap'].uv for c in u.vector), ob.name; use, two = overlap(me); print(f'    lightmap {use:.0%} used, {two:.2%} double'); assert two < .002, (ob.name, two)
for im in bpy.data.images: assert not im.size[0] or all(s & (s - 1) == 0 for s in im.size), (im.name, im.size[:])
raw = (D / 'part.glb').read_bytes(); mb = len(raw) / 1e6; assert tris < 100_000 and mb < 10 and struct.unpack('<I', raw[8:12])[0] == len(raw), (tris, mb)
js, _ = chunk(raw); gm = {m['name']: m for m in js['materials']}; names = {n['name'] for n in js['nodes']}
assert gm['signs_glass']['alphaMode'] == 'BLEND' and gm['signs_joint']['alphaMode'] == 'BLEND' and gm['signs_west_ped_count']['alphaMode'] == 'MASK' and len(LAMP) == 15
assert 'KHR_materials_ior' not in gm['signs_glass'].get('extensions', {}) and len({n['mesh'] for n in js['nodes'] if n['name'].startswith('signs_bin_')}) == 1 and sum(n['name'].startswith('signs_bin_') for n in js['nodes']) == 3      # the viewer finds panes by 'glass' in the name and gives them full reflections
for k in LAMP: assert f'signs_{k}' in names and 'emissiveTexture' in gm[f'signs_{k}'] and 'baseColorTexture' in gm[f'signs_{k}']['pbrMetallicRoughness'] and (gm[f'signs_{k}']['extensions']['KHR_materials_emissive_strength']['emissiveStrength'] > 0) == (k in START), k
assert all('normalTexture' in m for n, m in gm.items() if 'paint_' in n) and all('COLOR_0' in p['attributes'] for m in js['meshes'] for p in m['primitives'] if 'paint' in js['materials'][p['material']]['name'])
print(f'SIGNS OK {tris} triangles, {mb:.2f} MB, {len(js["images"])} images', {i.get('mimeType') for i in js['images']})
