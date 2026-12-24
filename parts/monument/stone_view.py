# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The shaders of stone.py straight on the meshes, without a bake: a look at the stone in under a minute (colours only roughly those of the walk). The marble comes from its tiles in tex/ (run step tex after marble.py). --trial: meshes and pictures of cache/trial_s.
python3 tools/slot.py blender -b --factory-startup -P parts/monument/stone_view.py -- <name> x,y,z,lx,ly,lz,fov,w,h[,stops[,x0,x1,y0,y1]] ...   one pair per picture -> cache/view_<name>.png; the last four: part of the frame, y from below"""
import math, os, pathlib, sys
import bpy
a = sys.argv[sys.argv.index('--') + 1:]; SUN = [float(q) for q in a.pop(0)[4:].split(',')] if a[0].startswith('sun=') else (-.766, -.025, .643)      # sun=x,y,z first: another sun, to compare with a photo
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import build, sheets, stone
if os.path.exists(sheets.CACHE / 'trial_s/low.blend') and '--trial' in a: a.remove('--trial'); sheets.LOW = sheets.CACHE / 'trial_s/low.blend'; build.OUT = sheets.CACHE / 'trial_s'
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
with bpy.data.libraries.load(str(sheets.LOW)) as (src, dst): dst.objects = src.objects
low = {o.name[9:]: o for o in dst.objects}; fine = sheets.fine_objects(); mats = {}
def mat(fn, name):
    if fn not in mats:
        m = bpy.data.materials.new(name); m.use_nodes = True; stone.X.nt = nt = m.node_tree; b = nt.nodes['Principled BSDF']; col, rough, hgt, n = fn(); X = stone.X
        X.put(b.inputs['Base Color'], col); X.put(b.inputs['Roughness'], rough); X.put(b.inputs['Normal'], stone.bump(hgt, n)); mats[fn] = m
    return mats[fn]
FN = dict(apron=stone.apron(), pedestal=stone.LOWER, carving=stone.LOWER, column=stone.COLUMN, figures=stone.COLUMN, capital=stone.COLUMN)
for o, fn in FN.items():
    for ob in fine.get(o) or [low[o]]:
        if ob.name not in s.collection.objects: s.collection.objects.link(ob)
        ob.data.materials.clear(); ob.data.materials.append(mat(fn, o))
m = low['marble']; s.collection.objects.link(m); kind = [0] * len(m.data.polygons); m.data.attributes['kind'].data.foreach_get('value', kind); m.data.materials.clear(); [m.data.materials.append(build.marble_material(k)) for k in 'ab']; m.data.polygons.foreach_set('material_index', kind); m.data.uv_layers['UVMap'].name = 'lightmap'; m.data.uv_layers['tile'].name = 'UVMap'
for o in fine:
    if o not in FN: [bpy.data.objects.remove(x) for x in fine[o]]
s.collection.objects.link(low['letters']); build.OUT = pathlib.Path(build.OUT); [s.collection.objects.link(o) for o in build.plant_objects()]
l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = 4.2; l.data.angle = .009; l.data.color = (1, .96, .90); l.rotation_euler = Vector(SUN).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(l)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.27, .323, .396, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1      # the light a shaded wall gets in glbtest.mjs, measured on a grey plate
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.sensor_fit = 'VERTICAL'
r = s.render; r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
s.cycles.device = 'GPU'; s.cycles.samples = 40; s.cycles.use_denoising = False; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
for name, v in zip(a[::2], a[1::2]):
    v = [float(q) for q in v.split(',')]; c.location = v[:3]; c.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(v[6]); r.resolution_x, r.resolution_y = int(v[7]), int(v[8]); s.view_settings.exposure = v[9] if len(v) > 9 else 0
    r.use_border = r.use_crop_to_border = len(v) > 10
    if len(v) > 10: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = v[10:14]
    r.filepath = str(sheets.CACHE / f'view_{name}.png'); bpy.ops.render.render(write_still=True); print('view', name, flush=True)
