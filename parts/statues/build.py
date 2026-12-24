# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Recreates the statues from scratch (fixed seeds): blender -b --factory-startup -P parts/statues/build.py [-- figure ...]
Without names it makes every finished figure, about three minutes each; with names only those (one per call keeps a run short). A run leaves its baked masks in
cache/masks/, and `-- <name> repaint` then only paints again (tex.py; `python tex.py <name>` prints the shares without Blender). For each it writes
cache/<name>.npz and tex/<name>{,_n,_orm}.webp, which parts/fountain reads. Then it writes the test scene test/part.blend with the pool figures on plain
blocks where the fountain puts them (and one mermaid apart with the sun on her front, SUN), for tools/render.py --parts statues/test. It never writes parts/statues/part.blend: --parts all would load that as a part."""
import math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import figures, geo, sculpt, tex
FIGURES = ('mermaid', 'triton')
PLACE = (('triton', (0, 180), 150), ('mermaid', (90, 270), 205)); CX, CY, R, TOP = .1, -50.5, 4.6, .12 + .70       # as PLACE in parts/fountain/build.py: directions, turn; fountain centre, distance, block top (0.70 m above the paving since the fountain build of 21:04)

SUN = (-20., -70., 287.)      # a third mermaid away from the fountain, turned so the fixed sun (from the west, 40 degrees high) lights her front from 15 degrees to her right, about as in photo 231 (from 40 degrees her own forearm shades the belly); the south one's front is in shade

def test():
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('statues_test'); bpy.context.scene.collection.children.link(coll)
    stone = geo.material('test_block', color=(.5, .45, .38), rough=.8); c = np.array([(x, y, z) for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'f4') * (.4, .4, TOP - .12) + (0, 0, .12)
    block = geo.mesh('test_block', [dict(v=c, f=[(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], uv=np.zeros((5, 4, 2)))])
    for name, dirs, turn in PLACE:
        if not (geo.CACHE / f'{name}.npz').exists(): continue
        tex.write(name)      # the same paint once more from the saved masks, with the pits of the crust in the normal map (tex.pitted)
        d = np.load(geo.CACHE / f'{name}.npz'); me = geo.mesh(name, [dict(v=d['v'], f=d['f'], uv=d['uv'])], sharp=180); me.materials.append(geo.material(name, *(geo.load_tex(name + x, not x) for x in ('', '_n', '_orm'))))
        for k, a in enumerate(dirs): t = math.radians(a); p = (CX + R * math.cos(t), CY + R * math.sin(t)); geo.obj(f'{name}.{k}', me, coll, loc=(*p, TOP), rot=t - math.pi / 2 + math.radians(turn)); geo.obj(f'block_{name}.{k}', block, coll, stone, loc=(*p, 0), rot=t)
        if name == 'mermaid': geo.obj('mermaid.sun', me, coll, loc=(*SUN[:2], TOP), rot=math.radians(SUN[2])); geo.obj('block_mermaid.sun', block, coll, stone, loc=(*SUN[:2], 0), rot=math.radians(SUN[2]))
    (HERE / 'test').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'test' / 'part.blend'), relative_remap=True)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    paint = 'repaint' in a; a = [x for x in a if x != 'repaint']      # repaint: only tex.py again, from the masks of an earlier run (sculpt.repaint)
    for name in a or FIGURES: sculpt.repaint(name) if paint else sculpt.run(name, *getattr(figures.module(name), 'SIZE', {}).get(name, ()))
    for m in dict.fromkeys(figures.module(n) for n in a or FIGURES): test() if m is figures else m.test()
