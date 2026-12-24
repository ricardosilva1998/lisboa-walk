# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""W5, the white walkway house -> w5.blend, w5.glb: python3 tools/slot.py blender -b --factory-startup -P parts/carmo_streets/west_w5.py [-- quick]
Read from lift-105 (heights, against the walkway floor 31.28 and the eave of E5, +-0.3 m) and 148 (two long balconies one floor apart, the upper one right under the attic; hooks, blank stone over the top windows, reliefs, square windows between flat pillars). The painted stand-in in houses.py has the upper balcony one floor too low.
W4, the same front's last two bays, still comes from parts/carmo/terrace.py (its STREET). Ground floor and lower rows: invented, no photo shows them."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE.parent / 'buildings'), str(HERE)]
import numpy as np
import east as E, elements as el
from mesh import Mesh, box, prism, run, wall
import west
from west import inside, plinth
E.H['W5'] = dict(zs=11.2, top=32.1, plaster='e9e7e0', stone='d8d4ca', base='c9c5ba')
LOWB, UPB, LEDGE, SILL, EAVE, RIDGE = 25.3, 28.5, 32.1, 33.1, 34.9, 37.0
def W5():
    h = E.House('W5'); U = [(i + .5) * h.ln / 5 for i in range(5)]; W = (.80, .79, .75)
    for u, k, kw in zip(U, ('shoes', 'shoes', 'home', 'door', 'hats'), (dict(bars=1), dict(sill=.35, bars=1), {}, {}, dict(sill=.35, bars=1))): w = .62 if k == 'door' else 1.12; E.opening(h, u - w, u + w, h.g(u) + 3.25, k, t=.22, frame='iron', **kw)
    wall(h.m, 0, h.ln, min(h.z) - .9, h.zs, h.holes, 'stone', 3.); h.ops.insert(0, ('stone', (0, h.ln, min(h.z) - .9, h.zs), h.base, (.8, 1.4))); plinth(h, .35)
    for u in U:
        E.win(h, u, 11.5, 13.9, 1.12); E.balcony(h, u - 1.1, u + 1.1, 11.46, 'bars', .55, th=.26); E.win(h, u, 15.6, 17.4, 1.12); E.win(h, u, 19.0, 20.8, 1.12); E.win(h, u, 22.3, 24.0, 1.12)
        for z in (LOWB, UPB): E.win(h, u, z + .04, z + 2.35, 1.12); E.hook(h, u + 1.0, z + .55)
        h.block(0, .035, u - .72, u + .72, UPB + 2.62, UPB + 3.2)      # blank stone over the top windows
    E.upper(h)
    for z in (LOWB, UPB): E.balcony(h, .12, h.ln - .12, z, 'lace', .72, th=.34)
    h.block(0, .06, h.ln - .5, h.ln, 11.2, LEDGE - .2); el.cornice(h, 0, h.ln, LEDGE + .12, .34, .42, rgb='d2cec4')
    o = -.18; m = h.m; ed = [0, *[v for u in U for v in (u - 1.12, u + 1.12)], h.ln]      # attic: reliefs below, wide square panes, flat pillars, lid
    box(m, o - .1, o, 0, h.ln, LEDGE, SILL, 'tint', tint=W); box(m, o - .16, o + .05, 0, h.ln, SILL - .06, SILL + .04, 'tint', .008, tint=W); box(m, o - .2, o, 0, h.ln, EAVE - .32, EAVE, 'tint', tint=W); run(m, [(o, EAVE - .2), (o + .12, EAVE - .16), (o + .22, EAVE - .04), (o + .22, EAVE + .04), (o, EAVE + .06)], 0, h.ln, 'white', step=4)
    for a, b in zip(ed[::2], ed[1::2]): box(m, o - .2, o + .05, a, b, LEDGE, EAVE - .3, 'tint', .008, tint=W)
    for u in U:
        for i in range(4):
            c, z = u - .81 + i * .54, (LEDGE + SILL) / 2 + .02
            for r0, r1, d in ((.25, .19, .035), (.09, 0, .03)): q = lambda r: [(c + r, z), (c, z + 1.3 * r), (c - r, z), (c, z - 1.3 * r)]; [prism(m, [q(r0)[j], q(r0)[(j + 1) % 4]] + ([q(r1)[(j + 1) % 4], q(r1)[j]] if r1 else [(c, z)]), o, o + d, 'tint') for j in range(4)]
        el.glaze(h, u, SILL + .06, 2.2, EAVE - SILL - .42, [(-1.02, 1.02, .06, EAVE - SILL - .5)]); [box(m, o - .1, o - .03, *q, 'white') for q in ((u - 1.12, u - 1.02, SILL, EAVE - .3), (u + 1.02, u + 1.12, SILL, EAVE - .3), (u - 1.02, u + 1.02, SILL, SILL + .12), (u - 1.02, u + 1.02, EAVE - .4, EAVE - .3))]
    for u, e in ((0, -1), (h.ln, 1)): q = [(o, u, LEDGE), (-11.9, u, LEDGE), (-11.9, u, EAVE), (o, u, EAVE)]; m.add(q, [[0, 1, 2, 3][::e]], 'tint', tint=W)      # sides and back of the attic
    m.add([(-11.9, 0, LEDGE), (-11.9, h.ln, LEDGE), (-11.9, h.ln, EAVE), (-11.9, 0, EAVE)], [[0, 3, 2, 1]], 'tint', tint=W); m.add([(-11.9, 0, EAVE), (-11.9, h.ln, EAVE), (-5.2, h.ln - 5.2, RIDGE), (-5.2, 5.2, RIDGE)], [[0, 3, 2, 1]], 'clay', uv=[(0, 0), (2.8, 3.5), (6, 3.5), (8.8, 0)])
    for u, v, e in ((0, 5.2, -1), (h.ln, h.ln - 5.2, 1)): m.add([(.05, u, EAVE + .06), (-11.9, u, EAVE + .06), (-5.2, v, RIDGE)], [[0, 1, 2][::e]], 'clay', uv=[(0, 0), (6.5, 0), (3.2, 3.5)][::e])
    P = [(.05, EAVE + .06), (-5.2, RIDGE)]; E.tiles(m, P, lambda i: 5.2 * i, lambda i: h.ln - 5.2 * i, .3); E.ridge(m, (-5.2, 5.2, RIDGE + .05), (-5.2, h.ln - 5.2, RIDGE + .05)); [E.ridge(m, (0, a, EAVE + .1), (-5.2, b, RIDGE + .05)) for a, b in ((0, 5.2), (h.ln, h.ln - 5.2))]
    for u in (5.6, 8.4): box(m, -4.9, -4.1, u - .5, u + .5, RIDGE - .6, RIDGE + .75, 'grey', .02)      # two grey vents on the ridge (lift-105)
    h.ops += [('drip', 0, h.ln, z, 1.2, .35) for z in (LEDGE - .2, LOWB - .3, UPB - .3)]; inside(h); return h
if __name__ == '__main__': west.main([W5()], 'w5', (92, 125), E.SHOPS)
