# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua Aurea: bridge to the south row's kit (import only), the street's own lines and levels, frames of the two rows. Used by west.py and east.py.
Frame of a house: o = out of the wall, s = to the right, z up from the pavement. West row: s = y. East row: s = -y."""
import sys, pathlib, math, random
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'south')]
import numpy as np, kit, tex, drape
from kit import Mesh, Unit, arc, bpy, box, mould, prism, railing, wall
from openings import balcony, cell, rect, wall_lantern, window          # single names only, never *: the kit's HERE would come with it
HERE = pathlib.Path(__file__).resolve().parent
tex.TEX = HERE / 'tex'; tex.PH = HERE / 'cache/ph'; drape.CACHE = HERE / 'cache'
def ours(*paths):
    """Every file we write goes through here: under parts/aurea or nothing is written."""
    assert HERE.name == 'aurea'
    for p in (*paths, tex.TEX, tex.PH, drape.CACHE): assert pathlib.Path(p).resolve().is_relative_to(HERE), f'would write to {p}, outside {HERE}'
from mathutils import Matrix
T, R = Matrix.Translation, lambda a: Matrix.Rotation(a, 4, 'Z')
BASE = -1.2                                               # foot of every wall, below its own pavement
DRIFT = .0187                                             # the street runs west by this much per metre going south [OSM way 309407908]
WX, EX, Y0 = -42.3, -29.5, -123.6                         # walls at y -123.6 [OSM 96295426, 96297483]
wx = lambda y: WX + DRIFT * (y - Y0); ex = lambda y: EX + DRIFT * (y - Y0)
LEVEL = [(-179, -1.2), (-160, -1.08), (-148, -.97), (-122, .12), (-98, .12)]          # pavement: level with the south row's houses W and S4, then down to the laser's street
pave = lambda y: float(np.interp(y, *zip(*LEVEL)))
FRAME = dict(W=T((WX, Y0, 0)) @ R(-math.atan(DRIFT)) @ T((0, -Y0, 0)), E=T((EX, Y0, 0)) @ R(math.pi - math.atan(DRIFT)) @ T((0, Y0, 0)), G=T((0, 0, 0)))
_shared = {}
def put_unit(u, key, frame, dz, coll, M, sheets={}):
    """One house into the world: merged meshes and shared instances, lifted by dz (= pave at its middle)."""
    F = T((0, 0, dz)) @ FRAME[frame]
    for m in {id(q): q for q in (*u.m.values(), *(q for _, q, _ in u.inst))}.values(): m.t = [tuple(min(1., c) for c in q) for q in m.t]          # the export's 16-bit tones end at 1
    for n, m in u.m.items():
        if m.f and n[:4] != 'far_': ob = kit._build(m, n if n.startswith('brand_') else f'{key}_{n}', coll, M, kit.mats.autouv(sheets), lightmap=n not in ('iron', 'glass')); ob.data.transform(F)
    for n, m, (o, y, z, ang, sy, sz) in u.inst:
        if n not in _shared: ob = kit._build(m, n, coll, M, kit.mats.autouv(sheets), lightmap=False); _shared[n] = ob.data
        else: ob = bpy.data.objects.new(n, _shared[n]); coll.objects.link(ob)
        ob.matrix_world = F @ T((o, y, z)) @ R(math.radians(ang)) @ Matrix.Diagonal((1, sy, sz, 1))
def cornice(m, s0, s1, z, out=.5, mat='stone'):
    """Main cornice, top edge at z."""
    mould(m, [(s0, 0), (s1, 0)], [(0, z - .55), (.06, z - .55), (.08, z - .42), (.20, z - .36), (.24, z - .24), (out - .06, z - .18), (out, z - .12), (out, z), (-.1, z)], mat, caps=True)
if __name__ == '__main__':          # self-check: both frames put a point of the wall on the map's line
    for k, f, g in (('W', wx, 1), ('E', ex, -1)): p = FRAME[k] @ T((0, g * -170., 0)).translation; assert abs(p.x - f(p.y)) < .02 and abs(p.y + 170) < .1, (k, p)
    ours(); print('base ok')
