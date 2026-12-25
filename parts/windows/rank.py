# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# python3 parts/windows/rank.py <site folder> x,y [x,y ...]      which places the page shows in full at a spot (app/places.js: the MOST nearest within FULL, on foot) and which stay simple beside them
import json, sys, math
R, spots = sys.argv[1], [tuple(map(float, a.split(','))) for a in sys.argv[2:]]
def away(P, x, y):
    ins, d = False, 1e9
    for a, b in zip([P[-1]] + P[:-1], P):
        if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: ins = not ins
        u, v = b[0]-a[0], b[1]-a[1]; t = max(0, min(1, ((x-a[0])*u+(y-a[1])*v)/((u*u+v*v) or 1))); d = min(d, math.hypot(x-a[0]-t*u, y-a[1]-t*v))
    return 0 if ins else d
names = json.load(open(f'{R}/app/places.json')); P = {n: json.load(open(f'{R}/parts/{n}/place.json')) for n in names}
for s in spots: print(s, '; '.join(f'{n} {d:.1f} m' for d, n in sorted((away(p['outline'], *s), n) for n, p in P.items() if 'outline' in p)[:7]))
