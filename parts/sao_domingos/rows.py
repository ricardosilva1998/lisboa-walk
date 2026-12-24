# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The plain houses of Rua das Portas de Santo Antao as a list for Chiado's house tool (parts/chiado/rows.js), and which houses of the simple city go.
Ends from OpenStreetMap, eaves from the laser. Colours, balconies: 330, 305, 324, 325, 303; a house without a line in FACTS is dealt out by the tool (no photo).
uv run -q --with numpy python parts/sao_domingos/rows.py -> data/houses.json, data/gone.json; check: node parts/chiado/rows.check.mjs parts/sao_domingos/data/houses.json"""
import json
import numpy as np
import place as P, study as S
SPECIAL = {96192123: 'Odeon', 96390013: 'Politeama', 96299647: 'Casa do Alentejo', 96390019: 'red hotel', 96390844: 'Coliseu', 176226817: 'Ateneu', 96390000: 'Associacao Comercial'}      # street.py
LARGO = [95408993, 96299593, 96299652, 96306172, 96306175, 96313025, 96313056, 96313066, 96313076, 96313095, 96299617]                                       # church.py, houses.py, palace.py (the last one)
FACTS = {96299641: dict(plaster='dcaea0'), 96299627: dict(plaster='9a5a44', joinery='white'), 96299650: dict(plaster='a8664c', joinery='white'), 96299651: dict(plaster='dcb27c'), 96299634: dict(plaster='e2c88e'), 96299626: dict(plaster='ddd2b4'),
         96299618: dict(plaster='ddd3b8', joinery='green'), 96299621: dict(plaster='d8cdb0', joinery='green'), 96299623: dict(plaster='e4dbc4', joinery='green'), 96299624: dict(plaster='d9ceb2', joinery='green'), 96390831: dict(plaster='e8b98e', joinery='white', roof='tile'), 96390850: dict(plaster='dfae9c', age='patches'), 96390011: dict(plaster='d6d0c0'), 96390032: dict(plaster='e3d5b4'), 96390843: dict(plaster='e6e2d6', roof='parapet', floors=[])}
# Rua Dom Antao de Almada, from our seam beside the church to Praca da Figueira (photo 19): nobody's place, the simple city stood there bare (review 23 Dec, point 14).  id: house, a, b, eave, facts; the ends towards the streets behind too, as the simple houses go
AWN = lambda L, n, w=2.2: [[(i + .5) * L / n, w, 2.9, k, '', 'none', *([1.1, '1c1f22'] if k != 'house' else [])] for i in range(n) for k in [('house', 'clothes', 'display', 'cafe', 'gold')[i % 5]]]
TILE = dict(plaster='a3b0b4', joinery='white', roof='mansard', dorm=list(range(1, 12, 2)), base=0., age='fresh', upper=4)
LANE = [('96306239a', (83.6, 64.7), (78.7, 25.8), 19.4, dict(TILE, shops=AWN(39.2, 13))), ('96306239b', (78.7, 25.8), (114.4, 23.8), 19.4, dict(TILE, roof='parapet', dorm=[])), ('96306239c', (114.4, 23.8), (116.6, 36.2), 19.4, dict(TILE, roof='parapet', dorm=[])),
        ('96299610a', (61.4, 23.7), (71.5, 23.2), 17.9, dict(plaster='e3d9bd', base=0., roof='parapet')), ('96299610b', (71.5, 23.2), (71.9, 41.9), 17.9, dict(plaster='e3d9bd', base=0.)), ('96299629a', (71.9, 41.9), (72.3, 60.1), 17.6, dict(plaster='ddd0ae', dorm=[1, 3])), ('96299637b', (72.3, 60.1), (72.4, 66.4), 15.7, dict(plaster='e6dcc0', roof='parapet'))]
def edges(w): p = np.array(w['p'][:-1]); q = np.roll(p, -1, 0); return (p, q) if np.sum(p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]) > 0 else (p[::-1], np.roll(p[::-1], -1, 0))
def shared(gone):
    """Edges of our bodies where Restauradores' fronts stand: our wall starts above their eaves only, or it stands before their shop windows (usability, 23 Dec). The same for the Ateneu's own side towards the passage, street.py's first 15 m of it."""
    g = next(g for g in gone if g['p'][-1] == [-25.7, 349.7]); a, b = np.array(g['p'][-1]), np.array(g['p'][0]); g['front'].append(len(g['p']) - 1); g['p'].append(np.round(a + (b - a) / np.hypot(*(b - a)) * 14.9, 2).tolist())
    for f in [f for part in ['restauradores'] + ['lavra'] * P.LAVRA for f in json.loads((P.HERE.parent / part / 'data/houses.json').read_text())]:
        for g in gone:
            for k, (a, b) in enumerate(zip(np.array(g['p']), np.roll(g['p'], -1, 0))):
                if k not in g['front'] and np.hypot(*(b - a)) > 1.5 and all(P.apart([f['a'], f['b']], *(a + (b - a) * t)) < 1.2 for t in (.1, .3, .5, .7, .9)): g['front'].append(k); g.setdefault('over', {})[k] = round(f['top'], 2)


