# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared by all scripts of this part: shapes (parts/carmo/kit.py, parts/buildings/mesh.py), materials, and piece() / save().
A module (station.py, market.py ...) has  FLOOR = ground height there, FLOOR_AT = outline of the test floor, and  def pieces(b): b.piece('station_front', fn, fn2, cell=2.); b.copies('lamp', fn, [(x, y, z, turn)...])
Each fn(m) adds shapes to the Mesh m in project metres (x east, y towards the theatre, z up). Draw a front as (o out, y right, z up) in its own Mesh and place it with stand(m, src, a, b): a = its left end seen from outside.
Colours: every shape takes tint=(r, g, b), linear, multiplied with the picture. Materials: see NEAR below. Use L(near, far) for counts; in the far version every material becomes one vertex colour."""
import importlib.util, math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
for p in ('buildings', 'carmo'): sys.path.insert(0, str(HERE.parent / p))
sys.path.insert(0, str(HERE))
import kit, mesh as K, mats, cds_paint
from kit import *                                                                                       # noqa: F401,F403
from kit import FAR, L, Mesh
_s = importlib.util.spec_from_file_location('carmo_build', HERE.parent / 'carmo/build.py'); carmo = importlib.util.module_from_spec(_s); _s.loader.exec_module(carmo)
carmo.SIZE.clear(); carmo.SIZE.update(cds_paint.SIZE); carmo.SIZE.update(calcada=3., setts=3.)
# name: (picture, roughness, colour of the far version)
PICTURES = dict(stone=('dressed', .85, (.62, .58, .50)), plaster=('plaster', .9, (.80, .80, .80)), concrete=('concrete', .85, (.80, .80, .78)), paving=('paving', .85, (.42, .39, .33)), black=('black', .8, (.055, .055, .057)), grass=('grass', .95, (.10, .15, .045)), gravel=('gravel', .95, (.40, .35, .27)),
    asphalt=('asphalt', .9, (.11, .11, .105)), pink=('pink', .8, (.45, .10, .20)), brick=('brick', .9, (.30, .09, .06)), tile=('canal_new', .85, (.42, .16, .08)), seam=('seam', .5, (.75, .75, .75)), slabs=('slabs', .8, (.52, .48, .40)), lichen=('lichen', .85, (.27, .25, .19)), planks=('planks', .75, (.26, .19, .13)), sett=('sett', .8, (.13, .13, .13)), planed=('planed', .85, (.36, .33, .28)), wet=('planed', .45, (.16, .16, .12)), knots=('knots', .8, (.17, .165, .15)), beach=('beach', .9, (.36, .31, .22)), cobble=('cobble', .8, (.15, .15, .152)), mural=('mural', .85, (.42, .19, .15)))
FLAT = dict(glass=((.022, .027, .031), .05), iron=((.022, .025, .026), .45), dark=((.035, .037, .040), .6), white=((.70, .70, .67), .45), metal=((.30, .31, .32), .4), paint=((1, 1, 1), .55), gloss=((1, 1, 1), .2), room=((.045, .04, .035), .9), dockwater=((.03, .05, .045), .1))     # paint, gloss: colour from tint
TINTED = {'paint', 'gloss', *PICTURES}
KIND = dict(asphalt='asphalt', pink='asphalt', sett='sett', cobble='sett', grass='grass', gravel='loose', beach='loose', planed='steps', wet='steps'); FLOORS = ['ground_' + k for k in ('asphalt', 'sett', 'calcada', 'loose', 'grass', 'steps')]      # what the feet hear; near.js reads it from the material's name
def materials():
    M = {}
    if FAR: M['plain'] = mats._material('cds_plain', rough=.85, tint=True); M.update({k: mats._material('cds_' + k, rough=.9, tint=True) for k in FLOORS}); return M
    for n, (img, r, _) in PICTURES.items(): M[n] = mats._material('cds_' + n, img=img, rough=r, tint=True, tex=(HERE.parent / 'comercio' if n == 'beach' else HERE) / 'tex')      # the same sand as the neighbour's: one beach
    for n, (c, r) in FLAT.items(): M[n] = mats._material('cds_' + n, c, r, tint=n in TINTED)
    M['clearglass'] = mats._material('cds_clearglass', (.86, .93, .95), .03, alpha=.12)
    return M
def simple(m, to='plain'):
    """Far version: one material, colours in the vertices."""
    c = np.array(m.t, float).reshape(-1, 3); done = np.zeros(len(c), bool)
    for f, a in zip(m.f, m.m):
        k = PICTURES[a][2] if a in PICTURES else FLAT.get(a, FLAT['glass'])[0]
        for i in f:
            if not done[i]: c[i] = np.clip(c[i], 0, 1.2) * k if a in TINTED else k; done[i] = True
    m.t = [tuple(x) for x in c]; m.m = [to if to != 'ground' else 'ground_' + KIND.get(a, 'calcada') for a in m.m]; return m
class Build:
    def __init__(s, name):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        if not FAR: cds_paint.everything('--paint' in sys.argv)
        s.name, s.M, s.tris, s.shared = name, materials(), {}, {}; s.top = bpy.data.collections.new('cds_' + name); bpy.context.scene.collection.children.link(s.top)
    def piece(s, name, *fns, cell=2.5, lightmap=True, weather=True, far='plain'):
        """One object. far: material of the far version, 'ground' for what people walk on. cell: big faces are cut to this size so that slow changes of tone show; 0 = leave them."""
        m = Mesh(); [f(m) for f in fns]
        if not m.f: return None
        bad = set(m.m) - set(PICTURES) - set(FLAT) - {'clearglass'}; assert not bad, f'{name}: no such material {bad}'
        if FAR: simple(m, far)
        ob = K.build(m, 'cds_' + name, s.top, s.M, carmo.autouv, lightmap=lightmap and not FAR)
        if weather: carmo.weather(ob, 0 if FAR else cell)
        ob.data.calc_loop_triangles(); s.tris[name] = [len(ob.data.loop_triangles), 1]; return ob
    def copies(s, name, fn, places, cell=0, weather=True):
        """The same mesh at many places [(x, y, z, degrees)...]: fn draws it round (0, 0, 0). The page draws four or more copies as one."""
        from mathutils import Matrix
        first = s.piece(name, fn, cell=cell, weather=weather)
        for i, (x, y, z, w, *k) in enumerate(places):
            ob = first if not i else bpy.data.objects.new(f'{first.name}_{i}', first.data)
            if i: s.top.objects.link(ob)
            ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(w), 4, 'Z') @ Matrix.Scale(k[0] if k else 1, 4)
        s.tris[name][1] = len(places)
    def save(s, folder, stem='part'):
        folder.mkdir(parents=True, exist_ok=True); n = sum(a * b for a, b in s.tris.values()); print('TRIS drawn', n, 'in file', sum(a for a, _ in s.tris.values()), s.tris)
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / f'{stem}.blend'), compress=True); f = folder / f'{stem}.glb'
        bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); print('GLB', f, round(f.stat().st_size / 1e6, 2), 'MB', flush=True); return n
