# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone set of the Palácio de São Bento from the kit, measured on photos 245 (70 px per metre in the wing, five times enlarged), 283 and 294. Order: parts/sao_bento/ORDERS.md.
Every call returns a Piece in metres: o out of the wall, y to the right seen from the front, z up; the zero point is written at each call.
    import sys; sys.path.insert(0, '<root>/parts/carved'); import sao_bento as B
    m.join(B.main_window(lod=0, arc=True), (0, y, 31.2))            # or  v, t, colour = B.main_window().tris()
Openings of the wall (y, z), same zero point: B.HOLE['main_window'], ['low_window'], ['small_window'].
    uv run -q --with numpy --with pillow python parts/carved/sao_bento.py       -> cache/look/sao_bento-*.png and triangles"""
import math
import numpy as np
import carved as C
STONE = dict(mat='trim', tint=(1.0, .985, .95))          # white limestone; mat and tint are the place's own to change
HOLE = dict(main_window=C.rect(1.5, 3.6), low_window=C.rect(1.28, 2.65), small_window=C.rect(1.28, 1.5))


def column(lod=0):
    """Corinthian column of the loggia, 8.9 m high, 1.06 m thick at the foot. Zero point: middle of the foot, all round; stands on a pedestal."""
    return C.column('corinthian', .53, 8.9, lod=lod, **STONE)
def pillar_capital(w=1.0, d=.25, lod=0):
    """Capital of the flat pillars on the wall behind the columns, 1.08 high. Zero point: middle of the foot, back in the wall."""
    return C.flat_capital(w, 1.08, d, 2, lod, **STONE)
def pedestal(pair=True, lod=0):
    """1.3 m high; for two columns 1.6 apart, or for one. Zero point: middle of the foot, all round."""
    return C.pedestal(3.5 if pair else 1.9, 1.9, 1.3, lod=lod, **STONE)
def loggia_rail(L, lod=0):
    """Balustrade between two pedestals, L long, .95 high, one pier in the middle. Zero point: its left end as seen from the front, middle line at o 0."""
    return C.balustrade(L, .95, .27, .28, posts=(.5,), lod=lod, **STONE)
def eave_rail(lod=0, L=4.5):
    """Balustrade on the eave for one window axis: pier, field, narrow pier, field; 1.0 high. Repeat it every L metres. It stands 20 m up, so its posts are simple: 80 axes have 73,000 triangles near. Zero point: middle of the first pier's foot, runs along +y."""
    if lod == 2: m = C.Piece(**STONE); C.block(m, -.07, .07, 0, L, 0, .87, .6); C.block(m, -.17, .19, 0, L, .85, 1.0); return C.block(m, -.17, .18, -.28, .28, 0, 1.015)
    m = C.Piece(**STONE); b = .14; rail = lambda z0, z1, e: C.ledge(m, [(b, 0), (b, L)], [(0, z0, .6), (e, z0 + .02, .8), (e, z1), (-2 * b - e, z1), (-2 * b - e, z0 + .02), (-2 * b, z0, .6), (0, z0, .6)]); rail(0, .16, .02); rail(.85, 1.0, .05)
    for y, w in ((0, .56), (L / 2, .30)): [C.block(m, -.17, .17, y0, y1, 0, 1.015) for y0, y1 in ((y - w / 2, y + w / 2),)]
    for a, c in ((.28, L / 2 - .15), (L / 2 + .15, L - .28)):
        if lod == 2: C.block(m, -.07, .07, a, c, .16, .85, .6); continue
        n = 8; p = C.turned(C.Piece(**STONE), [(.055, .16), (.092, .40), (.045, .66), (.07, .85)] if lod == 0 else [(.06, .16), (.09, .40), (.05, .85)], 6 if lod == 0 else 5, (.8, 1, .6, .9)[:4 if lod == 0 else 3], cap=False); [m.join(p, (0, a + (c - a) * (i + .5) / n, 0)) for i in range(n)]
    return m
def eave(plan, lod=0, big=False, closed=False):
    """Cornice on blocks along a plan line (o, y) with the building on its left; top at z 0. Wing: .95 high, .85 out; big: portico, 1.35 high, 1.1 out, with a row of teeth."""
    return C.block_cornice(plan, *((1.1, 1.35, -1.35, .66, (.26, .24), .17) if big else (.85, .95, -.95, .75, (.26, .20))), lod=lod, closed=closed, **STONE)
