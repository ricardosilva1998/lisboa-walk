# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The small pieces of 23 December side by side at eye level, to look at them -> parts/trees_lamps/shots/pieces-{1,2}.jpg.
  python3 tools/slot.py blender -b --factory-startup -P parts/trees_lamps/pieces_shot.py"""
import bpy, math, pathlib
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent

def meshes(path):
    """name -> mesh data of one glb (instanced pieces keep their own coordinates)."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(path)); new = [o for o in bpy.data.objects if o not in before]
    out = {}
    for o in new:
        if o.type == 'MESH': out.setdefault(o.data.name.split('.')[0], o.data); out.setdefault(o.name.split('.')[0], o.data)
    for o in new: bpy.data.objects.remove(o)
    return out

# (file, mesh names placed together, x, scale)
ROWS = [
    [('kit_garden', ['stone_bench'], -6.6, 1), ('kit_garden', ['hedge_1m', 'hedge_1m_fringe'], -4.6, 1), ('kit_garden', ['box_ball', 'box_ball_fringe'], -3.2, 1), ('kit_garden', ['garden_lamp'], -2.1, 1),
     ('kit_garden', ['small_bollard'], -1.4, 1), ('kit_garden', ['fence_2m'], .2, 1), ('kit_garden', ['gate_2m'], 2.5, 1), ('lanterns_bairro', ['lantern'], 3.8, 1), ('lanterns_bairro', ['washing_1'], 5.1, 1),
     ('lights_aurea', ['traffic_light'], 6.4, 1), ('cais_things', ['crossing_sign'], 7.2, 1), ('cais_things', ['poster_stand'], 8.1, 1)],
    [('lamps_sao_bento', ['cluster_lamp_115'], -13, 1), ('kit_garden', ['park_lamp'], -10, 1), ('kit_cypress', ['cypress'], -7.5, 1), ('trees_sao_bento', ['lime'], -2.5, 1), ('trees_parque', ['pine'], 5, 1),
     ('duque_things', ['citrus', 'citrus_wood', 'stone_ring'], 11, 1)],
]
for n, (row, cam_y, cam_z, aim_z, lens) in enumerate(zip(ROWS, (-11.5, -27), (1.65, 1.65), (1.3, 5.2), (32, 30))):
    bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene; cache = {}
    for file, names, x, scale in row:
        if file not in cache: cache[file] = meshes(HERE / f'{file}.glb')
        for name in names:
            if name not in cache[file]: print('MISSING', file, name); continue
            o = bpy.data.objects.new(name, cache[file][name]); scene.collection.objects.link(o); o.location = (x, 0, 0); o.scale = (scale,) * 3
    for m in bpy.data.materials:      # the leaf cards are cut out
        if m.use_nodes and 'leaves' in m.name: m.surface_render_method = 'DITHERED'
    g = bpy.data.meshes.new('ground'); g.from_pydata([(-40, -40, -.05), (40, -40, -.05), (40, 40, -.05), (-40, 40, -.05)], [], [(0, 1, 2, 3)]); ground = bpy.data.objects.new('ground', g); scene.collection.objects.link(ground)
    mat = bpy.data.materials.new('g'); mat.use_nodes = True; mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.22, .2, .17, 1); g.materials.append(mat)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.color = (1, .93, .82); sun.angle = .01; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(55), 0, math.radians(35)); scene.collection.objects.link(so)
    world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True; bg = world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.36, .50, .75, 1); bg.inputs['Strength'].default_value = .9
    cam = bpy.data.cameras.new('c'); cam.lens = lens; c = bpy.data.objects.new('c', cam); scene.collection.objects.link(c); scene.camera = c
    c.location = (0 if n == 0 else -1, cam_y, cam_z); c.rotation_euler = (Vector((0 if n == 0 else -1, 0, aim_z)) - c.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.engine = 'BLENDER_EEVEE'; scene.render.resolution_x, scene.render.resolution_y = 1920, 900
    scene.render.image_settings.file_format = 'JPEG'; scene.render.filepath = str(HERE / f'shots/pieces-{n + 1}.jpg'); bpy.ops.render.render(write_still=True); print('shot', n + 1)
