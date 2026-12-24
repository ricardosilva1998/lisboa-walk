# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the page needs before it loads anything here: place.json (outline, houses to hide) and walk.json (walls, posts, open borders).
uv run -q --with numpy python parts/sao_domingos/plug.py        after a change in place.py or largo.py's positions"""
import ast, json, random, re
import numpy as np
import place as P
from rows import LANE
SEAMS = [P.EDGE, P.FIGUEIRA, [P.WEST[0], P.WEST[1]], [P.WEST[-1], P.EAST[-1]], [(119.9, 96.3), P.SHOPS[-1]], *[[P.WEST[a], P.WEST[b]] for a, b in P.SIDES.values()], [(-22., 343.), (-25.8, 349.6)], [(6.3, 271.), (10.6, 274.2)]]      # the last: Beco de Sao Luis da Pena, up to Santana; before it: the yard way beside the Coliseu
UPHILL = [[(122., 103.), (122.7, 112.)], [(80.5, 134.), (87.3, 148.3)], [(88.2, 171.5), (86., 173.3)]]      # streets that leave the ramp
WEDGE = [[122.3, 106.86], [123.38, 109.25], [122.62, 111.94]]          # near.js wedge(): ground beyond our line at the foot of that first street, where the page hides the simple city's cut triangles
JOIN = [(60., 113.3), (60., 123.75)]                         # Largo and ramp are one floor here
# restaurant tables along the walls: side, from y, to y, cloth colours, chair colour, parasol or None (349, 330, 347, 303, 305; lengths estimated)
SETS = [('W', 160.5, 171., ['a3201f', 'e8e4d8'], 'd8d4c8', '7a5a3c'), ('W', 177.5, 191., ['2f4f9a', '2f4f9a'], '9aa0a4', None), ('W', 208., 226., ['d9ae3c', 'd9ae3c'], 'd8d4c8', None), ('W', 288., 299., ['e8e4d8', 'e8e4d8'], 'd8d4c8', 'e4dfd2'), ('W', 303., 320., ['e8e4d8', '8a2f24'], 'd8d4c8', 'd8c49c'), ('E', 253., 268., ['e8e4d8', 'e8e4d8'], 'd8d4c8', 'e4dfd2'),
        (((-.6, 287.8), (4.5, 286.04)), 0., 5.4, ['e8e4d8', 'e8e4d8'], 'd8d4c8', 'eeeae0'), (((-5., 295.), (-3.2, 288.7)), 0., 6.5, ['e8e4d8'], 'd8d4c8', None)]      # before the red hotel (303): a wall line instead of a side, metres along it; one cloth colour = one row
def terraces():
    """-> [name, x, y, z, turn, colour] for the row tool's shared pieces, and a post for every table."""
    R, out, posts = random.Random(330), [], []; c = lambda h: [round((int(h[i:i + 2], 16) / 255) ** 2.2, 3) for i in (0, 2, 4)]; put = lambda n, x, y, t, h='ffffff': out.append([n, round(x, 2), round(y, 2), round(float(P.z('low', x, y)), 3), round(t, 3), c(h)])
    for side, y0, y1, cloths, seat, shade in SETS:
        line = np.array(side if isinstance(side, tuple) else P.WEST if side == 'W' else P.EAST, float); y, k = y0 + .9, 0
        while y < y1 - .6:
            if isinstance(side, tuple): u = (line[1] - line[0]) / np.hypot(*(line[1] - line[0])); at = line[0] + u * y; n = np.array([u[1], -u[0]])
            else: x = np.interp(y, line[:, 1], line[:, 0]); x2 = np.interp(y + 1, line[:, 1], line[:, 0]); u = np.array([x2 - x, 1.]); u /= np.hypot(*u); n = np.array([u[1], -u[0]]) * (1 if side == 'W' else -1); at = np.array([x, y])
            t = float(np.arctan2(u[1], u[0]) - np.pi / 2)
            for row, d in enumerate((1.25, 2.95)[:len(cloths)]):
                q = at + n * d + u * R.uniform(-.08, .08); a = t + R.uniform(-.07, .07); put('table', *q, a); put('cloth', *q, a, cloths[(k + row) % len(cloths)]); posts.append([round(float(q[0]), 2), round(float(q[1]), 2), .55, round(out[-1][3] - .1, 2), round(out[-1][3] + 1., 2)]); R.random() < .8 and put('setting', *q, a)
                for e in (-1, 1): p = q + u * e * R.uniform(.60, .74); put('chair', *p, a + (np.pi if e > 0 else 0) + R.uniform(-.3, .3), seat)
            if shade and k % 2 == 0: q = at + n * 2.1 + u * .9; put('parasol', *q, t, shade)
            y += 1.85; k += 1
    return out, posts
