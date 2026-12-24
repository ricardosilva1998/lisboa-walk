# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""River terminal of Cais do Sodré. From the project folder:
python3 tools/slot.py blender -b --factory-startup -P parts/cais_ferry/build.py             part.blend, part.glb, data/walk.json
... -- --both       near, then far in the same turn. ... -- --far        far.glb (light version) and floor.glb (exact ground for the feet, never drawn)
... -- --shell      shell.glb: the outside towards the station, textured, second half of the light version
... -- --only ft_pier,ft_shell      some modules: cache/some.blend, for look.py.   ... --look <folder> <views|all> [blend] [size]      pictures in the same job (last argument).   Before: paint.py (pictures), zone.py (ground round it)."""
import importlib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fframe import *
ALL = ['ft_pier', 'ft_shore', 'ft_shell', 'ft_inside']
GROUND = dict(square=('paving', (1, 1, 1)), pavement=('paving', (1, 1, 1)), block=('concrete', (.45, .44, .42)), quay=('slabs', (.9, .9, .88)), stone=('stone', (.8, .78, .74)), road=('asphalt', (1, 1, 1)), rail=('gravel', (.70, .66, .62)), park=('grass', (1, 1, 1)), grass=('grass', (1, 1, 1)))
def strip(m):
    """What the simple city loses round our zone, as it was (zone.py)."""
    for kind, *q in json.loads((HERE / 'data/zone.json').read_text())['strip']: p = np.array(q).reshape(3, 3); g = GROUND.get(kind, GROUND['quay']); m.add(p.tolist(), [[0, 1, 2]], g[0], tint=g[1])
def skirt(m):
    """40 cm down along the border with Santos (meet.py), so that no slit shows where their ground lies lower."""
    for kind, *q in json.loads((HERE / 'data/zone.json').read_text()).get('skirt', []): a, b = q[:3], q[3:]; g = GROUND.get(kind, GROUND['quay']); m.add([a, (*a[:2], a[2] - .4), (*b[:2], b[2] - .4), b], [[0, 1, 2, 3]], g[0], tint=g[1])
def feet(mods):
    def f(m):
        for g in mods:
            for q, kind in getattr(g, 'ground', list)(): m.add(q, [list(range(len(q)))], 'planed')      # the one floor kind that sounds like steps: steel and slab
    return f
def main():
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None; b = Build('ferry'); own(b); mods = [importlib.import_module(n) for n in ALL if not only or n in only]
    if SHELL: mods = [importlib.import_module('ft_shell')]
    for m in mods: m.pieces(b)
    if not only and not SHELL: b.piece('ft_strip', strip, skirt, cell=0, weather=False, lightmap=False, far='ground')
    for o in bpy.data.objects:
        if o.name.startswith('cds_brand_'): o.name = o.name[4:]                                          # the public version drops brand_*
    if FAR and not only:
        w = b.piece('ft_feet', lay(feet(mods)), strip, cell=0, weather=False, lightmap=False, far='ground'); b.tris.pop('ft_feet'); [o.select_set(o is w) for o in bpy.context.scene.objects]
        bpy.ops.export_scene.gltf(filepath=str(HERE / 'floor.glb'), use_selection=True, export_format='GLB', export_yup=True, export_normals=False, export_tangents=False); bpy.data.objects.remove(w)
    if SHELL:
        for i in bpy.data.images:
            k = (1024 if i.name.startswith(('cf_board', 'cf_signs')) else 512) / max(*i.size, 1); k < 1 and i.scale(round(i.size[0] * k), round(i.size[1] * k))      # the light form of a place may weigh 3 MB
    n = b.save(HERE / 'cache' if only else HERE, 'shell' if SHELL else 'far' if FAR else 'some' if only else 'part')
    if not only: assert n <= (30000 if FAR else 400000), f'too heavy: {n}'
    if not (FAR or SHELL or only): walk(mods)
    if not (FAR or SHELL or only): import subprocess; subprocess.run(['python3', '-c', f"import sys, pathlib; sys.path.insert(0, {str(HERE.parent / 'east')!r}); from east_public import public; public(pathlib.Path({str(HERE / 'part.glb')!r}), pathlib.Path({str(HERE / 'part_public.glb')!r}))"], check=True)      # what goes online: without the operator's marks
def walk(mods):
    line = lambda l: [[round(float(q), 3) for q in (*W(*a), *W(*e), z0, z1)] for a, e, z0, z1 in l]; pier = importlib.import_module('ft_pier'); w = [q for m in mods for q in line(m.WALLS)]; p = [[round(float(q), 3) for q in (*W(s, t), r, z0, z1)] for m in mods for s, t, r, z0, z1 in m.POSTS]
    (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=w, posts=p, door=line(pier.SEA_DOOR)), separators=(',', ':'))); print('WALK', len(w), 'walls', len(p), 'posts')
if __name__ == '__main__':
    main()
    if '--both' in sys.argv: import subprocess; [subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '--python-exit-code', '1', '-P', __file__, '--', k], check=True) for k in ('--far', '--shell')]      # one turn in the line for all three
    if '--look' in sys.argv: import runpy; i = sys.argv.index('--look'); sys.argv = ['look', '--', *sys.argv[i + 1:]]; runpy.run_path(str(HERE / 'look.py'))
