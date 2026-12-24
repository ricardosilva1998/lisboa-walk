# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Look at the castle's own trees with tools/render.py's light: python3 tools/slot.py blender -b --factory-startup -P parts/castle/woods_view.py -- --out parts/castle/cache/test/w.png [options of render.py]
Pines near, middle, far; behind them oak, olive, cypress in the three versions."""
import pathlib, sys
import bpy
D = pathlib.Path(__file__).resolve().parent; f = D.parents[1]/'tools/render.py'; sys.path.insert(0, str(D)); src = f.read_text(); cut = 'bpy.ops.render.render('; assert src.count(cut) == 1
def stage():
    import woods, trees; woods.sheet()
    for o in [o for o in bpy.data.objects if o.name.startswith(('ctx', 'square', 'pavement'))]: bpy.data.objects.remove(o)
    make = lambda k, l, v: getattr(woods, k)(l, v) if k in ('pine', 'cypress') else woods.KINDS[k][0](shape=0, level=l, seed=v if l != 'far' else 0, wear=.4, **woods.KINDS[k][1])
    for i, (k, l, v) in enumerate([('pine', 'near', 0), ('pine', 'near', 1), ('pine', 'mid', 0), ('pine', 'far', 0), ('cypress', 'near', 0), ('cypress', 'mid', 0), ('cypress', 'far', 0), ('broad', 'near', 0), ('broad', 'mid', 0), ('olive', 'near', 0)]):
        ms = make(k, l, v); print('TREE', k, l, v, [trees.tris(m) for m in ms], flush=True)
        for me in ms: o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.location = ((0, 18 - 12*i, 0) if i < 4 else (10, 24 - 7.5*(i - 4), 0))
    trees.let_light_through()
exec(compile(src.replace(cut, 'stage(); ' + cut), str(f), 'exec'), {**globals(), '__file__': str(f), '__name__': 'render'})
