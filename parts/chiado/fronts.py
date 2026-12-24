# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which fronts there are: every edge of a house outline that looks onto a street, with its ground levels (field.json, from floor.py) and eave. python3 parts/chiado/fronts.py  -> data/fronts.json
a front runs from a (left end seen from the street) to b. z: ground at 9 places from a to b. Everything else about a house is dealt with in houses.py."""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
M = json.loads((HERE / 'data/map.json').read_text())['ways']; G = json.loads((HERE / 'data/field.json').read_text()); F = json.loads((ROOT / 'far/data/houses.json').read_text()); F = F.get('houses', F)
OWN = [(-121, -276), (-121, -330), (-345, -330), (-345, -345), (-506, -330), (-506, -186), (-345, -186), (-340, -206), (-280, -206), (-150, -250)]      # houses whose middle lies in here are ours
def ground(x, y):
    u, v = (x - G['x0']) / G['step'], (y - G['y0']) / G['step']; i, j = min(max(int(u), 0), G['nx'] - 2), min(max(int(v), 0), G['ny'] - 2); u -= i; v -= j; z = G['z']
    return (z[j][i] * (1 - u) + z[j][i + 1] * u) * (1 - v) + (z[j + 1][i] * (1 - u) + z[j + 1][i + 1] * u) * v
def inside(p, poly):
    odd = False
    for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]):
        if (b > p[1]) != (d > p[1]) and p[0] < (c - a) * (p[1] - b) / (d - b) + a: odd = not odd
    return odd
def area(p): return sum(a * d - c * b for (a, b), (c, d) in zip(p, p[1:] + p[:1])) / 2
def main(wide=False):      # wide: edges that look over open ground to a street further off than 11 m become fronts too
    H = {k: [tuple(q) for q in w['p'][:-1]] for k, w in M.items() if 'building' in w['tags'] and w['p'][0] == w['p'][-1] and w['tags']['building'] not in ('roof', 'kiosk') and k != '717797505'}
    H = {k: p if area(p) > 0 else p[::-1] for k, p in H.items()}; out = []      # counterclockwise: outside lies on the right of every edge
    streets = [w['p'] for w in M.values() if w['tags'].get('highway') and w['tags']['highway'] not in ('steps', 'corridor') and w['tags'].get('layer', '0')[0] != '-' and 'tunnel' not in w['tags']]
    def near(p, r=11): return foot(p, r) is not None
    def foot(p, r):      # a point of a street less than r away
        for l in streets:
            for (a, b), (c, d) in zip(l, l[1:]):
                n = (c - a) ** 2 + (d - b) ** 2 or 1; t = min(1, max(0, ((p[0] - a) * (c - a) + (p[1] - b) * (d - b)) / n)); q = (a + t * (c - a), b + t * (d - b))
                if math.dist(p, q) < r: return q
        return None
    lost = []
    def open_to_street(p):      # no house between p and a street within 40 m: a wide square, not a courtyard
        q = next((q for r in (15, 20, 25, 30, 35, 40) if (q := foot(p, r))), None)
        if not q: return False
        x0, x1, y0, y1 = min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]); by = [h for h in H.values() if min(c[0] for c in h) < x1 and max(c[0] for c in h) > x0 and min(c[1] for c in h) < y1 and max(c[1] for c in h) > y0]; n = int(math.dist(p, q)) + 1
        return not any(inside((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n), h) for i in range(n + 1) for h in by)
    for k, p in H.items():
        mid = [sum(q[i] for q in p) / len(p) for i in (0, 1)]
        if not inside(mid, OWN): continue
        n = len(p); runs = []
        for i in range(n):
            a, b = p[i], p[(i + 1) % n]; L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); m = ((a[0] + b[0]) / 2 + d[1] * 1.5, (a[1] + b[1]) / 2 - d[0] * 1.5)      # 1.5 m outside
            if any(inside(m, q) for q in H.values()): runs.append(None); continue
            far = not near(m); seen = far and L > 2 and open_to_street(m)
            if far and not (wide and seen):
                runs.append(None)
                if seen: lost.append((k, L, a, b))
                continue
            if runs and runs[-1] and abs(runs[-1][2][0] * d[1] - runs[-1][2][1] * d[0]) < .05: runs[-1][1] = b      # goes straight on
            else: runs.append([a, b, d])
        if len(runs) > 1 and runs[0] and runs[-1] and abs(runs[-1][2][0] * runs[0][2][1] - runs[-1][2][1] * runs[0][2][0]) < .05: runs[0][0] = runs.pop()[0]
        for j, (a, b, d) in enumerate(r for r in runs if r):      # outline counterclockwise: seen from outside it runs from left to right
            L = math.dist(a, b); z = [round(ground(a[0] + (b[0] - a[0]) * t / 8 + d[1] * .3, a[1] + (b[1] - a[1]) * t / 8 - d[0] * .3), 2) for t in range(9)]
            if L > 2: out.append(dict(id=f'{k}_{j}', house=k, name=M[k]['tags'].get('name', ''), a=a, b=b, L=round(L, 1), z=z, eave=F.get(k if k[0] == 'r' else 'w' + k) or F.get('r' + k.split('_')[0].strip('r')) or [0, 0, 0, 0], levels=M[k]['tags'].get('building:levels')))
    if lost: print(len(lost), 'edges over 11 m from a street of the map got no front, but no house stands between (Cais do Sodré had a 16 m opening that way): house, metres, ends', *(f'   {k} {L:.1f} {[round(v, 1) for v in a]} {[round(v, 1) for v in b]}' for k, L, a, b in sorted(lost, key=lambda q: -q[1])), sep='\n', file=sys.stderr)
    (HERE / 'data/fronts.json').write_text(json.dumps(out, ensure_ascii=False)); return out
if __name__ == '__main__':
    for f in main(): print(f['id'], f['L'], f['a'], f['b'], f['z'][0], f['z'][-1], f['eave'], f['levels'], f['name'])
