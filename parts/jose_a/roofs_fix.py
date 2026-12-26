# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After parts/roofs/make.py: at the two houses on the corners of Rua do Carrião the map's outline runs up to 0.9 m out past the corner where both fronts meet, and the roof kit closed that with a blank wall over the pavement. Leaves only the corner itself."""
import json, math, pathlib
D = pathlib.Path(__file__).parent / 'data'; R = json.loads((D / 'roofs.json').read_text()); H = {h['id']: h for h in json.loads((D / 'houses.json').read_text())}; n = 0
for r in R:
    for f in r['fronts']:
        for g in r['fronts']:
            c = H[f]['b']
            if f == g or math.dist(c, H[g]['a']) > .05: continue
            keep = [i for i, p in enumerate(r['ring']) if math.dist(p, c) < .06 or math.dist(p, c) > 1.3]; turn = [i for i in keep if math.dist(r['ring'][i], c) < .06]
            if turn and len(keep) < len(r['ring']) and f[:4] == g[:4] and {f + 'l', g + 'l'} & set(r['fronts']):
                n += len(r['ring']) - len(keep); s = list(r['sides']); s[turn[0]] = 'e'; r['sides'] = ''.join(s[i] for i in keep); r['ring'] = [r['ring'][i] for i in keep]
# 120-124: one more such point, half a metre into the pavement. 126-132: the map's outline is only half the house; corners of the city's survey instead
r = next(r for r in R if r['fronts'] == ['e120']); assert r['ring'][0][0] < -145.5; r['ring'], r['sides'] = r['ring'][1:], r['sides'][1:]
r = next(r for r in R if r['fronts'] == ['e126']); r['ring'], r['sides'] = [[-149.6, 754.2], [-145.2, 745.1], [-138.5, 749.2], [-142.3, 758.5]], 'epbp'; [r.pop(k, None) for k in ('chimney', 'light', 'aerial', 'dormers')]
assert n == 4, n; (D / 'roofs.json').write_text(json.dumps(R)); print('corner points of the map dropped:', n)
