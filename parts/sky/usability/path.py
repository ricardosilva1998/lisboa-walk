# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A free way on foot round every wall and post of some places: uv run -q --with numpy --with shapely --with scipy python parts/sky/usability/path.py cais_do_sodre,cais_platforms x,y x,y ...   -> WAY for park.mjs"""
import json, sys, heapq, math, shapely
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
R = 'parts/'; g = []
for p in sys.argv[1].split(','):
    d = json.load(open(f'{R}{p}/data/walk.json'))
    for w in d['walls']: g.append(LineString([w[:2], w[2:4]]).buffer(.42))
    for q in d.get('posts', []) + [t for l in (d['trees'].values() if isinstance(d.get('trees'), dict) else [d.get('trees', [])]) for t in l]: g.append(Point(q[:2]).buffer((q[2] if len(q) > 2 and q[2] < 3 else .3) + .4))
P = [tuple(map(float, a.split(','))) for a in sys.argv[2:]]; T = shapely.STRtree(g); S = .25
hit = lambda s: any(g[i].intersects(s) for i in T.query(s))
def way(a, b):
    k = lambda p: (round(p[0] / S), round(p[1] / S)); A, B = k(a), k(b); D = {A: 0}; back = {}; H = [(0, A)]; seen = {}
    ok = lambda c: seen.setdefault(c, not hit(Point(c[0] * S, c[1] * S)))
    while H:
        _, c = heapq.heappop(H)
        if c == B: break
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                n = (c[0] + i, c[1] + j); e = D[c] + math.hypot(i, j)
                if (i or j) and e < D.get(n, 1e9) and (n == B or ok(n)) and len(D) < 1500000: D[n] = e; back[n] = c; heapq.heappush(H, (e + math.dist(n, B), n))
    else: sys.exit(f'no way from {a} to {b}')
    l = [B]
    while l[-1] != A: l.append(back[l[-1]])
    l = [(x * S, y * S) for x, y in l[::-1]]; o = [l[0]]; i = 0
    while i < len(l) - 1:
        j = len(l) - 1
        while j > i + 1 and hit(LineString([l[i], l[j]])): j -= 1
        o.append(l[j]); i = j
    return o
full = []
for a, b in zip(P, P[1:]): full += way(a, b)[1:]
print(f'START={P[0][0]:g},{P[0][1]:g} WAY=' + json.dumps(full, separators=(',', ':')))
