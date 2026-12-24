# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The near version. python3 tools/slot.py blender -b --factory-startup -P parts/comercio/build.py   (maps.py and floor.py first)
-> part.glb: every shape once, `<shape>__near` and `<shape>__mid`, at the origin; places.json: where near.js puts them; ground.glb: the floor with all its pictures; part.blend: the whole square put together."""
import importlib.util, json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import bpy, numpy as np
from mathutils import Matrix
import bay as B, maps, mats, tower as T, wings as W; from geo import *
from mesh import build as _build, fuse
_s = importlib.util.spec_from_file_location('arch_build', HERE.parent / 'arch' / 'build.py'); AB = importlib.util.module_from_spec(_s); _s.loader.exec_module(AB); HERE = pathlib.Path(__file__).resolve().parent; AB.HERE = HERE      # cutting, welding, shade and export of the arch, read only
IMG = dict(wall='wall', pier='pier', rust='rust', stone='lioz', crown='crown', field='yellow', plaster='plaster', tile='tiles', tile_new='tiles', tile_old='tiles', arcade='arcade', pale='pale', slab='slab', band='band', sett='sett', road='road', beach='beach', steps='steps', quay='slab', block='lioz'); FINE = ('white', 'green', 'iron', 'glass', 'pane', 'blind', 'day')

def materials():
    mk = lambda n, *a, **k: mats._material('comercio_' + n if n != 'glass' else n, *a, tex=HERE / 'tex', **k); D = {k: mk(v, img=v, rough=.85, tint=True) for k, v in IMG.items()}
    for k, c, r in (('white', (.80, .80, .76), .40), ('green', (.013, .026, .024), .38), ('iron', (.016, .026, .022), .45), ('pane', (.05, .055, .06), .1), ('blind', (.36, .35, .31), .5), ('zinc', (.64, .64, .61), .6), ('hollow', (.07, .062, .05), .95), ('rail', (.36, .34, .32), .32), ('groove', (.03, .028, .026), .9), ('mast', (.16, .165, .17), .5), ('post', (.018, .03, .025), .45), ('lamp', (.62, .60, .52), .3), ('brass', (.30, .20, .075), .35)): D[k] = mk(k, c, r)
    D['day'] = mk('day', (.045, .055, .065), .3); D['glass'] = mk('glass', img='interiors', rough=.03, ior=1.8, wavy=True); return D
def slope(c, n):
    """Metres along the eaves and up a roof slope, whichever way it looks: the rows of tiles stay level."""
    h = np.hypot(n[:, 0], n[:, 1]); h = np.where(h < .05, 1, h); s, t = n[:, 0] / h, n[:, 1] / h; o, y = c[:, 0], c[:, 1]; return np.c_[s * y - t * o, -(s * o + t * y) / np.maximum(abs(n[:, 2]), .5)]
def uvs(mat, lift=0.):
    """lift: the tower's cornice sits that much higher than the wings', whose picture it shares."""
    a, b = maps.SIZE[IMG.get(mat, 'lioz')]
    def f(c, n):
        o, y, z = c.T
        if mat == 'crown': return np.c_[y / a + .5, (z + .25 * np.where(n[:, 2] > .5, o, 0) - maps.Z0 - lift) / b]
        if mat.startswith('tile'): return slope(c, n) / (a, b)
        if mat == 'arcade': return np.c_[y / a + .5, (o - B.CO) / b + .5]
        if mat == 'pier': z = z - B.PLINTH          # a joint lies on top of the plinth
        k = np.abs(n).argmax(1); return np.where((k == 0)[:, None], np.c_[y, z], np.where((k == 1)[:, None], np.c_[o + y, z], np.c_[y, o])) / (a, b) + (.5, 0)
    return f
TILES = dict(tile=(.46, .15, .085), tile_new=(.47, .135, .075), tile_old=(.17, .10, .08))          # sunlit 148,85,70 in photo 116; 2022: old dark tiles west of the arch, new red ones east (480)
def tinted(m):
    m.t = list(m.t)
    for f, k in zip(m.f, m.m):
        if k in TILES:
            for v in f: m.t[v] = TILES[k]
    return m
def piers(m):
    """Stone below the spring of the arches is one block wide."""
    m.m = ['pier' if k == 'wall' and max(m.v[i][2] for i in f) < B.ZS + .01 else k for f, k in zip(m.f, m.m)]; return m
def ready(m, step=1.): return AB.weld(piers(tinted(AB.worn(AB.dense(m, step) if step else m))))
def far_ready(m):
    """Distance shapes: only big walls are cut, or the shade of a window's corners fills the whole strip above it. Mouldings stay whole."""
    out = Mesh(); [out.join(AB.dense(q, 1.6) if big else q) for big, q in m.split(lambda k, c: k in ('wall', 'rust', 'field')).items()]; return ready(out, 0)
