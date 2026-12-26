# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""data/solid.json: the drops and the rail along SCARP (floors.py) added from cache/walls.json. Only needed while fronts.py, which writes the whole file from the same list, does not start (parts/alfama/simple.py wants names of its own study.py): python3 parts/mouraria/scarp_solid.py, after floors.py. Can run twice."""
import json, math, pathlib
HERE = pathlib.Path(__file__).resolve().parent; (ax, ay), (bx, by) = json.loads((HERE / 'cache/plan.json').read_text())['scarp']; L = math.hypot(bx - ax, by - ay); u = ((bx - ax)/L, (by - ay)/L)
off = lambda x, y: abs((x - ax)*u[1] - (y - ay)*u[0]); new = []
for x0, y0, x1, y1, z0, z1, *_ in json.loads((HERE / 'cache/walls.json').read_text()):
    s = ((x0 + x1)/2 - ax)*u[0] + ((y0 + y1)/2 - ay)*u[1]
    if 0 < s < L and max(off(x0, y0), off(x1, y1)) < .2 and math.dist((x0, y0), (x1, y1)) > .05: new.append([round(v, 2) for v in (x1, y1, x0, y0, z0, z1)])      # free side on the left
f = HERE / 'data/solid.json'; d = json.loads(f.read_text()); d['walls'] = [w for w in d['walls'] if not (max(off(*w[:2]), off(*w[2:4])) < .2 and 0 < ((w[0] + w[2])/2 - ax)*u[0] + ((w[1] + w[3])/2 - ay)*u[1] < L)] + new
f.write_text(json.dumps(d, separators=(',', ':'))); print(len(new), 'walls along the scarp of', len(d['walls']))
