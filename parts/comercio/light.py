# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The light version: far.glb (houses, towers, river steps' stone) and floor.glb. python3 tools/slot.py blender -b --factory-startup -P parts/comercio/light.py [-- pictures]
First, when a shape is newer than they are (or with "pictures"), it draws our own detailed bay and tower straight from the front in even light (tex/far_*.webp); the light version wears them on simple shapes. Before: maps.py, floor.py."""
import json, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build as K, wings as W, tower as T, bay as B, bpy, numpy as np, math
from geo import Mesh, tris, sweep, strip
from mesh import build as _build, fuse
from mathutils import Matrix, Vector
HERE = K.HERE; TEX = HERE / 'tex'; Z0, ZH = -.9, 19.1
PIC = dict(front=(4 * B.P, Z0, ZH, 1024, 1024), side=(4 * B.P, Z0, ZH, 512, 512), back=(4 * B.P, Z0, 8.1, 1024, 512), tower=(24.6, Z0, 27.7, 1024, 1024))      # metres across, from, up; pixels
def snap(name, meshes, D):
    w, z0, h, pw, ph = PIC[name]; s = bpy.context.scene; c = bpy.data.collections.new(name); s.collection.children.link(c)
    for i, (m, y) in enumerate(meshes): _build(m, f'{name}{i}', c, D, (lambda k: K.uvs(k, 8.7)) if name == 'tower' else K.uvs, lightmap=False).matrix_world = Matrix.Translation((0, y, 0))
    q = Mesh(); q.add([(-9, -w, z0 - 1), (-9, w, z0 - 1), (-9, w, z0 + h + 1), (-9, -w, z0 + h + 1)], [[0, 1, 2, 3]], 'gap' if name == 'tower' else 'zinc'); _build(q, 'behind', c, D, K.uvs, lightmap=False)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = w; cam.location = (40, 0, z0 + h / 2); cam.rotation_euler = Vector((-1, 0, 0)).to_track_quat('-Z', 'Y').to_euler()
    if name == 'tower':          # a soft lamp from the upper left: worn on a flat wall, pilasters and mouldings would vanish without their shadows
        lamp = bpy.data.lights.new('lamp', 'SUN'); lamp.energy = 1.1; lamp.angle = .5; lo = bpy.data.objects.new('lamp', lamp); c.objects.link(lo); lo.rotation_euler = Vector((-1, .8, -.9)).to_track_quat('-Z', 'Y').to_euler()
    r = s.render; r.resolution_x, r.resolution_y = pw, ph; k = (h / ph) / (w / pw); r.pixel_aspect_x, r.pixel_aspect_y = max(1, 1 / k), max(1, k); s.world.node_tree.nodes['Background'].inputs[1].default_value = .72 if name == 'tower' else .98; r.image_settings.file_format = 'WEBP'; r.image_settings.quality = 88; r.image_settings.color_mode = 'RGB'; r.filepath = str(TEX / f'far_{name}.webp'); bpy.ops.render.render(write_still=True); bpy.data.collections.remove(c)
def pictures(D):
    D['gap'] = K.mats._material('gap', (.30, .33, .37), 1.)          # what shows between the tower's balusters: roof and sky
    s = bpy.context.scene; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); s.render.engine = 'CYCLES'; s.cycles.samples = 64; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'
    for k in ('glass', 'pane'):          # no mirror in the white world, or every window comes out as pale as the wall; instead the little that the sky gives back outdoors
        q = D[k].node_tree.nodes['Principled BSDF'].inputs; q['Specular IOR Level'].default_value = 0; q['Roughness'].default_value = 1; q['Emission Color'].default_value = (.8, .92, 1, 1); q['Emission Strength'].default_value = .035
    D['iron'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; B.IRON_B[:] = [(.045 + .4 * r, k) for r, k in B.IRON_B]          # balusters three times as wide, in these pictures only (tower.py shares the list): at 100 m a pixel mixes bars and wall, and rails that are black in photo 116 came out pale grey
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); s.cycles.device = 'GPU'; at = [(i - 1.5) * B.P for i in range(4)]; K4 = ('glass', 'door', 'window', 'door')
    wall = lambda k, i: K.ready(B.bay(True, k, i * 3 + 1, spout=i % 2 == 1 and i < 3)); snap('front', [(wall(k, i), y) for i, (k, y) in enumerate(zip(K4, at))], D); snap('side', [(K.ready(W.closed(True, k, i + 3)), y) for i, (k, y) in enumerate(zip(('window', 'window', 'door', 'window'), at))], D)
    def back(k, i): m = Mesh(); B.back(m, True, k, i * 3 + 2); return K.ready(m)
    snap('back', [(back(k, i), y) for i, (k, y) in enumerate(zip(K4, at))], D); q = T.side(True, False, 2); t = T.frame_(True); f = [i for i, g in enumerate(t.f) if np.mean([t.v[j][0] for j in g]) > T.W2 - 1]; u = Mesh(); u.add([(x - T.W2, y, z) for x, y, z in t.v], [t.f[i] for i in f], 'stone'); snap('tower', [(K.ready(q), 0), (K.ready(u), 0)], D)
# ---------------------------------------------------------------- shapes with their own picture coordinates and colours
class Light:
    def __init__(s): s.d = {}
    def add(s, mat, v, uv, col, f): V, U, C, F = s.d.setdefault(mat, ([], [], [], [])); n = len(V); V += [tuple(map(float, p)) for p in v]; U += [tuple(map(float, p)) for p in uv]; C += [tuple(col)] * len(v); F += [[i + n for i in q] for q in f]
    def tris(s): return {k: sum(len(q) - 2 for q in d[3]) for k, d in s.d.items()}
LIN = lambda h: tuple((lambda c: c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
FLAT = dict(crown='b0a89b', plaster='c9c2b5', green='1f2a28', iron='1c2220', pane='2a3034', day='5a6670', blind='72716a', zinc='a6a6a2', white='c8c8c0', hollow='4a463f', field='c8953a', pilot='b9b09f', block='c3b8a6', post='141c19', mast='6b6c6d', lamp='cfccc0')
def grey(k): return (k, k, k)
WARM = (.19, .155, .125)          # under the arcade: little sky, much light thrown back by the sunny square
def world(place):
    x, y, z, turn, k, mir = place; a = math.radians(turn); c, s = math.cos(a), math.sin(a); g = k * (-1 if mir else 1); west = x < -60 and y < -650 and z > -6.9          # the wing, not the tower
    def put(p): Y = y + s * p[0] + c * p[1] * g; return x + c * p[0] - s * p[1] * g, Y, z + p[2] + (float(W.sag(Y)) if west else 0)
    return put, mir
def solid(L, m, place, shade=1.):
    """A plain Mesh: stone keeps its joints, the rest gets one colour per material."""
    fn, mir = world(place)
    for q, mat in zip(m.f, m.m):
        if mat == 'arcade': continue
        p = np.array([m.v[i] for i in q]); n = np.cross(p[1] - p[0], p[2] - p[0]); k = np.abs(n).argmax(); uv = p[:, [1, 2]] if k == 0 else np.c_[p[:, 0] + p[:, 1], p[:, 2]] if k == 1 else p[:, [1, 0]]; f = [list(range(len(q)))[::-1 if mir else 1]]; v = [fn(a) for a in p]
        if mat in ('wall', 'stone', 'lioz'): L.add('stone', v, uv / (4.53, 4.96) + (.5, 0), grey(shade), f)
        elif mat.startswith('tile'): L.add('tile', v, (K.slope(p, np.repeat([n / np.linalg.norm(n)], len(p), 0)) / (1.7, 1.6)).tolist(), K.TILES[mat], f)
        else: L.add('plain', v, uv, [c * shade for c in LIN(FLAT[mat])], f)
def chain(L, fn, mat, prof, y0, y1, uv, col, wide=0.):
    """Profile [(o, z)...] from bottom to top, led along the front from y0 to y1; wide: grows with o at both ends (corners of a tower)."""
    for (a, b), (c, d) in zip(prof, prof[1:]): v = [(a, y0 - wide * a, b), (a, y1 + wide * a, b), (c, y1 + wide * c, d), (c, y0 - wide * c, d)]; L.add(mat, [fn(p) for p in v], [uv(p[1], p[2]) for p in v], col, [[0, 1, 2, 3]])
FRONT = [(0, 7.24), (.24, 7.47), (.30, 7.68), (0, 7.75), (-.02, 8.2), (-.02, 14.84), (.08, 15.1), (.24, 15.45), (.55, 15.61), (.74, 15.92), (.80, 16.08), (.04, 16.24), (.04, 17.76), (.08, 17.82), (.08, 17.95), (-.05, 18.0), (-.45, 18.0), (-.45, 16.9)]
def run(L, F, y0, y1, p, kind):
    fn, _ = world(F.at(0)); pic = 'side' if kind == 'side' else 'front'; uv = lambda y, z: ((y - y0) / (4 * p), (z - Z0) / ZH); one = grey(1); chain(L, fn, pic, FRONT, y0, y1, uv, one); foot = -1.5
    if kind == 'side': chain(L, fn, pic, [(0, foot), (0, 7.24)], y0, y1, uv, one); return
    n = 7; T_ = B.T + .3; A = B.A          # deeper than built: the shared sun (bias .0002 of 9 km) shades every wall whose back lies less than 1.8 m behind it along the light
    for i in range(round((y1 - y0) / p)):
        c = y0 + (i + .5) * p; h = p / 2; arc = [(c + A * math.cos(t), B.ZS + A * math.sin(t)) for t in np.linspace(math.pi, 0, n + 1)]; edge = [(c - A, foot), *arc, (c + A, foot)]
        for o, mat, col, s in ((0, pic, one, 1), (-T_, 'stone', WARM, -1)):
            q = [(c - h, foot), (c - h, 7.24), *[(a, 7.24) for a, _ in arc[1:-1]], (c + h, 7.24), (c + h, foot)]; V = [(o, *e) for e in edge] + [(o, *e) for e in q]; k = len(edge); f = [[k, 0, 1, k + 1], *[[k + j, j, j + 1, k + j + 1] for j in range(1, n + 1)], [k + n + 1, n + 1, n + 2, k + n + 2]]; g = [uv(a, b) if s > 0 else (a / 4.53, b / 4.96) for _, a, b in V]; L.add(mat, [fn(v) for v in V], g, col, [r[::s] for r in f])
        V = [(0, *e) for e in edge] + [(-T_, *e) for e in edge]; k = len(edge); L.add('stone', [fn(v) for v in V], [(v[0] / 4.53, v[2] / 4.96) for v in V], (.88, .80, .70), [[j, j + k, j + k + 1, j + 1] for j in range(k - 1)])
    if kind == 'mouth': chain(L, fn, 'plain', [(B.BACK, foot), (B.BACK, 7.2)], y0, y1, lambda y, z: (0, 0), [c * w * .25 for c, w in zip(LIN('c9c2b5'), WARM)]); return          # in the shade behind, else the last bay ends white
    chain(L, fn, 'back', [(B.BACK, foot), (B.BACK, 7.2)], y0, y1, lambda y, z: ((y - y0) / (4 * p), (z - Z0) / 8.1), WARM); r = (-T_ - B.BACK) / 2; m = (B.BACK - T_) / 2; V = [(m + r * math.cos(t), y, B.ZS + 2.08 * math.sin(t)) for y in (y0, y1) for t in np.linspace(0, math.pi, 9)]; L.add('plain', [fn(v) for v in V], [(0, 0)] * 18, [c * w for c, w in zip(LIN('c9c2b5'), WARM)], [[j, j + 1, j + 10, j + 9] for j in range(8)])
    for i in range(round((y1 - y0) / p) + 1):          # the arches across the way
        c = y0 + i * p; V = [(m + (r - .12) * math.cos(t), y, B.ZS + 1.94 * math.sin(t)) for y in (max(y0, c - .3), min(y1, c + .3)) for t in np.linspace(0, math.pi, 7)]; L.add('plain', [fn(v) for v in V], [(0, 0)] * 14, [q * w * .9 for q, w in zip(LIN('c9c2b5'), WARM)], [[j, j + 1, j + 8, j + 7] for j in range(6)])
TOWER = [(.16, -1.5), (.16, .42), (.05, 1.10), (0, 1.15), (0, 6.62), (.30, 7.02), (.38, 7.34), (.06, 7.5), (0, 7.85), (0, 14.72), (.05, 15.3), (.48, 15.52), (.62, 15.92), (.06, 16.12), (0, 16.66), (0, 23.42), (.05, 24.0), (.55, 24.26), (.74, 24.72), (.02, 25.0), (0, 26.38), (.1, 26.5), (.1, 26.62), (0, 26.7), (-.42, 26.7), (-.42, 25.3)]
def towers(L, trophy):
    por = Mesh(); T.porch_(por, False); door = Mesh(); a = 1.3; W.quad(door, .03, -a, a, 0, 4.9, 'green'); [W.quad(door, .05, s * .62 - .48, s * .62 + .48, .4, 2.95, 'pane') for s in (1, -1)]; top = T.top()
    for x, y, z, turn, mir in T.PLACES:
        P_ = (x, y, z, turn, 1, mir); fn, _ = world(P_); solid(L, top, P_)
        for k in range(4):
            c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]; w = lambda p: fn((c * (p[0] + T.W2) - s * p[1], s * (p[0] + T.W2) + c * p[1], p[2])); d = Light(); chain(d, w, 'tower', TOWER, -T.W2, T.W2, lambda q, h: (q / 24.6 + .5, (h - Z0) / 27.7), grey(1), 1.)
            for mat, (V, U, C, F) in d.d.items(): L.add(mat, V, U, K.CREAM, [q[::-1] for q in F] if mir else F)
            rot = lambda m, dx=0.: T.paste(Mesh(), m, lambda v: np.c_[c * (v[:, 0] + dx) - s * v[:, 1], s * (v[:, 0] + dx) + c * v[:, 1], v[:, 2]])
            if k == 0: solid(L, rot(por, T.W2), P_, .95); solid(L, rot(door, T.W2), P_)
            solid(L, rot(T.paste(Mesh(), trophy, lambda v: (v if not T.FACES[k] else np.c_[-v[:, 1], v[:, 0], v[:, 2]]) + (T.W2 - 1., T.W2 - 1., T.TT))), P_, .85)
def houses():
    L = Light(); out, roofs, runs = W.layout(); [run(L, *r) for r in runs]; C = W.corner(W.W0, False); pil = Mesh()          # pil: the white strips of the side streets
    for z0, z1, o in ((-1.5, 2.0, .16), (2.0, 14.1, .10), (14.1, 14.84, .2), (14.84, 15.6, .3), (15.6, 16.24, .84), (16.24, 17.8, .12), (17.8, 18.0, .18)): W.box(pil, -.02, o, -.55, .55, z0, z1, 'wall' if z1 < 14.2 else 'crown')
    for n, p in out:
        if n in ('corner', 'pilaster', 'stop', 'niche'): solid(L, dict(corner=C, pilaster=pil, stop=W.stop(1.35, False), niche=W.niche(False))[n], p)
    z = np.load(HERE / 'cache/plain.npz'); st = np.r_[0, np.cumsum(z['f'])]; q = Mesh(); q.add(z['v'].tolist(), [z['i'][a:b].tolist() for a, b in zip(st, st[1:])], 'post'); q.m = [str(k) for k in z['m']]; K.lamps(q, True); solid(L, q, (0, 0, 0, 0, 1, False))
    for F, *q in roofs:
        y0, y1, d = q[:3]; solid(L, W.hip(*q), F.at(0)); b = Mesh(); e = -d + .6; W.quad(b, 0, y0 + .5, y1 - .5, -1.5, 16.8, 'pilot'); b = T.paste(Mesh(), b, lambda v: v * (1, -1, 1) + (e, y0 + y1, 0), False); b.add([(e + .05, y1 - .5, -1.5), (e + .05, y0 + .5, -1.5), (e + .05, y0 + .5, 16.8), (e + .05, y1 - .5, 16.8)], [[3, 2, 1, 0]], 'pilot')          # seen by nobody: faces away from the sun, so it throws the shadow the outer face does not
        b.add([(e, y0 + .5, 16.7), (e, y1 - .5, 16.7), (-.5, y1 - .5, 16.7), (-.5, y0 + .5, 16.7)], [[0, 1, 2, 3]], 'pilot')          # the same for the roof slope towards the sun
        for y, s in ((y0 + .55, -1), (y1 - .55, 1)): b.add([(e, y, -1.5), (-7., y, -1.5), (-7., y, 16.8), (e, y, 16.8)], [[0, 1, 2, 3][::-s]], 'pilot')
        solid(L, b, F.at(0))
    return L
def material(name, img=None, rough=.86, colour=True):
    m = bpy.data.materials.new('comercio_' + name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough; m.use_backface_culling = True; out = None
    if img: t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; out = t.outputs[0]
    if colour:
        c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'
        if out: x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(out, x.inputs[6]); nt.links.new(c.outputs[0], x.inputs[7]); out = x.outputs[2]
        else: out = c.outputs[0]
    nt.links.new(out, p.inputs['Base Color']); return m
def picture(f, n): i = bpy.data.images.load(str(TEX / f)); i.scale(*n) if tuple(i.size) != n else None; i.pack(); return i
def objects(L, coll, mats):
    for k, (V, U, C, F) in L.d.items():
        me = bpy.data.meshes.new(k); me.from_pydata(V, [], F); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U)[vi].ravel()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[np.array(C), np.ones(len(C))].ravel()); me.color_attributes.active_color = c; me.materials.append(mats[k]); ob = bpy.data.objects.new('comercio_far_' + k, me); coll.objects.link(ob)
def floor_(coll):
    z = np.load(HERE / 'cache/floor.npz'); st = np.r_[0, np.cumsum(z['f'])]; v = z['v']
    for mat in sorted(set(z['m'])):
        pol = [z['i'][a:b].tolist() for a, b, k in zip(st, st[1:], z['m']) if k == mat]; used = sorted({i for q in pol for i in q}); new = {i: n for n, i in enumerate(used)}; me = bpy.data.meshes.new(str(mat)); me.from_pydata(v[used].tolist(), [], [[new[i] for i in q] for q in pol]); me.update(); name = {'quay': 'slab'}.get(str(mat), str(mat)); a, b = K.maps.SIZE[name]; vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); nn = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', nn); nn = np.abs(nn.reshape(-1, 3)); cnt = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', cnt); k = np.repeat(nn.argmax(1), cnt); p = v[used][vi]; uv = np.where((k == 2)[:, None], p[:, :2], np.where((k == 0)[:, None], p[:, [1, 2]], p[:, [0, 2]])) / (a, b); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[K.patchy(v[used]) * K.wet(v[used]), np.ones(len(used))].ravel()); me.color_attributes.active_color = c
        me.materials.append(material(f'floor_{mat}', picture(f'{name}_c.webp', (512, 512) if name in ('pale', 'slab', 'band', 'sett') else (256, 256)), .5 if name == 'arcade' else .9)); coll.objects.link(bpy.data.objects.new(f'floor_{mat}', me))
def export(coll, path):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in coll.objects]; bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_image_format='WEBP', export_image_quality=80, export_vertex_color='MATERIAL', export_animations=False, export_normals=False)      # flat faces: the browser makes their normals itself, a quarter less to load
    print(path.name, round(path.stat().st_size / 1e6, 2), 'MB', flush=True)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    age = lambda *f: [(HERE / q).stat().st_mtime for q in f if (HERE / q).exists()]; drawn = age(*(f'tex/far_{k}.webp' for k in PIC))
    if 'pictures' in sys.argv or len(drawn) < len(PIC) or min(drawn) < max(age('bay.py', 'wings.py', 'tower.py', 'build.py', 'light.py', 'tex/yellow_c.webp', 'tex/lioz_c.webp')): pictures(K.materials())
    top = bpy.data.collections.new('comercio'); s.collection.children.link(top); a, b = (bpy.data.collections.new(n) for n in ('houses', 'floor')); [top.children.link(c) for c in (a, b)]
    L = houses(); towers(L, fuse(T.trophy(), .06, 340)); n = L.tris(); print('TRIANGLES', n, sum(n.values())); assert sum(n.values()) + sum(np.load(HERE / 'cache/floor.npz')['f'] - 2) < 30500          # 30k is the budget of a place's light version
    mats = {k: material(k, picture(f'far_{k}.webp', PIC[k][3:]), .8) for k in PIC}; mats |= dict(stone=material('stone', picture('wall_c.webp', (512, 512))), tile=material('tile', picture('tiles_c.webp', (256, 256))), plain=material('plain')); objects(L, a, mats); floor_(b); print('floor', sum(len(p.vertices) - 2 for o in b.objects for p in o.data.polygons)); export(a, HERE / 'far.glb'); export(b, HERE / 'floor.glb'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'cache/far.blend'), compress=True)
if __name__ == '__main__': main()
