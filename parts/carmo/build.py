# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Convento do Carmo: the roofless church, its apse above Rossio, portal, nave and bell tower.
python3 tools/slot.py blender -b --factory-startup -P parts/carmo/build.py                near version: part.blend, part.glb
python3 tools/slot.py blender -b --factory-startup -P parts/carmo/build.py -- --far       far version: far.blend, far.glb (same shapes, coarser, one small picture)"""
import json, math, pathlib, struct, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector, noise
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from kit import FAR, L, Mesh, RND
import kit, east, west, terrace, mesh as K, mats, paint
NAME = 'far' if FAR else 'part'; OUT = pathlib.Path(sys.argv[sys.argv.index('--out') + 1]).resolve() if '--out' in sys.argv else HERE; TEX = HERE / 'tex'
PLACE = Matrix.Translation((-168.05, -153.0, 0)) @ Matrix.Rotation(math.radians(7.85), 4, 'Z')          # the church frame of cams.py
SIZE = {**paint.SIZE}

def materials():
    M = {}; m = lambda n, **k: M.setdefault(n, mats._material('carmo_' + n, tex=TEX, **k))
    if FAR:
        m('stone', img='far', rough=.92, tint=True); m('plain', rough=.85, tint=True); return M
    for n, r in dict(ashlar=.92, rubble=.95, dressed=.85, worn=.85, soot=.88, crust=.9, lime=.92, plaster=.9, paving=.85, gravel=.95, grass=.95, door=.55).items(): m(n, img=n, rough=r, tint=True)
    m('tile', img='canal_new', rough=.85, tint=True); m('clock', img='clock', rough=.5); m('leaded', img='leaded', rough=.22, tint=True); m('lead', rough=.8, tint=True); m('glass', col=(.030, .036, .040), rough=.06); m('white', col=(.62, .62, .58), rough=.5); m('iron', col=(.03, .032, .034), rough=.5); m('red', col=(.13, .018, .014), rough=.55); m('bronze', col=(.10, .12, .09), rough=.5, metal=.6)
    r = m('runs', img='runs', rough=.95); nt = r.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t.image.alpha_mode = 'CHANNEL_PACKED'; nt.links.new(t.outputs['Alpha'], nt.nodes['Principled BSDF'].inputs['Alpha']); r.surface_render_method = 'BLENDED'
    return M
MASONRY = {'ashlar', 'rubble', 'dressed', 'worn', 'soot', 'crust', 'lime', 'plaster', 'paving', 'gravel', 'stone'}
def autouv(mat):
    s = SIZE.get(mat, 2.)
    def f(c, n):
        """Upright faces: along the wall and up, whatever way the wall looks; flat ones from above."""
        h = np.hypot(n[:, 0], n[:, 1]); t = np.c_[-n[:, 1], n[:, 0]] / np.maximum(h, 1e-6)[:, None]; flat = np.abs(n[:, 2]) > .75; u = (c[:, :2] * t).sum(1)
        return np.where(flat[:, None], c[:, :2], np.c_[u, c[:, 2]]) / s
    return f
PLAIN = dict(red=(1, 1, 1), glass=(.05, .055, .06), white=(.6, .6, .56), iron=(.04, .04, .045), bronze=(.1, .12, .09), lead=(1, 1, 1), leaded=(1, 1, 1), door=(1, 1, 1), tile=(1, 1, 1), clock=(1, 1, 1), plaster=(.80, .80, .80), lime=(.62, .57, .50), grass=(1, 1, 1))
def simple(m):
    """Far: two materials, colours in the vertices."""
    c = np.array(m.t, float)
    for f, a in zip(m.f, m.m):
        if a in PLAIN and PLAIN[a] != (1, 1, 1):
            for i in f: c[i] = PLAIN[a] if a in ('glass', 'white', 'iron', 'bronze') else c[i]
    m.t = [tuple(x) for x in c]; m.m = ['plain' if a in PLAIN else 'stone' for a in m.m]; return m
def weather(ob, cell, much=1.):
    """Cut big faces small enough to carry slow changes of tone, then tint: clouds, damp foot, bleached tops."""
    me = ob.data
    if cell:
        bm = bmesh.new(); bm.from_mesh(me); co = np.array([v.co[:] for v in bm.verts])
        for ax in range(3):
            for k in np.arange(math.floor(co[:, ax].min() / cell) + .5, co[:, ax].max() / cell) * cell: 
                n = [0, 0, 0]; n[ax] = 1; p = [0, 0, 0]; p[ax] = k + .137; big = [f for f in bm.faces if f.calc_perimeter() > 4 * cell and min(v.co[ax] for v in f.verts) < p[ax] < max(v.co[ax] for v in f.verts)]      # small faces need no cut
                if big: bmesh.ops.bisect_plane(bm, geom=[*{v for f in big for v in f.verts}, *{e for f in big for e in f.edges}, *big], dist=1e-4, plane_co=p, plane_no=n)
        bm.to_mesh(me); bm.free()
    a = me.color_attributes.get('Col')
    if not a: return
    c = np.empty(len(me.vertices) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4)
    for i, v in enumerate(me.vertices):
        p = v.co; b = noise.noise(p * .16) + .5 * noise.noise(p * .41 + Vector((9, 3, 1))); d = noise.noise(p * .9 + Vector((2, 7, 5))); k = 1 + .20 * b + .08 * d - .6 * max(0, b * .7 + d * .5 - .22)
        for u, v_, z, ru, rv, rz, t in kit.SOOTY:
            q = ((p.x - u) / ru) ** 2 + ((p.y - v_) / rv) ** 2 + ((p.z - z) / rz) ** 2
            if q < 1: k *= 1 - (1 - t) * (1 - q)
        k = 1 + much * (k - 1); c[i, :3] *= (k, k * (1 + .012 * d), k * (1 - .03 * b))
    a.data.foreach_set('color', np.clip(c, 0, 1).ravel())
def runs(stains):
    m = Mesh(); r = np.random.default_rng(77)
    for a, b, y, z, w, h in stains:
        s = Mesh(); k = r.integers(8); e = (k / 8, (k + 1) / 8)[::r.choice((-1, 1))]; o = .012; s.add([(o, y - w / 2, z - h), (o, y + w / 2, z - h), (o, y + w / 2, z), (o, y - w / 2, z)], [[0, 1, 2, 3]], 'runs', uv=[(e[0], 0), (e[1], 0), (e[1], 1), (e[0], 1)]); kit.stand(m, s, a, b)
    for q, t in east.LEAN: k = r.integers(8); m.add(q, [[0, 1, 2, 3]], 'runs', uv=[(k / 8, 0), ((k + 1) / 8, 0), ((k + 1) / 8, t), (k / 8, t)])
    return m

def carved(top, M):
    """The statues session's stones: each stored once, its copies share the mesh. One flat mapping and shared points, or the file grows by 1.7 MB instead of 0.7."""
    mean = (.632, .58, .48); made = {}                                # mean of the picture `dressed`: the vertex colours stand for the whole colour
    for i, (name, u, v, z, deg, k) in enumerate(kit.CARVED):
        if name not in made:
            a = np.load(HERE.parent / f'statues/cache/carmo_{name}.npz'); p = a['v'].astype(float); m = Mesh(); m.add(p.tolist(), a['f'].tolist(), 'dressed', True, np.clip(a['col'] / mean, 0, 1).tolist(), uv=(np.c_[p[:, 1], p[:, 2] - p[:, 0]] / SIZE['dressed']).tolist())
            made[name] = ob = K.build(m, f'carmo_carved_{name}', top, M, autouv, lightmap=False); ob.data.validate(); ob.data.uv_layers.new(name='lightmap', do_init=False)          # empty, but without it this is a second draw call
        else: ob = bpy.data.objects.new(f'carmo_carved_{name}_{i}', made[name].data); top.objects.link(ob)
        ob.matrix_world = PLACE @ Matrix.Translation((u, v, z)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Scale(k, 4)
    return made.values()

def pack(path):
    """Blender writes vertex colours and lightmap coordinates as floats; bytes and shorts are enough and save 3 MB."""
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]; V, A = j['bufferViews'], j['accessors']; part = [d[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in V]
    for key, wide, kind, code in (('COLOR_0', 3, np.uint8, 5121), ('TEXCOORD_1', 2, np.uint16, 5123)):
        for i in {p['attributes'][key] for m in j['meshes'] for p in m['primitives'] if key in p['attributes']}:
            a = A[i]; v = a['bufferView']
            if a['componentType'] != 5126 or a['type'] != f'VEC{wide}': continue
            x = np.frombuffer(part[v], np.float32).reshape(-1, wide); assert len(x) == a['count'] and x.min() > -.001 and x.max() < 1.001, (key, x.min(), x.max())
            if wide == 3: x = np.c_[x, np.ones(len(x))]; a['type'] = 'VEC4'
            part[v] = (np.clip(x, 0, 1) * np.iinfo(kind).max + .5).astype(kind).tobytes(); a.update(componentType=code, normalized=True); a.pop('min', 0); a.pop('max', 0)
    for i in {p['attributes']['NORMAL'] for m in j['meshes'] for p in m['primitives'] if 'NORMAL' in p['attributes']}:          # normals as signed bytes, 4 per corner (KHR_mesh_quantization)
        a = A[i]; v = a['bufferView']
        if a['componentType'] != 5126: continue
        x = np.frombuffer(part[v], np.float32).reshape(-1, 3); assert len(x) == a['count']
        part[v] = np.c_[np.rint(np.clip(x, -1, 1) * 127), np.zeros(len(x))].astype(np.int8).tobytes(); a.update(componentType=5120, normalized=True); V[v]['byteStride'] = 4
        for key in ('extensionsUsed', 'extensionsRequired'): j[key] = sorted({*j.get(key, []), 'KHR_mesh_quantization'})
    out = b''
    for v, q in zip(V, part): out += b'\0' * (-len(out) % 4); v.update(byteOffset=len(out), byteLength=len(q)); out += q
    out += b'\0' * (-len(out) % 4); j['buffers'][0]['byteLength'] = len(out); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(t) + len(out), len(t), b'JSON') + t + struct.pack('<I4s', len(out), b'BIN\0') + out)

