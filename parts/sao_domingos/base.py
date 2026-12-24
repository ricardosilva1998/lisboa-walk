# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What every module here shares: the building kit of parts/buildings (imported, never edited), fronts that stand on their line, painted sheets, export.
A module (church.py, palace.py, ...) has make(K): it adds objects through K and returns nothing. Build it with build.py, look at it with preview.py.
Kit frame of a front: o = metres out of the wall, y = to the right seen from the street (0 = left end), z = up, true height."""
import hashlib, json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; KIT = HERE.parent / 'buildings'
for p in (HERE, KIT): sys.path.insert(0, str(p))
import mesh, elements, mats, tex                             # noqa: E402
from mesh import Mesh                                        # noqa: E402
tex.TEX = HERE / 'tex'; tex.PH = KIT / 'cache/ph'
class Front:
    """Wall line from a (left end seen from the street) to b."""
    def __init__(s, a, b): s.a, s.b = np.array(a, float), np.array(b, float); d = s.b - s.a; s.L = float(np.hypot(*d)); s.u = d / s.L; s.n = np.array([s.u[1], -s.u[0]])
    def at(s, o, y, z=0.): return (*(s.a + s.u * y + s.n * o), z)
    def matrix(s): return Matrix(((s.n[0], s.u[0], 0, s.a[0]), (s.n[1], s.u[1], 0, s.a[1]), (0, 0, 1, 0), (0, 0, 0, 1)))
class Kit:
    def __init__(s, name):
        s.name = name; s.coll = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(s.coll); s.sheets, s.facades, s.M, s.lib = {}, {}, None, {}
    def paint(s, b, plaster, px=40, seed=1, tint=False):
        """Paint the sheet of a Building (call after its last block/shape/dirt). b.z0..b.z1, b.y0..b.y1 = the sheet; px per metre, rounded to a power of two, at most 2048. Kept in tex/ until something changes."""
        w, h = (int(2 ** min(11, max(6, round(math.log2(v * px))))) for v in (b.y1 - b.y0, b.z1 - b.z0)); f = HERE / f'tex/facade_{b.key}_c.webp'; k = f.with_suffix('.key'); mark = hashlib.md5(repr((b.y0, b.y1, b.z0, b.z1, w, h, plaster, b.ops, seed)).encode()).hexdigest()
        if not f.exists() or not k.exists() or k.read_text() != mark: tex.facade(b.key, b.y0, b.y1, b.z0, b.z1, w, h, plaster, b.ops, seed); k.write_text(mark)
        s.sheets[b.key] = b; s.facades[f'facade_{b.key}'] = tint; s.M = None
    def material(s, name, *a, **k): s.mats(); s.M[name] = mats._material(f'{s.name}_{name}', *a, tex=HERE / 'tex', **k); s.own = {**getattr(s, 'own', {}), name: s.M[name]}
    def mats(s):
        if s.M is None: s.M = {**mats.materials(HERE / 'tex', s.facades), **getattr(s, 'own', {})}
        return s.M
    def put(s, name, m, F=None, lightmap=True):
        """Mesh -> object, standing on a Front (or at the origin, if the mesh is in world metres already)."""
        if not m.f: return
        o = mesh.build(m, name, s.coll, s.mats(), mats.autouv(s.sheets), lightmap=lightmap)
        if F: o.matrix_world = F.matrix()
        return o
    def copy(s, name, m, F, o, y, z, turn=0.):
        """One more linked copy of a small piece (window, balcony, chair): same name = same mesh, stored once. m: the Mesh, or a function that makes it."""
        if name not in s.lib: s.lib[name] = mesh.build(m() if callable(m) else m, name, s.coll, s.mats(), mats.autouv(s.sheets), lightmap=False).data; bpy.data.objects.remove(bpy.data.objects[name])
        ob = bpy.data.objects.new(name, s.lib[name]); s.coll.objects.link(ob); ob.matrix_world = (F.matrix() if F else Matrix()) @ Matrix.Translation((o, y, z)) @ Matrix.Rotation(turn, 4, 'Z'); return ob
    def building(s, b, F, wall=None):
        """Put what a kit Building collected: stone and wall (b.m), iron, glass, window copies."""
        s.put(f'{b.key}_wall', b.m, F); s.put(f'{b.key}_iron', b.iron, F, lightmap=False); s.put(f'{b.key}_glass', b.glass, F, lightmap=False)
        for m, n, y, z, *o in b.inst: s.copy(n, m, F, o[0] if o else 0., y, z)
