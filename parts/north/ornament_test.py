# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The carved ornaments on a plain wall at the real place, front in shade, in the light of tools/render.py; needs no part.blend.
python3 tools/slot.py blender -b --factory-startup -P parts/north/ornament_test.py -- --set garlands,figures [--scale .5] [--samples 48]
Sets: see SETS. Pictures go to cache/orn/. Always prints the triangles of every piece, one and with all copies."""
import argparse, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parents[1] / 'tools/render.py'; OUT = HERE / 'cache/orn'; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
a = argparse.ArgumentParser(); a.add_argument('--set', default='garlands'); a.add_argument('--scale', type=float, default=.5); a.add_argument('--samples', type=int, default=48); q = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
sys.argv = ['blender', '--', '--out', str(OUT / 'x.png'), '--parts', '', '--ev', '2', '--samples', str(q.samples), '--seconds', '25']
R = {'__file__': str(TOOL)}; exec(compile(TOOL.read_text().split('bpy.ops.render.render(write_still=True)')[0], 'render.py', 'exec'), R)
import bpy, numpy as np, build, front, mats, pieces, skin
from mathutils import Vector
from carve import relief
from mesh import Mesh
for o in [o for o in bpy.data.objects if o.name.startswith('ctx') and abs(o.location.y - 114) < 20]: bpy.data.objects.remove(o)
M = mats.materials(HERE / 'tex', {}); relief('mask_a'); M['relief'] = mats._material('relief', rough=.85, img='relief', tint=True, tex=HERE / 'tex'); M['door'] = mats._material('door', (.007, .0072, .0078), .42)
def uv(n): return lambda c, nr: np.where((np.abs(nr) > .7)[:, :1], c[:, 1:], np.where((np.abs(nr) > .7)[:, 1:2], c[:, ::2], c[:, :2])) / 1.7
coll = bpy.data.collections.new('orn'); R['s'].collection.children.link(coll); WALL = (.93, .90, .86); FRIEZE = (.62, .60, .56)
def put(name, m, o, y, z, frame='front', tone=None):
    if set(m.m) == {'relief'}: skin.dress(name, m, frame)
    elif tone: m.t = [tone] * len(m.v)
    else: m.t = [skin.mixed(t, .93) for t in m.t]; skin.hollows(m)
    ob, me = build.make(name, m, build.FRAME[frame], coll, M, uv); ob.location = build.FRAME[frame] @ Vector((o, y, z)); 'lightmap' in me.uv_layers and name != 'wall' and print('LIGHT SHEET', name, build.sheet(me)); return len(me.loop_triangles)
def wall(y0, y1, z0, z1, tone=WALL, frame='front', o=0): m = Mesh(); m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], 'stone'); put('wall', m, 0, 0, 0, frame, tone)
def frame(y, z0, z1, w, k=1.): m = Mesh(); front.panel(m, y, 0, w, z0, z1, k); m.t = [WALL] * len(m.v); put('frame', m, 0, 0, 0, tone=WALL)
def shoot(name, pos, look, mm, res):
    s, c = R['s'], R['cam']; c.location = pos; c.data.lens = mm; c.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x, s.render.resolution_y = (round(v * q.scale) for v in res); s.render.filepath = str(OUT / f'{name}.png'); bpy.ops.render.render(write_still=True); print('RENDERED', name)
def garlands():
    wall(-6, 6, 4, 14)
    for i in range(5): y = (i - 2) * 2.1; frame(y, 10.23, 11.10, 1.74); put(f'garland_{i}', relief(f'garland_{i}'), 0, y, 10.665)
    shoot('garlands', (-1.05, 94.4, 9.4), (-1.05, 99.6, 10.6), 50, (1280, 420)); shoot('garlands_side', (5.2, 94.6, 6.6), (2.5, 99.6, 10.6), 60, (1280, 853))
def figures():
    wall(-6, 6, 12, 19)
    for i, n in enumerate(('night', 'dusk', 'noon', 'dawn')): y, z = (i % 2 - .5) * 2.8, 16.135 - (i // 2) * 1.75; frame(y, z - .715, z + .715, 2.45, 1.2); put(n, relief(n), 0, y, z)
    shoot('figures', (0, 92.6, 13.5), (0, 99.6, 15.26), 44, (1280, 853))
def far():
    """The size they have in 306: pavilion, 90 m away."""
    wall(-6, 6, 4, 19)
    for y, n, g in ((-3, 'night', 'garland_0'), (3, 'dawn', 'garland_1')): frame(y, 15.42, 16.85, 2.45, 1.2); put(n, relief(n), 0, y, 16.135); frame(y, 10.23, 11.10, 1.74); put(g, relief(g), 0, y, 10.665)
    put('mask_b', relief('mask_b'), 0, 0, 16.125); put('cap', pieces.capital(False), 0, 0, 11.5); shoot('far', (0, 9.6, 1.75), (0, 99.6, 13.4), 190, (1280, 853))
def masks():
    wall(-6, 6, 12, 19)
    for i, k in enumerate('abc'): put('mask_' + k, relief('mask_' + k), 0, (i - 1) * 1.1, 16.125)
    shoot('masks', (-.6, 94.6, 14.2), (0, 99.6, 16.1), 62, (1280, 853))
def caps():
    wall(-6, 6, 8, 13); m = Mesh(); pieces.box(m, 0, .25, -.51, .51, 9, 11.1, 'stone', .01); put('shaft', m, 0, -1.2, 0, tone=WALL); put('cap', pieces.capital(False), 0, -1.2, 11.5)
    m = Mesh(); pieces.lathe(m, [(.42, 9), (.42, 11.1)], (0, 0, 0), 'stone', 32); put('column', m, 1.2, 1.2, 0, tone=WALL); put('cap_column', pieces.capital(True), 1.2, 1.2, 11.5)
    shoot('caps', (.9, 95.2, 9.6), (0, 99.2, 11.25), 48, (1280, 720))
def frieze():
    wall(-6, 6, 10, 16, FRIEZE)
    for n, y in (('rosette', -1.61), ('rosette', 1.61), ('leafspan', 0), ('end_l', -2.505), ('end_r', 2.505)): put(n, relief(n), 0, y, 12.5)
    shoot('frieze', (0, 93.8, 10.8), (0, 99.6, 12.5), 42, (1280, 480))
def west():
    wall(-125, -110, 4, 19, WALL, 'west'); put('side_arms', relief('arms'), 0, -117, 12.7, 'west')
    for n, y in (('lyre', -115.2), ('lyre', -118.8), ('wreath', -116.4), ('wreath', -117.6)): put('side_' + n, relief(n), 0, y, 11.3, 'west')
    R['s'].view_settings.exposure -= 2; shoot('west', (-36, 114, 9.5), (-29.9, 117, 12), 38, (1280, 720)); R['s'].view_settings.exposure += 2
def shield():
    m, _ = pieces.door(3.0, [(.35, .77), (.93, 1.92), (2.06, 2.42)]); put('door', m, 0, 0, 1, tone=(1, 1, 1)); wall(-3, 3, 0, 1); shoot('shield', (.2, 97.9, 1.75), (.38, 99.9, 2.35), 45, (900, 900))
COPIES = dict(garland_0=4, garland_1=4, garland_2=5, garland_3=5, garland_4=3, rosette=5, leafspan=4, coffer=40, mask_a=5, mask_b=7, mask_c=4, lyre=12, wreath=8, cap_pilaster=18, cap_column=6, shield=10)
def count():
    from carve import PIECES
    tri = lambda m: sum(len(f) - 2 for f in m.f); n = {k: tri(relief(k)) for k in PIECES}; n.update(cap_pilaster=tri(pieces.capital(False)), cap_column=tri(pieces.capital(True))); m = Mesh(); pieces._shield(m, 0, 0, 0); n['shield'] = tri(m)
    print('ONE', n); print('DIFFERENT', sum(n.values()), 'WITH COPIES', sum(v * COPIES.get(k, 1) for k, v in n.items())); print('MAPS KB', [(f.name, f.stat().st_size // 1000) for f in sorted((HERE / 'tex').glob('relief*'))])
OUT.mkdir(parents=True, exist_ok=True); count(); SETS = q.set.split(',')
for n in SETS:
    if n == 'count': continue
    [bpy.data.objects.remove(o) for o in list(coll.objects)]; globals()[n]()
