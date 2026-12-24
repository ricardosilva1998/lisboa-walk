# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which of our fronts stands flat before a walker? Same rule as app/places.js (show the MOST nearest places in full, a new one must be CLOSER metres nearer): python3 parts/conceicao/seen.py <package site>
Walks our streets both ways and names fronts within 11 m, seen from the street side, whose place is not shown. No browser: loading time is not in it."""
import json, math, pathlib, sys
T = pathlib.Path(sys.argv[1]); MOST, CLOSER, FULL, LIGHT, NEAR = 2, 20, 150, 250, 11
P = {q: json.loads((T / 'parts' / q / 'place.json').read_text())['outline'] for q in json.loads((T / 'app/places.json').read_text()) if q != 'vehicles'}      # vehicles has no full(), it takes none of the two; P = {q: o for q, o in P.items() if o}
OURS = 'conceicao_west conceicao_east juliao_middle nicolau_west nicolau_east rua_comercio_west rua_comercio_east'.split()
F = [(q, f['id'], f['a'], f['b']) for q in OURS for f in json.loads((T / 'parts' / q / 'data/houses.json').read_text())]
def seg(p, a, b): L = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 or 1e-9; t = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L)); return math.hypot(p[0] - a[0] - t * (b[0] - a[0]), p[1] - a[1] - t * (b[1] - a[1]))
def away(o, p):
    n = sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(o, o[1:] + o[:1])); return 0 if n % 2 else min(seg(p, a, b) for a, b in zip(o, o[1:] + o[:1]))
WALKS = {'Conceição': [(-200, -497), (-92, -499.5), (157, -502), (260, -500)], 'São Julião': [(-200, -541), (-105, -541), (157, -545), (260, -545)], 'Comércio': [(-200, -586), (-95, -586), (157, -589), (260, -589)], 'São Nicolau': [(-150, -419), (-73, -419), (161, -422), (260, -420)], 'Áurea': [(-41, -330), (-43, -465), (-45, -607), (-46, -700)], 'Prata': [(104, -330), (101, -465), (100, -608), (99, -700)]}
bad = {}
for name, w in WALKS.items():
    for back in (0, 1):
        r = w[::-1] if back else w; shown = set()
        for a, b in zip(r, r[1:]):
            L = math.dist(a, b)
            for k in range(int(L) + 1):
                p = (a[0] + (b[0] - a[0]) * k / L, a[1] + (b[1] - a[1]) * k / L); e = {q: away(o, p) for q, o in P.items()}
                shown = set(sorted((q for q in e if e[q] < (LIGHT if q in shown else FULL)), key=lambda q: e[q] - (CLOSER if q in shown else 0))[:MOST])
                for q, i, c, d in F:
                    if q not in shown and seg(p, c, d) < NEAR and (d[0] - c[0]) * (p[1] - c[1]) - (d[1] - c[1]) * (p[0] - c[0]) < 0: bad.setdefault((name, 'back' if back else 'forth', q, i), []).append((round(p[0]), round(p[1]), sorted(shown)))
for k, v in bad.items(): print(*k, len(v), 'm, from', v[0], 'to', v[-1][:2])
print(len(bad), 'flat fronts close by'); assert F and P
