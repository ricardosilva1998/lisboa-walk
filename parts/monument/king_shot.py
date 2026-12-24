# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test pictures of the finished king (cache/king.npz, tex/king*.webp) in the light of tools/render.py (sky, sun, colour and exposure copied from it), on the real column top
appended from part.blend (read only; plain stand-ins if that fails):  python3 tools/slot.py blender -b --factory-startup -P parts/monument/king_shot.py -- [6 7 8 9 10 11 5 4] [grey]
Writes shots/king-NN-<what>.jpg. `grey` shows the light mesh in plain clay (with its normal map), to judge the form without the paint."""
import fcntl, json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
L = json.loads((ROOT / 'layout.json').read_text()); arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; GREY = 'grey' in arg; EYE = 1.7 - .11      # paving lies 0.11 under the monument's foot
# name: camera, look-at, lens mm, size, extra stops
SHOTS = {6: ('like-photo288', (24.4, -29.1, EYE), (0, .15, 25.6), 320, (853, 1280), 1., None), 7: ('like-photo242', (-3.1, -35.9, EYE), (0.03, .15, 25.65), 320, (853, 1280), 0, None),
         8: ('side-like-photo212', (-52., -30., EYE), (0, .15, 25.6), 460, (853, 1280), 0, None), 9: ('from-the-ground-30m-85mm', (-4., -29.7, EYE), (0, 0, 24.6), 85, (1280, 853), 0, None),
         10: ('from-the-ground-30m-200mm', (-4., -29.7, EYE), (0, .1, 25.2), 200, (853, 1280), 0, None), 11: ('like-photo242-bright-neutral-sky', (-3.1, -35.9, EYE), (0.03, .15, 25.65), 320, (853, 1280), 0, 'white'),
         5: ('back', (4., 30., EYE), (0, .15, 25.6), 250, (853, 1280), 1., None), 4: ('like-photo201', (-105., -235., 40.), (0, .15, 25.7), 2400, (853, 1280), 0, None),
         12: ('front-like-photo215', (3., -38., EYE), (0, .1, 25.75), 330, (853, 1280), 0, None), 13: ('front-right-like-photo201', (-105., -235., 40.), (0, .15, 25.7), 2400, (853, 1280), 0, None),
         14: ('left-side-like-photo288', (24.3, -17.6, EYE), (0, .15, 25.7), 285, (853, 1280), 1., None), 15: ('from-the-ground-30m-85mm', (-4., -29.7, EYE), (0, 0, 24.6), 85, (1280, 853), 0, None),
         16: ('from-the-ground-30m-zoom-200mm', (-4., -29.7, EYE), (0, .1, 25.2), 200, (853, 1280), 0, None)}
# distances fitted to the photos by how much the figure is shortened against the ball's width: 242 about 34 degrees up (36 m), 288 about 31 (38 m, 40 degrees to his left), 212 about 21 (60 m, 60 degrees to his right).
# 06 and the back are shade views: one stop more, as tools/render.py --ev 1. 11 has one bright neutral sky and no sun, as the overcast photo 242.
lock = open(ROOT / '.render.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene

def mesh(name, v, f, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, t)) for t in f]); me.update()
    if uv is not None: me.uv_layers.new(name='UVMap').uv.foreach_set('vector', np.asarray(uv, 'f4').ravel())
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); s.collection.objects.link(o); return o
def plain(name, col, rough=.8, metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
def turned(name, prof, mat, n=64):
    """Body of revolution from (radius, z) pairs."""
    a = np.arange(n) * 2 * np.pi / n + (np.pi / 4 if n == 4 else 0); v = [(r * math.cos(t), r * math.sin(t), z) for r, z in prof for t in a]; f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new(name, me); s.collection.objects.link(o); o.data.materials.append(mat); return o

z = np.load(HERE / 'cache' / 'king.npz'); king = mesh('king', z['v'], z['f'], z['uv']); m = bpy.data.materials.new('king_bronze'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
def tex(name, color): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(HERE / 'tex' / f'{name}.webp')); t.image.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; return t
nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('king_n', False).outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
if GREY: b.inputs['Base Color'].default_value = (.5, .5, .5, 1); b.inputs['Roughness'].default_value = .8
else:
    nt.links.new(tex('king', True).outputs[0], b.inputs['Base Color']); sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex('king_orm', False).outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[1], b.inputs['Roughness']); nt.links.new(sep.outputs[2], b.inputs['Metallic'])
king.data.materials.append(m)
def column_top():
    """The real column top from part.blend (appended, read only): every mesh that reaches above 19.5 m, without the stand-in king. part.blend stands 0.23 higher (paving and apron)."""
    n = 0
    try:
        with bpy.data.libraries.load(str(HERE / 'part.blend')) as (src, dst): dst.objects = list(src.objects)
        for o in dst.objects:
            if o is None: continue
            if o.type != 'MESH' or o.name.lower().startswith('king') or max((o.matrix_world @ Vector(c)).z for c in o.bound_box) < 19.5: bpy.data.objects.remove(o); continue
            s.collection.objects.link(o); o.location.z -= .23; n += 1
    except Exception as e: print('KING: part.blend not usable:', e, flush=True)
    return n
N_TOP = column_top(); print('KING column top from part.blend:', N_TOP, 'objects', flush=True)
if not N_TOP:      # plain stand-ins
    stone = plain('stone', (.62, .60, .55)); bronze = plain('dome', (.105, .043, .032), .5, 0.); g = dict(zc=23.34, r=.672, z0=23.28, top=23.93)
    for o in (turned('dome', [(math.sqrt(max(g['r'] ** 2 - (q - g['zc']) ** 2, 1e-4)), q) for q in np.linspace(g['z0'], g['top'], 24)] + [(0., g['top'])], bronze, 96),
              turned('drum', [(0, 23.30), (.66, 23.30), (.80, 23.24), (.86, 23.1), (.87, 23.0), (.815, 22.98), (.846, 22.88), (.80, 22.80), (.80, 22.2)], stone, 96)): o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    turned('capital', [(.80, 22.2), (1.55, 22.2), (1.6, 21.9), (1.25, 21.3), (1.05, 20.7), (.98, 20.5)], stone, 4); turned('shaft', [(.98, 20.5), (1.12, 6.), (1.5, 5.5), (1.5, 0)], stone)
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -.11)); bpy.context.object.data.materials.append(plain('ground', (.33, .32, .29)))

# light, colour and exposure exactly as tools/render.py
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = 0.06
grey = nt.nodes.new('ShaderNodeRGBToBW'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4
nt.links.new(sky.outputs[0], grey.inputs[0]); nt.links.new(sky.outputs[0], mix.inputs[6]); nt.links.new(grey.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 1000
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dev in p.devices: dev.use = dev.type == 'METAL'
r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 64; s.cycles.time_limit = 20; s.cycles.use_denoising = True; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
for i in ([int(a) for a in arg if a.isdigit()] or [6, 7, 8, 9, 10, 11]):
    name, pos, look, mm, res, ev, sky_ = SHOTS[i]; bg.inputs[1].default_value = 1.1 if sky_ else .06; sun.hide_render = bool(sky_)
    for l in list(bg.inputs[0].links): nt.links.remove(l)
    if sky_: bg.inputs[0].default_value = (.86, .88, .92, 1)
    else: nt.links.new(mix.outputs[2], bg.inputs[0])
    cam.location = pos; cam.data.lens = mm; cam.rotation_euler = (Vector(look) - cam.location).to_track_quat('-Z', 'Y').to_euler(); r.resolution_x, r.resolution_y = res; v.exposure = -0.05 + ev
    r.filepath = str(HERE / 'shots' / f"king-{i:02d}-{'grey-' if GREY else ''}{name}.jpg"); bpy.ops.render.render(write_still=True); print('KING SHOT', r.filepath, flush=True)
