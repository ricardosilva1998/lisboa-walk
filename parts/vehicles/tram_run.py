# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The tram for running in the browser, made of the pieces of tram.py: parts/vehicles/tram.glb (near) and tram_light.glb (far). How to move it: "Running the tram" in NOTES.md.
Here the nose looks to +Y (-Z in the browser), x > 0 is the right side with the doors in use; origin on top of the rail, in the middle between the axles.
    blender -b --factory-startup -P parts/vehicles/tram_run.py -- [--light | --near | --walk] [--draft] [--wire 5.8] [--doors 0..1] [--sign 0..3 0..2]
Both land in cache/tram/new/; after a look in the browser (cache/tram/tools/close.mjs) copy them here. --walk: tram_walk.glb, all three levels in one file for the walk's near.js (groups tram_LOD0..2, names end in _0.._2, one set of pictures). --draft: no glb. The last four set the pose in tram_stage/run.blend, for pictures; the files always hold: pole up at 5.80 m, pantograph down, doors shut, lamps dark, PRAZERES 28"""
import json, math, struct, sys
import numpy as np
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import kit, tram as T
from kit import Mesh
V3 = lambda p: np.asarray(p, float) * (-1, -1, 1)      # place in tram.py -> place here
BEND, TIE = V3(T.BEND), Vector((0, -T.TIE, -.05))      # ends of the moving rope: at the roof edge, eye under the pole (in the pole's own frame)
NAMES = {'lamp_head': 'lamp_head', 'lamp_side': 'lamp_day', 'lamp_tail': 'lamp_tail', 'lamp_inside': 'lamp_inside'}
WIRES = np.arange(5.4, 6.301, .1); PAN = .065      # contact strip over the turning point of the pantograph's head

def pantograph(h):
    """Turning angles about x (radians) of lower arm, upper arm and head for the height of the wire over the rail. The head goes straight up and stays level"""
    A, K, H = (V3(p)[1:] for p in (T.FOOT, T.KNEE, T.HEAD)); ang = lambda v: math.atan2(v[1], v[0]); a, b = np.linalg.norm(K - A), np.linalg.norm(H - K); G = np.array([H[0], h - PAN]); d = np.linalg.norm(G - A)
    low = ang(G - A) - math.acos((a * a + d * d - b * b) / (2 * a * d)); knee = A + a * np.array([math.cos(low), math.sin(low)]); low -= ang(K - A); up = ang(G - knee) - ang(H - K); return low, up - low, -up
def pose(col, pole=5.8, swing=0., panto=None, doors=0., roll=0.):
    """pole, panto: height of the wire, None is down; swing: pole to the right, doors: 0 shut to 1 open, roll: forwards; degrees"""
    O = {o.name: o for o in col.objects}; O['pole_foot'].rotation_euler[2] = math.radians(swing); O['pole'].rotation_euler[0] = -T.pole_angle(pole) if pole else -math.radians(T.HOOK)
    for n, a in zip(('pantograph', 'pantograph_upper', 'pantograph_head'), pantograph(panto) if panto else (0, 0, 0)):
        if n in O: O[n].rotation_euler[0] = a
    for n, o in O.items():
        if n[:5] == 'door_': o.rotation_euler[2] = math.radians(o['open_degrees'] * doors)
        if n[:6] == 'wheel_': o.rotation_euler[0] = -math.radians(roll)
    bpy.context.view_layer.update(); r = O['pole_rope']; d = O['body'].matrix_world.inverted() @ (O['pole'].matrix_world @ TIE) - r.location; r.rotation_mode = 'QUATERNION'; r.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); r.scale = 1, 1, d.length; bpy.context.view_layer.update()
def sign(col, front, rear):
    """What offset.y = n / 8 does in the browser"""
    for n, k in (('sign_front', front), ('sign_rear', rear)):
        for u in col.objects[n].data.uv_layers.active.data: u.uv[1] -= k / 8

