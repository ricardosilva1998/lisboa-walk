# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All houses round the Largo and the lane as a list for Chiado's house tool (parts/chiado/rows.js), and which houses of the simple city go. One line of FACTS per piece of lav.OUTLINE (its number), clockwise from our seam; a piece without a line is a garden wall (things.py).
uv run -q --with numpy --with shapely python parts/lavra/fronts.py -> data/houses.json, data/gone.json; check: node parts/chiado/rows.check.mjs parts/lavra/data/houses.json"""
import json
import numpy as np
import lav as V, study as S
LONG = 9.5                                                   # on the steep lane a front is cut into pieces of this length, each with its own level ground floor; windows and eaves run through
CREAM, YELLOW, WHITE, TILE = dict(plaster='e4dcc6'), dict(plaster='e4d5aa', joinery='white'), dict(plaster='ebe7dc', joinery='white'), dict(plaster='ebe6d6', tiles=[2, 'c2a050', '3a5a96'], stone='e6e2d6', joinery='green', age='streaks')
LAVRA = dict(plaster='e3d3a4', joinery='white', ground='granite', rail='iron', bal=1); LONGH = dict(plaster='ece8dd', joinery='white', plain=1, ground='plaster'); PLAIN = dict(ground='plaster', plain=1)
# piece: (id, top above our zero, look). Tops: laser. Colours: photos 911 934 953 939 913 892 872 (lane), 894 (Largo)
FACTS = {0: ('96192098s', 17.3, CREAM), 1: ('96192130', 24.0, dict(plaster='d9c7a4')), 2: ('96192124', 17.8, YELLOW), 3: ('96192120', 21.8, CREAM), 4: ('96192120', 21.8, CREAM), 5: ('96192120', 21.8, CREAM), 6: ('96192120', 21.8, CREAM), 7: ('96192120', 21.8, CREAM), 8: ('96192108', 21.0, dict(plaster='d8b9a4', joinery='white')), 9: ('96192108w', 21.4, WHITE),
         15: ('481215211', 22.2, dict(plaster='e6c9a0', joinery='green')), 17: ('481215210', 16.4, WHITE), 18: ('481215207', 24., dict(plaster='dfc9a0', joinery='green')), 19: ('481215207', 24., dict(plaster='dfc9a0', joinery='green')), 20: ('481215208', 24., dict(plaster='d3a892')),
         23: ('96766868', 22.6, LAVRA), 24: ('96766868', 22.6, LAVRA), 25: ('96766853', 32.4, LONGH), 26: ('96766861', 39.6, dict(plaster='e8d9b0', joinery='green', **PLAIN)), 27: ('96766861', 39.6, dict(plaster='e8d9b0', joinery='green', **PLAIN)), 28: ('96766814', 42.6, dict(plaster='ddc6b4', **PLAIN)), 29: ('96766856', 46.4, dict(plaster='e6dfcc', **PLAIN)), 30: ('96766903', 50.6, dict(plaster='e2cda0', **PLAIN)),
         35: ('garden_house', 53.4, dict(plaster='e6ddc6', **PLAIN)), 36: ('96766904', 55.8, dict(plaster='dcc0ac', **PLAIN)), 37: ('96766904', 55.8, dict(plaster='dcc0ac', **PLAIN)), 39: ('96766817', 45., dict(plaster='e9e2cf', **PLAIN)), 40: ('96766901', 42., dict(plaster='dfd2b2', **PLAIN)), **{k: ('96766899', 41.6, dict(plaster='ece8da', joinery='white', **PLAIN)) for k in (41, 42, 43, 44, 45, 46)},
         52: ('610852874', (45.4, 51.2), dict(plaster='e6e2d6', joinery='green', age='patches', wear=.7, **PLAIN)), 58: ('1561006307', 49.6, dict(plaster='e2d3a2', joinery='green', **PLAIN)),      # low sheds with tile roofs, photos 926 948 957
         50: ('yellow_bend', 52.6, dict(plaster='e6d8b2', **PLAIN)), 51: ('yellow_bend', 55.2, dict(plaster='e6d8b2', **PLAIN)), 60: ('1561006302', 60.6, dict(plaster='e4dccb', **PLAIN)), 66: ('96766820', 31.4, dict(plaster='e4d4a6', age='patches', wear=.6, **PLAIN)), 68: ('96766820w', 29.6, dict(plaster='e6dcc6', **PLAIN)),
         70: ('468102965', 18.6, dict(plaster='e4d9c0', **PLAIN)), 71: ('468102970', 22., TILE), 72: ('468102970', 22., TILE), 73: ('468102968', 23.6, dict(plaster='d9b48e')), 74: ('468102969', 20.3, dict(plaster='e6dcc2')), 75: ('468102976', 19.4, dict(plaster='dcc49a'))}
# fronts that do not stand on our outline: the pale palace on the hill, seen over the garden wall (photos 913 929) and from the top (948): id -> ends, ground, top, look
WEAR = {25: .8, 66: .8, 24: .5}                              # dirt for the row tool: the long pale house and house 66 strong, the palace medium, the rest of the lane .6; the Largo is dealt out by the tool (main 23 Dec: the lane is too clean)
HILL = {'palace_n': ((72.6, 503.2), (70.5, 500.5), 43., 60.6), 'palace_w': ((70.5, 500.5), (67.1, 486.4), 43., 60.6), 'palace_e': ((91.1, 502.1), (84.4, 511.4), 50., 60.6)}
KEEP = {96192097, 98544533, 96192098}                        # stand already: the first two with all fronts in parts/avenida (no26.py, heritage.py: pieces 10 11 13 14), the last as plain walls in parts/sao_domingos, with our front (piece 0) on them
def main():
    O = json.loads((V.ROOT / 'parts/sao_domingos/data/osm.json').read_text())['ways']; T, G = S.read('top'), S.read('ground'); P = np.array(V.OUTLINE); Q = np.roll(P, -1, 0); out, gone, mine = [], [], []
    for k, (ident, tops_, look) in FACTS.items():
        a, b = P[k], Q[k]; L = np.hypot(*(b - a)); u = (b - a) / L; inn = np.array([u[1], -u[0]]); a, b = (a + inn * .05, b + inn * .05) if k == 0 else (a, b); g = lambda t: float(V.z(*(a + (b - a) * t + inn * .4))); steep = abs(g(1) - g(0)) / L; n = max(1, int(np.ceil(L / LONG))) if steep > .06 else 1; mine.append((a, b)); look = {**({'wear': WEAR.get(k, .6)} if 24 <= k <= 72 else {}), **({'peel': .7 if k in (25, 66) else .4, 'scrawl': .35} if 24 <= k < 71 else {}), **look, **({'wear': WEAR[k]} if k in WEAR else {})}; plain, bal = look.pop('plain', 0), look.pop('bal', 0)
        for i in range(n):
            top = tops_ if np.isscalar(tops_) else round(tops_[0] + (tops_[1] - tops_[0]) * (i + .5) / n, 2); z = [round(g((i + t) / n), 2) for t in np.linspace(0, 1, 5)]; l = L / n; lo, hi = min(z), max(z); base = round(max((lo + hi) / 2, hi - .9), 2); eave = top - base; h = 3.25 if not plain else 3.05; levels = [top - .75 - h * (j + 1) for j in range(9)]; levels = [q for q in levels if q > hi + 2.75][::-1]
            f = dict(id=f'{ident}_{k}{"abcdefg"[i]}', a=(a + (b - a) * i / n).round(3).tolist(), b=(a + (b - a) * (i + 1) / n).round(3).tolist(), z=z, base=base, top=top, corner=[i == 0 and ((k - 1) % len(P) in FACTS or k == 60), i == n - 1 and (k + 1) % len(P) in FACTS], deep=5, **look)
            if levels:
                f['band'] = round(levels[0] - base - .02, 2); c = max(1, round(l / (2.9 if plain else 3.1))); f['bays'] = [round((j + .5) * l / c, 2) for j in range(c)]; w = min(1.9, l / c - .85); up = []
                for j, q in enumerate(levels): tall = not plain and j < len(levels) - 1; up.append([round(q - base + (.12 if tall else .75), 2), 'fr' if tall and l / c > 2.1 else 're' if l / c > 2 else 'sg', ('c' if bal and j == 1 else 'e') if tall and l / c > 2.1 else None, 'bars'])
                f['floors'] = up; ht = round(min(3., f['band'] - (hi - base) - .75), 2); door = c // 2
                if plain or steep > .06: f['shops'] = [[y, 1.15 if j == door else .95, ht if j == door else min(ht, 2.5), 'house' if j == door and (i % 2 == 0) else 'shutter'] for j, y in enumerate(f['bays']) if l > 2.6 and w > .8] or [[round(l / 2, 2), min(1.0, l - .9), min(ht, 2.5), 'shutter']]
            else: f.update(floors=[], ac=0, band=round(eave - .8, 2), shops=[[round(l / 2, 2), 1.1, 2.4, 'house']])
            out.append(f)
    for ident, (a, b, g, top) in HILL.items():
        L = np.hypot(b[0] - a[0], b[1] - a[1]); c = max(1, round(L / 3.2)); n = round((top - g - 5.) / 3.9); mine.append((np.array(a), np.array(b)))
        out.append(dict(id=ident, a=list(a), b=list(b), z=[g], base=g, top=top, corner=[ident != 'palace_e', ident != 'palace_w']      # palace_e meets house 60 at a right angle
                        , deep=5, plaster='ece7da', joinery='white', ground='plaster', band=4.2, bays=[round((j + .5) * L / c, 2) for j in range(c)], floors=[[round(4.2 + .75 + j * (top - g - 5.) / n, 2), 're', None, 'bars'] for j in range(n)], strings=[[4.25, 4.45]], shops=[[round((j + .5) * L / c, 2), 1.15, 2.7, 'house' if j == c // 2 and c > 1 else 'shutter'] for j in range(c)]))
    solid = [w for w in O if w['closed'] and 'building' in w['tags'] and w['id'] not in KEEP]
    for w in solid:
        p = np.array(w['p'][:-1]); r = np.roll(p, -1, 0); p = p if (p[:, 0] * r[:, 1] - r[:, 0] * p[:, 1]).sum() > 0 else p[::-1]; hit = any(V.inside(p, *(a + (b - a) * t + np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a)) * .8)) for a, b in zip(P, Q) for t in (.1, .3, .5, .7, .9) if not any(np.allclose(a, s[0]) and np.allclose(b, s[1]) or np.allclose(a, s[1]) and np.allclose(b, s[0]) for s in V.SEAMS.values())) or V.inside(V.OUTLINE, *p.mean(0))
        if not hit: continue
        front = [i for i, (a, b) in enumerate(zip(p, np.roll(p, -1, 0))) if any(V.apart([c, d], *a) < .35 and V.apart([c, d], *b) < .35 or V.apart([a, b], *c) < .35 and V.apart([a, b], *d) < .35 for c, d in mine)]
        g = np.stack(np.meshgrid(np.arange(p[:, 0].min(), p[:, 0].max(), 1.), np.arange(p[:, 1].min(), p[:, 1].max(), 1.)), -1).reshape(-1, 2); g = g[V.inside(p, *g.T)]
        if len(g) < 3: continue
        tops = [f['top'] for f in out if f['id'].split('_')[0] == str(w['id'])]; top = float(np.percentile(S.at(T, *g.T), 35)); gone.append(dict(id=w['id'], p=p.round(2).tolist(), front=front, z=round(float(S.at(G, *p.T).min()) - 1.5, 1), top=round(min([top, *[t - .35 for t in tops]]), 1)))
    low = json.loads((V.ROOT / 'parts/windows/lavra_low.json').read_text()); assert set(low) <= {f['id'] for f in out}, 'lavra_low.json names a front we do not have'      # barred windows on the ground floor, made by the windows session for pieces 24 and 25
    for f in out:
        f.update(low.get(f['id'], {})); f['head'] = 'straight'      # doors and shutters have straight stone heads (photos 871 872 892 911 934), no cut corners
        if f['id'].startswith('468102970_71'):      # tile house, lane side: tiles down to the stone foot (things() in build.py) and windows instead of shops (photos 871, 934, 955)
            f['shops'] = []; f['floors'].insert(0, [round(max(f['z']) - f['base'] + 1.05, 2), 'lo', None, 'bars'])
        if f['id'].startswith('468102965_70'): f['floors'] = [[1.2, 'lo', 'grid', 'bars', '', [1.5, 6.25]]]          # piece 70: the same row beside its door (3.88)
    for g in gone[:]:      # one height for a whole house with its low yard wings: behind a front that is higher, a strip of body up to its eaves, or its attic and chimneys stand in the air
        for f in out:
            if f['id'].split('_')[0] != str(g['id']) or f['top'] - g['top'] < .6: continue
            a, b = np.array(f['a']), np.array(f['b']); n = np.array([a[1] - b[1], b[0] - a[0]]) / np.hypot(*(b - a)) * f['deep']; n *= 1 if V.inside(np.array(g['p']), *(((a + b) / 2 + n * .2)[:, None]))[0] else -1
            gone.append(dict(id=g['id'], p=np.round([a, b, b + n, a + n], 2).tolist(), front=[0], z=round(g['top'] - .5, 1), top=round(f['top'] - .35, 1), strip=1))
    import hide; hide.feet(gone)
    (V.HERE / 'data/houses.json').write_text('[' + ',\n'.join(json.dumps(o) for o in out) + ']'); (V.HERE / 'data/gone.json').write_text('[' + ',\n'.join(json.dumps(o) for o in gone) + ']'); print(len(out), 'fronts,', len(gone), 'houses go'); [print(g['id'], g['front'], g['z'], g['top'], len(g['p'])) for g in gone]
if __name__ == '__main__': main()