def on(line, a, b): return max(P.apart(line, *a), P.apart(line, *b), P.apart(line, *((np.add(a, b)) / 2))) < .06
BORDERS = dict(coliseu=[[-22, 343], [-5, 295], .62], alentejo=[[8.1, 251.5], [20.5, 213.6], 1.52], tronco=[[-50.18, 399.22], 3.6, 2.7])          # with parts/santo_antao: theirs begins so many metres behind these fronts; the passage: middle, width, foot
LAVRA = P.LAVRA                                              # not online yet: until then our north end meets the simple city, 22 cm higher there. Run rows.py and this file again when lavra goes into the list
PATCH = next((json.loads(f.read_text()) for f in (P.OUT / 'data/patch.json', P.HERE / 'data/patch.json') if f.exists()), None)      # printed by patch.mjs for one version of the city; without it the old WEDGE
def cut(w):
    """A wall without the gaps of place.GAPS that lie on it."""
    a, b = np.array(w[:2]), np.array(w[2:4]); L = float(np.hypot(*(b - a))); u = (b - a) / L; parts = [(0., L)]
    for m, wide in P.GAPS:
        s = float(np.dot(np.subtract(m, a), u))
        if P.apart([a, b], *m) < .6 and 0 < s < L: parts = [(p, q) for lo, hi in parts for p, q in ((lo, min(hi, s - wide / 2)), (max(lo, s + wide / 2), hi)) if q - p > .02]
    return [w] if parts == [(0., L)] else [[*map(float, np.round([*(a + u * p), *(a + u * q)], 2)), *w[4:]] for p, q in parts]
