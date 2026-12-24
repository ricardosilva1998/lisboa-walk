# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Street objects of the square, all from parts/props: the big lamps, the terrace of the kiosk (860), planters at the hall's corners (787). Far: only plain lamp posts."""
import json, math, sys
import bpy
from common import *
W = json.loads((HERE / 'data/walk.json').read_text())
def far(m):
    for x, y, z in W['lamps']: tube(m, [(x, y, z - .1), (x, y, z + 7.2)], .1, 'green', 3); box(m, x - 1.0, x + 1.0, y - .22, y + .22, z + 6.4, z + 7.3, 'green', 0, True)
def place(coll):
    """Linked copies, one mesh each: the viewer draws them in one go. Heights are those of floor.py."""
    sys.path.append(str(HERE.parent / 'props')); import cafe, street_props as sp
    out = []
    def put(me, x, y, z, turn): o = bpy.data.objects.new(f'municipio_{me.name}_{len(out)}', me); o.location = (x, y, z); o.rotation_euler[2] = turn; coll.objects.link(o); out.append(o)
    lamp = sp.square_lamp()
    for x, y, z in W['lamps']: put(lamp, x, y, z, math.pi / 2)
    for name, x, y, z, turn in W['things']:
        me = {'parasol': lambda: sp.parasol(size=3.2), 'table': lambda: cafe.table(round_=True, cloth=None, top=None, on=()), 'chair': sp.folding_chair, 'planter': lambda: sp.planter(length=1., width=1., height=.7, hedge=True, colour=(.018, .018, .02))}[name](); put(me, x, y, z, turn)
    return out
