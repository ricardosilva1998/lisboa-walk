# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test render of this part with a stand-in for the paving round the theatre, which other parts make later. Light, camera and options are those of tools/render.py:
python3 tools/slot.py blender -b --factory-startup -P parts/north/preview.py -- --out <x.png> --parts north --pos=.. --look=.. --mm .. [--photo 306]
--views front,west2 [--scale .5]: several named views of cameras.py in one run; --out is then a folder.
--photo: the exact camera of a photo from cameras.py (no tilt, shifted), for overlay.py."""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parents[1] / 'tools/render.py'; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
photo = None
if '--photo' in sys.argv: i = sys.argv.index('--photo'); photo = sys.argv[i + 1]; del sys.argv[i:i + 2]
names, scale = [], 1.
for k in ('--views', '--scale'):
    if k in sys.argv: i = sys.argv.index(k); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; names, scale = (v.split(','), scale) if k == '--views' else (names, float(v))
code, end = TOOL.read_text().split('bpy.ops.render.render(write_still=True)'); R = {'__file__': str(TOOL)}; exec(compile(code, 'render.py', 'exec'), R)      # takes .render.lock itself: do not lock here too
if 'calcada_square' in R['loaded']:      # the real paving is there: keep only what it does not reach yet, the pavement round the theatre, from the real kerb line on, in the tone of worn paving
    bpy = R['bpy']; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name in ('square', 'pavement', 'pavement_east')]; R['box']('under', -22.4, 23.2, -74.8, 74, -.02, .09, (.35, .34, .31)); line = [(-33.4, 100.5), (-20.4, 88.8), (.2, 84.4), (20.6, 84.6), (27.6, 80.6), (35.6, 80.6), (60, 80.6), (60, 150), (-60, 150), (-60, 105.2), (-33.4, 105.2)]
    me = bpy.data.meshes.new('forecourt'); n = len(line); me.from_pydata([(x, y, z) for z in (-.1, .06) for x, y in line], [], [list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]); m = bpy.data.materials.new('forecourt'); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = (.27, .25, .22, 1); I['Roughness'].default_value = .75; me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new('forecourt', me))
else: R['box']('forecourt', -60, 60, 74, 150, -.02, .12, (.35, .34, .31))
s = R['s']
if photo:
    from mathutils import Matrix, Vector
    from cameras import CAMS, axes
    c = CAMS[photo]; right, down, fwd = (Vector(v) for v in axes(c)); cam = s.camera; cam.matrix_world = Matrix.Translation(c[0]) @ Matrix((right, -down, -fwd)).transposed().to_4x4()
    f, shift, w, h = c[4:]; cam.data.lens = 36 * f / w; cam.data.shift_y = shift / w; s.render.resolution_x, s.render.resolution_y = 1280, round(1280 * h / w)
if names:
    from mathutils import Vector
    from cameras import VIEWS
    ev = s.view_settings.exposure
    for n in names: p, q, mm, (w, h), e = VIEWS[n]; c = s.camera; c.location = p; c.data.lens = mm; c.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x, s.render.resolution_y = round(w * scale), round(h * scale); s.view_settings.exposure = ev + e; s.render.filepath = str(pathlib.Path(R['o'].out).resolve() / (n + '.png')); R['bpy'].ops.render.render(write_still=True); print('RENDERED', n)
    sys.exit()
R['bpy'].ops.render.render(write_still=True); print('RENDERED', R['o'].out)
