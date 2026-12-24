# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""articulado.py with its old inside as nodes of their own, tried on a copy in memory: articulado.py itself stays as it is.
python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/inside/tram15/split.py ; writes cache/inside/tram15/split.glb (level 0) with articulado_inside_front_0, _middle_0, _rear_0 below the bodies"""
import pathlib, sys, types
HERE = pathlib.Path(__file__).resolve().parent; VEH = HERE.parents[1]; OUT = VEH / 'cache/inside/tram15'; sys.path[:0] = [str(VEH)]
def source():
    t = (VEH / 'articulado.py').read_text()
    def cut(a, b): nonlocal t; assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    # everything that is added while ROOM[0] is on gets a '~' before its material; finish() makes an object of its own from those faces
    cut("class Mesh(Mesh):\n", "ROOM = [False]\ndef room(f, *a, **k):\n    \"\"\"What f adds belongs to the inside: near.js hides it when somebody rides\"\"\"\n    ROOM[0] = not LOD[0]; f(*a, **k); ROOM[0] = False\nclass Mesh(Mesh):\n")
    cut("        return super().add(v, f, mat, n, uv, **k)\n", "        return super().add(v, f, '~' * ROOM[0] + mat, n, uv, **k)\n")
    cut("    at = np.array(at, float); O = kit.Mesh().join(painted(M)", "    if any(m[0] == '~' for m in M.m):\n        A, R = kit.Mesh(), kit.Mesh(); [(setattr(o, 'v', M.v), setattr(o, 'n', M.n), setattr(o, 'uv', M.uv)) for o in (A, R)]\n        for f, m in zip(M.f, M.m): o = R if m[0] == '~' else A; o.f.append(f); o.m.append(m.lstrip('~'))\n        o = finish(A, name, col, at, up, base); finish(R, name.replace('articulado_', 'articulado_inside_'), col, at, o, at); return o\n    at = np.array(at, float); O = kit.Mesh().join(painted(M)")
    cut("    grid(M, [a, b], rows(c, d), lambda *q: 'inner', -.012, back=True); frame(", "    room(grid, M, [a, b], rows(c, d), lambda *q: 'inner', -.012, back=True); frame(")
    cut("grid(o, wy, rows(.36, Z_SILL + .02, Z_WIN - .02, 2.50), lambda *a: 'wall'", "room(grid, o, wy, rows(.36, Z_SILL + .02, Z_WIN - .02, 2.50), lambda *a: 'wall'")
    cut("    if LOD[0] < 2: inside(o, F)\n", "    if LOD[0] < 2: room(inside, o, F)\n")
    cut("    low_floor(M, -Y_MID, Y_MID, .362); ceiling(M, -Y_MID, Y_MID); box(M, (-.80, .80)", "    room(low_floor, M, -Y_MID, Y_MID, .362); room(ceiling, M, -Y_MID, Y_MID); box(M, (-.80, .80)")
    cut("    for s in (-1, 1): box(M, sorted((s * .37, s * 1.13)), (-1.40, 1.40), (.36, .64), 'pod', .01); [seat(M, s * .88, y, .64, f) for y, f in ((-1.12, 1), (-.40, -1), (.40, 1), (1.12, -1))]; poles(M, (-.76, .76), s * .42, -1.7, 1.7, .64)\n",
        "    for s in (-1, 1): room(box, M, sorted((s * .37, s * 1.13)), (-1.40, 1.40), (.36, .64), 'pod', .01); [room(seat, M, s * .88, y, .64, f) for y, f in ((-1.12, 1), (-.40, -1), (.40, 1), (1.12, -1))]; room(poles, M, (-.76, .76), s * .42, -1.7, 1.7, .64)\n")
    return t
def module(): m = types.ModuleType('articulado_split'); m.__file__ = str(VEH / 'articulado.py'); exec(compile(source(), str(VEH / 'articulado.py'), 'exec'), m.__dict__); return m
if __name__ == '__main__':
    import bpy
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    A = module(); A.HERE = OUT / 'new'; A.materials(); c = bpy.data.collections.new('level0'); bpy.context.scene.collection.children.link(c); A.build(c, 0); A.check(c, 0); A.write(list(c.objects), 'split.glb'); f = OUT / 'new/cache/articulado/new/split.glb'; f.replace(OUT / 'split.glb'); print('SPLIT', [(o.name, o.parent.name, len(o.data.polygons)) for o in c.objects if '_inside_' in o.name])
