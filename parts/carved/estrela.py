# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Front set of the Basílica da Estrela from the kit, measured on photos 460 (35.7 px per metre) and 527. Order: parts/estrela/ORDERS.md.
Every call returns a Piece in metres: o out of the wall, y to the right seen from the front, z up; its back lies in the wall (o 0), its zero point is written at each call.
    import sys; sys.path.insert(0, '<root>/parts/carved'); import estrela as S
    m.join(S.window(lod=1), (0, y, 77.3))            # Mesh.join of parts/buildings/mesh.py, or  v, t, colour = S.window().tris()
The openings of the wall: S.HOLE['window'], ['niche'], ['low_niche'], ['door']: outlines (y, z) that run anticlockwise, same zero point as the piece.
    uv run -q --with numpy --with pillow python parts/carved/estrela.py       -> cache/look/estrela-*.png and the triangles of the whole front"""
import math
import numpy as np
import carved as C
STONE = dict(mat='trim', tint=(1.04, 1.03, 1.0))          # Estrela's own material and light tone; the kit's hollows multiply on it
arc = lambda r, z, a0, a1, n: [(r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(a0, a1, n + 1)]
flip = lambda L: [(-y, z) for y, z in L[::-1]]
both = lambda *S: [list(q) for q in S] + [flip(q) for q in S[::-1]]          # stretches of the right half, first to last, then the left half
flat = lambda S: [p for i, q in enumerate(S) for p in (q if i == 0 else q[1:])]
SHOULDER = [(.75, 2.80), (.75, 3.10), (.71, 3.19), (.58, 3.22)]          # upper windows and niches: the round head is narrower than the opening
HOLE = dict(window=flat(both([(.75, 0), (.75, 2.80)], SHOULDER, arc(.58, 3.22, 0, math.pi / 2, 8))), low_niche=[(.70, 0)] + arc(.70, 2.84, 0, math.pi, 16) + [(-.70, 0)], door=[(1.05, 0)] + arc(1.05, 4.65, 0, math.pi, 20) + [(-1.05, 0)]); HOLE['niche'] = HOLE['window']
HOOD = dict(angle=[(1.09, 4.14), (0, 4.62)], round=[(1.09, 4.14), (.98, 4.24), (.74, 4.40), (.40, 4.53), (0, 4.58)])


def capital(lod=0):
    """On the four columns. Zero point: middle of the shaft's top, all round; shaft radius .38 there, 1.0 m high, slab 1.22 wide."""
    return C.capital('composite', .38, 1.0, lod, **STONE)
def pillar_capital(broad=True, storey=0, d=.2, lod=0):
    """On the flat pillars. Zero point: middle of the shaft's top, back in the wall. storey 0: shafts 1.40 (broad) or .90 wide, 1.0 high; storey 1: 1.28 or .70 wide, .84 high. d: how far the shaft stands out."""
    w = ((.90, 1.40), (.70, 1.28))[storey][broad]; return C.flat_capital(w, (1.0, .84)[storey], d, 3 if broad else 2, lod, **STONE)
def vase(h=3.4, lod=0):
    """Pairs on the roof edge (3.4 high), smaller ones on the towers. Zero point: middle of the foot, all round; a corner points to the front."""
    return C.torch(h, lod, **STONE)
def _upper(kind, foot, lod):
    m = C.Piece(**STONE); L = HOOD[kind] if lod == 0 or kind == 'angle' else HOOD[kind][::2]; ear = [(1.16, 2.80), (1.17, 3.02), (1.13, 3.26), (1.05, 3.46), (1.02, 3.72), (1.03, 4.14)]
    inner = both([(.75, 0), (.75, 2.80)], [(.75, 2.80), (.75, 2.80)], SHOULDER, arc(.58, 3.22, 0, math.pi / 2, (8, 5, 3)[lod])); outer = both([(1.02, 0), (1.02, 2.80)], [(1.02, 2.80), (1.16, 2.80)], ear if lod == 0 else [ear[i] for i in (0, 2, 3, 5)] if lod == 1 else [ear[0], ear[-1]], [(1.03, 4.14), *L[1:]])
    m.join(C.plate(inner, outer, .10, -.06, **STONE)); L = L + flip(L)[1:]; C.sweep(m, L, C.sec('hood' if lod < 2 else 'fillet', .20, .42))
    if foot: C.block(m, 0, .10, -1.02, 1.02, foot, -.001); C.block(m, 0, .14, -.80, .80, foot * .72, -.02)
    if lod < 2:
        edge = flat(outer[:3]); [C.sweep(m, q, [(-.07, .10, .6), (-.05, .135), (0, .135), (0, .02, .6)]) for q in (edge, flip(edge))]; q = HOLE['window']; C.sweep(m, q, [(0, .10, .7), (.02, .125), (.07, .125), (.08, .10, .6)])
        m.join(C.keystone(.70, .42, .25, .24, .08, lod, **STONE), (0, 0, 3.80))
    return m
