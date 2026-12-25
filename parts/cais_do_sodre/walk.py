# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything one bumps into -> data/walk.json {walls: [ax, ay, bx, by, z0, z1] (free side on the left from a to b), posts: [x, y, r, z0, z1], trees and small (small.py): {kind: [x, y, z, degrees, scale]}}. Called at the end of build.py; house rows bring their own walls."""
import json, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
RADIUS = dict(lamp_ornate=.32, lamp_modern=.17, column=.17, tram_pole=.18, bollard=.08, dome=.24, young=.1, parasol=.2, poplar=.12, nettle=.18, jacaranda=.22, tipuana=.40, olive=.2, pine=.3, plane=.28, washingtonia=.25); LOW = dict(bollard=.93, dome=.39,); TREES = ('young', 'poplar', 'nettle', 'jacaranda', 'tipuana', 'olive', 'pine', 'plane', 'washingtonia')
def write(mods, small):
    S = json.loads((HERE / 'data/places.json').read_text()); G = np.load(HERE / 'cache/ground.npz'); W, P = [], []; add = lambda a, b, z0, z1: W.append([*a[:2], *b[:2], z0, z1])
    for m in mods: W += [list(w) for w in getattr(m, 'WALLS', [])]; P += [list(p) for p in getattr(m, 'POSTS', [])]
    for k, r in RADIUS.items(): P += [[x, y, r * (s if k in TREES else 1), z - .3, z + LOW.get(k, 5.)] for x, y, z, w, s in S.get(k, [])]
    for (ax, ay, bx, by), (za, zb) in zip(G['coast'], G['cz']):      # quays: nobody walks into the river
        z = np.nanmax([za, zb, -8.]); add((ax, ay), (bx, by), z - 1.5, z + 1.2)
    EAST = 'slope' in G.files      # the half east of x -465 (parts/ribeira_das_naus)
    for ax, ay, bx, by in G['shore'] if EAST else (): add((ax, ay), (bx, by), -12, -8.4)      # nor from the beach
    if EAST: add((-430, -838.2), (-180, -838.2), -12, -5)      # as far as the water on the planks
    D = G['dock'][:, :2] if EAST else []      # the rim of the dry dock from both sides, open to the south
    for a, b in zip(D, D[1:]): add(b, a, -7.6, -4.5); add(a, b, -10, -7.7)
    W = [[round(float(q), 2) for q in w] for w in W if np.hypot(w[2] - w[0], w[3] - w[1]) > .05]; P = [[round(float(q), 2) for q in p] for p in P]
    assert np.isfinite(np.array(W)).all() and np.isfinite(np.array(P)).all(); (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=W, posts=P, trees={k: S[k] for k in TREES if k in S}, small=small), separators=(',', ':'))); print('WALK', len(W), 'walls', len(P), 'posts')
