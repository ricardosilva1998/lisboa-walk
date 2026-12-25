# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Low shrubs (clump_2, drawn as "mound" of parts/props/beds.glb, about .75 m round) stay inside their bed: smaller near the kerb, gone where they would become tufts. Run after place.py and statues.py; changes nothing the second time.
uv run -q --with shapely --with numpy python parts/avenida/kerb.py <things.json in> <things.json out>"""
import json, math, sys
import shapely
from shapely import Point, unary_union
from map import su
from plan import plan
R, LEAST = .75, .5
p = plan(); bed = unary_union([p['beds'], p['grass']]).buffer(.02).buffer(-.02); shapely.prepare(bed); edge = bed.boundary; D = json.load(open(sys.argv[1])); less = gone = out = 0
for k in ('clump_2_0', 'clump_2_1'):
    keep = []
    for o in D['things'][k]:
        q = Point(*su(o[0], o[1])); far = edge.distance(q) if bed.contains(q) else 0; out += far == 0; m = math.floor(100 * far / R) / 100 if far else 0
        if m < LEAST: gone += 1; continue
        if m < o[4]: less += 1; o[4] = m
        keep.append(o)
    D['things'][k] = keep
json.dump(D, open(sys.argv[2], 'w')); print('shrubs left', sum(len(D['things'][k]) for k in ('clump_2_0', 'clump_2_1')), 'smaller', less, 'gone', gone, 'of these outside every bed', out)