def shapes(f):
    """Every shape once; `side` and `trophy` belong to a tower's front, whose middle is the origin."""
    q = W.pieces(f); q['lion'] = lambda: fuse(B.lion(), .02 if f else .05, 1100 if f else 160); q |= dict(tower_front=lambda: T.side(f, True, 0), tower_side=lambda: T.side(f, False, 7), tower=lambda: (m := T.frame_(f), m.join(T.top()))[0], trophy=lambda: fuse(T.trophy(), .028 if f else .05, 7000 if f else 900, 1.1)); return q
def places():
    """[shape, x, y, z, turn, stretch, mirrored]"""
    out = [[n, *p] for n, p in W.layout()[0]]
    for x, y, z, turn, mir in T.PLACES:
        out.append(['tower', x, y, z, turn, 1, mir])
        for k in range(4): t = turn + (-90 if mir else 90) * k; a = math.radians(t); at = lambda o, s: (x + math.cos(a) * o - math.sin(a) * s, y + math.sin(a) * o + math.cos(a) * s); e = T.W2 - 1.0; out.append(['tower_side' if k else 'tower_front', *at(T.W2, 0), z, t, 1, mir]); out.append(['trophy', *at(e, -e if mir else e), z + T.TT, t + (-T.FACES[k] if mir else T.FACES[k]), 1, mir])
    return [[n, *(round(v, 4) for v in p[:5]), bool(p[5])] for n, *p in out]
def leaning(p):
    """For the west wing: how far the piece sinks (wings.sag), and how much more per metre to the south; near.js bends it so."""
    if p[0].startswith(('tower', 'trophy')) or p[1] > -60 or p[2] < -783: return ()
    d = float(W.sag(p[2])); return () if W.sag(p[2] - 2.3) == 0 else (round(d, 4), round(float(W.sag(p[2] - 2.) - W.sag(p[2] + 2.)) / 4, 5))
def upstairs(me, z):
    """Window recesses above z keep more of the sky than the arcades (near.js makes low values dark): their white frames are light in every photo."""
    c = me.color_attributes['Col'].data; q = np.empty(len(c) * 4, np.float32); c.foreach_get('color', q); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); assert len(c) == len(me.vertices); up = v[2::3] > z; q[3::4][up] = .22 + .78 * q[3::4][up]; face = (v[0::3] > -.03) & ~up & (z > 0); q[3::4][face] = .32 + .68 * q[3::4][face]          # the front itself, or the spandrels go dark beside the pale rings
    if z > 0: back = (v[0::3] < B.BACK + .6) & ~up; q[3::4][back] = np.minimum(q[3::4][back], .16)          # or bright patches beside the hoods of the back wall
    if z > 0:          # dirt at the foot of walls, doors and piers, up to about a metre
        low = np.clip((1.15 - v[2::3]) / 1.1, 0, 1); q[0::4] *= 1 - .34 * low; q[1::4] *= 1 - .37 * low; q[2::4] *= 1 - .42 * low
        y, o = v[1::3], v[0::3]; n = .5 + .25 * np.sin(y * 4.3 + o * 2.9) + .25 * np.sin(y * 9.7 - o * 6.1 + 2); foot = np.clip(1 - v[2::3] / (.16 + .55 * n), 0, 1) ** .7          # splashes and shoes: a darker, uneven edge along the floor
        for i, d in enumerate((.42, .46, .52)): q[i::4] *= 1 - d * foot
    c.foreach_set('color', q)
