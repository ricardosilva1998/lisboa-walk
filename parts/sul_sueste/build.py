# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds Sul e Sueste. From the project folder:
python3 tools/slot.py blender -b --factory-startup -P parts/sul_sueste/build.py -- [--far] [--only station,wings] [--look view,view|all]
Without --only: part.blend, part.glb (--far: far.glb, floor.glb). --only writes to cache/try/. --look also takes pictures (cams.json) into cache/look/."""
import importlib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from base import *
import base
HERE = base.HERE; ALL = ['ground', 'station', 'hall', 'wings', 'terminal', 'things']; opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
def main():
    only = opt('--only'); b = Build('sul_sueste'); own(b); [importlib.import_module(n).pieces(b) for n in (only.split(',') if only else ALL) if (HERE / f'{n}.py').exists()]
    if only and 'ground' not in only: b.piece('testfloor', lambda m: plate(m, [(100, -935), (360, -935), (360, -800), (100, -800)], G0, 'paving'), lightmap=False, cell=0)
    n = b.save(HERE / 'cache/try' if only else HERE, 'far' if FAR else 'part')
    if FAR and not only: assert n <= 30000, f'light version too heavy: {n}'
    if opt('--look'): look(opt('--look'))
def own(b):
    """Pictures and materials only this place has."""
    PICTURES.update(octagon=('octagon', .22, (.62, .55, .46)), greymarble=('greymarble', .35, (.24, .27, .30)), towns=('towns', .3, (.5, .4, .2)), forecourt=('forecourt', .85, (.48, .44, .38)), skylight=('', 1, (.9, .95, 1)), bluetile=('bluetile', .25, (.24, .31, .45)))
    w = base._m.carmo.weather; base._m.carmo.weather = lambda ob, cell: w(ob, cell, .35)      # smooth white plaster: hardly any clouds of grey, the dirt is drawn under the ledges
    if FAR: return
    import sul_paint, mats; sul_paint.everything('--paint' in sys.argv); base._m.carmo.SIZE.update(octagon=1.8, greymarble=2.4, towns=1., forecourt=7.2, bluetile=3.2)
    for n in ('octagon', 'greymarble', 'towns', 'forecourt', 'bluetile'): b.M[n] = mats._material('sul_' + n, img=n, rough=PICTURES[n][1], tint=True, tex=HERE / 'tex')
    b.M['skylight'] = mats._material('sul_skylight', (.8, .87, .92), .6, emit=(.85, .93, 1, 1.6))
def look(which):
    """Cycles pictures under the project's sun."""
    from mathutils import Vector
    V = json.loads((HERE / 'cams.json').read_text()); s = bpy.context.scene; sun_ = Vector(json.loads((HERE.parents[1] / 'layout.json').read_text())['sun']['to_sun_xyz']).normalized()
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; sky = t.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; sky.sun_elevation = math.asin(sun_.z); sky.sun_rotation = math.atan2(sun_.x, sun_.y); t.links.new(sky.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .32
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.2; l.color = (1, .96, .90); l.angle = .0092; o = bpy.data.objects.new('sun', l); o.rotation_euler = sun_.to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
    me = bpy.data.meshes.new('river'); me.from_pydata([(-500, -2500, -10), (1200, -2500, -10), (1200, -926, -10), (-500, -926, -10)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('river'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF'].inputs; q['Base Color'].default_value = (.03, .06, .08, 1); q['Roughness'].default_value = .12; me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('river', me))
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co; c.clip_end = 3000; s.render.engine = 'CYCLES'; s.cycles.samples = 32; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.render.resolution_x, s.render.resolution_y = 1200, 800; s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = .3; s.render.image_settings.file_format = 'JPEG'
    try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; s.cycles.device = 'GPU'
    except Exception as e: print('no GPU:', e)
    out = HERE / 'cache/look'; out.mkdir(parents=True, exist_ok=True)
    for n in V if which == 'all' else which.split(','): eye, to, mm = V[n]; co.location = eye; co.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; s.render.filepath = str(out / f'{n}{"-far" if FAR else ""}.jpg'); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
main()