def coliseu(out, gone):
    """parts/santo_antao draws these houses behind our fronts: no body, or a shorter one (the simple houses go all the same), and the passage to the Patio do Tronco opens; its stone arch is street.py's tronco()."""
    for g in gone:
        has = lambda x, y: any(np.hypot(p[0] - x, p[1] - y) < .4 for p in g['p'])
        if has(-49, 394.7) and has(-54.8, 418.3) or has(8.1, 251.5) and has(60.5, 231.5): g['body'] = []
        if has(-22.3, 342.9) and has(60.4, 325.7): g['body'] = [[-22, 343], [-5, 295], [19.51, 303.68], [2.51, 351.68]]; g['front'] = [0]
    assert [len(g['body']) for g in gone if 'body' in g].count(0) == 2 and sum('body' in g for g in gone) == 3
    f = next(f for f in out if f['id'] == '96192098a'); (x, y), w = P.GAPS[1]; c = float(np.hypot(x - f['a'][0], y - f['a'][1])); f.update(open=[c - w / 2, c + w / 2, 6.8], shops=[[1.35, 1.3, 2.9, 'house']])
def main():
    O = json.loads((P.HERE / 'data/osm.json').read_text())['ways']; T = S.read('top'); G = S.read('ground'); H = [w for w in O if w['closed'] and ('building' in w['tags'] or w['id'] == 96299617)]; out, gone = [], []; sides = [[P.WEST[a], P.WEST[b]] for a, b in P.SIDES.values()] + [[P.EAST[11], P.EAST[10]]]
    solid = lambda x, y: any(P.inside(w['p'][:-1], x, y) for w in H)
    for w in H:
        p, q = edges(w); front = []; ids = w['id']
        for a, b in zip(p, q):
            L = np.hypot(*(b - a))
            if L < 1.5: continue
            u = (b - a) / L; n = np.array([u[1], -u[0]]); mid = (a + b) / 2; street = any(max(P.apart(l, *a), P.apart(l, *b), P.apart(l, *mid)) < .9 for l in (P.WEST, P.EAST))
            side = not street and any(min(P.apart(s, *a), P.apart(s, *b)) < 1.2 for s in sides) and not solid(*(mid + n * 1.5))      # goes round the corner into a side street
            if street or side: front.append((a, b, L, n, street))
        if not any(f[4] for f in front) and ids not in LARGO: continue
        # 96390003 was a shell behind scaffolding when the laser flew (330): the neighbours' height
        own = ids in SPECIAL or ids in LARGO; seen = [any(f[0] is a_ or np.allclose(f[0], a_) and np.allclose(f[1], b_) for f in front) or ids in LARGO and any(max(P.apart(l, *a_), P.apart(l, *b_), P.apart(l, *((a_ + b_) / 2))) < 1.2 for l in (P.CHURCH, P.CREAM, P.RAMP + P.RAMP[:1], [P.EAST[0]] + P.PALACE)) for a_, b_ in zip(p, q)]
        g = np.stack(np.meshgrid(np.arange(p[:, 0].min(), p[:, 0].max(), 1.), np.arange(p[:, 1].min(), p[:, 1].max(), 1.)), -1).reshape(-1, 2); g = g[P.inside(p, *g.T)]; high = np.sort(S.at(T, *g.T)); body = dict(p=np.round(p, 2).tolist(), front=[i for i, v in enumerate(seen) if v], z=round(float(min(S.at(G, *(p + (p.mean(0) - p) * -.05).T))) - 1, 1), top=round(float(np.percentile(high, 30)), 1), own=int(own)); gone.append(body)
        if own: continue
        k = [np.median([S.at(T, *(a + (b - a) * t - n * d)) for t in np.linspace(.3, .7, 9) for d in (1., 1.6, 2.2)]) for a, b, L, n, st in front if st]; top = round(float(max(k)), 1); body['top'] = 15.1 if ids == 96390003 else round(min(body['top'], top - .3), 1)
        for i, (a, b, L, n, st) in enumerate(front):
            h = lambda t: float(P.z('low', *(a + (b - a) * t + n * .4))) if st else float(S.at(G, *(a + (b - a) * t + n * 1.2)))
            out.append(dict(id=f'{ids}{"abc"[i]}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(h(t), 2) for t in np.linspace(0, 1, 5)], top=max(top, 5.), **FACTS.get(ids, {})))
            if (d := {'96390003b': 6.6, '96390843b': 3.5}.get(out[-1]['id'])): out[-1]['deep'] = d      # the outline; the tool's 11 m stood out into Rua do Jardim do Regedor and into Beco de Sao Luis da Pena (holes session, 23 Dec)
            if out[-1]['id'] == '96390843b': out[-1]['shops'] = [[round(1.556 + 3.111 * k, 2), 1.3 if t == 'house' else 2.2, 2.25, t] for k, t in enumerate(('display', 'display', 'cakes', 'house', 'clothes', 'display'))]      # as dealt, but no souvenir room: 7 m deep, it came out into the lane
            near = lambda c: any(np.hypot(*(c - d)) < .1 for j, f in enumerate(front) if j != i for d in f[:2]); out[-1]['corner'] = [near(a), near(b)]
            if top < 5: out[-1].update({'top': 15.4} if ids == 96390003 else {'band': 3.})
    # the lane between the two palaces, seen from the Largo (review 23 Dec): the map's corner of the white palace stood 2 m before houses.py's front with its windows; the hill house behind has windows in its top four floors only
    b = next(b for b in gone if [85.2, 149.3] in np.round(b['p'], 1).tolist()); b['p'] = [{(89., 157.): [89.6, 156.7], (85.2, 149.3): [87.9, 148.]}.get(tuple(np.round(v, 1).tolist()), v) for v in b['p']]
    a, b = np.array([88.55, 162.85]), np.array([96.05, 157.45]); out.append(dict(id='96313056a', a=a.tolist(), b=b.tolist(), z=[round(float(S.at(G, *(a + (b - a) * t + np.array([-.58, -.81]) * 1.2))), 2) for t in np.linspace(0, 1, 5)], top=22.5, corner=[False, False], ground='plaster', shops=[[2.2, 1.1, 2.3, 'house'], [6.8, .95, 1.5, 'shutter']]))
    next(g for g in gone if [88.6, 162.9] in np.round(g['p'], 1).tolist() and [96.1, 157.5] in np.round(g['p'], 1).tolist())['front'].append(12)      # the openings of a front need nothing behind them
    way = lambda l: np.subtract(l[2], l[1]) / np.hypot(*np.subtract(l[2], l[1])); turn = lambda l, m: l[2] == m[1] and abs(way(l) @ way(m)) < .5          # two fronts at a right angle: neither gets a side wall there, it would close the other's windows
    for i, a, b, top, facts in LANE:
        a, b = np.array(a), np.array(b); u = (b - a) / np.hypot(*(b - a)); n = np.array([u[1], -u[0]]); out.append(dict(id=i, a=a.tolist(), b=b.tolist(), z=[round(float(np.clip(S.at(G, *(a + (b - a) * t + n * 1.2)), -.25, .05)), 2) for t in np.linspace(0, 1, 9)], **{'top': top, 'corner': [any(turn(l, (i, tuple(a), tuple(b))) for l in LANE), any(turn((i, tuple(a), tuple(b)), l) for l in LANE)], **facts}))
    for i, top in ((96306239, 19.1), (96299610, 17.6), (96299629, 17.3)):          # 96299637 is houses.py's 'closed'
        p, q = edges(next(w for w in H if w['id'] == i)); gone.append(dict(p=np.round(p, 2).tolist(), front=[k for k, (a, b) in enumerate(zip(p, q)) if any(np.allclose(a, l[1]) and np.allclose(b, l[2]) for l in LANE)], z=-1., top=top, own=0))
    for p, top in (([[11.15, 252.81], [13.9, 254.], [8.28, 266.25], [7.38, 265.55]], 7.35), ([[8.28, 266.25], [7.24, 268.53], [6.88, 268.36], [7.92, 266.08]], 7.35), ([[7.24, 268.53], [6.26, 270.66], [5.9, 270.49], [6.88, 268.36]], 6.2)):
        gone.append(dict(p=p, front=[], z=4.2, top=top, own=0))      # 96390843 from the lane behind it: plain walls on its body up to the roof of the fronts, or one looks into their open backs (holes session, 23 Dec)
    shared(gone)
    if P.COLISEU: coliseu(out, gone)
    (P.OUT / 'data/houses.json').write_text('[' + ',\n'.join(json.dumps(o) for o in out) + ']'); (P.OUT / 'data/gone.json').write_text(json.dumps(gone)); print(len(out), 'fronts,', len(gone), 'houses go'); [print(o['id'], o['a'], o['b'], o['z'][0], o['z'][-1], o['top'], o['corner']) for o in out]
if __name__ == '__main__': main()
