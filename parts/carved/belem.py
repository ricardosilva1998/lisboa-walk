# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carved pieces of the Palácio de Belém from the kit: the two kinds of white rings on the palace front (photos 7, 38, 25) and the open urn on its pedestal in the square (photos 13, 25). Order: parts/belem_palace/ORDERS.md.
Every call returns a Piece in metres: o out of the wall, y to the right seen from the front, z up.
    import sys; sys.path.insert(0, '<root>/parts/carved'); import belem as B
    m.join(B.ring(lod=0), (0, y, z))          # or  v, t, colour = B.ring().tris()
    uv run -q --with numpy --with pillow python parts/carved/belem.py       -> shots/09-belem.jpg and triangles"""
import math
import numpy as np
import carved as C
WHITE, STONE = dict(mat='white', tint=(.86, .86, .84)), dict(mat='lioz', tint=(.74, .71, .64))
R0, R1 = .38, .60          # the filled circle of wall plaster; outer edge of its round moulding
SQUARE = [(.29, -.88), (.52, -.88), (.53, -.72), (.60, -.56), (.70, -.45), (.80, -.42), (.80, .48), (.71, .51), (.57, .66), (.48, .84), (.46, .94), (0, .99)]          # right half of the outline, foot to top
POINT = [(.29, -.95), (.52, -.95), (.47, -.84), (.47, -.70), (.62, -.55), (.76, -.30), (.83, -.20), (.83, .14), (.77, .20), (.68, .44), (.50, .62), (.29, .74), (.13, .84), (.05, .93), (0, 1.04)]


def ring(kind='square', lod=0):
    """White ring round a circle of wall plaster: no hole in the wall. kind: square (the two wings and the ends, 1.6 x 1.95) or point (middle body, 1.66 x 2.0). Zero point: middle of the circle on the wall face; .06 out, the round moulding .16."""
    m = C.Piece(**WHITE); H = SQUARE if kind == 'square' else POINT; low = [(.62 * math.sin(t), -.64 * math.cos(t)) for t in np.linspace(-.28, .28, 5 if lod < 2 else 2)]          # between the two feet
    L = np.array(low + H + [(-y, z) for y, z in H[::-1] if y > 0]); a = np.unwrap(np.arctan2(L[:, 1], L[:, 0])); assert (np.diff(a) > -1e-9).all(), 'seen from the middle the outline must run one way round'
    if lod < 2: q = np.sort(np.r_[a, [t for t in np.arange(a[0], a[0] + math.tau, math.tau / (40, 24)[lod]) if np.abs(a - t).min() > .03 and t < a[-1]]]); L = np.c_[np.interp(q, a, L[:, 0]), np.interp(q, a, L[:, 1])]; a = q
    L, a = np.vstack([L, L[:1]]), np.r_[a, a[0] + math.tau]; I = R1 * .97 * np.c_[np.cos(a), np.sin(a)]; e = .06; at = lambda P, o: np.c_[np.full(len(P), o), P]; C.grid(m, [at(I, e), at(L, e)], (1, 0, 0), 1., False)
    for i in range(len(L) - 1): d = L[i + 1] - L[i]; math.hypot(*d) > 1e-4 and C.grid(m, [at(L[i:i + 2], e), at(L[i:i + 2], 0)], (0, d[1], -d[0]), np.array([[.9], [.55]]), False)
    c = [(math.cos(t) * R0, math.sin(t) * R0) for t in np.arange((32, 18, 10)[lod]) * math.tau / (32, 18, 10)[lod]]; w = R1 - R0; C.sweep(m, c, [(0, 0, .45), (0, .05, .7), (.03, .07), (.05, .07, .6), (.08, .13), (.13, .16), (.18, .13), (w, .05, .5)] if lod == 0 else [(0, 0, .5), (.04, .07, .8), (.12, .16), (w, .05, .6)], True)
    if kind == 'square': C.ledge(m, [(0, -.47), (.06, -.47), (.06, 0), (.06, .47), (0, .47)], [(0, .88, .7), (.04, .92), (.09, .96), (.09, 1.00), (-.06, 1.03)] if lod < 2 else [(0, .88), (.09, .98), (-.06, 1.03)]); lod < 2 and C.block(m, .06, .064, -.11, .11, .72, .82, .35)
    else: lod == 0 and C.knob(m, (.06, 0, .76), .05, 6, 4)
    if lod < 2: [C.block(m, 0, .10, *sorted((s * .27, s * .56)), H[0][1] - .07, H[0][1]) for s in (1, -1)]
    return m
def urn(lod=0, bowl_only=False):
    """Open ribbed bowl on a square pedestal, 2.0 high, .82 wide. Zero point: middle of the foot on the ground, all round. bowl_only: the bowl alone (.70 high, foot at z 0)."""
    m = C.Piece(**STONE); z = 0 if bowl_only else 1.30
    if not bowl_only:
        s = [(.37, -.37), (.37, .37), (-.37, .37), (-.37, -.37)]; C.ledge(m, s, [(.04, 0, .7), (.04, .13), (.005, .16, .8), (0, .17), (0, 1.08), (.03, 1.12, .7), (.04, 1.14), (.04, 1.22), (-.05, 1.225), (-.05, 1.30), (-.12, 1.30)] if lod < 2 else [(.03, 0, .7), (0, .17), (0, 1.1), (.04, 1.22), (-.12, 1.30)], True); m.add([(o * .68, y * .68, 1.30) for o, y in s], [[0, 1, 2, 3]])
    P = [(.20, 0, .7), (.20, .04), (.13, .08, .6), (.115, .16, .75), (.15, .23), (.155, .25, .7), (.24, .32), (.33, .42), (.365, .52), (.345, .60, .75), (.33, .62, .7), (.37, .655), (.38, .67), (.375, .70), (.32, .70), (.29, .63, .4)] if lod == 0 else [(.20, 0, .7), (.12, .10, .7), (.15, .24), (.33, .42), (.36, .53), (.33, .62, .7), (.38, .68), (.31, .70), (.29, .63, .4)] if lod == 1 else [(.18, 0), (.12, .14, .8), (.36, .50), (.37, .70)]
    n = (72, 16, 8)[lod]; a = np.arange(n + 1) * math.tau / n; rib = np.abs(np.sin(9 * a)) ** .6          # 18 swelling ribs on the bowl
    Q = np.array([[((r - (.030 * (1 - k) if lod == 0 and .24 < h < .61 else 0)) * math.cos(t), (r - (.030 * (1 - k) if lod == 0 and .24 < h < .61 else 0)) * math.sin(t), z + h) for t, k in zip(a, rib)] for r, h, *_ in P]); T = np.array([[(p[2] if len(p) > 2 else 1.) * (1 - .45 * (1 - k) if lod == 0 and .24 < p[1] < .61 else 1.) for k in rib] for p in P])
    if lod == 0:          # ribs need the fine circle, foot and lip do not
        for i, j, s in ((0, 5, 6), (5, 10, 1), (10, 14, 3)): C.grid(m, Q[i:j + 1, ::s], lambda c: c * (1, 1, 0) + (0, 0, 1e-3), T[i:j + 1, ::s])
    else: C.grid(m, Q[:-1] if lod == 1 else Q, lambda c: c * (1, 1, 0) + (0, 0, 1e-3), T[:-1] if lod == 1 else T)
    if lod < 2: s = 3 if lod == 0 else 1; C.grid(m, Q[-2:, ::s], lambda c: c * (-1, -1, 0), T[-2:, ::s])          # inside
    k = 12 if lod == 0 else 8; r, h = P[-1][:2]; return m.add([(r * math.cos(t), r * math.sin(t), z + h) for t in np.arange(k) * math.tau / k], [list(range(k))], tint=(.05, .04, .03))          # earth


if __name__ == '__main__':
    import pathlib, look; from PIL import Image
    H = pathlib.Path(__file__).resolve().parent; S = Image.new('RGB', (1500, 1120), (90, 90, 90)); G = C.Piece('stone', (.72, .45, .38)); C.block(G, -.3, 0, -1.3, 3.5, -1.4, 1.5)
    for lod in (0, 1, 2): print('lod', lod, *(f'{k} {p.count()}' for k, p in dict(square=ring('square', lod), point=ring('point', lod), urn=urn(lod)).items()))
    G.join(ring('square')); G.join(ring('point'), (0, 2.2, 0)); im = look.draw(G, 1000, -15, -12, True, sun=(.55, -.5, .67))[0]; S.paste(Image.fromarray((im * 255).astype('uint8')), (0, 0)); U = urn(); U.join(urn(1), (0, 1.2, 0)); U.join(urn(2), (0, 2.4, 0)); im = look.draw(U, 760, 0, 8, True, sun=(.55, -.5, .67))[0]; im = Image.fromarray((im * 255).astype('uint8')); S.paste(im, (0, 620)); im = Image.fromarray((look.draw(urn(), 480, 20, 8, True, sun=(.55, -.5, .67))[0] * 255).astype('uint8')); S.paste(im, (1010, 0)); S.save(H / 'shots/09-belem.jpg', quality=90)
