# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain Baixa houses for a new street: a list for parts/chiado/rows.js out of docs/city/baixa-fronts.json, by the rules of docs/city/baixa-grid.md.
uv run -q --with numpy --with rasterio --with pyproj python city/baixa.py parts/<place>/data/houses.json "Rua do Crucifixo" "Rua da Vitória:-100..-60"
After a colon: only fronts whose middle lies there, metres along y for the long streets, along x for the cross streets.
What a photo shows goes into parts/<place>/data/hand.json, {"<id in the list>": {field: value}}, any field of rows.js; it is laid over the rule and survives the next run."""
import json, math, pathlib, random, sys, zlib; import numpy as np
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / 'city'), str(R / 'tools')]
import street as T; from height import height
FAMILY = {**T.FAMILY, 'grey': ['c6c0b2', 'b9b2a2', 'aba493']}; OLD = dict(white=2, cream=6, yellow=4, ochre=6, grey=5, pink=1, green=1, tiles=2)          # shares: proposals of baixa-grid.md, to check against photos
SHARE = {'Rua Áurea': dict(white=4, cream=6, yellow=2, grey=5, blue=3, pink=1, tiles=2), 'Rua da Madalena': dict(white=7, cream=6, yellow=3, ochre=2, grey=3, pink=2, blue=1, tiles=3)}
FOOD, SHUT = ('cafe', 'cafed', 'cakes'), 'shutter'
TRADE = {'Rua Áurea': ['clothes', 'gold', 'souvenir', 'display', 'clothesd'], 'Rua dos Fanqueiros': ['clothes', 'clothesd', 'display', 'souvenir', SHUT], 'Rua da Madalena': ['display', SHUT, 'cafe', 'clothesd', SHUT], 'Rua do Crucifixo': ['clothesd', 'display', 'cafe', SHUT]}
SIGN = {'clothes': ['MODAS', 'TECIDOS', 'RETROSARIA', 'CAMISARIA'], 'display': ['CANDEEIROS', 'FERRAGENS', 'PAPELARIA', 'UTILIDADES'], 'cafe': ['RESTAURANTE', 'CAFÉ', 'CERVEJARIA'], 'cakes': ['PASTELARIA'], 'gold': ['OURIVESARIA', 'RELOJOARIA'], 'souvenir': ['ARTESANATO', 'LEMBRANÇAS']}          # invented trades, no real names
NARROW = ('Rua dos Sapateiros', 'Rua dos Douradores', 'Rua do Crucifixo')

def pick(all_, wish):
    out = []
    for w in wish:
        st, _, span = w.partition(':'); assert st in all_, f'{st}: not in the list, there are {list(all_)}'; lo, hi = sorted(map(float, span.split('..'))) if span else (-1e9, 1e9)
        for side, rows in all_[st].items():
            k = 1 if side in 'EW' else 0
            for q in rows:
                p, r = sorted((q['from'], q['to']), key=lambda v: v[k]); a, b = (p, r) if side in 'NW' else (r, p)          # left and right end seen from the street
                if lo <= (p[k] + r[k]) / 2 <= hi and math.dist(a, b) > 2.5: out.append(dict(id=f"{q['id']}_{''.join(c for c in st if c.isupper())[-1]}{side}", house=q['id'], st=st, side=side, k=k, span=(p[k], r[k]), a=list(a), b=list(b), ridge=q['ridge'] or 21.5, name=q.get('name')))
    assert out, 'no front in that stretch'; return out

def spots(f):
    """five places along the foot, each 1.5, 2.5 and 3.5 m in front of the wall"""
    L = math.dist(f['a'], f['b']); u = ((f['b'][0] - f['a'][0]) / L, (f['b'][1] - f['a'][1]) / L); return [(f['a'][0] + u[0] * L * t + u[1] * d, f['a'][1] + u[1] * L * t - u[0] * d) for t in (.04, .27, .5, .73, .96) for d in (1.5, 2.5, 3.5)]

def rule(F):
    H = {}; Z = np.nanmedian(np.array(height(*zip(*[p for f in F for p in spots(f)]))[0]).reshape(-1, 5, 3), axis=2)          # one question for all: every call reads the laser files again
    for f, z in zip(F, Z): assert np.isfinite(z).all(), f"{f['id']}: no laser ground"; f['z'] = [round(float(v), 2) for v in np.polyval(np.polyfit(range(5), z, 2), range(5))]; H.setdefault(f['house'], []).append(f)
    fam = {}
    for hid, fr in H.items():          # what all fronts of a house share
        r = random.Random(zlib.crc32(str(hid).encode())); z = [v for f in fr for v in f['z']]; st = fr[0]['st']
        near = {fam[g['house']] for f in fr for g in F if g['house'] in fam and g['st'] == f['st'] and g['span'][0] < f['span'][1] + .6 and g['span'][1] > f['span'][0] - .6}; share = {k: v for k, v in SHARE.get(st, OLD).items() if k not in near} or OLD
        fam[hid] = k = r.choices(list(share), list(share.values()))[0]; h = dict(base=round(max((max(z) + min(z)) / 2, max(z) - T.F1 + .43 + 2.9), 2), plaster=r.choice(FAMILY[k]), joinery=r.choice(['green', 'green', 'white', 'wine']), head=r.choice(['cut', 'cut', 'straight']), wear=round(r.uniform(.35, .85), 2), age=r.choice(T.AGES), ground=r.choice(['', 'plaster', 'plaster', 'smooth', 'granite']), **T.usual(min(max(f['ridge'] for f in fr), 26.4), r))
        if k == 'tiles': h.update(tiles=[r.choice([1, 2, 3]), r.choice(T.PATTERN)], ground=r.choice(['', 'smooth']))
        if st in NARROW and r.random() < 1 / 3: h['floors'] = [[h['floors'][0][0] + .35, 're'], *h['floors'][1:]]          # one house in three without balconies
        for f in fr:
            r = random.Random(zlib.crc32(f['id'].encode())); L = math.dist(f['a'], f['b']); n = max(1, round(L / 3.05)); w = round(min(2.2, L / n - .85), 2); f.update(json.loads(json.dumps(h)), pipe=1); f['bays'] = [round((i + .5) * L / n, 2) for i in range(n)]; f['dorm'] = [i for i in range(n) if i % 2] if h['dorm'] else []
            pool = TRADE.get(f['st'], [*FOOD, SHUT, SHUT]); door = r.randrange(n) if n > 1 else -1; kind = r.choice(pool); f['shops'] = []
            for i, y in enumerate(f['bays']):
                if i == door: f['shops'].append([y, 1.3, 3.2, 'house']); kind = r.choice([q for q in pool if q != kind]); continue
                s = [y, w, 3.2, kind]; names = SIGN.get(kind.removesuffix('d')); first = i in (0, door + 1); f['shops'].append(s + ([r.choice(names), r.choice(['stone', 'board'])] if first and names else [])); first and kind not in (SHUT, 'display') and r.random() < .5 and f['shops'][-1].extend([round(r.uniform(.9, 1.3), 2), r.choice(['d9cfb4', '2c4a3a', '7a1f1c', '20304e'])]) if len(f['shops'][-1]) > 4 else None
            f['corner'] = [False, False]
        for f in fr:          # the same house round the corner
            for g in fr:
                if g is f: continue
                for i, e in enumerate('ab'):
                    for o in 'ab':
                        if math.dist(f[e], g[o]) < .6: g[o] = list(f[e]); f['corner'][i] = True
        for f in fr:
            for on, i in zip(f['corner'], (0, -1)):
                if on and f['shops'][i][3] not in (SHUT, 'house'):
                    q = f['shops'][i]; q[3] = 'display'
                    if len(q) > 4 and q[4] in SIGN['cafe'] + SIGN['cakes']: q[4:] = [('MODAS', 'CAMISARIA')[zlib.crc32(f['id'].encode()) % 2], q[5]]      # no food sign over a clothes window (review of Rua dos Sapateiros, 24 December)
    return F

if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1]); F = rule(pick(json.loads((R / 'docs/city/baixa-fronts.json').read_text()), sys.argv[2:])); hand = out.parent / 'hand.json'; hand = json.loads(hand.read_text()) if hand.exists() else {}; known = {f['id'] for f in F}
    assert set(hand) <= known, f'hand.json names no such front: {set(hand) - known}'
    for f in F: f.update(hand.get(f['id'], {}))
    named = [f"{f['id']} {f['name']}" for f in F if f['name']]; out.parent.mkdir(parents=True, exist_ok=True); out.write_text('[\n' + ',\n'.join(json.dumps({k: v for k, v in f.items() if k not in ('house', 'st', 'side', 'k', 'span', 'ridge', 'name') and v not in ([False, False], [])}, ensure_ascii=False) for f in F) + '\n]\n')
    print(len(F), 'fronts of', len({f['house'] for f in F}), 'houses ->', out); print('known buildings, look at each by hand:', '; '.join(named) or 'none')