def _hood(m, w, z, deep, lod):
    """Level ledge with its ends, top at z."""
    s = [(.30, -.20, .5), (.42, -.16, .6), (.50, -.13, .55), (.86, -.12, .5), (.88, -.10, .9), (.90, -.04), (1, 0)] if lod == 0 else [(.30, -.20, .5), (.50, -.13, .5), (.88, -.11, .9), (1, 0)]; q = w / 2 - deep
    C.ledge(m, [(0, -q), (0.001, -q), (0.001, q), (0, q)], [(o * deep, z + e, *c) for o, e, *c in s]); return m.add([(0, -w / 2, z), (deep, -w / 2, z), (deep, w / 2, z), (0, w / 2, z)], [[0, 1, 2, 3]])
def main_window(lod=0, arc=False, rail=True):
    """Window of the main floor: frame, frieze, two brackets, gable (triangle, or arc: they take turns), small balustrade in front. Zero point: middle of the opening's foot on the ledge; 1.5 wide, 3.6 high; 5.1 high in all."""
    m = C.Piece(**STONE); w, h = 1.5, 3.6; m.join(C.frame(C.rect(w, h), .27, .11, lod=lod, **STONE)); C.block(m, 0, .06, -1.05, 1.05, h + .27, 4.30, .9)
    for g in (1, -1): y0, y1 = sorted((g * (w / 2 + .27), g * 1.36)); C.block(m, 0, .05, y0, y1, 0, 4.30); m.join(C.console(.24, .34, .80, lod, **STONE), (.04, g * 1.21, 4.30))
    _hood(m, 2.95, 4.50, .50, lod); m.join(C.gable('arc' if arc else 'straight', 2.95, .50, .50, .16, .05, lod=lod, **STONE), (0, 0, 4.50))
    if rail and lod < 2: m.join(C.balustrade(1.6, .80, .20, .20, (), lod=max(lod, 1), **STONE), (.13, -.8, 0))
    elif rail: C.block(m, .06, .2, -.8, .8, 0, .8, .75)
    return m
def low_window(lod=0):
    """Tall window of the ground floor: frame, straight hood on two brackets, sill on two brackets. Zero point: middle of the opening's foot; 1.28 wide, 2.65 high."""
    m = C.Piece(**STONE); w, h = 1.28, 2.65; m.join(C.frame(C.rect(w, h), .22, .09, lod=lod, **STONE)); C.block(m, 0, .05, -.86, .86, h + .22, 3.32, .9)
    for g in (1, -1): y0, y1 = sorted((g * (w / 2 + .22), g * 1.08)); C.block(m, 0, .04, y0, y1, 0, 3.32); m.join(C.console(.19, .26, .58, lod, **STONE), (.03, g * .97, 3.32)); lod < 2 and m.join(C.console(.24, .24, .32, 1, **STONE), (0, g * .82, -.13))
    _hood(m, 2.36, 3.52, .40, lod); return m.join(C.shelf(2.36, .32, .13, lod, **STONE))
def small_window(lod=0):
    """Square window between the two rows, with a small keystone. Zero point: middle of the opening's foot; 1.28 wide, 1.5 high."""
    m = C.frame(C.rect(1.28, 1.5), .22, .07, closed=True, lod=lod, **STONE); return m.join(C.keystone(.34, .28, .20, .12, .04, lod, **STONE), (0, 0, 1.48)) if lod < 2 else m
def arch_console(lod=0):
    """Bracket on top of the five arches. Zero point: middle of its top edge, back in the wall; .72 wide, 1.0 high."""
    return C.console(.66, .46, 1.0, lod, **STONE)
