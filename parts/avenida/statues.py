# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""War memorial and the statues of parts/memorial, parts/writers and parts/writers_south on the avenue: enters them in data/things.json and place.json, takes the stand-ins, plants and the lamp there out, puts posts round the feet. Changes nothing the second time.
python3 parts/avenida/statues.py [data/things.json place.json]      after place.py (which writes both files anew) and before doubles.py and gaps.py"""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; TF, PF = map(pathlib.Path, sys.argv[1:3]) if len(sys.argv) > 2 else (HERE / 'data/things.json', HERE / 'place.json')
su = lambda x, y: (-.27396 * (x + 192) + .96174 * (y - 480), .96174 * (x + 192) + .27396 * (y - 480))
# x, y, z of our floor, radius of the round post one bumps into
NORTH = [(-437, 1261.9, 36.27, .79), (-423.7, 1221.2, 34.82, .79), (-395, 1273.9, 36.31, .79), (-384, 1232.6, 34.58, .79), (-410.1, 1154, 32.40, .95)]
SOUTH = [(-149.2, 425.1, 6.95, 1.25), (-212.65, 642.73, 11.04, 1.3), (-225, 685.1, 12.67, .5), (-258.6, 795.8, 17.22, .45)]
PALM = (-258.6 - .27396 * 2.5 + .96174 * .8, 795.8 + .96174 * 2.5 + .27396 * .8)      # right behind Chopin (photo; the map's palm at s 324.5)
D = json.loads(TF.read_text()); T = D['things']; feet = NORTH + SOUTH; near = lambda o, r: any(math.hypot(o[0] - x, o[1] - y) < r + q for x, y, _, q in feet)
for k in ('memorial', 'bust'): T.pop(k, None)
gone = {}
for k, L in T.items():
    keep = [o for o in L if not near(o, .5 if k.startswith('clump') else .3 if k == 'litter' else .15)]; gone[k] = len(L) - len(keep); T[k] = keep
print('taken out:', {k: v for k, v in gone.items() if v}); assert all(k.startswith('clump') or k in ('litter', 'lamp') for k, v in gone.items() if v), 'something larger stands in the way'
D['posts'] = [p for p in D['posts'] if not near(p, .15)]
palms = [(math.dist(o[:2], PALM), k, i) for k, L in T.items() if k.startswith('date_palm') for i, o in enumerate(L)]; d, k, i = min(palms); assert d < 8, 'no palm near Chopin'
if d > .01: old = T[k][i][:2]; T[k][i][:2] = [round(v, 2) for v in PALM]; n = sum(math.dist(p[:2], old) < .3 for p in D['posts']); D['posts'] = [[*map(lambda v: round(v, 2), PALM), *p[2:]] if math.dist(p[:2], old) < .3 else p for p in D['posts']]; print(f'palm moved {d:.1f} m, posts with it {n}')
D['posts'] += [[x, y, r, z - .5, z + 3] for x, y, z, r in feet]
at = lambda L: [[x, y] for x, y, *_ in L]; span = lambda L: [round(min(su(x, y)[0] for x, y, *_ in L), 1), round(max(su(x, y)[0] for x, y, *_ in L), 1)]
D['hand'] = [h for h in D['hand'] if h['file'] not in ('memorial', 'statues_north', 'statues_south')] + [{'file': 'memorial', 's': 297.1, 'at': [[-289.94, 761.02]]}, {'file': 'statues_north', 's': 760, 'span': span(NORTH), 'at': at(NORTH)}, {'file': 'statues_south', 's': 160, 'span': span(SOUTH), 'at': at(SOUTH)}]
TF.write_text(json.dumps(D)); P = json.loads(PF.read_text()); P['files'] = list(dict.fromkeys(P['files'] + ['memorial/memorial', 'memorial/memorial_far', 'writers/statues_north', 'writers/statues_north_far', 'writers_south/statues_south', 'writers_south/statues_south_far'])); PF.write_text(json.dumps(P, separators=(',', ':'), ensure_ascii=False))
