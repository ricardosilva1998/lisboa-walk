# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The back of the lions' bank (map way 689733366), 34 m of our west side, y -449 to -483: its fronts only -> added to data/houses.json. Ground, body and roof are Rua Áurea south's (parts/aurea_south), so our street goes into a release together with that one.
Last step of run.sh, after the roofs. Photo 450: a pale peach house with cafés, then a pale pink one with close-set windows, stone ground floor, no balconies; where one ends is a guess."""
import json, math, pathlib
p = pathlib.Path(__file__).parent / 'data/houses.json'; F = [f for f in json.loads(p.read_text()) if not f['id'].startswith('689733366')]
A, B, Z = [-10.4, -483.1], [-9.8, -448.9], [-4.7, -4.35]; cut = .47      # south end, north end, heights of the pavement
at = lambda t: [round(a + (b - a) * t, 3) for a, b in zip(A, B)]; z = lambda s, t: [round(Z[0] + (Z[1] - Z[0]) * (s + (t - s) * i / 4), 2) for i in range(5)]
def front(name, s, t, pitch, shops, **k):
    a, b = at(s), at(t); L = math.dist(a, b); n = round(L / pitch); bays = [round((i + .5) * L / n, 2) for i in range(n)]
    return dict(dict(id='689733366_' + name, a=a, b=b, z=z(s, t), base=-4.54, eave=21.9, roof='tile', bare=True, pipe=1, bays=bays, shops=[[y, *shops[i % len(shops)]] for i, y in enumerate(bays)], joinery='white'), **k)
F += [front('S1', 0, cut, 2.35, [[1.3, 3.2, 'display'], [1.3, 3.2, 'shutter'], [1.3, 3.2, 'display'], [1.3, 3.2, 'house'], [1.3, 3.2, 'empty']], plaster='d8b9ac', ground='', head='straight', wear=.4, age='streaks', floors=[[4.95, 're'], [8.35, 're'], [11.75, 're'], [15.15, 're'], [18.6, 'sg']]),
      front('S2', cut, 1, 3.05, [[1.9, 3.2, 'cafe'], [1.3, 3.2, 'house'], [2.1, 3.2, 'cafe', 'RESTAURANTE', 'board', 1.2, 'b8a67e'], [2.1, 3.2, 'cafed'], [2.1, 3.2, 'display', 'PAPELARIA', 'stone'], [2., 3.2, 'shutter']], plaster='e2ccb4', ground='smooth', head='cut', wear=.5, age='patches', floors=[[4.95, 're'], [9.05, 're'], [12.85, 're'], [16.1, 'lo'], [19.2, 'sg']])]
p.write_text('[\n' + ',\n'.join(json.dumps(f, ensure_ascii=False) for f in F) + '\n]\n'); print('bank:', len(F), 'fronts in all')
