# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""How much of the street a driver sees is plain: python3 parts/sky/pack/ahead.py <result.json of drive-ahead.sh> ...
For the car's place and 15, 30, 45, 60 m further along the real line: the place that builds that piece of street (outline within 8 m, not vehicles), and whether it is shown in full."""
import bisect, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; S = ROOT / 'parts/sky/cache/w/r35d3/.public/site'
O = {n: json.loads((S / 'parts' / n / 'place.json').read_text())['outline'] for n in json.loads((S / 'app/places.json').read_text()) if n != 'vehicles'}
def away(o, x, y):
    odd, best = False, 1e9
    for (a, b), (c, d) in zip(o, o[1:] + o[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: odd = not odd
        u, v = c - a, d - b; t = max(0, min(1, ((x - a) * u + (y - b) * v) / ((u * u + v * v) or 1))); best = min(best, ((x - a - t * u) ** 2 + (y - b - t * v) ** 2) ** .5)
    return 0 if odd else best
seen = {}
def owner(x, y):
    k = (round(x), round(y))
    if k not in seen: d, n = min((away(o, *k), n) for n, o in O.items()); seen[k] = n if d < 8 else None
    return seen[k]
def judge(rows):      # rows: [ms, x, y, heading, kmh, up, real, full, busy] with every field filled
    way, m = [(0, rows[0][1], rows[0][2])], 0
    for r in rows:
        s = ((r[1] - way[-1][1]) ** 2 + (r[2] - way[-1][2]) ** 2) ** .5
        if s > .5: m += s; way.append((m, r[1], r[2]))
    M, at, n = [w[0] for w in way], {}, {d: [0, 0] for d in (0, 15, 30, 45, 60)}; k = 0; here = 0
    for r in rows:
        while k + 1 < len(way) and (way[k][1] - r[1]) ** 2 + (way[k][2] - r[2]) ** 2 > (way[k + 1][1] - r[1]) ** 2 + (way[k + 1][2] - r[2]) ** 2: k += 1
        if not -640 < r[2] < -100: continue      # Rua Aurea
        out = []
        for d in n:
            w = way[min(len(way) - 1, bisect.bisect(M, M[k] + d))]; p = owner(w[1], w[2])
            if p is None: continue
            bad = p not in r[7].split(); n[d][0] += bad; n[d][1] += 1; out.append(('PLAIN ' if bad else 'full  ') + p)
        for y in (-227, -507, -577):      # 240, 520, 590 m of newdriver.mjs
            if y not in at and r[2] <= y: at[y] = out
    return {d: round(100 * a / max(1, b)) for d, (a, b) in n.items()}, at
def fill(L):
    out, last = [], []
    for r in L:
        if len(r) > 5: last = r[5:]
        out.append([*r[:5], *last])
    return out
if __name__ == '__main__':
    for f in sys.argv[1:]:
        R = json.loads(pathlib.Path(f).read_text()); share, at = judge(fill(R['extra']))
        print(f"{R['name']}: longest pause {R['run']['longest_ms']} ms, over 100 ms {R['run']['over100']}, {R['run_s']} s, top {R['top_kmh']} km/h, page errors {len(R['errors'])}\n  plain in % of the time, by metres ahead: {share}")
        for y, l in at.items(): print(f'  y {y} (0, 15, 30, 45, 60 m ahead):', ' | '.join(l), ' PLAIN', sum(q.startswith('PLAIN') for q in l), 'of', len(l))
