# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the built castle in tools/render.py's light, without a browser: python3 tools/slot.py blender -b --factory-startup -P parts/castle/castle_view.py -- --out parts/castle/cache/test/c1 --shots 0,3,8 [--samples 40 --seconds 20 --res 1280x720]
Reads part.glb, patch.glb, trees_near.glb, trees_mid.glb and trees.json; --shots counts the lines of views.json. Not in the picture: the city round it and the weather that near.js paints over the stone."""
import json, math, pathlib, sys
import bpy
from mathutils import Matrix, Quaternion
D = pathlib.Path(__file__).resolve().parent; f = D.parents[1]/'tools/render.py'; src = f.read_text(); cut = 'bpy.ops.render.render(write_still=True)'; assert src.count(cut) == 1
argv = sys.argv; k = argv.index('--shots'); SHOTS = [int(i) for i in argv[k + 1].split(',')]; del argv[k:k + 2]
OUT = pathlib.Path(argv[argv.index('--out') + 1]).resolve(); OUT.mkdir(parents=True, exist_ok=True); argv += ['--parts', '']; VIEWS = json.loads((D/'views.json').read_text())
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(D/name)); return [o for o in set(bpy.data.objects) - old if o.type == 'MESH']
def tint(m):
    """The colours in the corners (damp feet, tones) go over the picture, as in the page."""
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b or not b.inputs['Base Color'].links or any(n.type in ('VERTEX_COLOR', 'ATTRIBUTE') for n in nt.nodes): return
    c = b.inputs['Base Color'].links[0].from_socket; v = nt.nodes.new('ShaderNodeVertexColor'); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(c, x.inputs[6]); nt.links.new(v.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
def stage():
    for o in [o for o in bpy.data.objects if o.name.startswith(('ctx', 'square', 'pavement', 'ground'))]: bpy.data.objects.remove(o)
    load('part.glb'); load('patch.glb'); near, mid = load('trees_near.glb'), load('trees_mid.glb')
    for o in near:
        if o.name.startswith('castle_all'): near.remove(o); break
    kinds = {}
    for o in near + mid: q = o.name.split('_'); kinds.setdefault((q[1], ('near' if o in near else 'mid') + q[2]), []).append(o)
    size = {k: (max(max(c[2] for c in o.bound_box) for o in os), max((max(c[i] for c in o.bound_box) - min(c[i] for c in o.bound_box))/2 for o in os for i in (0, 1))) for k, os in kinds.items()}
    for i, (x, y, z, h, r, kind) in enumerate(json.loads((D/'trees.json').read_text())):
        close = min(math.dist((x, y), VIEWS[s]['pos'][:2]) for s in SHOTS) < 60; key = ('olive' if kind == 'small' else kind, f'near{1 + i % 2}' if close else 'mid1'); high, wide = size[key]
        for o in kinds[key]:
            n = bpy.data.objects.new(f'tree{i}', o.data); bpy.context.scene.collection.objects.link(n); n.matrix_world = Matrix.LocRotScale((x, y, z - .1), Quaternion((0, 0, 1), i*2.4), (r/wide, r/wide, h/high))
    for o in near + mid: bpy.data.objects.remove(o)
    for m in bpy.data.materials: m.use_nodes and tint(m)
    sys.path.insert(0, str(D.parent/'props')); import trees
    for m in bpy.data.materials:
        if m.name.startswith('trees_leaf_'): m['leaf_light'] = trees.LIGHT
    trees.let_light_through()
def shoot(s, cam, r):
    from mathutils import Vector
    for i in SHOTS:
        c = VIEWS[i]; cam.location = c['pos']; cam.data.lens = c.get('mm', 24); cam.data.clip_end = 3000; cam.rotation_euler = (Vector(c['look']) - cam.location).to_track_quat('-Z', 'Y').to_euler(); s.view_settings.exposure = -.05 + c.get('ev', 0); r.filepath = str(OUT/f'v{i:02d}.png'); bpy.ops.render.render(write_still=True); print('SHOT', i, flush=True)
exec(compile(src.replace(cut, 'stage(); shoot(s, cam, r)'), str(f), 'exec'), {**globals(), '__file__': str(f), '__name__': 'render'})
