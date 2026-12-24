# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""train.py with its old rooms as nodes of their own, tried on a copy in memory: train.py itself stays as it is. room_<car>_<level> hangs under the car beside body_<car>_<level> and holds the old room and what shuts the passages between the cars (the dark plane in the bellows, the middle of the end wall).
python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/inside/cascais/split.py ; writes cache/inside/cascais/split.glb (level 0)"""
import pathlib, sys, types
HERE = pathlib.Path(__file__).resolve().parent; VEH = HERE.parents[1]; OUT = VEH / 'cache/inside/cascais'; sys.path[:0] = [str(VEH)]
def source():
    t = (VEH / 'train.py').read_text()
    def cut(a, b, n=1): nonlocal t; assert t.count(a) == n, (t.count(a), a); t = t.replace(a, b)
    cut("way = [(-.55, 1.26), (.55, 1.26), (.55, 3.24), (-.55, 3.24)]; sheet(M, P, [], lambda q", "way = [(-.55, 1.26), (.55, 1.26), (.55, 3.24), (-.55, 3.24)]; sheet(M, P, [] if shut else [way], lambda q")
    cut("def tail(M, y, s):\n", "def tail(M, y, s, shut=True, only=False):\n")
    cut("    M.add(R[-1], [tuple(range(len(q)))], 'gap', np.tile([0, s, 0.], (len(q), 1))); b = Mesh()", "    if shut: M.add(R[-1], [tuple(range(len(q)))], 'gap', np.tile([0, s, 0.], (len(q), 1)))\n    b = Mesh()")
    cut("def body(kind):\n    M = Mesh(); L = LEN[kind]; [side(M, kind, s) for s in (1, -1)]; tail(M, -L / 2, -1);", "def closing(kind):\n    \"\"\"What shuts the passage: the middle of the end wall and the plane in the bellows; hidden together with the old room\"\"\"\n    M = Mesh(); L = LEN[kind]\n    for y, s in ((-L / 2, -1), (L / 2, 1))[:1 if kind == 'cab' else 2]: sheet(M, [(-.55, 1.26), (.55, 1.26), (.55, 3.24), (-.55, 3.24)], [], lambda q, y=y: np.c_[q[:, 0], np.full(len(q), y), q[:, 1]], (0, s, 0), 'metal', lambda q: np.c_[20 + (q[:, 0] + 1.6) * 380, (3.8 - q[:, 1]) * 33]); q = rrect(1.30, 2.24, .10, Q(4, 2, 2)); M.add(np.c_[q[:, 0], np.full(len(q), y + s * (GAP / 2 + .002)), 2.26 + q[:, 1]], [tuple(range(len(q)))], 'gap', np.tile([0, s, 0.], (len(q), 1)))\n    return M\ndef old_room(kind): M = closing(kind); room(M, kind); return M\ndef body(kind):\n    M = Mesh(); L = LEN[kind]; [side(M, kind, s) for s in (1, -1)]; tail(M, -L / 2, -1, LOD[0] > 1);")
    cut("    else: tail(M, L / 2, 1)\n    if LOD[0] < 2: room(M, kind)\n", "    else: tail(M, L / 2, 1, LOD[0] > 1)\n")
    cut("n = lambda q: f'{q}_{i}_{lod}'; obj(lambda: body(kind), ('body', kind), n('body'), (0, 0, 0), car)\n", "n = lambda q: f'{q}_{i}_{lod}'; obj(lambda: body(kind), ('body', kind), n('body'), (0, 0, 0), car)\n        if lod < 2: obj(lambda: old_room(kind), ('room', kind), n('room'), (0, 0, 0), car)\n")
    cut("h = b.overlap(tree(n)); P = at", "h = b.overlap(tree(n)); P = at")
    return t
def module(): m = types.ModuleType('train_split'); m.__file__ = str(VEH / 'train.py'); exec(compile(source(), str(VEH / 'train.py'), 'exec'), m.__dict__); return m
if __name__ == '__main__':
    import bpy
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    A = module(); A.materials(); c = bpy.data.collections.new('level0'); bpy.context.scene.collection.children.link(c); A.build(c, 0)
    try: A.check(c, 0)
    except AssertionError as e: print('CHECK', e)
    (OUT / 'new/out').mkdir(parents=True, exist_ok=True); A.HERE = OUT / 'new'; A.write(); (OUT / 'new/out/train.glb').replace(OUT / 'split.glb'); print('SPLIT', [(o.name, o.parent.name, len(o.data.polygons)) for o in c.objects if o.name[:4] in ('room', 'body')])