def materials():
    T.materials(); M = bpy.data.materials
    for old, new in [*(('tram_' + a, b) for a, b in NAMES.items()), ('tram_lamp_turn', 'lamp_indicator_left'), ('tram_lamp_turn', 'lamp_indicator_right'), ('tram_sign', 'sign_front'), ('tram_sign', 'sign_rear')]:
        m = M[old].copy(); m.name = new; kit.MATS[new] = m; i = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        if new[:4] == 'sign': next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE').image = kit.image('tram_signs_c.webp', 'sRGB')
        else: i.default_value = 1.      # so that colour and picture get into the file; dark() switches them off there
def build(col, lod):
    P = T.pieces(lod, (('fl', 'fr', 'rr', 'rl'), ('fr', 'rr'), ())[lod], not lod); body = P['body'][0]
    for n in ('letters', 'wiper'): body.join(P.pop(n)[0]) if n in P else None
    if lod < 2: body.join(T.rope(lod))
    D = {n: (Mesh().join(T.placed(q[0], q[1]), T.TURN), V3(q[1]), *q[2:]) for n, q in P.items()}; kit.SWAP.clear()
    def make(n, name, par=None, origin=(0, 0, 0)):
        M, at, *deg = D[n]; v, u = np.concatenate(M.v), np.concatenate(M.uv); M.m = [NAMES.get(m[5:], f'lamp_indicator_{"right" if v[q[0], 0] > 0 else "left"}' if m == 'tram_lamp_turn' else name if m == 'tram_sign' else m) if m else m for q, m in zip(M.f, M.m)]
        if n[:5] == 'sign_': r = 0 if n == 'sign_front' else 4; u[:, 1] = 1 - (r + 1) / 8 + (u[:, 1] * 2 % 1) / 8; M.uv = [u]
        o = M.obj(name, col, tuple(at - origin), par, ground=None)
        if deg: o['open_degrees'] = deg[0]
        return o
    b = make('body', 'body'); make('inside', 'inside', b) if 'inside' in D else None; make('brand', 'brand_trams', b); make('sign_front', 'sign_front', b); make('sign_rear', 'sign_rear', b); f = make('wheel', 'wheel_front', b); f.location = 0, T.AXLE, T.R_WHEEL; r = bpy.data.objects.new('wheel_rear', f.data); col.objects.link(r); r.parent = b; r.location = 0, -T.AXLE, T.R_WHEEL; f['wheel_radius'] = r['wheel_radius'] = T.R_WHEEL
    for n in D:
        if n[:5] == 'door_': make(n, n[:-1] + {'1': 'wide', '2': 'narrow'}[n[-1]], b)
    e = kit.empty('pole_foot', col, V3(T.PIV)); e.parent = b; make('pole', 'pole', e, V3(T.PIV))
    if lod == 2: M = Mesh(); T.rod(M, [T.EYE_ROPE, T.BEND], .008, 'wire', 3); T.placed(M).obj('rope_low', col, (0, 0, 0), b, ground=None)      # far: no pantograph; its rope hangs straight
    else: l = make('panto_low', 'pantograph', b); u = make('panto_up', 'pantograph_upper', l, V3(T.FOOT)); make('panto_head', 'pantograph_head', u, V3(T.KNEE))
    q = Mesh(); T.rod(q, [(0, 0, 0), (0, 0, 1)], .006 if lod < 2 else .008, 'wire', 6 if lod < 2 else 3); T.placed(q).obj('pole_rope', col, tuple(BEND), b, ground=None); pose(col); return b