def drops(lod=0):
    """Three stone squares with a point, small drops and a hanging leaf, on the piers between the arches. Zero point: middle of the top edge, back in the wall; 2.2 wide, 1.4 high."""
    m = C.Piece(**STONE)
    for y in (-.78, 0, .78):
        a = .30; big = y == 0; C.block(m, 0, .12, y - a, y + a, -.62, 0)
        if lod == 2: continue
        q = [(.121, y + s * .23, -.31 + t * .23) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add([*q, (.21, y, -.31)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
        if lod == 0 and not big: [C.turned(m, [(.03, 0), (.05, .06), (.055, .12)], 6, (.7, .9, .7)) and m.v.__setitem__(slice(len(m.v) - 24, None), [(o + .07, v + y + d, z - .75) for o, v, z in m.v[-24:]]) for d in (-.18, 0, .18)]
    t = np.array([0, .3, .7, 1]); C.grid(m, [[(k * math.cos(q), .27 * r * math.sin(q) * 1.0, -.62 - .75 * s) for q in np.linspace(-math.pi / 2, math.pi / 2, 5)] for s, r, k in zip(t, (1, 1, .7, .05), (.15, .17, .12, .02))], (1, 0, 0), np.array([[.6], [.9], [.9], [.8]])); lod == 0 and C.leaf(m, [(.03, 0, -1.40), (.14, 0, -1.15), (.19, 0, -.85), (.17, 0, -.64)], (1, 0, 0), .46, 0, 3, tip=False, blunt=.3)
    return m
def cartouche(lod=0):
    """Blank shield on the two middle piers, 1.0 wide and 1.1 high. Zero point: its middle, back in the wall."""
    return C.cartouche(1.0, 1.1, lod, **STONE)
def roundel(r=.36, lod=0):
    """Round boss: .36 between the arches, .22 in the frieze over the columns. Zero point: its middle, back in the wall."""
    return C.roundel(r, lod=lod, **STONE)


if __name__ == '__main__':
    import pathlib, look; from PIL import Image
    out = pathlib.Path(__file__).resolve().parent / 'cache/look'; out.mkdir(parents=True, exist_ok=True); N = dict(column=10, pedestal=6, main_window=22, low_window=22, small_window=22, eave_rail=80, arch_console=5, drops=4, cartouche=2, roundel=12, pillar_capital=8)
    for lod in (0, 1, 2): K = {k: globals()[k](lod=lod).count() for k in N}; print('lod', lod, ' '.join(f'{k} {n}x{N[k]}' for k, n in K.items()), 'all', sum(K[k] * N[k] for k in N))
    def dim(p, k=.62): p.t = [tuple(k * c for c in q) for q in p.t]; return p
    def show(name, parts, w, az, el):          # parts: (piece, place); G: the plain wall and dark openings
        G = C.Piece('stone', (.58, .57, .55)); [G.join(dim(p), d) for p, d in parts]; im = look.draw(G, w, az, el, False, sun=(.55, -.55, .62))[0]; f = out / f'sao_bento-{name}.png'; Image.fromarray((im * 255).astype('uint8')).save(f); print(f, im.shape)
    W = C.Piece('stone', (.93, .92, .89)); C.block(W, -.5, 0, -2.25, 11.25, 18.1, 37.65); hole = lambda k, y, z: W.add([(.012, a + y, b + z) for a, b in HOLE[k]], [[0, 1, 2, 3]], tint=(.09, .05, .04)); P = [(W, (0, 0, 0))]
    for i in range(3): y = 4.5 * i; [hole(k, y, z) for k, z in (('main_window', 31.2), ('low_window', 22.0), ('small_window', 26.6))]; P += [(main_window(0, i % 2 == 1), (0, y, 31.2)), (low_window(), (0, y, 22.0)), (small_window(), (0, y, 26.6)), (eave_rail(), (-.1, y - 2.25, 37.6)), (C.pilaster(1.1, 6.3, .12, **STONE), (0, y + 2.25, 31.2))]
    P += [(eave([(0, -2.25), (0, 11.25)]), (0, 0, 37.6)), (C.ledge(C.Piece(**STONE), [(0, -2.25), (0, 11.25)], C.cornice(.35, .7, -.7)), (0, 0, 31.2))]; show('wing', P, 1000, -18, -14)
    P = [(pedestal(), (0, .8, 0)), (column(), (0, 0, 1.3)), (column(), (0, 1.6, 1.3)), (pedestal(False), (0, 6.7, 0)), (column(), (0, 6.7, 1.3)), (loggia_rail(3.2), (0, 2.55, 0)), (eave([(-1.5, -.6), (.6, -.6), (.6, 7.6), (-1.5, 7.6)], big=True), (0, 0, 13.4))]; W = C.Piece('stone', (.93, .92, .89)); C.block(W, -1.5, .5, -.6, 7.6, 10.2, 12.1); C.block(W, -1, 1, -1.5, 8.2, -4, 0); C.block(W, -1.5, .6, -.6, 7.6, 12, 13.3)
    P += [(W, (0, 0, 0)), *[(roundel(.22), (.5, y, 11.4)) for y in (0, 1.6, 6.7)], (arch_console(), (1, 3.6, -.6)), (drops(), (1, .4, -.8)), (cartouche(), (1, 6.7, -2.4)), (roundel(), (1, 6.7, -1.1))]; show('loggia', P, 900, -16, -12)
