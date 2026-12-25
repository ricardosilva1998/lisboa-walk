# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the place without the page: preview.py of Terreiro do Trigo (sky, sun and colours of the page) with our files.
uv run -q --with numpy --with shapely --with pyproj --with scipy python parts/monte/context.py ; python3 tools/slot.py blender -b --factory-startup -P parts/monte/preview.py -- [camera ...] [--light] [--samples 40] [--width 1280]   -> shots/v-<camera>.jpg (cams.json)"""
import pathlib
ME = pathlib.Path(__file__).resolve().parent; s_ = (ME.parent / 'terreiro_do_trigo/preview.py').read_text()
def r(a, b):
    global s_; assert s_.count(a) == 1, a; s_ = s_.replace(a, b)
r("HERE = pathlib.Path(__file__).resolve().parent;", "HERE = ME;"); r("(['floor', 'marks_far'] if LIGHT else ['near', '../trees_lamps/trigo_green']) + ['cache/rows']", "['floor', 'trees'] if LIGHT else ['floor', 'part', 'trees']")
r("for o in list(bpy.data.objects):      # both levels", """was = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(HERE.parent / 'trees_lamps/kit_garden.glb')); kit = [o for o in bpy.data.objects if o not in was]; from mathutils import Matrix; bpy.context.view_layer.update()
for n_, rows in json.loads((HERE / 'data/things.json').read_text()).items():
    for o in kit:
        if o.type == 'MESH' and (o.name.split('.')[0] == n_ or o.parent and o.parent.name.split('.')[0] == n_):
            for x_, y_, z_, t_, *_ in rows: c = bpy.data.objects.new('thing', o.data); s.collection.objects.link(c); c.matrix_world = Matrix.Translation((x_, y_, z_)) @ Matrix.Rotation(t_, 4, 'Z') @ o.matrix_world
[setattr(o, 'hide_render', True) for o in kit]; print('kit', sorted({o.name for o in kit})[:20])
for o in list(bpy.data.objects):      # both levels of the trees lie in the file
    if any(q and q.name.split('.')[0].endswith('_far' if not LIGHT else '!') for q in (o, o.parent)) and o not in kit: o.hide_render = True
for o in list(bpy.data.objects):      # both levels""")
exec(compile(s_, 'preview', 'exec'))