def make():
    walls = []
    p5, p6 = np.array(P.PARAPET[5]), np.array(P.PARAPET[6]); gate = tuple((p5 + p6) / 2)          # palace.py leaves the parapet open for cars from p5 to here
    for zone, ring in P.ZONES.items():
        ring = [q for k, a in enumerate(ring) for q in ([a, gate] if {a, ring[(k + 1) % len(ring)]} == {P.PARAPET[5], P.PARAPET[6]} else [a])]
        r = np.asarray(ring, float); area = np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]); r = r if area > 0 else r[::-1]
        for a, b in zip(r, np.roll(r, -1, 0)):               # counter-clockwise, so the free side is on the left
            if np.hypot(*(b - a)) < .05 or any(on(s, a, b) for s in [*SEAMS, JOIN, [P.PARAPET[5], gate], *(UPHILL if zone == 'ramp' else [])]): continue
            z = [float(P.z(zone, *p)) for p in (a, b)]; rail = zone == 'ramp' and on(P.WALL, a, b) or zone == 'court' and on(P.PARAPET, a, b); walls.append([*map(float, np.round([*a, *b, min(z) - .4, max(z) + (1.15 if rail else 5.)], 2))])
    walls += [[*a, *b, -.6, 5.] for _, a, b, _, _ in LANE]
    walls += [[*a, *b, 0., 30.] for a, b in (((6.2, 270.8), (13.9, 254.)), ((13.9, 254.), (30.5, 261.4)), ((30.5, 261.4), (44.8, 263.6)))]      # houses of ours along that lane: the simple city's own are gone there
    # the same house 96313095 towards the lane: no floor there but no wall either, and people caught on its corner (usability, 24 Dec). Its tip is cut by 15 cm: the page's step() feels round you at twelve points only and sticks at a sharp corner (cache/lines.mjs: 37 of 192 walks before, 4 with the wall, 0 with the cut)
    tip, ends = np.array([122.7, 112.]), [np.array(q) for q in ((112.5, 117.), (127.7, 123.7))]; a, b = [np.round(tip + (q - tip) / np.hypot(*(q - tip)) * .15, 2).tolist() for q in ends]
    old = next(w for w in walls if w[:4] == [122.7, 112., 112.5, 117.]); old[:2] = a; walls += [[*a, *b, 2., 30.], [*b, 127.7, 123.7, 2., 30.]]
    walls = [q for w in walls for q in cut(w)]
    src = (P.HERE / 'largo.py').read_text(); lamps = ast.literal_eval(re.search(r'^LAMPS = (\[.*?\])  ', src, re.M)[1])
    low, ramp = (lambda x, y: float(P.z('low', x, y))), (lambda x, y: float(P.z('ramp', x, y))); post = lambda x, y, r, h, f: [x, y, r, round(f(x, y) - .2, 2), round(f(x, y) + h, 2)]
    posts = [post(71.9, 99.0, .95, 1.25, low), post(68.3, 79.8, .62, 2.3, low), post(66.7, 84.2, .35, 6., low), *[post(x, y, .16, 4.6, ramp) for x, y in lamps]]
    things, tables = terraces(); posts += tables
    # meet: where near.js pulls our edge to the simple city's ground. Not towards Restauradores and Lavra: those floors are built to data/seams.json, and while they load the simple city lies there up to 29 cm higher
    (P.OUT / 'walk.json').write_text(json.dumps(dict(open=[[*map(float, a), *map(float, b)] for s in [*SEAMS[1:], *UPHILL] for a, b in zip(s, s[1:])], meet=[[*map(float, a), *map(float, b)] for s in (SEAMS[1], *([] if LAVRA else [SEAMS[3]]), SEAMS[4], SEAMS[-2], SEAMS[-1], *UPHILL) for a, b in zip(s, s[1:])], walls=walls, posts=posts, things=things, **({'patch': {k: PATCH[k] for k in ('at', 'tris')}} if PATCH else {})), separators=(',', ':')))
    gone = json.loads((P.OUT / 'data/gone.json').read_text()); hide = []
    for g in gone:                                           # a house goes when its middle is inside: its own outline, plus a small square round the middle for bent ones
        c = np.mean(g['p'], 0); hide.append(g['p']); hide += [] if P.inside(g['p'], *c) else [np.round(c + d, 1).tolist() for d in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
    hide.append(next(w['p'][:-1] for w in json.loads((P.HERE / 'data/osm.json').read_text())['ways'] if w['id'] == 96299637))          # houses.py's 'almada': the plain house stood in front of its windows
    hide.append([[88.9, 158.9], [89.1, 158.9], [89.1, 159.1], [88.9, 159.1]])          # the simple city's tree in the lane right of the palace
    ring = [[round(v, 2) for v in q] for q in P.LOW]; more = [[[round(v, 2) for v in q] for q in z] for z in (P.RAMP, P.COURT)]
    k = more[0].index([122.0, 103.0]) + 1; floors = [*more, *PATCH['rings']] if PATCH else [more[0][:k] + WEDGE + more[0][k:], *more[1:]]
    (P.OUT / 'place.json').write_text(json.dumps(dict(**dict(borders=BORDERS) if P.COLISEU else {}, name='Largo de São Domingos', add='addSaoDomingos', outline=ring, floors=floors, hide=more + [h for h in hide if h] + (PATCH['hide'] if PATCH else []), noCars=[], replaces=['ginjinha_standin', 'far_church', 'far_cream', 'N2_back']), ensure_ascii=False, separators=(',', ':'))); return walls, posts, hide
def check(walls, posts):
    """Flood the floor from Rossio's corner, 0.4 m away from every wall and post: every street that leaves the place, the ramp and the palace's court must be reached."""
    X, Y = np.meshgrid(np.arange(-60, 126, .25), np.arange(62, 406, .25)); free = np.zeros(X.shape, bool)
    for r in P.ZONES.values(): free |= P.inside(r, X, Y)
    for ax, ay, bx, by, *_ in walls: free &= P.apart([(ax, ay), (bx, by)], X, Y) > .4
    for x, y, r, *_ in posts: free &= np.hypot(X - x, Y - y) > r + .4
    at = lambda x, y: (int(round((y - 62) / .25)), int(round((x + 60) / .25))); todo, seen = [at(59., 96.)], np.zeros(free.shape, bool); assert free[todo[0]]
    while todo:
        i, j = todo.pop()
        if 0 <= i < free.shape[0] and 0 <= j < free.shape[1] and free[i, j] and not seen[i, j]: seen[i, j] = True; todo += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
    ends = {'Figueira': P.FIGUEIRA, 'behind the theatre': SEAMS[2], 'north end': SEAMS[3], 'Barros Queiros': SEAMS[4], **{k: [P.WEST[a], P.WEST[b]] for k, (a, b) in P.SIDES.items()}, **{f'uphill {k}': l for k, l in enumerate(UPHILL)}, 'Beco de Sao Luis': SEAMS[-1], 'beside the Coliseu': SEAMS[-2], 'court': [(60., 128.), (60., 132.)]}
    for k, (a, b) in ends.items(): d = P.apart([a, b], X, Y); n = int((seen & (d < .6)).sum()); assert n > 8, f'{k}: closed ({n})'
    print('walk:', len(ends), 'ways out reached,', int(seen.sum() / 16), 'm2 of', int(free.sum() / 16))
if __name__ == '__main__': w, p, h = make(); print(len(w), 'walls,', len(p), 'posts,', sum(map(bool, h)), 'outlines to hide'); check(w, p)