def main():
    if not FAR or not (TEX / 'far_c.webp').exists(): paint.paint()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    top = bpy.data.collections.new('carmo'); bpy.context.scene.collection.children.link(top); M = materials(); made = []
    def piece(name, *fns, cell=1.6, much=1.):
        m = Mesh(); [f(m) for f in fns]
        if FAR: simple(m)
        for b in [b for b in dict.fromkeys(m.m) if b not in M]: raise KeyError(b)
        ob = K.build(m, 'carmo_' + name, top, M, autouv, lightmap=not FAR); weather(ob, 0 if FAR else cell, much); made.append(ob)
    piece('apse', east.apse, cell=2.2); piece('chapels_south', east.south_chapels, cell=2.2); piece('chapels_north', east.north_chapels, cell=2.4); piece('tower', east.tower, cell=2.4); piece('transept', east.transept, cell=3.)
    west.pieces(piece); piece('ground', terrace.ground, cell=2.4, much=.35)
    shapes = {}
    for i, (u, v, z, h) in enumerate(east.PIERS):                     # all piers of one height share a mesh
        k = round(h, 1)
        if k not in shapes: east.PIER.__init__(); east.pier(east.PIER, 0, 0, 0, h); shapes[k] = K.build(east.PIER, f'carmo_pier_{int(k)}', top, M, autouv); weather(shapes[k], 2.2); ob = shapes[k]
        else: ob = bpy.data.objects.new(f'carmo_pier_{int(k)}_{i}', shapes[k].data); top.objects.link(ob)
        ob.matrix_world = PLACE @ Matrix.Translation((u, v, z)) @ Matrix.Rotation(math.pi / 2 * (i % 4), 4, 'Z')
    if not FAR: ob = K.build(runs(east.STAINS), 'carmo_runs', top, M, autouv, lightmap=False); made.append(ob)
    if not FAR: shapes |= {o.name: o for o in carved(top, M)}
    tris = {}
    for o in made: o.data.transform(PLACE); o.data.update(); o.data.calc_loop_triangles(); tris[o.name] = len(o.data.loop_triangles)
    for ob in shapes.values(): tris[ob.name] = f'{sum(len(p.vertices) - 2 for p in ob.data.polygons)} x {ob.data.users}'
    print('TRIS', (n := sum(t for t in tris.values() if isinstance(t, int))), tris); assert not FAR or n <= 30000, 'far version too heavy'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f'{NAME}.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / f'{NAME}.glb'), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False)
    pack(OUT / f'{NAME}.glb'); print('GLB', round((OUT / f'{NAME}.glb').stat().st_size / 1e6, 2), 'MB')
if __name__ == '__main__': main()
