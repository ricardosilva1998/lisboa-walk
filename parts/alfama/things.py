# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees, umbrellas, tables: every kind once in things.glb, the places in data/things.json.   python3 tools/slot.py blender -b --factory-startup -P parts/alfama/things.py
Trees stand where the map has them (natural=tree); before the red palace 5 m from the wall (photo 111). Terraces: photos 31, 111, 1207."""
import json, math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'props'), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
import cafe, trees, zones as Z
from view import inside, floor_z, PLACE
bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.context.scene.collection; R = np.random.default_rng(6); INST, POSTS, OBJ = [], [], {}
def kind(name, meshes):
    if name in OBJ: return name
    e = bpy.data.objects.new(name, None); C.objects.link(e); OBJ[name] = e
    for i, me in enumerate(meshes): o = bpy.data.objects.new(f'{name}_{i}', me); o.parent = e; C.objects.link(o)
    return name
def put(name, x, y, z, rot=0, r=.25, h=2.5): INST.append(dict(node=name, x=round(float(x), 2), y=round(float(y), 2), z=round(float(z), 3), rot=round(float(rot) % 360, 1))); r and POSTS.append([round(float(v), 2) for v in (x, y, r, z, z + h)])
O = json.loads((HERE / 'data/osm.json').read_text()); F = json.loads((HERE / 'data/houses.json').read_text()); spots = [(*n['p'], n['tags']) for n in O['nodes'] if n['tags'].get('natural') == 'tree' and inside(np.array(n['p']), PLACE)]
red = next(f for f in F if f['id'] == 'w98550176_0'); a, b = np.array(red['a']), np.array(red['b']); d = (b - a)/np.hypot(*(b - a)); o = np.array([d[1], -d[0]]); row = [(*(a + d*t + o*6.3), {}) for t in (6, 14.5, 23, 31.5, 40)]; spots += [q for q in row if all(math.hypot(q[0] - s[0], q[1] - s[1]) > 4 for s in spots)]
walls = [(np.array(f['a']), np.array(f['b'])) for f in F]
def clear(p): return min(np.hypot(*(p - (a_ + (b_ - a_)*np.clip(np.dot(p - a_, b_ - a_)/np.dot(b_ - a_, b_ - a_), 0, 1)))) for a_, b_ in walls)
for i, (x, y, t) in enumerate(spots):
    p = np.array([x, y]); g = (t.get('genus', '') + t.get('species', '')).lower(); big = x < 660 and clear(p) > 5.5
    if inside(p, np.array(Z.GARDEN)): continue                                         # the garden has its own planting
    k = i % 3; n = kind(f'palm', trees.washingtonia(0)) if 'washington' in g or 'phoenix' in g else kind(f'plane_{k % 2}', trees.plane(k % 2, height=13., spread=9., clear=3.8, trunk=.22)) if big else kind(f'nettle_{k % 2}', trees.nettle(k % 2, height=6.2, spread=5.6, clear=2.1, trunk=.10)); put(n, x, y, floor_z(x, y) - .05, R.uniform(0, 360))
kind('palm_tall', trees.washingtonia(1)); put('palm_tall', 708.3, -421.6, 32.3, 40, h=6)            # the fan palm in front of the viewpoint (photos 1060, 1175, 1177), beside the wall in Beco de Santa Helena
sys.path.insert(1, str(HERE.parent / 'avenida')); import importlib.util; _s = importlib.util.spec_from_file_location('avenida_things', HERE.parent / 'avenida/things.py'); avenida = importlib.util.module_from_spec(_s); _s.loader.exec_module(avenida)
for i, (x, y, big) in enumerate(((314.8, -583.6, 1), (332.2, -593.2, 0), (337.6, -596.4, 0), (343.2, -598.8, 0), (309.8, -571.0, 0))):      # the square before the Se: crowns in the laser along the retaining wall
    put(kind('plane_0', trees.plane(0, height=13., spread=9., clear=3.8, trunk=.22)) if big else kind('plane_low', trees.plane(1, height=10.3, spread=7.4, clear=3.2, trunk=.17)), x, y, floor_z(x, y, .8) - .05, 70*i)
kiosk = avenida.kiosk(); put(kind('kiosk', kiosk if isinstance(kiosk, (list, tuple)) else [kiosk]), 327.9, -590.2, floor_z(327.9, -590.2, .8), 35, 1.95, 3.)      # map: Quiosque Lisboa
print('trees', len(INST), [(round(s[0]), round(s[1]), s[2].get('species', '')) for s in spots])
cloth = [(.80, .78, .72), (.10, .20, .15)]; U = [kind(f'umbrella_{i}', [cafe.umbrella(size=2.6, edge=2.15, top=2.75, cloth=c)]) for i, c in enumerate(cloth)]; kind('table', [cafe.table(size=.70, cloth=None, bare=(.12, .12, .12), on=())]); kind('chair', [cafe.metal_chair(colour=(.10, .10, .10))])
def set_(x, y, z, turn, um):
    if um is not None: put(U[um], x + .95, y, z, turn, .06)
    put('table', x, y, z, turn, .42, .8)
    for q in range(4):
        if R.random() < .82: w = math.radians(turn + 90*q); put('chair', x - math.sin(w)*.72, y + math.cos(w)*.72, z, turn + 90*q + 180 + R.uniform(-9, 9), .30, .8)
for i, t in enumerate(np.arange(3.2, 45, 3.3)): p = a + d*t + o*(3.0 + .15*(i % 2)); set_(*p, floor_z(*p, .8), math.degrees(math.atan2(d[1], d[0])), (0, 0, 1)[i//5 % 3])                      # before the red palace
for i in range(4):
    for j in range(3): p = np.array([711.5, -375.]) + i*np.array([3.6, -7.0])*.55 + j*np.array([4.0, 2.0]); set_(*p, Z.Z_LOWER, -62, None if (i + j) % 2 else 0)                                    # lower cafe terrace
for i in range(3): p = np.array([655.3, -478.2]) + i*np.array([2.0, -2.5]); set_(*p, floor_z(*p, .8), -50, 0)                                                                              # cafe over the pool
json.dump(dict(instances=INST, posts=POSTS), open(HERE / 'data/things.json', 'w')); tri = {}
for o_ in C.objects:
    if o_.type == 'MESH': o_.data.calc_loop_triangles(); tri[o_.parent.name] = tri.get(o_.parent.name, 0) + len(o_.data.loop_triangles)
print('each', tri, 'in all', sum(tri[i['node']] for i in INST), 'places', len(INST)); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'things.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=str(HERE / 'things.glb'), export_format='GLB', export_image_format='WEBP', export_image_quality=84, export_tangents=False, export_yup=True)
