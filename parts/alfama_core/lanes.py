# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Handrails on the stairs and wall lanterns in the lanes. Two steps, same file:
$U parts/alfama_core/lanes.py                                                              where they stand -> data/lanes.json (after fronts.py and street_fronts.mjs)
python3 tools/slot.py blender -b --factory-startup -P parts/alfama_core/lanes.py            -> lanes.glb"""
import json, os, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; os.environ['PLACE'] = 'alfama_core'; sys.path[:0] = [str(HERE), str(HERE.parent / 'alfama'), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
def plan():
    import shapely
    from scipy import ndimage as nd
    from shapely.geometry import LineString, Polygon
    from rows import ground, O, PLACE
    import importlib.util; m = importlib.util.spec_from_file_location('core_floors', HERE / 'floors.py'); street_ends = importlib.util.module_from_spec(m); m.loader.exec_module(street_ends); street_ends = street_ends.street_ends
    W = np.load(HERE / 'cache/reach.npz'); X0, Y0, S = W['x']; near = nd.distance_transform_edt(W['R'], return_indices=True); room = near[0]*S; at = lambda p: float(room[min(max(int((p[1] - Y0)/S), 0), room.shape[0] - 1), min(max(int((p[0] - X0)/S), 0), room.shape[1] - 1)]); own = Polygon(PLACE['outline']); rails, lamps = [], []
    for w in O['ways']:
        if w['tags'].get('highway') != 'steps' or len(w['p']) < 2: continue
        c = street_ends(LineString(w['p']), O['ways']).intersection(own)
        for g in getattr(c, 'geoms', [c]):
            if g.geom_type != 'LineString' or g.length < 4: continue
            q = [np.array(g.interpolate(s).coords[0]) for s in np.linspace(.3, g.length - .3, max(3, round(g.length/1.6)))]; free = np.median([at(p) for p in q]); d = np.gradient(np.array(q), axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]
            if free < .5: continue
            if free < 1.35: q = [p + v*max(0, at(p) - .02) for p, v in zip(q, n)]       # narrow: along the wall; wide: in the middle (photos 12 and 72)
            z = [ground(*p) for p in q]
            if all(v is not None for v in z): rails.append([[round(float(v), 2) for v in (*p, h)] for p, h in zip(q, z)])
    F = json.loads((HERE / 'data/street.json').read_text())
    for f in sorted(F, key=lambda f: (-f['L'], f['id'])):
        if f['L'] < 3.5: continue
        a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/f['L']; b_ = f['bays']; y = (b_[0] + b_[1])/2 if len(b_) > 1 else .35; p = a + d*y; h = float(np.interp(y, np.linspace(0, f['L'], len(f['z'])), f['z']))
        if all(np.hypot(*(p - q[0:2])) > 15 or abs(h - q[4]) > 4 for q in lamps): lamps.append([*(round(float(v), 3) for v in (*p, *(d[1], -d[0]), h))])
    import fountain; apron = [round(float(ground(*fountain.at(o, y))), 3) for o, y in fountain.APRON]
    (HERE / 'data/lanes.json').write_text(json.dumps(dict(rails=rails, lamps=lamps, apron=apron))); print(len(rails), 'handrails', round(sum(len(r) for r in rails)*1.6), 'm;', len(lamps), 'wall lanterns'); assert rails and len(lamps) > 20
def make():
    import bpy, math, mats2, mesh
    from elements import lantern
    D = json.loads((HERE / 'data/lanes.json').read_text()); bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.context.scene.collection; M = mats2.materials(); m = mesh.Mesh()
    for r in D['rails']:
        top = [(x, y, z + .92) for x, y, z in r]; mesh.tube(m, top, .024, 'greeniron', 6, True)
        for (x, y, z), t in zip(r, top): mesh.tube(m, [(x, y, z - .12), t], .019, 'greeniron', 5)
    for x, y, ox, oy, z in D['lamps']:
        q = mesh.Mesh(); lantern(q, .62, 0, 0, 1.15); q.v = [(x + ox*o - oy*s, y + oy*o + ox*s, z + 3.35 + h) for o, s, h in q.v]; m.join(q)
    import fountain; fountain.put(m, D['apron'])
    ob = mesh.build(m, 'lanes', C, M, mats2.uvs, lightmap=False); ob.data.calc_loop_triangles(); print('lanes', len(ob.data.loop_triangles), 'triangles'); bpy.ops.export_scene.gltf(filepath=str(HERE / 'lanes.glb'), export_format='GLB', export_yup=True, export_image_format='WEBP', export_image_quality=80); print('GLB', round((HERE / 'lanes.glb').stat().st_size/1e6, 2), 'MB')
if __name__ == '__main__': make() if 'bpy' in sys.modules else plan()
