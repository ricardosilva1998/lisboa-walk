# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Torre de Belém: tower, river bastion, footbridge and shore.
python3 tools/slot.py blender -b --factory-startup -P parts/torre_belem/build.py              near version: part.blend, part.glb
python3 tools/slot.py blender -b --factory-startup -P parts/torre_belem/build.py -- --far     far version: far.blend, far.glb (same shapes, coarser, one small picture)
--views x.png/104/29 also draws quick pictures (look.py) in the same run; --paint paints the pictures again (--pave: only the ground's); --only bastion,shore builds just these pieces (test, nothing exported)."""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from place import OX, OY, TURN      # before the others: parts/carmo has a place.py too
from shapes import FAR, Mesh, GREY
import mesh as K, mats
import painting as paint, tower, bastion, shore
NAME, TEX = 'far' if FAR else 'part', HERE / 'tex'; PLACE = Matrix.Translation((OX, OY, 0)) @ Matrix.Rotation(TURN, 4, 'Z'); SIZE = paint.SIZE
ONLY = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
BASE = dict(trim=(.52, .455, .35), crust=(.33, .295, .24), cone=(.52, .455, .35), skirt=(.19, .17, .13), floor=(.55, .49, .39), dark=(.03, .03, .032), glass=(.075, .08, .09), red=(.09, .018, .015), white=(.7, .7, .68), iron=(.04, .04, .045), chain=(.07, .035, .028), timber=(.08, .05, .035), deck=(.23, .20, .16), rail=(.13, .055, .035), sand=(.33, .265, .18), steps=(.42, .385, .31), rock=(.048, .046, .042), cobble=(.070, .066, .058))
def materials():
    M = {}; m = lambda n, **k: M.setdefault(n, mats._material('belem_' + n, tex=TEX, **k))
    if FAR: m('wall', img='far', rough=.92, tint=True); m('plain', rough=.9, tint=True); m('stone', img='far_tile', rough=.92, tint=True)
    else:
        for n, r in dict(wall=.93, trim=.9, crust=.95, skirt=.8, floor=.85, deck=.9, rail=.7, timber=.6, sand=.97, steps=.85, rock=.34, cobble=.8, carved=.9).items(): m(n, img=n, rough=r, tint=True)
        m('cone', img='wall', rough=.93, tint=True); m('room', img='trim', rough=.95, tint=True); m('dark', col=(.012, .012, .013), rough=.95); m('glass', col=(.020, .024, .030), rough=.08); m('red', col=(.060, .014, .011), rough=.7); m('white', col=(.72, .72, .70), rough=.4); m('iron', col=(.05, .05, .055), rough=.6); m('chain', col=(.085, .040, .030), rough=.75)
        nt = M['wall'].node_tree; N = nt.nodes; p = N['Principled BSDF']; src = p.inputs['Base Color'].links[0].from_socket; uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'weather'; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(TEX / 'weather.webp'), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; nt.links.new(uv.outputs[0], t.inputs[0])
        x = N.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; y = N.new('ShaderNodeVectorMath'); y.operation = 'SCALE'; y.inputs['Scale'].default_value = 2; nt.links.new(src, x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(x.outputs[0], y.inputs[0]); nt.links.new(y.outputs[0], p.inputs['Base Color']); M['wall']['plain'] = (src.node.name, src.name)
    for q in M.values(): q.use_backface_culling = True
    return M
def autouv(mat):
    s = SIZE['wall'] if mat == 'stone' else SIZE.get(mat, 2.)
    def f(c, n):
        """Upright faces: along the wall and up, whatever way the wall looks; flat ones from above."""
        h = np.hypot(n[:, 0], n[:, 1]); t = np.c_[-n[:, 1], n[:, 0]] / np.maximum(h, 1e-6)[:, None]; flat = np.abs(n[:, 2]) > .75; return np.where(flat[:, None], c[:, :2], np.c_[(c[:, :2] * t).sum(1), c[:, 2]]) / s
    return f
def sheets(ob):
    """Every face that lies on a big wall finds its place on the weather sheet; the stone picture is locked to the same metres."""
    me = ob.data; wall = [i for i, m in enumerate(me.materials) if m.name == 'belem_wall']
    if not wall: return
    n, k = len(me.loops), len(me.polygons); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); p = co.reshape(-1, 3)[vi]; nn = np.empty(k * 3); me.polygons.foreach_get('normal', nn); c = np.empty(k * 3); me.polygons.foreach_get('center', c); tot = np.empty(k, int); me.polygons.foreach_get('loop_total', tot); mi = np.empty(k, int); me.polygons.foreach_get('material_index', mi)
    pol = np.repeat(np.arange(k), tot); nn, c = nn.reshape(-1, 3), c.reshape(-1, 3); uv = np.zeros(n * 2); L0 = me.uv_layers['UVMap'].data; L0.foreach_get('uv', uv); uv = uv.reshape(-1, 2); wv = np.full((n, 2), (4000. / paint.AW, 1900. / paint.AH)); done = ~np.isin(mi, wall)
    for name, (a, b, deg, y0, y1, z0, z1, X, Y) in paint.SHEETS.items():
        w = math.radians(deg); o, d = np.array((math.cos(w), math.sin(w))), np.array((-math.sin(w), math.cos(w))); q = c[:, :2] - (a, b); y = q @ d; hit = ~done & (nn[:, :2] @ o > .9) & (q @ o < 1.0) & (q @ o > -.6) & (y > y0 - .9) & (y < y1 + .9) & (c[:, 2] > z0 - 1.8) & (c[:, 2] < z1 + .1); done |= hit; l = hit[pol]
        yy, zz = (p[l, :2] - (a, b)) @ d, p[l, 2]; uv[l] = np.c_[yy, zz] / SIZE['wall']; wv[l] = np.c_[(X + (np.clip(yy, y0, y1) - y0) * paint.PX) / paint.AW, (Y + (np.clip(zz, z0, z1) - z0) * paint.PX) / paint.AH]
    if FAR: L0.foreach_set('uv', wv.ravel()); return
    L0.foreach_set('uv', uv.ravel()); me.uv_layers.new(name='weather').data.foreach_set('uv', wv.ravel()); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
STONE = ('trim', 'crust', 'skirt', 'floor', 'steps'); TILE = np.array((.62, .54, .40))      # what the far version draws with the small stone picture, and the mean colour of that picture
def hollows(m):
    """Near version: dirt sits in the hollows and on the tops of carved stone, raised parts are washed pale (photos 36, 170, 200)."""
    v = np.array(m.v, float); use = [(f, a) for f, a in zip(m.f, m.m) if a in ('trim', 'dressed', 'crust')]
    if not use: return m
    t = np.array([(f[0], f[i], f[i + 1]) for f, _ in use for i in range(1, len(f) - 1)]); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); N = np.zeros_like(v); S = np.zeros_like(v); w = np.zeros(len(v)); D = np.zeros(len(v))
    for i in range(3):
        np.add.at(N, t[:, i], n)
        for j in (1, 2): b = t[:, (i + j) % 3]; e = np.linalg.norm(v[b] - v[t[:, i]], axis=1); np.add.at(S, t[:, i], v[b]); np.add.at(w, t[:, i], 1); np.add.at(D, t[:, i], e)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; k = np.maximum(w, 1); c = ((S / k[:, None] - v) * N).sum(1) / (D / k + 1e-6)      # > 0 in a hollow, < 0 on a ridge
    g = (1 - .55 * np.clip(c / .28, 0, 1) + .08 * np.clip(-c / .3, 0, 1)) * (1 - .24 * np.clip((N[:, 2] - .3) / .6, 0, 1) - .20 * np.clip(-N[:, 2] - .4, 0, .6) / .6); m.t = [tuple(np.minimum(1, np.array(a) * b)) if x else a for a, b, x in zip(m.t, g, w > 0)]; return m