def test(col, near):
    """Names and lamps, wheels without wobble, doors that cut nothing, pole and pantograph at every wire height, nothing loose, nothing the wrong way round"""
    bad = []; ok = lambda c, what: c or bad.append(what); O = {o.name: o for o in col.objects}; at = lambda n: np.array([O[n].matrix_world @ v.co for v in O[n].data.vertices]); B = O['body']; doors = [n for n in O if n[:5] == 'door_']
    want = {'body', 'brand_trams', 'sign_front', 'sign_rear', 'wheel_front', 'wheel_rear', 'pole_foot', 'pole', 'pole_rope', 'pantograph', 'pantograph_upper', 'pantograph_head', *(f'door_{c}_{w}' for c in (('fl', 'fr', 'rl', 'rr') if near else ('fr', 'rr')) for w in ('wide', 'narrow')), *(['inside'] if near else [])}; ok(set(O) == want, f'names {set(O) ^ want}')
    lamps = {m.name for n in ('body', 'inside') if n in O for m in O[n].data.materials if m.name[:4] == 'lamp'}; ok(lamps == {*NAMES.values(), 'lamp_indicator_left', 'lamp_indicator_right'}, f'lamps {lamps}'); ok(not [n for n, o in O.items() if o.data and n not in ('body', 'inside') and any(m.name[:4] == 'lamp' for m in o.data.materials)], 'lamp outside the body')
    tree = lambda n: BVHTree.FromPolygons(at(n).tolist(), [tuple(p.vertices) for p in O[n].data.polygons]); body, still = tree('body'), at('body'); mid = lambda n, i, p=None: (still if p is None else p)[list(O[n].data.polygons[i].vertices)].mean(0)
    for n in ('wheel_front', 'wheel_rear'):
        p = np.array([v.co for v in O[n].data.vertices]); box = np.r_[p.min(0), p.max(0)]; print('RUN', n, 'largest radius', np.hypot(p[:, 1], p[:, 2]).max().round(4), 'lowest point', at(n)[:, 2].min().round(4))
        for a in (90, 37, 200): pose(col, roll=a); q = at(n) - np.array(O[n].location); d = np.abs(np.r_[q.min(0), q.max(0)] - box).max(); ok(d < .001, f'{n} wobbles {d:.4f}'); hit = [mid('body', i) for i, _ in body.overlap(tree(n))]; hit = [h for h in hit if np.hypot(*(h - O[n].location)[1:]) > .12]; ok(not hit, f'{n} cuts the body at {np.round(hit[:4], 2).tolist()}')
    for k in (.2, .4, .6, .8, 1):
        pose(col, doors=k); trees = {n: tree(n) for n in doors}
        for n in doors:
            h = np.array(O[n].location); own = at(n); far = lambda p: np.hypot(*(p - h)[:2]) > .045; hit = [mid('body', i).round(2).tolist() for i, j in body.overlap(trees[n]) if far(mid('body', i)) and far(mid(n, j, own))]; ok(not hit, f'{n} at {k:.1f} cuts the body {len(hit)} times, {hit[:5]}'); ok(not [m for m in doors if m > n and trees[m].overlap(trees[n])], f'{n} meets another leaf at {k:.1f}')
    def free():
        """Air round the moving rope, from 5 cm over its bend (there it meets its lower part)"""
        a, b = O['pole_rope'].location, O['pole'].matrix_world @ TIE; return min(body.find_nearest(a.lerp(b, k))[3] for k in np.linspace(.05 / (b - a).length, 1, 200)) - .006
    pose(col, pole=None); ok(free() > .008, f'rope {free():.3f} from the body, pole on its hook'); table = []
    for h in WIRES:
        for swing in (0, 25, -25): pose(col, pole=h, swing=swing, panto=h); z = at('pole')[:, 2].max(); ok(abs(z - h) < .02, f'pole {z:.3f} at {h:.1f}'); r = O['pole_rope'].matrix_world @ Vector((0, 0, 1)) - O['pole'].matrix_world @ TIE; ok(r.length < .001, f'rope off by {r.length:.3f}'); ok(free() > .008, f'rope {free():.3f} from the body, wire {h:.1f}, swing {swing}')
        p = at('pantograph_head'); ok(abs(p[:, 2].max() - h) < .02, f'pantograph {p[:, 2].max():.3f} at {h:.1f}'); top = p[p[:, 2] > h - .03]; ok(np.ptp(top[:, 1]) > .3, 'head not level'); table.append((h, math.degrees(T.pole_angle(h)), *np.degrees(pantograph(h)), p[:, 2].max(), z))
    print('RUN wire, pole, lower arm, upper arm, head (degrees), top of the pantograph, of the pole'); [print('RUN', ' '.join(f'{x:8.2f}' for x in q)) for q in table]
    for kw in (dict(), dict(pole=None, panto=5.8), dict(doors=1.)): pose(col, **kw); l = kit.loose(col, .012); ok(not l, f'loose, {kw}: {l}')
    pose(col); print('RUN size', np.vstack([at(n) for n, o in O.items() if o.data]).min(0).round(3), np.vstack([at(n) for n, o in O.items() if o.data]).max(0).round(3), 'bend of the rope', np.round(BEND, 3))
    try: print('FACING', kit.facing(col))
    except AssertionError as x: bad.append(str(x))
    assert not bad, '\n'.join(bad)