def window(lod=0):
    """Frame, keystone and low angled hood of an upper window. Zero point: middle of the opening's foot; 1.5 wide, 3.8 high."""
    return _upper('angle', -.40, lod)
def niche(lod=0):
    """The same frame with a round hood, shelf on two brackets, for the upper niches. Zero point: middle of the niche's floor edge; 1.5 wide, 3.8 high."""
    return _upper('round', 0, lod).join(C.shelf(2.42, .36, .15, lod, .92, .42, .26, **STONE))
def low_niche(lod=0):
    """Lower niches: strips, two brackets under a small gable with level ends, keystone, shelf, and the angled panel on the wall above. Zero point: middle of the niche's floor edge; 1.4 wide, 3.54 high."""
    m = C.Piece(**STONE); n = (8, 5, 3)[lod]; m.join(C.plate(both([(.70, 0), (.70, 2.84)], arc(.70, 2.84, 0, math.pi / 2, n)), both([(1.09, 0), (1.09, 3.74)], [(1.09, 3.74), (.86, 3.74), (0, 4.14)]), .10, -.06, **STONE))
    C.sweep(m, [(1.20, 3.72), (.86, 3.72), (0, 4.12), (-.86, 3.72), (-1.20, 3.72)], C.sec('hood' if lod < 2 else 'fillet', .20, .46)); m.join(C.shelf(2.56, .38, .16, lod, .98, .34, .30, **STONE))
    if lod < 2:
        for g in (1, -1): m.join(C.console(.27, .26, .70, lod, **STONE), (.09, g * .90, 3.42))
        m.join(C.keystone(.50, .40, .24, .20, .08, lod, **STONE), (0, 0, 3.52)); C.sweep(m, [(.70, 0), *arc(.70, 2.84, 0, math.pi, 2 * n), (-.70, 0)], [(0, .10, .7), (.02, .125), (.07, .125), (.08, .10, .6)])
        m.join(_panel([(0, 4.84), (1.0, 4.16)], [(0, 5.16), (.72, 4.73)], 1.0, .72, 5.85, 6.30, 6.69, .05, lod))
    return m
def _panel(low, high, wide, inside, elbow, top, end, ear, lod):
    """Raised panel with ears on the wall over a door or niche; low, high: right half of its lower edge and of the field's lower edge, from the middle outwards."""
    inner = [high, [high[-1], (inside, elbow)], [(inside, elbow)] * 2, [(inside, elbow), (inside, top)], [(inside, top), (0, top)]]; outer = [low, [low[-1], (wide, elbow)], [(wide, elbow), (wide + ear, elbow)], [(wide + ear, elbow), (wide + ear, end)], [(wide + ear, end), (0, end)]]; I, U = ([list(q) for q in L] + [flip(q) for q in L[::-1]] for L in (inner, outer))
    m = C.plate(I, U, .05, closed=True, **STONE)
    if lod == 0: I, U = ([q for q, w in zip(flat(L), flat(L)[1:]) if q != w] for L in (I, U)); C.sweep(m, I, [(0, .05, .55), (.012, .075), (.05, .075), (.06, .05, .55)], True); C.sweep(m, U, [(-.06, .05, .55), (-.05, .075), (-.012, .075), (0, .05, .7)], True)
    return m
def door(lod=0):
    """Plain round frame, imposts, and the panel with the pointed curve above. Zero point: middle of the threshold; opening 2.1 wide, 5.7 high."""
    m = C.Piece(**STONE); n = (20, 12, 6)[lod]; C.sweep(m, [(1.05, 4.65), *arc(1.05, 4.65, 0, math.pi, n)[1:-1], (-1.05, 4.65)], [(0, -.06, .6), (0, .07), (.30, .07), (.30, 0, .55)])
    for g in (1, -1):
        y0, y1 = sorted((g * 1.05, g * 1.33)); C.block(m, -.06, .07, y0, y1, 0, 4.47); y0, y1 = sorted((g * 1.03, g * 1.45)); C.ledge(m, [(0, y0), (.09, y0), (.09, y1), (0, y1)], [(0, 4.44, .6), (.03, 4.50), (.07, 4.54), (.08, 4.65), (-.09, 4.65)])
    if lod < 2: low = [(0, 6.76), (.16, 6.71), (.27, 6.61), (.34, 6.45), (.62, 6.36), (.97, 6.19), (1.35, 5.87)]; high = [(0, 7.17), (.16, 7.06), (.34, 6.96), (.55, 6.73), (.80, 6.60), (1.07, 6.48)]; m.join(_panel(low if lod == 0 else low[::2], high if lod == 0 else [high[i] for i in (0, 2, 3, 5)], 1.35, 1.07, 7.76, 8.43, 8.81, .06, lod))
    return m