def matrix(p): x, y, z, t, k, mir = p; return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(t), 4, 'Z') @ Matrix.Diagonal((1, -k if mir else k, 1, 1))
CREAM = (1, .96, .87)          # the towers' stone is creamier than the wings' (photos 89, 99)
def roofs(m):
    """Roofs and plain backs of the blocks, in place."""
    for F, *q in W.layout()[1]:
        y0, y1, d = q[:3]; W.placed(m, W.hip(*q), F.at(0)); b = Mesh(); e = -d + .6; b.add([(e, y1 - .5, -1.5), (e, y0 + .5, -1.5), (e, y0 + .5, 16.8), (e, y1 - .5, 16.8)], [[0, 1, 2, 3]], 'plaster'); b.add([(e + .05, y1 - .5, -1.5), (e + .05, y0 + .5, -1.5), (e + .05, y0 + .5, 16.8), (e + .05, y1 - .5, 16.8)], [[3, 2, 1, 0]], 'plaster')          # seen by nobody: faces away from the sun, so it throws the shadow the outer face does not
        b.add([(e, y0 + .5, 16.7), (e, y1 - .5, 16.7), (-.5, y1 - .5, 16.7), (-.5, y0 + .5, 16.7)], [[0, 1, 2, 3]], 'plaster')          # hidden ceiling: the sun came in through the roof slope and out through a small window
        for y, s in ((y0 + .55, -1), (y1 - .55, 1)): b.add([(e, y, -1.5), (-7., y, -1.5), (-7., y, 16.8), (e, y, 16.8)], [[0, 1, 2, 3][::-s]], 'plaster')
        W.placed(m, b, F.at(0))
    return m
def lamps(m, far):
    """The two-lantern lamps of the small objects session (parts/props) on the four spots things.py keeps. Its colours per corner become our two paints; the paper stickers are left out."""
    sys.path.append(str(HERE.parent / 'props')); import street_props as sp
    me = sp.square_lamp(far=far); name = [q.name for q in me.materials]; print('lamp', name, sum(len(p.vertices) - 2 for p in me.polygons)); kind = ['lamp' if 'glass' in q else 'post' if 'worn' in q or 'paint' in q else '' for q in name]
    for x, y, z in np.load(HERE / 'cache/lamps.npy'):
        for k in ('post', 'lamp'): m.add([(x + p.co.x, y + p.co.y, z + p.co.z) for p in me.vertices], [list(p.vertices) for p in me.polygons if kind[p.material_index] == k], k, k == 'post')
def ground(coll, D):
    m = Mesh()
    for name in ('floor', 'things'): z = np.load(HERE / f'cache/{name}.npz'); st = np.r_[0, np.cumsum(z['f'])]; n = len(m.v); m.v += z['v'].tolist(); m.f += [(z['i'][a:b] + n).tolist() for a, b in zip(st, st[1:])]; m.m += [str(k) for k in z['m']]; m.s += [bool(k) for k in z['s']]
    lamps(m, False); m.t = (patchy(m.v) * wet(m.v)).tolist(); out = []
    for k, q in m.split(lambda n, c: n).items(): o = _build(q, f'floor_{k}', coll, D, floor_uvs); o.data.materials[0].name = f'floor_{k}'; out.append(o)
    return out
