# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roofs and back walls of our houses, by the tool of parts/roofs (LISTS.md there): parts/<place>/data/roofs.json. After every change of the fronts:   python3 parts/conceicao/roofs.py
WITH: who stands in the walk. A place missing there needs our walls towards it: take it out here and run again.
python3 parts/conceicao/roofs.py <package>: writes them into that package instead, for the neighbours it really has."""
import json, math, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parents[2]; OUT = R / 'parts/conceicao/cache/roofs'; OUT.mkdir(parents=True, exist_ok=True)
MAKE = ['rua_comercio_west', 'rua_comercio_east', 'conceicao_west', 'conceicao_east', 'nicolau_west', 'nicolau_east']      # of two places with fronts on one house the first makes the roof
WITH = ['crucifixo', 'sapateiros_south', 'aurea_south', 'fanqueiros', 'madalena', 'douradores_mid', 'douradores_south', 'municipio', *MAKE, 'juliao_middle']; TO = pathlib.Path(sys.argv[1]) if sys.argv[1:] else R
if sys.argv[1:]: here = set(json.loads((TO / 'app/places.json').read_text())); here |= {'douradores_mid', 'douradores_south'} if 'douradores' in here else set(); print('not there:', set(WITH) - here); WITH = [q for q in WITH if q in here]
CITY = {'r19291170': (-1, 8), 'r1396217': (1, 46.4), 'w96313040': (-1, 4.9), 'w96313041': (1, 49.1), 'w689733352': (-1, 10.1)}      # city/ has these houses' ends at Rua Augusta, roof and back too: ours keeps x < (-1) or x > (1) this
STAY = {'w96319770'}      # only our front is there, the simple city's house stays with its roof (`only` in build.py)
AWAY = {'689733369_SW', '689733358_SE'}; LIST, FULL = R / 'parts/nicolau_west/data/houses.json', R / 'parts/conceicao/cache/before_side/nicolau_west.houses.json'      # these two stand in parts/sapateiros_south (their side.json), but their roofs are made here

def take_out(file, full):      # last step of all: without it both fronts stand there twice
    L = json.loads(file.read_text()); full.parent.mkdir(parents=True, exist_ok=True); full.write_text(file.read_text()); file.write_text('[\n' + ',\n'.join(json.dumps(f, ensure_ascii=False) for f in L if f['id'] not in AWAY) + '\n]\n')

def put_in(file):      # 96319790_NT of Rua dos Fanqueiros faces our street (online since version 11); its roof stays there. Their list has it no more
    L, more = json.loads(file.read_text()), json.loads((R / 'parts/conceicao/data/from_fanqueiros.json').read_text()); ids = {f['id'] for f in more}; file.write_text(json.dumps([f for f in L if f['id'] not in ids] + more, ensure_ascii=False, separators=(',', ':')))

def cut(r, way, x):
    n = len(r['ring']); ring, sides, old = [], '', {}      # old: side before -> (side now, metres cut off at its start)
    for i, (p, q) in enumerate(zip(r['ring'], r['ring'][1:] + r['ring'][:1])):
        u, v = way * (p[0] - x), way * (q[0] - x); m = [x, round(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]), 2)] if u * v < 0 and min(abs(u), abs(v)) > .5 else None
        if u > -.5 and v > -.5 or m and u > 0: old[i] = (len(ring), 0); ring.append(p); sides += r['sides'][i]
        elif m: old[i] = (len(ring), math.dist(p, m)); ring.append(m); sides += r['sides'][i]
        elif u > -.5: ring.append(p); sides += 'p'      # from here back along the cut
        if m and u > 0: ring.append(m); sides += 'p'
    size = [math.dist(p, q) for p, q in zip(ring, ring[1:] + ring[:1])]
    dorm = [{**d, 'side': old[d['side']][0], 'at': round(d['at'] - old[d['side']][1], 2)} for d in r.get('dorm', []) if d['side'] in old]
    r.update(ring=ring, sides=sides, dorm=[d for d in dorm if 1.2 < d['at'] < size[d['side']] - 1.2], **{k: [a for a in r[k] if way * (a[0] - x) > 1] for k in ('light', 'aerial') if r.get(k)})
    assert len(ring) == len(sides) and sides.count('p') >= 1, r['id']

def make(q):
    import os; subprocess.run(['uv', 'run', '-q', '--with', 'numpy', '--with', 'shapely', '--with', 'rasterio', '--with', 'pyproj', 'python', 'parts/roofs/make.py', q, '--out', str(OUT / f'{q}.json')], cwd=R, check=True, stdout=subprocess.DEVNULL, env={**os.environ, 'WITH': ','.join(WITH)}); return json.loads((OUT / f'{q}.json').read_text())

if __name__ == '__main__':
    assert AWAY <= {f['id'] for f in json.loads(LIST.read_text())}, f'the roofs need {AWAY}: first build.py nicolau_west, or copy {FULL} over {LIST}'
    with ThreadPoolExecutor(6) as pool: lists = dict(zip(MAKE, pool.map(make, MAKE)))
    lists = {q: [r for r in L if r['id'] not in STAY] for q, L in lists.items()}; lists['conceicao_east'].append(json.loads((R / 'parts/conceicao/data/roof_96315945.json').read_text()))      # its house, but both fronts stand in juliao_middle, where make.py does not look: the roof as made on 23 December
    owner = {r['id'][1:]: (r['id'], q) for q, L in lists.items() for r in L if not r.get('by')}
    for r in (r for L in lists.values() for r in L if r['id'] in CITY and not r.get('by')): cut(r, *CITY[r['id']]); print(r['id'], r['sides'], r['ring'])
    houses = lambda q: json.loads((R / 'parts' / q / 'data/houses.json').read_text()); far = {}
    for f in houses('juliao_middle'):
        if (i := f['id'].split('_')[0]) in owner: far.setdefault(i, []).append(f['id'])
    lists['juliao_middle'] = [dict(id=owner[i][0], fronts=F, by=owner[i][1]) for i, F in far.items()]
    for q, L in lists.items(): (TO / 'parts' / q / 'data/roofs.json').write_text(json.dumps(L, ensure_ascii=False, separators=(',', ':'))); print(q, len(L), 'without a roof:', sorted({f['id'] for f in houses(q)} - {i for r in L for i in r['fronts']}))
    take_out(LIST, FULL); print('nicolau_west without', AWAY, '- did they change? then Baixa renews side.json')
    put_in(R / 'parts/nicolau_east/data/houses.json')