def dark(f):
    """Lamps switched off in the file: their colour is black, the picture of the head lamp stays"""
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n])
    for m in g['materials']:
        if m['name'][:5] == 'lamp_': m['emissiveFactor'] = [0, 0, 0]; m.get('extensions', {}).pop('KHR_materials_emissive_strength', 0)
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, len(b) - n + len(j), len(j), 0x4E4F534A) + j + b[20 + n:])

def write(name):
    for x in bpy.data.objects: x.select_set(True)
    f = T.HERE / f'cache/tram/new/{name}.glb'; f.parent.mkdir(parents=True, exist_ok=True); bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False, export_cameras=False, export_lights=False); dark(f); kit.pack(f); print('WROTE', f, round(f.stat().st_size / 1e6, 2), 'MB'); assert f.stat().st_size < 8e6
def walk(draft):
    bpy.ops.wm.read_factory_settings(use_empty=True); kit.MATS.clear(); materials()
    for lod, most in enumerate((120000, 30000, 6000)):
        c = bpy.data.collections.new(f'level{lod}'); bpy.context.scene.collection.children.link(c); b = build(c, lod); me = [x for x in c.objects if x.data]; n = sum(sum(len(p.vertices) - 2 for p in x.data.polygons) for x in me); print('BUILT level', lod, n, 'triangles,', sum(len(x.data.materials) for x in me), 'draw calls'); assert n < most
        if lod < 2: test(c, lod == 0)
        else: print('FACING', kit.facing(c))
        r = kit.empty(f'tram_LOD{lod}', c, (0, 0, 0)); b.parent = r
        for x in list(c.objects):
            if x != r: x.name = f'{x.name}_{lod}'
    if not draft: write('tram_walk')

def main():
    import argparse; a = argparse.ArgumentParser(); a.add_argument('--light', action='store_true'); a.add_argument('--near', action='store_true'); a.add_argument('--walk', action='store_true'); a.add_argument('--draft', action='store_true'); a.add_argument('--wire', type=float, default=5.8); a.add_argument('--doors', type=float, default=0); a.add_argument('--sign', type=int, nargs=2, default=(0, 0)); o = a.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if o.walk: return walk(o.draft)
    for name, near, most in (('tram', True, 120000), ('tram_light', False, 30000)):
        if o.light and near or o.near and not near: continue
        bpy.ops.wm.read_factory_settings(use_empty=True); kit.MATS.clear(); materials(); c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); body = build(c, int(not near)); me = [x for x in c.objects if x.data]; n = sum(sum(len(p.vertices) - 2 for p in x.data.polygons) for x in me); print('BUILT', name, n, 'triangles,', sum(len(x.data.materials) for x in me), 'draw calls'); assert n < most; test(c, near)
        if not o.draft: write(name)
        if near:      # for our pictures: nose to -Y as in tram.py, lamps as in service
            pose(c, pole=o.wire, doors=o.doors); sign(c, *o.sign); T.cycles_glass(); r = kit.empty('tram_LOD_run', c, (0, 0, 0)); body.parent = r; body.rotation_euler[2] = math.pi
            for m in bpy.data.materials:
                if m.name[:5] == 'lamp_': m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = m['lit_strength'] if m.name in ('lamp_head', 'lamp_tail', 'lamp_inside') else 0
            (T.HERE / 'tram_stage').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(T.HERE / 'tram_stage/run.blend'), compress=True)
if __name__ == '__main__': main()
