# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run --offline -q --with trimesh --with shapely --with numpy python parts/vehicles/lines.py : the ways the trams run in the walk -> parts/vehicles/lines.json
Track: the ways of the OpenStreetMap route relations (far/, parts/alfama, parts/chiado draw their rails from the same ways), corners rounded; where city/ has its own finer rails (Rua da Conceição, Rua da Prata) those.
Points about 1 m apart in curves, up to 8 m on straights; stops as metres along the line. Heights are read from the ground while the tram runs."""
import json, sys
import numpy as np, shapely
from shapely import LineString, Point
sys.dont_write_bytecode = True; sys.path[:0] = ['far', 'city']
import osm
# name: route relations one after the other, strip of the front sign, of the rear sign (NOTES, "Signs"), kind of tram, metres between two trams, the line it goes on with at the end (itself: a loop)
LINES = {'28_west': ([6552489], 0, 0, 28, 600, '28_east'), '28_east': ([6552490], 1, 0, 28, 600, '28_west'), '12': ([1411178], 2, 1, 28, 580, '12'), '25': ([275382, 6595975], 3, 2, 28, 620, '25'), '15_west': ([6549266], -1, 0, 15, 600, '15_east'), '15_east': ([6549265], 0, 0, 15, 600, '15_west')}
SIGN = {'25': [(103.1, -517.8)]}      # the stop sign our Rua da Prata has at y -513.6, for the nose
GAP = {'12': 35}      # metres missing in the map at (350, 108): straight on
START = {'15_west': (32, -657.7)}      # Praça do Comércio: the curves before it, round Figueira, are too sharp for the joints of the long tram
EASY = {'15': 14.2}      # smallest radius in metres: its joints touch at 24.8 degrees
N, P, _, _, L, _ = osm.load(); E = json.load(open('city/data/osm.json'))['elements']
REL = {e['id']: e for e in E if e['type'] == 'relation'}
OWN = [np.array(v)[:, :2] for v in json.load(open('city/data/rua-da-prata.json'))['tracks'].values()]
step = .5

def even(p):
    p = np.asarray(p, float)[:, :2]; p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 1e-3]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, s[-1], round(s[-1] / step) + 1)
    return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]
def smooth(p, sigma):
    k = np.arange(-round(4 * sigma / step), round(4 * sigma / step) + 1) * step; w = np.exp(-k ** 2 / 2 / sigma ** 2); w /= w.sum(); h = len(k) // 2
    ends = lambda a: np.r_[2 * a[0] - a[h:0:-1], a, 2 * a[-1] - a[-2:-h - 2:-1]]
    return np.c_[np.convolve(ends(p[:, 0]), w, 'valid'), np.convolve(ends(p[:, 1]), w, 'valid')]
def radius(p, d=2):       # over 2 m before and after
    a, b, c = p[:-2 * d * 2], p[2 * d:-2 * d], p[4 * d:]; u, v = b - a, c - b; turn = np.abs(np.arctan2(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0], (u * v).sum(1))); return np.hypot(*u.T) / np.maximum(turn, 1e-9), b

def ease(p, least):      # rounder only where a bend is sharper than `least`
    lev = (1.6, 2.5, 3.5, 5, 6.5, 8, 10); S = np.array([smooth(p, q) for q in lev]); k = np.arange(len(p)); want = np.zeros(len(p))
    for _ in range(20):
        w = np.convolve(np.r_[np.full(20, want[0]), want, np.full(20, want[-1])], np.ones(41) / 41, 'valid'); f = np.floor(w).astype(int).clip(0, len(lev) - 2); t = (w - f)[:, None]; q = S[f, k] * (1 - t) + S[f + 1, k] * t; bad = np.flatnonzero(radius(q)[0] < least) + 4
        if not len(bad): return q
        for b in bad: want[max(0, b - 24):b + 25] += .7 / len(bad)
        want = np.minimum(want + .3 * (np.convolve(np.isin(k, bad), np.ones(49), 'same') > 0), len(lev) - 1.01)
    raise SystemExit(f'a bend stays sharper than {least} m')

# Where two lines meet. follow: they lie on the same rails in the same direction, the one behind sees the one in front: [line, from, to, other line, from, to].
# shared: bodies would touch (some air, both holds on the rails) without one following the other - oncoming, crossing, merging, parting: [[line, from, to], ...], places of the middle of the tram; one tram at a time
BODY = {28: [(-.99, .99, -3.3, 5.3)], 15: [(-.95, .95, -1.2, 3.1), (2.07, 9.28, 0, 10.1), (-2.07, -9.28, 0, 10.1)]}      # the bodies: two places on the line that hold it, metres from the middle; its ends, from the first of them
WIDE = {}      # half width where it is not the trams' 1.3
LONG = {28: 9, 15: 24.5}
def bodies(g, loop, kind):
    s = np.arange(0, g.length, 1.); at = lambda d: np.array([q.coords[0] for q in shapely.line_interpolate_point(g, (s + d) % g.length if loop else np.clip(s + d, 0, g.length))]); out = []
    for a, b, i0, i1 in BODY[kind]:
        A, B = at(a), at(b); u = (B - A) / np.maximum(np.hypot(*(B - A).T), 1e-9)[:, None]; n = np.c_[u[:, 1], -u[:, 0]]; out.append(shapely.polygons(np.stack([A + u * i + n * j * WIDE.get(kind, 1.3) for i, j in ((i0, 1), (i1, 1), (i1, -1), (i0, -1))], 1)))
    q = at(.5) - at(-.5); return shapely.union_all(np.array(out), axis=0), at(0), q / np.maximum(np.hypot(*q.T), 1e-9)[:, None]
def meet(out):      # lines -> lines.json: with the places where they meet
    names = list(out); after = {n: out[n]['next'] for n in names}; kind = {n: out[n]['kind'] for n in names}; shape = {n: bodies(LineString(out[n]['points']), after[n] == n, kind[n]) for n in names}; follow, zones = [], []
    for x, na in enumerate(names):
        for nb in names[x:]:
            (A, pa, ua), (B, pb, ub) = shape[na], shape[nb]; i, j = shapely.STRtree(B).query(A, predicate='intersects')
            if na == nb: d = np.abs(i - j); d = np.minimum(d, len(A) - d) if after[na] == na else d; ok = (d > 30) & (i < j); i, j = i[ok], j[ok]
            if after[na] == nb and na != nb: ok = (i > 12) & (i < len(A) - 12) & (j > 12) & (j < len(B) - 12); i, j = i[ok], j[ok]      # the ends, where one becomes the other
            if not len(i): continue
            same = (np.hypot(*(pa[i] - pb[j]).T) < (.7 if na in LINES and nb in LINES else 1.2)) & ((ua[i] * ub[j]).sum(1) > .9); best = {}      # place on a -> the nearest one on b
            for a, b, d in zip(i[same], j[same], np.hypot(*(pa[i] - pb[j]).T)[same]):
                if a not in best or d < best[a][1]: best[a] = (b, d)
            keys = np.array(sorted(best), int); stretches = []
            for a in keys:
                b = best[a][0]
                if stretches and a - stretches[-1][1] <= 2 and 0 <= b - stretches[-1][3] <= 4: stretches[-1][1], stretches[-1][3] = a, b
                else: stretches.append([a, a, b, b])
            stretches = [q for q in stretches if q[1] - q[0] >= 12]
            on = np.full(len(A), np.nan)
            for a0, a1, b0, b1 in stretches: on[a0:a1 + 1] = np.interp(np.arange(a0, a1 + 1), [k for k in keys if a0 <= k <= a1], [best[k][0] for k in keys if a0 <= k <= a1])
            for a0, a1, b0, b1 in stretches: cuts = np.unique(np.r_[np.arange(a0, a1, 50), a1]); follow += [[na, int(a), int(c), nb, round(float(on[a]), 1), round(float(on[c]), 1)] for a, c in zip(cuts, cuts[1:])]
            have = np.zeros(len(B), bool)
            for q in stretches: have[q[2]:q[3] + 1] = True
            own = ~np.isnan(on[i]) & have[j] & (np.abs(np.nan_to_num(on[i], nan=-1e6) - j) < LONG[kind[na]] + LONG[kind[nb]]); i, j = i[~own], j[~own]      # one behind the other on the same rails
            if not len(i): continue
            pts = np.c_[i, j]; near = shapely.STRtree(shapely.points(pts)); mark = np.full(len(pts), -1); n = 0      # places that lie together on both lines are one meeting
            for k in range(len(pts)):
                if mark[k] >= 0: continue
                todo = [k]; mark[k] = n
                while todo:
                    q = todo.pop()
                    for m in near.query(shapely.points(pts[q]), predicate='dwithin', distance=25):
                        if mark[m] < 0: mark[m] = n; todo.append(m)
                n += 1
            for k in range(n): q = pts[mark == k]; zones.append([[na, int(q[:, 0].min()) - 1, int(q[:, 0].max()) + 1], [nb, int(q[:, 1].min()) - 1, int(q[:, 1].max()) + 1]])
    raw = [list(map(tuple, z)) for z in zones]; again = True
    while again:      # meetings that overlap on a line are one: nobody can stand between them
        again = False
        for a in range(len(zones)):
            for b in range(a + 1, len(zones)):
                if any(p[0] == q[0] and p[1] < q[2] + 2 and q[1] < p[2] + 2 for p in zones[a] for q in zones[b]):
                    every = zones[a] + zones[b]; merged = []
                    for n in dict.fromkeys(q[0] for q in every):
                        for q in sorted(q for q in every if q[0] == n):
                            if merged and merged[-1][0] == n and q[1] < merged[-1][2] + 2: merged[-1][2] = max(merged[-1][2], q[2])
                            else: merged.append(list(q))
                    zones[a] = merged; del zones[b]; again = True; break
            if again: break
    clash = [set() for _ in zones]      # which two stretches of a meeting place really get in each other's way
    for (na, a0, a1), (nb, b0, b1) in raw:
        k, i = next((k, i) for k, z in enumerate(zones) for i, q in enumerate(z) if q[0] == na and q[1] <= a0 and a1 <= q[2]); j = next(j for j, q in enumerate(zones[k]) if q[0] == nb and q[1] <= b0 and b1 <= q[2]); clash[k] |= {(i, j), (j, i)}
    return dict(lines=out, follow=follow, shared=zones) | ({} if set(out) <= set(LINES) else dict(clash=[sorted(c) for c in clash]))
def main():
    out = {}
    for name, (rels, front, rear, kind, apart, after) in LINES.items():
        line = []; members = [m for rel in rels for m in REL[rel]['members']]; loop = name == after
        for m in members:
            if m['type'] != 'way' or m.get('role') in ('platform',) or m['ref'] not in L: continue
            c = [tuple(q[:2]) for q in L[m['ref']].coords]
            if line and np.hypot(*np.subtract(c[-1], line[-1])) < np.hypot(*np.subtract(c[0], line[-1])): c = c[::-1]
            assert not line or np.hypot(*np.subtract(c[0], line[-1])) < GAP.get(name, 1), (name, 'gap before way', m['ref'], line[-1], c[0])
            line += c
        raw = even(line)
        if name in START: raw = raw[np.hypot(*(raw - START[name]).T).argmin():]
        if loop: assert np.hypot(*(raw[0] - raw[-1])) < 1; raw = np.r_[raw[-41:-1], raw, raw[1:41]]      # 20 m more at both ends, so that the joint is as smooth as the rest
        p = ease(raw, EASY[name[:2]]) if name[:2] in EASY else smooth(raw, 1.6)
        if loop: raw, p = raw[40:-40], p[40:-40]; p[-1] = p[0]
        for own in OWN:       # the finer rails of the street page: take them where the line lies on them and runs their way, 6 m of passing over at each end
            g = LineString(own); s = np.array([g.project(Point(q)) for q in p]); on = np.array([g.interpolate(t).coords[0] for t in s]); near = (np.hypot(*(on - p).T) < .8) & (s > .01) & (s < g.length - .01)
            t = np.gradient(p, axis=0); a = np.array([g.interpolate(min(q + .5, g.length)).coords[0] for q in s]) - on; near &= (t * a).sum(1) > 0
            w = near.astype(float)
            for i in np.flatnonzero(np.diff(near.astype(int))):       # no jump where they begin and end
                j = np.arange(len(p)); d = np.abs(j - i - .5) / (6 / step); w = np.minimum(w, np.where(near, np.clip(d, 0, 1), 0))
            p = p + (on - p) * w[:, None]
            if near.any(): print(name, 'on the finer rails for', round(near.sum() * step), 'm')
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; r, at = radius(p); off = np.hypot(*(p - raw).T); i = int(r.argmin())
        keep = [0]       # drop points while the line stays within 5 mm
        for j in range(1, len(p) - 1):
            a, b = p[keep[-1]], p[j + 1]; q = p[keep[-1]:j + 2]; u = (b - a) / np.hypot(*(b - a)); d = q - a
            if np.abs(d[:, 0] * u[1] - d[:, 1] * u[0]).max() > .005 or s[j + 1] - s[keep[-1]] > 8: keep.append(j)
        keep.append(len(p) - 1); g = LineString(p); stops = []
        for m in members:
            if m['type'] == 'node' and m['role'].startswith('stop') and m['ref'] in P:
                d = Point(P[m['ref']])
                if g.distance(d) < 6: stops.append((round(g.project(d), 1), N[m['ref']].get('tags', {}).get('name', '')))
        for q in SIGN.get(name, []): stops.append((round(g.project(Point(q)), 1), 'Rua da Prata'))
        stops = sorted(set(stops)); stops = [q for i, q in enumerate(stops) if not i or q[0] - stops[i - 1][0] > 25]
        out[name] = dict(front=front, rear=rear, kind=kind, apart=apart, next=after, points=[[round(float(v), 3) for v in p[j]] for j in keep], stops=stops)
        print(name, round(s[-1]), 'm,', len(keep), 'points,', len(stops), 'stops, smallest radius %.1f m at' % r[i], at[i].round(), '; from the map at most %.2f m at' % off.max(), p[off.argmax()].round(), 'closed' if np.hypot(*(p[0] - p[-1])) < 1 else 'open')
    out = meet(out); print(len(out['follow']), 'pieces on common rails;', len(out['shared']), 'meetings:', *out['shared'], sep='\n  ')
    json.dump(out, open('parts/vehicles/lines.json', 'w'), separators=(',', ':'), ensure_ascii=False)
if __name__ == '__main__': main()
