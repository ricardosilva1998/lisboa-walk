# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the place under the project's sun and sky, trees and house rows included: from part.blend. (Not called look.py: cais_do_sodre has one, and its folder comes first.)
node parts/chiado/rows.mjs parts/alecrim/data/houses.json parts/alecrim/tex/rows.glb --near=-640,-490 --r 95; the same with rows_up.glb --near=-510,-410 --r 100
python3 tools/slot.py blender -b parts/alecrim/part.blend -P parts/alecrim/pictures.py -- square,church      -> shots/<name>.jpg"""
import json, math, pathlib, sys
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
CAMS = {      # eye, look, mm. church and square: as photos 662 and 655
    'church': ((-656.5, -498.5, -5.0), (-684.0, -467.6, 2.6), 27), 'square': ((-671.8, -478.9, -5.0), (-656.1, -493.0, -3.0), 26), 'fountain': ((-647.5, -500.8, -5.0), (-656.1, -493.0, -1.6), 28), 'flank': ((-664.5, -455.5, -5.1), (-684, -455, .5), 22),
    'paulo_west': ((-700, -436, -5.2), (-745, -396, -2.5), 26), 'paulo_east': ((-640, -492, -5.0), (-600, -525, -2), 26), 'alecrim_up': ((-532, -512, 6.4), (-498, -437, 14), 26), 'stephens': ((-581, -512, -3.4), (-556, -462, 5), 24), 'steps': ((-541, -527, 5.2), (-585, -503, -2), 26), 'alecrim_down': ((-464.5, -362, 21.85), (-510, -450, 12), 26), 'quintela': ((-497, -336, 23.0), (-462, -332, 24.5), 24), 'flores': ((-566, -497, .2), (-545, -462, 5), 26),
    'palace': ((-470, -338, 24.4), (-447, -335, 31), 20), 'kiosk': ((-644.5, -491.5, -5.0), (-636.3, -498.0, -4.4), 30), 'star': ((-645, -505, 5.5), (-665, -485, -6.6), 22)}
UP = {'palace', 'stephens', 'alecrim_up', 'alecrim_down', 'quintela', 'flores'}      # these see the houses of rows_up.glb
def look(names, out):
    s = bpy.context.scene; L = json.loads((ROOT / 'layout.json').read_text()); s.render.engine = 'CYCLES'; sets = {}
    for f in ('rows', 'rows_up'):      # houses in full round the square, and round the middle of Rua do Alecrim: both at once would be 120 MB per picture
        rows, had = HERE / f'tex/{f}.glb', set(bpy.data.objects)
        old = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=str(rows))
        for m in set(bpy.data.materials) - old:
            if not m.name.startswith('rows_') or not m.node_tree or 'glass' in m.name: continue
            t = m.node_tree; t.links.new(t.nodes.new('ShaderNodeVertexColor').outputs['Color'], t.nodes['Principled BSDF'].inputs['Base Color'])
        sets[f] = set(bpy.data.objects) - had
    trees = json.loads((HERE / 'data/places.json').read_text())
    with bpy.data.libraries.load(str(HERE.parent / 'cais_do_sodre/trees.blend')) as (src, dst): dst.objects = [o for o in src.objects if '_near_' in o and o.split('_')[0] in trees]
    for o in dst.objects:
        for x, y, z, w, k in trees[o.name.split('_')[0]]: q = bpy.data.objects.new(o.name + '_c', o.data); s.collection.objects.link(q); q.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(w), 4, 'Z') @ Matrix.Scale(k, 4)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .06
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.color = (1, .96, .90); sun.angle = math.radians(.53); o = bpy.data.objects.new('sun', sun); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; cam.clip_end = 2000; s.cycles.samples = 40; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.resolution_x, s.render.resolution_y = 1280, 853; s.view_settings.view_transform = 'AgX'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
    try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(q, 'use', True) for q in p.devices]; s.cycles.device = 'GPU'
    except Exception as e: print('no GPU:', e)
    for n in names or CAMS:
        eye, at, mm = CAMS[n]; [setattr(q, 'hide_render', f != ('rows_up' if n in UP else 'rows')) for f, l in sets.items() for q in l]; co.location = eye; co.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = mm; s.render.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
if __name__ == '__main__': a = [q for q in sys.argv[sys.argv.index('--') + 1:] if q[:2] != '--'] if '--' in sys.argv else []; look(a[0].split(',') if a else None, HERE / 'shots')
