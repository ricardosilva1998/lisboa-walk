# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# Rooms of shops that stand in a window round the corner: every pair of fronts of a place that share a corner, with the real triangles of the pieces.
# uv run -q --with numpy python parts/conceicao/corners.py [place ...]      0 = good. Rule that prevents it: houses.py, "A shop's room"
import gzip, json, math, sys, numpy as np
OURS = 'conceicao_west conceicao_east juliao_middle nicolau_west nicolau_east rua_comercio_west rua_comercio_east'.split(); ROOM = ('clothes', 'souvenir', 'gold', 'cafe', 'cakes', 'empty')
J, B, SEEN = json.load(open('city/shared/pieces.json')), gzip.open('city/shared/pieces.bin.gz').read(), {}
def piece(name):
    if name not in SEEN: e = J[name][0]['solid']; n = e['n']; p = np.frombuffer(B, '<u2', 3 * n, e['at']).reshape(-1, 3) / 65535 * np.array(e['size']) + e['lo']; q = e['at'] + 20 * n; SEEN[name] = p[np.frombuffer(B, '<u2', e['i'], q + (-q & 3)).reshape(-1, 3)]
    return SEEN[name]
total = 0
for place in sys.argv[1:] or OURS:
    H = json.load(open(f'parts/{place}/data/houses.json')); H = H if isinstance(H, list) else H.get('houses', H); bad = []
    for f in H:
        f['L'] = math.dist(f['a'], f['b']); c = f.get('corner', [False, False])      # rooms right at a corner become 'display', as in complete() of rows.js
        f['sh'] = [[*s[:3], 'display' if s[3].rstrip('d') in ROOM and (c[0] and s[0] - s[1] * .66 < 1 or c[1] and f['L'] - s[0] - s[1] * .66 < 1) else s[3]] for s in f.get('shops', []) if s[0] < 3 or f['L'] - s[0] < 3]
        f['A'] = np.array(f['a']); f['u'] = (np.array(f['b']) - f['A']) / f['L']; f['out'] = np.array([f['u'][1], -f['u'][0]])
    for f in H:
        for g in H:
            if g is f or min(math.dist(f['a'], g['b']), math.dist(f['b'], g['a'])) > .3: continue
            for s in g['sh']:
                if s[3] not in J or 'solid' not in J[s[3]][0]: continue
                T = piece(s[3]); P = g['A'] + (T[..., 1] * s[1] / (1.3 if s[3] == 'house' else 2.2) + s[0])[..., None] * g['u'] + T[..., 0][..., None] * g['out'] - f['A']; y, o, z = P @ f['u'], P @ f['out'], T[..., 2] * s[2] / 3.2
                N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); size = np.linalg.norm(N, axis=1); N = N / (size[:, None] + 1e-12); side = (N[:, :1] * g['out'] + N[:, 1:2] * g['u']) @ f['out']
                for t in f['sh']:
                    k = (size > 1e-4) & (abs(N[:, 2]) < .5) & (side > -.95) & (y.max(1) > t[0] - t[1] / 2 + .01) & (y.min(1) < t[0] + t[1] / 2 - .01) & (o.max(1) > -.25) & (o.min(1) < .05) & (z.min(1) < t[2])      # upright, not turned right away, before the glass
                    if k.any(): bad.append(f"{f['id']} at {t[0]}: room of {g['id']} at {s[0]}")
    total += len(bad); print(place, len(bad), *bad[:4], sep=' | ')
sys.exit(total > 0)