# Places in the church's own heights; y to the right as a visitor sees it (Estrela's u with the sign turned), o 0 = front of the porch, towers 3.2 further back.
T = -3.2; PLACES = dict(
    capital=[(.62, y, 72.85) for y in (-6, -2, 2, 6)], door=[(0, y, 64.32) for y in (-4, 0, 4)] + [(T, y, 64.32) for y in (-13, 13)], window=[(0, y, 77.3) for y in (-3.85, 3.85)] + [(T, y, 77.3) for y in (-13, 13)], niche=[(T, y, 77.2) for y in (-8.45, 8.45)], low_niche=[(T, y, 66.3) for y in (-8.45, 8.45)],
    low_broad=[(T, y, 72.85) for y in (-15., -10.6, 10.6, 15.9)], up_broad=[(0, y, 82.56) for y in (-6.2, 6.2)] + [(T, y, 82.56) for y in (-15., -10.6, 10.6, 15.9)], up=[(0, y, 82.56) for y in (-2, 2)], vase=[(-1.1, s * 5.7, 84.7) for s in (-1, 1)] + [(-2., s * 6.9, 84.7) for s in (-1, 1)])
def kinds(lod=0, up=None):
    """One Piece of each kind. up: another level for the capitals of the upper storey (1 saves 15,000 triangles)."""
    up = lod if up is None else up; return dict(capital=capital(lod), door=door(lod), window=window(lod), niche=niche(lod), low_niche=low_niche(lod), low_broad=pillar_capital(True, 0, lod=lod), up_broad=pillar_capital(True, 1, lod=up), up=pillar_capital(False, 1, lod=up), vase=vase(lod=lod))
def front(lod=0, places=PLACES):
    """The whole set in one Piece, at PLACES (give your own table to move or leave out pieces)."""
    m = C.Piece(**STONE); K = kinds(lod); [m.join(K[k], p) for k, L in places.items() for p in L]; return m


if __name__ == '__main__':
    import pathlib, look; from PIL import Image
    out = pathlib.Path(__file__).resolve().parent / 'cache/look'; out.mkdir(parents=True, exist_ok=True)
    for lod in (0, 1, 2): print('lod', lod, ' '.join(f'{k} {p.count()}x{len(PLACES[k])}' for k, p in kinds(lod).items()), 'all', front(lod).count())
    m = front(); m.t = [tuple(.62 * c for c in q) for q in m.t]; G = C.Piece('stone', (.60, .59, .57)); D = C.Piece('dark', (.03, .03, .03))          # plain wall for the picture beside the photo
    for a, b, o in ((-7.25, 7.25, 0), (-15.73, -7.25, T), (7.25, 16.75, T)): C.block(G, o - .5, o, a, b, 64, 84.6); [C.ledge(G, [(o - .4, a), (o, a), (o, b), (o - .4, b)], C.cornice(d, h, z, lod=lod)) for d, h, z in ((.62, 1.3, 74.8), (.8, 1.2, 83.5))]
    C.block(G, -4, 0, -7.25, -7.2, 64, 84.6); C.block(G, -4, 0, 7.2, 7.25, 64, 84.6); C.Piece.add(G, [(.02, -7.9, 84.6), (.02, 7.9, 84.6), (.02, 0, 89)], [[0, 1, 2]])
    for y in (-6, -2, 2, 6): m.join(C.base('attic', .45, .5, mat='s', tint=(.62, .61, .59)), (.62, y, 65.5)); C.turned(G, [(.45, 65.9), (.38, 72.86)], 16, cap=False); G.v[-32:] = [(a + .62, b + y, c) for a, b, c in G.v[-32:]]; C.block(G, 0, 1.2, y - .6, y + .6, 64, 65.5); C.block(G, 0, 1.2, y - .5, y + .5, 73.85, 74.8); C.block(G, 0, 1.5, y - .8, y + .8, 75.2, 76.05)
    for k, w, z0, z1 in (('low_broad', 1.4, 64, 72.86), ('up_broad', 1.28, 76.1, 82.57), ('up', .7, 76.1, 82.57)): [C.block(G, o, o + .2, y - w / 2, y + w / 2, z0, z1) for o, y, _ in PLACES[k]]
    for k, h in (('door', 'door'), ('window', 'window'), ('niche', 'niche'), ('low_niche', 'low_niche')): [D.add([(o + .03, y + a, z + b) for a, b in HOLE[h]], [list(range(len(HOLE[h])))], tint=(.03, .03, .03) if k == 'door' else (.25, .06, .04) if k == 'window' else (.3, .29, .28)) for o, y, z in PLACES[k]]
    G.join(D).join(m); im = look.draw(G, 1500, 0, -9, False, sun=(.55, -.55, .62))[0]; f = out / 'estrela-front.png'; Image.fromarray((im * 255).astype('uint8')).save(f); print(f, im.shape)