def soot(ms, R=1.0, n=24):
    """Old dirt: from every point of the carved stone n rays look round for 1 m; what other stone hides from the rain stays dark (photos 29, 104, 173). Long flat faces are left alone."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V, F, k = [], [], 0
    for m in ms: V += m.v; F += [[k + i for i in f] for f in m.f]; k += len(m.v)
    tree = BVHTree.FromPolygons(V, F); r = np.random.default_rng(29); i = np.arange(n) + .5; z = np.sqrt(1 - i / n); w = i * 2.39996; D = np.c_[np.cos(w) * np.sqrt(1 - z * z), np.sin(w) * np.sqrt(1 - z * z), z]
    for m in ms:
        v = np.array(m.v, float); use = [f for f, a in zip(m.f, m.m) if a in ('trim', 'crust', 'cone')]
        if not use: continue
        t = np.array([(f[0], f[j], f[j + 1]) for f in use for j in range(1, len(f) - 1)]); c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); N = np.zeros_like(v); E = np.zeros(len(v)); O = np.zeros(len(v)); near = np.zeros(len(v)); cnt = np.zeros(len(v))
        for j in range(3): np.add.at(N, t[:, j], c); e = np.linalg.norm(v[t[:, (j + 1) % 3]] - v[t[:, j]], axis=1); np.maximum.at(E, t[:, j], e); np.maximum.at(E, t[:, (j + 1) % 3], e)
        L_ = np.linalg.norm(N, axis=1); ids = np.flatnonzero((L_ > 1e-12) & (E < (3.5 if FAR else 1.6))); N[ids] /= L_[ids][:, None]
        for q in ids:
            a = N[q]; x = np.cross(a, (0, 0, 1.) if abs(a[2]) < .9 else (1., 0, 0)); x /= np.linalg.norm(x); y = np.cross(a, x); s = r.uniform(0, math.tau); cs, sn = math.cos(s), math.sin(s); d = D[:, :1] * (x * cs + y * sn) + D[:, 1:2] * (y * cs - x * sn) + D[:, 2:] * a; p = Vector(v[q] + a * .012); o = 0.
            for b in d.tolist():
                h = tree.ray_cast(p, b, R)[3]
                if h is not None: o += 1 - .5 * h / R
            O[q] = o / n
        for j in range(3): np.add.at(near, t[:, j], O[t[:, (j + 1) % 3]]); np.add.at(cnt, t[:, j], 1)
        O = np.where(cnt > 0, .5 * O + .5 * near / np.maximum(cnt, 1), O); k_ = 1 - .84 * np.clip(1.30 * O - .05, 0, 1) ** .85; hue = np.array((1., .985, .965)); m.t = [tuple(np.array(a) * (b if b > .97 else b * hue)) if u else a for a, b, u in zip(m.t, k_, E > 0)]
def simple(m):
    """Far version: three materials. Carved stone darkens where rain and salt leave their crust: on top and below ledges."""
    c = [None] * len(m.v); v = np.array(m.v, float); up = np.zeros(len(v)); cnt = np.zeros(len(v)); r = np.random.default_rng(5)
    for f, a in zip(m.f, m.m):
        n = np.zeros(3)
        for i in range(1, len(f) - 1): n += np.cross(v[f[i]] - v[f[0]], v[f[i + 1]] - v[f[0]])
        if a in ('trim', 'crust'): up[f] += n[2] / (np.linalg.norm(n) + 1e-9); cnt[f] += 1
    up /= np.maximum(cnt, 1); dirt = (1 - .42 * np.clip(-up, 0, 1) - .30 * np.clip(up, 0, 1)) * r.uniform(.86, 1.04, len(v))
    for f, a in zip(m.f, m.m):
        if a != 'wall':
            for i in f: c[i] = tuple(np.minimum(1, np.array(BASE[a]) * m.t[i] * dirt[i] / (TILE if a in STONE else 1)))
    m.t = [b or a for a, b in zip(m.t, c)]; m.m = ['wall' if a == 'wall' else 'stone' if a in STONE else 'plain' for a in m.m]; m.uv = {}; return m
def simpler(rows):
    """Loose stones far from every place one can stand (eyes.json) use a plainer shape; the tiniest there go."""
    from place import world
    big, mid, _ = shore.TYPES; eyes = np.array(json.loads((HERE / 'eyes.json').read_text())); out = []
    for r in rows:
        d = np.sqrt(((eyes - (*world(r[1], r[2]), r[3])) ** 2).sum(1).min()); i = r[0]
        if d > 18 and max(r[5:8]) < .11: continue
        if i < big and d > 12: i = big + i % mid
        if big <= i < big + mid and d > (7 if r[0] >= big else 22): i = big + mid + i % shore.TYPES[2]
        out.append([i, *r[1:]])
    return out
def main():
    need = ['wall_c', 'weather', 'far_c', 'far_tile_c'] + ([] if FAR else ['trim_c', 'deck_c', 'timber_c', 'cobble_c', 'carved_c'])
    if '--paint' in sys.argv or not all((TEX / f'{n}.webp').exists() for n in need): paint.paint(FAR)
    elif '--pave' in sys.argv and not FAR: paint.pave()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    top = bpy.data.collections.new('torre_belem'); bpy.context.scene.collection.children.link(top); M = materials(); tris = {}; made = []
    def piece(name, *fns, lightmap=True):
        if ONLY and not any(name.startswith(o) for o in ONLY): return
        m = Mesh(); [f(m) for f in fns]; m.m = ['trim' if a == 'dressed' else a for a in m.m]; bad = np.argwhere(~np.isfinite(np.array(m.v, float))); assert not len(bad), (name, 'broken points')
        made.append((name, m, lightmap))
    def finish(name, m, lightmap):
        simple(m) if FAR else hollows(m)
        ob = K.build(m, 'belem_' + name, top, M, autouv, lightmap=lightmap and not FAR); sheets(ob); ob.matrix_world = PLACE; tris[name] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    tower.pieces(piece); bastion.pieces(piece); shore.pieces(piece); soot([m for _, m, _ in made]); [finish(*a) for a in made]
    if not FAR and not ONLY:                                           # loose stones: a few shapes and a list of places, near.js makes the copies
        from place import world
        for i in range(sum(shore.TYPES)): K.build(shore.broken(i), f'belem_stone_{i}', top, M, autouv, lightmap=False)
        rows = simpler(shore.stones()); (HERE / 'stones.json').write_text(json.dumps([[r[0], *(round(float(q), 2) for q in (*world(r[1], r[2]), r[3], r[4] + TURN)), *(round(float(q), 3) for q in r[5:])] for r in rows], separators=(',', ':'))); print('STONES', len(rows))
    print('TRIS', sum(tris.values()), tris); assert not FAR or sum(tris.values()) <= 30000, 'far version too heavy'
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'{NAME}.blend'), compress=True)
    if ONLY: return
    for me in [] if FAR else bpy.data.meshes:                          # half a pixel: the file gets 1.6 MB smaller
        if 'UVMap' in me.uv_layers: d = me.uv_layers['UVMap'].data; q = np.zeros(len(d) * 2, 'f4'); d.foreach_get('uv', q); d.foreach_set('uv', np.round(q * 2048) / 2048)
    if not FAR:                                                        # the browser multiplies the weather sheet itself (near.js)
        w = M['wall']; node, sock = w['plain']; w.node_tree.links.new(w.node_tree.nodes[node].outputs[sock], w.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    bpy.ops.export_scene.gltf(filepath=str(HERE / f'{NAME}.glb'), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); print('GLB', round((HERE / f'{NAME}.glb').stat().st_size / 1e6, 2), 'MB')
if __name__ == '__main__':
    main()
    if '--views' in sys.argv: import look; o, *v = sys.argv[sys.argv.index('--views') + 1].split('/'); look.draw(str(HERE / 'shots' / o), v, FAR, True)