def wet(v):
    """River side: steps, walls and sand grow dark and green towards the water at -10, the two columns up to 1.5 m above it (photos 501, 538, 653)."""
    v = np.asarray(v, float); s = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); k = (s(-8.75, -9.95, v[:, 2]) * (v[:, 1] < -823.9))[:, None]; c = (np.hypot(np.minimum(abs(v[:, 0] - 15.9), abs(v[:, 0] - 26.77)), v[:, 1] + 872.3) < 1.2) * s(-8.35, -8.6, v[:, 2]); c = c[:, None]; tint = np.where(((v[:, 0] < -1) & (v[:, 1] < -825))[:, None], [.70, .69, .62], [.50, .64, .32]); return (1 + k * (tint - 1)) * (1 - c) + c * np.array([.07, .07, .06])
def patchy(v):
    """Wear over many metres, one tone per corner: the pictures repeat after 5 m and must stay even."""
    x, y = np.asarray(v, float)[:, :2].T; q = sum(np.sin(x * a + y * b + c) for a, b, c in ((.11, .05, 0), (-.07, .16, 2), (.23, -.19, 4), (.31, .37, 1), (-.52, .29, 5))); return np.clip(1 + .028 * q, .85, 1.1)[:, None] * [1, 1, 1] * (1 + .006 * np.sin(x * .09 - y * .13)[:, None] * [1, 0, -1])
def floor_uvs(mat):
    a, b = maps.SIZE[IMG.get(mat, 'slab')]; return lambda c, n: (lambda k: np.where((k == 2)[:, None], c[:, :2], np.where((k == 0)[:, None], c[:, [1, 2]], c[:, [0, 2]])) / (a, b))(np.abs(n).argmax(1))
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; top = bpy.data.collections.new('comercio'); s.collection.children.link(top); D = materials(); P = places(); (HERE / 'places.json').write_text(json.dumps([[*p, *leaning(p)] for p in P], separators=(',', ':'))); kept = {}; drawn = {}; used = set()
    ground_ = ground(top, D); r = Mesh(); [r.join(ready(q, 0)) for q in roofs(Mesh()).split(lambda k, c: k).values()]; house = _build(r, 'roofs', top, D, uvs)          # each colour by itself: a corner shared with plaster bleached the whole roof side
    for level in ('mid', 'near'):
        c = bpy.data.collections.new(level); top.children.link(c); lib = {}
        for n, g in shapes(level == 'near').items():
            m = g(); m = m.split(lambda k, c: k == 'arcade')[False]; m = m if n in ('lion', 'trophy') else (ready if level == 'near' else far_ready)(m); u = (lambda k: uvs(k, 8.7)) if n.startswith('tower') else uvs
            if n.startswith('tower'): m.t = [tuple(a * b for a, b in zip(t, CREAM)) for t in m.t]
            lib[n] = _build(m, f'{n}__{level}', c, D, u); AB.creased(lib[n].data); print(level, n, tris(m), flush=True); drawn[n, level] = tris(m)
        for n, *p in P:
            o = lib[n]
            if (level, n) in used: o = bpy.data.objects.new(n, o.data); c.objects.link(o)
            used.add((level, n)); o.matrix_world = matrix(p)
        bpy.context.view_layer.update(); AB.shade(list(lib.values())); [upstairs(lib[n].data, -99 if n.startswith('tower_') else 7.3) for n in lib if n.startswith(('tower_', 'bay_', 'closed_', 'mouth'))]; c.hide_render = level == 'mid'
        kept |= {(level, n): o for n, o in lib.items()}
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True)
    out = list(kept.values()); [setattr(o, 'matrix_world', Matrix()) for o in out]
    print('TRIANGLES stored', sum(drawn.values()), 'all near', sum(drawn[n, 'near'] for n, *_ in P), 'all mid', sum(drawn[n, 'mid'] for n, *_ in P)); mb = AB.export('part.glb', [*out, house]) + AB.export('ground.glb', ground_); assert mb < 40, mb
if __name__ == '__main__': main()
