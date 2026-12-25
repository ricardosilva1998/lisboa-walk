# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Kiosk on the pavement beside the market (OSM w689516036, a cafe with tables outside; no real name): the shared open kiosk of parts/props/terrace_kit.py, green, with three parasols, tables and chairs of parts/props/cafe.py.
Guessed: its colour and where the tables stand (between the two trees and the market)."""
import math, sys
import bpy
from mathutils import Matrix
from base import *
from things import _ground
sys.path.insert(0, str(HERE.parent / 'props')); import cafe, terrace_kit as tk
AT, FACE = (-692.3, -605.2), 160.                      # middle; degrees its front (+y) is turned
PARASOLS = [(-687.9, -607.6, 10.), (-692.0, -610.6, 40.), (-696.6, -608.8, 75.)]
z = lambda x, y: float(_ground([(x, y)])[0]); Z0 = FLOOR = z(*AT); FLOOR_AT = [(-706, -620), (-678, -620), (-678, -592), (-706, -592)]
WALLS, POSTS = [], [(*AT, 1.45, Z0 - .5, Z0 + 3.), *[(x, y, .3, z(x, y) - .3, z(x, y) + 2.2) for x, y, _ in PARASOLS]]
def pieces(b):
    n = 0
    def put(me, x, y, w, name):
        nonlocal n; ob = bpy.data.objects.new(f'cds_{name}_{n}', me); b.top.objects.link(ob); ob.matrix_world = Matrix.Translation((x, y, z(x, y))) @ Matrix.Rotation(math.radians(w), 4, 'Z'); n += 1
        me.calc_loop_triangles(); t = b.tris.setdefault(name, [len(me.loop_triangles), 0]); t[1] += 1
    put(tk.kiosk((.035, .085, .055), (3, 4, 5), level='far' if FAR else 'near'), *AT, FACE, 'kiosk')
    if FAR: return
    para = cafe.umbrella(size=2.6, cloth=(.74, .70, .60), frame=(.30, .30, .30))
    for x, y, w in PARASOLS: put(para, x, y, w, 'kiosk_parasol')
    chair, tab = cafe.metal_chair(colour=(.08, .16, .11)), cafe.table(cloth=None, bare=(.70, .70, .68), round_=True, foot='pedestal', on=())
    for x, y, w in PARASOLS:
        for s in (-1, 1):
            c = math.radians(w); tx, ty = x + s * .95 * math.cos(c), y + s * .95 * math.sin(c); put(tab, tx, ty, 0, 'kiosk_table')
            for k in (.6 + s * .3, 3.6 - s * .2): put(chair, tx + math.cos(c + k) * .68, ty + math.sin(c + k) * .68, w + math.degrees(k) - 90, 'kiosk_chair')
