# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone pieces of the Museu de Arte Antiga from the kit: the baroque portal of the street front (photo 240) and two covered urns (photo 533). Order: parts/arte_antiga/ORDERS.md.
Every call returns a Piece in metres: o out of the wall, y to the right seen from the front, z up; the zero point is written at each call.
    import sys; sys.path.insert(0, '<root>/parts/carved'); import arte_antiga as A
    m.join(A.portal(lod=0), (0, y, z))            # or  v, t, colour = A.portal().tris()
Holes of the wall: A.HOLE['door'], ['window'] (y, z), same zero point as the portal. The arms in the frieze belong to the statues session: a blank shield stands there, portal(arms=False) leaves it out.
Heights are read from an oblique photo, tied to 12 m in all: up to 0.3 m uncertain.
    uv run -q --with numpy --with pillow python parts/carved/arte_antiga.py       -> cache/look/arte_antiga.png and triangles"""
import math
import numpy as np
import carved as C
STONE = dict(mat='trim', tint=(.80, .76, .70)); LEAF = dict(mat='wood', tint=(.19, .33, .32))          # grey-white limestone; blue-green door
HOLE = dict(door=C.rect(2.0, 4.0), window=[(y, z + 6.15) for y, z in C.rect(1.35, 3.3)])


def door(lod=0):
    """The double door, 2.0 x 4.0, its front .25 behind the wall."""
    m = C.Piece(**LEAF); o = -.25; C.block(m, o - .05, o, -1, 1, 0, 4.0)
    if lod < 2:
        for g in (1, -1):
            for z0, z1 in ((.25, 1.15), (1.35, 2.75), (2.95, 3.7)):
                L = [(g * .52 + y, z0 + z) for y, z in C.rect(.66, z1 - z0)]; C.sweep(m, L, [(-.03, o, .5), (0, o + .035), (.05, o + .035), (.07, o, .5)], True); lod == 0 and z0 < 2.9 and C.block(m, o, o + .02, g * .52 - .24, g * .52 + .24, z0 + .10, z1 - .10)
        C.block(m, o, o + .05, -.05, .05, 0, 4.0)
    return m
def portal(lod=0, arms=True, leaves=True):
    """The whole portal, 5.0 wide, 12 high. Zero point: middle of the threshold on the wall."""
    m = C.Piece(**STONE); K = dict(lod=lod, **STONE); f = lod < 2
    m.join(C.frame(C.rect(2.0, 4.0), .32, .16, **K)); leaves and m.join(door(lod))
    C.block(m, 0, .10, -2.0, 2.0, 4.32, 5.95, .85); C.ledge(m, [(0, -1.45), (.10, -1.45), (.10, 1.45), (0, 1.45)], [(0, 4.34, .6), (.05, 4.38), (.06, 4.46), (0, 4.48)])
    for g in (1, -1):
        m.join(C.pilaster(.56, 4.45, .20, **K), (0, g * 1.66, 0)); lod == 0 and C.sweep(m, [(g * 1.66 + y, .75 + z) for y, z in C.rect(.32, 3.1)], [(-.02, .201, .5), (0, .225), (.03, .225), (.05, .201, .5)], True)
        C.block(m, 0, .22, g * 1.66 - .28, g * 1.66 + .28, 4.45, 5.95); f and m.join(C.console(.40, .30, 1.15, **K), (.18, g * 1.66, 5.90))          # stacked brackets over the pillars
        # half gable that ends in a coil, with a finial on its back
        L = C.curve([(2.46, 6.15), (2.36, 6.62), (2.02, 7.02), (1.62, 7.16)], (5, 3, 2)[lod]); L = [(g * y, z) for y, z in L]; L = L if g > 0 else L[::-1]; C.sweep(m, L, [(-.22, 0, .5), (-.22, .40, .7), (-.16, .46), (.02, .50), (.10, .56), (.16, .56), (.16, 0)]); q = C.volute(.33, 2.1, hand=-g, back=.52, lod=lod, arm=.10, **STONE); m.join(q, (.54, g * 1.50, 6.98))
        C.turned(p := C.Piece(**STONE), [(.20, 0), (.20, .16), (.15, .20), (.15, .30), (.30, .40), (.34, .52), (.28, .64), (.13, .74), (.13, .82), (.22, .90), (.22, .98), (.12, 1.05), (.09, 1.45), (.11, 1.50), (.11, 1.56), (.06, 1.60)] if lod == 0 else [(.20, 0), (.15, .30), (.34, .52), (.13, .78), (.22, .94), (.12, 1.05), (.08, 1.6)], (14, 8, 5)[lod], cap=True); C.knob(p, (0, 0, 1.70), .11, (10, 6, 5)[lod], (7, 5, 4)[lod]); m.join(p, (.28, g * 2.12, 6.98))
        y = g * .98          # curled strips beside the window
        if f:
            m.join(C.volute(.27, 2.1, hand=g, back=.14, lod=lod, arm=.05, **STONE), (.14, g * 1.27, 7.45)); v = C.volute(.13, 1.8, hand=-g, back=.12, lod=lod, arm=.03, **STONE); v.v = [(a, -b, -c) for a, b, c in v.v]; m.join(v, (.12, g * 1.13, 9.62))
            S = [(g * a, b) for a, b in C.curve([(1.30, 7.02), (1.18, 6.70), (1.06, 6.30)], 3)]; T = [(g * a, b) for a, b in C.curve([(1.10, 9.50), (1.03, 9.0), (1.04, 8.3), (1.12, 7.85), (1.24, 7.72)], 3)]
            for Q in (S, T): C.sweep(m, Q if g < 0 else Q[::-1], [(-.055, 0, .5), (-.055, .11), (.055, .11), (.055, 0, .5)])
    C.ledge(m, [(0, -2.5), (.22, -2.5), (.22, 2.5), (0, 2.5)], C.cornice(.32, .28, 5.90, lod=lod)); C.block(m, 0, .22, -2.5, 2.5, 5.9, 6.185)
    m.join(C.frame([(y, z) for y, z in HOLE['window']], .26, .14, **K)); C.block(m, 0, .06, -1.0, 1.0, 9.71, 10.05)
    C.ledge(m, [(0, -1.05), (.14, -1.05), (.14, 1.05), (0, 1.05)], C.cornice(.30, .30, 9.92, lod=lod)); m.join(C.gable('arc', 2.55, .82, .42, .17, .03, lod=lod, **STONE), (0, 0, 10.22))
    if f: h = C.shell(1.0, 11, lod, **STONE); h.v = [(.04 + o * .55, y * 1.02, z * .74) for o, y, z in h.v]; m.join(h, (0, 0, 10.24))
    for y, z, b, h in ((0, 11.0, .22, 1.0), (-.92, 10.76, .17, .72), (.92, 10.76, .17, .72)): C.block(m, .02, .02 + 2 * b, y - b, y + b, z - .06, z + (.18 if y == 0 else .30)); m.join(C.bud(h, h * .22, 12, y == 0, **K), (.02 + b, y, z + (.18 if y == 0 else .30)))
    if arms: m.join(C.cartouche(.85, 1.15, **K), (.11, 0, 5.20))
    for g in (1, -1): q = C.foliage(.95, 1.15, **K); m.join(q if g > 0 else q.mirror(), (.10, g * .36, 4.62))
    return m
def _lobes(m, r, z0, z1, n, lod):
    """Hanging tongues under a rim."""
    k = n * (6 if lod == 0 else 2); a = np.arange(k + 1) * math.tau / k; w = np.abs(np.sin(n * a / 2)) ** .6; P = [[(r * s * math.cos(q), r * s * math.sin(q), z1 + (z0 - z1) * t * (.55 + .45 * b)) for q, b in zip(a, w)] for s, t in ((1.0, 0), (1.03, .5), (.90, 1))]; C.grid(m, P, lambda c: c * (1, 1, 0), np.array([1, .9, .5])[:, None] * (.45 + .55 * w))
def big_urn(lod=0):
    """Covered urn beside the stairs with its square foot, 3.0 high. Zero point: middle of its foot on the pier, all round."""
    m = C.pedestal(.98, .98, .95, lod=lod, **STONE); q = [(.40, .95), (.34, 1.02), (.20, 1.10), (.19, 1.16), (.27, 1.20), (.27, 1.25), (.36, 1.30), (.46, 1.66), (.50, 1.82)]; C.turned(m, q if lod == 0 else q[::2], (8, 8, 6)[lod], [1. if r > .22 else .6 for r, z in (q if lod == 0 else q[::2])], False, 22.5, cap=False)
    if lod < 2: _lobes(m, .56, 1.80, 2.14, 12, lod)
    q = [(.50, 1.82), (.54, 2.12), (.66, 2.16), (.66, 2.21), (.50, 2.27), (.44, 2.36), (.44, 2.39), (.40, 2.43), (.39, 2.52), (.35, 2.55), (.32, 2.62), (.22, 2.70), (.08, 2.75), (.05, 2.78)]; q = q if lod == 0 else [q[i] for i in (0, 1, 3, 4, 8, 11, 13)]; C.turned(m, q, (20, 10, 6)[lod], [.5, .5, *[1] * (len(q) - 2)], cap=False); C.knob(m, (0, 0, 2.88), .12, (12, 8, 5)[lod], (8, 5, 4)[lod]); return m
def small_urn(lod=0):
    """Slim square vase with a ball on the cornice corners, 2.05 high. Zero point: middle of its foot, all round."""
    m = C.Piece(**STONE); q = [(.40, 0), (.40, .30), (.34, .42), (.25, .47), (.23, .56), (.29, .60), (.41, .66), (.42, .78), (.34, 1.02), (.23, 1.28), (.16, 1.50), (.14, 1.56), (.23, 1.60), (.23, 1.65), (.10, 1.70), (.07, 1.76)]; q = q if lod == 0 else [q[i] for i in (0, 1, 4, 6, 7, 10, 12, 15)]
    C.turned(m, [(r * 1.35, z) for r, z in q], 4, [.65 if .2 < r < .26 and z < .6 else 1. for r, z in q], False, 45, cap=False); C.knob(m, (0, 0, 1.90), .15, (12, 8, 5)[lod], (8, 5, 4)[lod]); return m


if __name__ == '__main__':
    import pathlib, look; from PIL import Image
    out = pathlib.Path(__file__).resolve().parent / 'cache/look'; out.mkdir(parents=True, exist_ok=True)
    for lod in (0, 1, 2): print('lod', lod, *(f'{f.__name__} {f(lod).count()}' for f in (portal, big_urn, small_urn)))
    G = C.Piece('stone', (.62, .45, .12)); C.block(G, -.5, 0, -3.2, 3.2, 0, 12.6); [G.add([(.01, y, z) for y, z in HOLE['window']], [[0, 1, 2, 3]], tint=(.08, .09, .1))]; [G.add([(.012, y, z) for y, z in HOLE['door']], [[0, 1, 2, 3]], tint=(.05, .05, .05))]; q = portal(); q.v = [(o + (.3 if m_ else 0), y, z) for (o, y, z), m_ in zip(q.v, [abs(c[1] / c[0] - LEAF['tint'][1] / LEAF['tint'][0]) < .3 for c in q.t])]; G.join(q); G.join(big_urn(), (1.5, 4.6, 0)); G.join(small_urn(), (1.5, 6.0, 0))
    im = look.draw(G, 1100, -25, -14, False, sun=(.6, .5, .62))[0]; f = out / 'arte_antiga.png'; Image.fromarray((im * 255).astype('uint8')).save(f); print(f, im.shape)
