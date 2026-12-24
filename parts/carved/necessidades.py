# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Chapel front of the Palácio das Necessidades from the kit, measured on photo 122 (three times enlarged: 98 px per metre at the porch, 88 at the wall behind). Order: parts/necessidades/ORDERS.md.
Every call returns a Piece in metres: o out of the wall, y to the right seen from the front, z up from the square (17.0). Zero point of all of them: middle of the chapel, front of the upper wall (o 0), z 0 = square. The columns stand PORCH in front of it.
    import sys; sys.path.insert(0, '<root>/parts/carved'); import necessidades as N
    m.join(N.front(lod=0), (0, y, 17.0))            # all stone in one Piece, or porch(), upper(), top(), garden_urn() alone
Holes of the walls (y, z): N.HOLE['window'], ['niche'] (at y -2.8 and 2.8) in the upper wall; ['arch'], ['side'] (at y -3.15 and 3.15) in the porch wall, which stands at o PORCH - .45.
    uv run -q --with numpy --with pillow python parts/carved/necessidades.py       -> cache/look/necessidades.png and triangles"""
import math
import numpy as np
import carved as C
STONE = dict(mat='trim', tint=(.84, .80, .73)); IRON = dict(mat='iron', tint=(.03, .03, .032)); PORCH = 4.2; WALL = PORCH - .45; FLOOR = .5          # warm white limestone; axis of the columns; porch wall; porch floor
AT = (-4.6, -1.72, 1.72, 4.6); arc = lambda r, z, n: [(r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]
HOLE = dict(window=[(.70, 8.4), *arc(.70, 10.7, 14), (-.70, 8.4)], niche=[(.50, 8.7), *arc(.50, 10.7, 10), (-.50, 8.7)], arch=[(1.15, FLOOR), *arc(1.15, 4.75, 16), (-1.15, FLOOR)], side=[(.76, FLOOR), (.76, 3.72), (.60, 3.80), (.46, 4.05), (-.46, 4.05), (-.60, 3.80), (-.76, 3.72), (-.76, FLOOR)])


def terrace_vase(lod=0):
    """Vase with a closed flame on the terrace rail, 1.5 high. Zero point: middle of its foot, all round."""
    m = C.Piece(**STONE); q = [(.22, 0), (.22, .05), (.13, .10), (.13, .22), (.16, .30), (.26, .42), (.27, .50), (.17, .60), (.12, .68), (.20, .74), (.23, .80), (.20, .86), (.12, .90)]; q = q if lod == 0 else [q[i] for i in (0, 2, 5, 6, 8, 10, 12)]; C.turned(m, q, (14, 8, 5)[lod], [.65 if r < .14 else 1. for r, z in q], cap=False); return m.join(C.bud(.66, .19, 9, True, lod, **STONE), (0, 0, .86))
def garden_urn(lod=0):
    """Wide bowl with a garland on a pillar in the garden, 2.75 high, open on top (earth inside). Zero point: middle of the pillar's foot, all round."""
    m = C.pedestal(.92, .92, 1.38, lod=lod, **STONE)
    for z, a in ((1.38, .42), (1.48, .36), (1.58, .29)): C.block(m, -a, a, -a, a, z, z + .10)
    q = [(.27, 1.68), (.27, 1.72), (.15, 1.82), (.12, 1.94), (.17, 1.98), (.17, 2.02), (.30, 2.12), (.45, 2.26), (.53, 2.42), (.54, 2.54), (.49, 2.62), (.50, 2.66), (.58, 2.70), (.58, 2.75), (.50, 2.75), (.47, 2.68)]; q = q if lod == 0 else [q[i] for i in (0, 2, 3, 6, 8, 9, 11, 13, 14, 15)]
    C.turned(m, q, (24, 12, 8)[lod], [.6 if r < .16 else 1. for r, z in q], cap=False); m.add([(.47 * math.cos(a), .47 * math.sin(a), 2.68) for a in np.arange(12) * math.tau / 12], [list(range(12))], tint=(.10, .08, .05))
    if lod < 2:
        g = np.random.default_rng(4); n = 26 if lod == 0 else 12
        for i in range(n): a = math.tau * (i + g.uniform(-.2, .2)) / n; z = 2.42 + .05 * math.sin(4 * a) + g.uniform(-.02, .02); c, s = math.cos(a), math.sin(a); w = g.uniform(-.09, .09); C.leaf(m, [(.52 * c, .52 * s, z + .05), (.59 * c - w * .5 * s, .59 * s + w * .5 * c, z), (.55 * c - w * s, .55 * s + w * c, z - .10)], (c, s, 0), .21 if lod == 0 else .26, 1, tip=False, back=True, tone=g.uniform(.8, 1)); lod == 0 and C.knob(m, (.55 * math.cos(a + .1), .55 * math.sin(a + .1), z + g.uniform(-.04, .05)), .045, 6, 4)
    return m
def porch(lod=0):
    """Four columns on blocks, beam that steps forward over each, cornice, terrace rail with four vases, frames of the three openings in the porch wall. Steps, floor and walls belong to the place."""
    m = C.Piece(**STONE); K = dict(lod=lod, **STONE); cap = C.capital('ionic', .285, .58, **K); foot = C.base('attic', .335, **K); shaft = C.turned(C.Piece(**STONE), [(.335 - .05 * max(0, t - .3) ** 1.5 / .7 ** 1.5, .32 + 3.66 * t) for t in np.linspace(0, 1, (8, 4, 2)[lod])], (24, 14, 8)[lod], cap=False)
    for y in AT:
        m.join(C.pedestal(1.0, 1.0, 1.25, False, **K), (PORCH, y, 0)); [m.join(p, (PORCH, y, z)) for p, z in ((foot, 1.25), (shaft, 1.25), (cap, 5.22))]
        C.block(m, WALL, PORCH + .33, y - .33, y + .33, 5.80, 6.55)
    out = PORCH + .10; plan = [(0, -5.0)]
    for y in AT: plan += [(out, y - .36), (out + .28, y - .36), (out + .28, y + .36), (out, y + .36)]
    plan = [(0, -4.96), (out + .28, -4.96), *plan[3:-2], (out + .28, 4.96), (0, 4.96)]          # the outer steps lie on the corners
    C.ledge(m, plan, [(-.05, 5.80, .5), (-.05, 6.05), (0, 6.08), (0, 6.20), (-.04, 6.22), (-.04, 6.55, .85)] if lod == 0 else [(-.04, 5.80), (-.04, 6.55)]); C.ledge(m, plan, [(o - .04, z, *c) for o, z, *c in C.cornice(.46, .62, 6.55, lod=lod)] if lod < 2 else [(-.04, 6.55, .6), (.36, 6.8), (.42, 7.17)])
    m.add([(0, -5.3, 7.17), (out + .6, -5.3, 7.17), (out + .6, 5.3, 7.17), (0, 5.3, 7.17)], [[0, 1, 2, 3]]); m.add([(0, -4.9, 5.80), (out + .2, -4.9, 5.80), (out + .2, 4.9, 5.80), (0, 4.9, 5.80)], [[3, 2, 1, 0]], .45)
    for a, b, posts in ((AT[0], AT[1], ()), (AT[1], AT[2], (.5,)), (AT[2], AT[3], ())): m.join(C.balustrade(b - a - .72, .95, .25, .26, posts, lod=lod, **STONE), (out + .02, a + .36, 7.17))
    for g in (1, -1): m.join(C.Piece(**STONE).join(C.balustrade(out - .4, .95, .25, .26, (), lod=max(lod, 1), **STONE), turn=90), (out - .3, g * 4.6, 7.17))
    v = terrace_vase(lod)
    for y in AT: m.join(C.pedestal(.62, .62, 1.05, False, **K), (out + .06, y, 7.17)); m.join(v, (out + .06, y, 8.22))
    C.sweep(m, [(1.15, 4.75), *arc(1.15, 4.75, (16, 10, 6)[lod])[1:-1], (-1.15, 4.75)], [(o, WALL + d, *c) for o, d, *c in C.sec('architrave' if lod < 2 else 'fillet', .26, .12)])
    for g in (1, -1): C.block(m, WALL, WALL + .10, *sorted((g * 1.15, g * 1.41)), FLOOR, 4.62); C.block(m, WALL, WALL + .17, *sorted((g * 1.13, g * 1.47)), 4.62, 4.75)
    for g in (1, -1):
        q = [(y + g * 3.15, z) for y, z in HOLE['side']]; C.sweep(m, q, [(o, WALL + d, *c) for o, d, *c in C.sec('architrave' if lod < 2 else 'fillet', .20, .10)]); C.ledge(m, [(WALL, g * 3.15 - 1.02), (WALL + .06, g * 3.15 - 1.02), (WALL + .06, g * 3.15 + 1.02), (WALL, g * 3.15 + 1.02)], C.cornice(.14, .22, 4.42, lod=lod)); lod < 2 and m.join(C.keystone(.42, .42, .32, .12, **STONE, lod=lod), (WALL + .02, g * 3.15, 4.02))
        lod < 2 and C.sweep(m, [(y * 1.0 + g * 3.15, z + 4.85) for y, z in C.rect(1.5, .80)], [(-.03, WALL, .5), (-.02, WALL + .04), (.02, WALL + .04), (.03, WALL, .5)], True)
    return m
def upper(lod=0):
    """Wall over the terrace: four flat pillars, arched window with a bent hood, frames of the two niches, beam and cornice. z 7.2 to 12.85."""
    m = C.Piece(**STONE); K = dict(lod=lod, **STONE); cap = C.flat_capital(.62, .62, .12, 2, lod, **STONE)
    for y in (-4.18, -1.6, 1.6, 4.18): C.block(m, 0, .12, y - .31, y + .31, 7.17, 11.15); C.block(m, 0, .18, y - .37, y + .37, 7.17, 7.75); m.join(cap, (0, y, 11.15)); C.block(m, 0, .14, y - .33, y + .33, 11.77, 12.25)
    C.sweep(m, HOLE['window'], C.sec('architrave' if lod < 2 else 'fillet', .20, .09)); n = (14, 9, 5)[lod]; L = [(1.32, 11.0), (1.02, 11.0), *[p for p in arc(.98, 10.8, n) if p[1] > 11.05], (-1.02, 11.0), (-1.32, 11.0)]; C.sweep(m, L, C.sec('hood' if lod < 2 else 'fillet', .16, .26))
    if lod < 2: [m.join(C.console(.22, .20, .42, lod, **STONE), (0, g * 1.14, 11.0)) for g in (1, -1)]; m.join(C.keystone(.32, .26, .18, .16, **K), (0, 0, 11.38))
    for g in (1, -1):
        C.sweep(m, [(y + g * 2.85, z) for y, z in HOLE['niche']], C.sec('architrave' if lod < 2 else 'fillet', .12, .06)); lod == 0 and C.sweep(m, [(y + g * 2.85, z + 8.55) for y, z in C.rect(1.36, 2.95)], [(-.02, 0, .5), (-.02, .035), (.02, .035), (.02, 0, .5)], True); m.join(C.shelf(1.3, .22, .12, lod, **STONE), (0, g * 2.85, 8.7))
        w = [[(4.5, 7.17), (4.5, 10.3)]], [C.curve([(5.05, 7.17), (4.92, 7.9), (4.70, 8.8), (4.58, 9.6), (4.5, 10.3)], 3 if lod == 0 else 1).tolist()]; w = w if g > 0 else [[[(-y, z) for y, z in q[::-1]] for q in L] for L in w]; m.join(C.plate(*w, -.02, -.35, **STONE))          # curved side wing
    C.ledge(m, [(-.3, -4.55), (0, -4.55), (0, 4.55), (-.3, 4.55)], [(0, 11.77), (.05, 11.80), (.05, 11.95), (.09, 11.98), (.09, 12.03), (0, 12.05)] if lod == 0 else [(.05, 11.77), (.05, 12.03), (0, 12.05)]); C.ledge(m, [(-.6, -4.52), (.12, -4.52), (.12, 4.52), (-.6, 4.52)], C.cornice(.42, .60, 12.25, lod=lod)); return m
def top(lod=0):
    """Gable with sun disc, four small vases, scrolled foot and the iron cross; z 12.85 to 18.7."""
    m = C.Piece(**STONE); K = dict(lod=lod, **STONE); f = lod < 2; w, h = 9.5, 2.45; m.join(C.gable('straight', w, h, .50, .30, .02, **K), (0, 0, 12.85)); m.add([(-.55, -w / 2, 12.85), (-.55, w / 2, 12.85), (-.55, 0, 12.85 + h + .28)], [[0, 2, 1]]); m.add([(-.55, -w / 2, 12.85), (.10, -w / 2, 12.85), (.10, w / 2, 12.85), (-.55, w / 2, 12.85)], [[3, 2, 1, 0]], .4); q = 12.85 + h
    for g in (1, -1): m.add([(-.55, 0, q + .31), (.50, 0, q + .31), (.50, g * w / 2, 13.13), (-.55, g * w / 2, 13.13)], [[0, 1, 2, 3][::g]], .9)          # its little roof
    n = (40, 24, 12)[lod]; a = np.arange(n) * math.tau / n; m.add([(.05, .80 * math.cos(t), 13.92 + .80 * math.sin(t)) for t in a], [list(range(n))]); C.sweep(m, [(.80 * math.cos(t), 13.92 + .80 * math.sin(t)) for t in a], [(0, .02, .6), (0, .09), (.07, .09), (.07, 0, .5)], True)
    for i in range(16 if f else 0): t = math.tau * i / 16; e, s = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); r1 = .72 if i % 2 == 0 else .62; m.add([(.052, *(e * .26 + (0, 13.92))), (.052, *(e * r1 - s * .045 + (0, 13.92))), (.052, *(e * r1 + s * .045 + (0, 13.92))), (.11, *(e * .55 + (0, 13.92)))], [[0, 1, 3], [1, 2, 3], [2, 0, 3]], [.8, .5, .5, 1.05])
    v = terrace_vase(max(lod, 1)); [m.join(v, (-.22, y, z), scale=k) for y, z, k in ((-4.15, 13.3, 1.0), (4.15, 13.3, 1.0), (-1.6, 14.62, .55), (1.6, 14.62, .55))]; [C.block(m, -.45, .0, y - .22, y + .22, z - .5, z + .02) for y, z in ((-4.15, 13.3), (4.15, 13.3), (-1.6, 14.62), (1.6, 14.62))]
    C.block(m, -.4, .3, -.55, .55, q - .1, q + .55); z = q + .55
    for g in (1, -1): m.join(C.scroll([(g * .26, z + .52), (g * .34, z + .2), (g * .62, z - .10)], .20, .16, .52, hand=g, lod=lod, **STONE), (-.25, 0, 0)) if f else None
    C.turned(b := C.Piece(**STONE), [(.36, 0), (.30, .10), (.22, .50), (.30, .58), (.30, .68), (.20, .74), (.16, .80)], 4, 1., False, 45); m.join(b, (-.02, 0, z)); z += .8
    I = C.Piece(**IRON); t = .035; C.block(I, -.02 - t, -.02 + t, -t, t, z, z + 1.85); C.block(I, -.02 - t, -.02 + t, -.58, .58, z + 1.10, z + 1.10 + 2 * t)
    if f:
        for y, e in ((0, z + 1.87), (.60, z + 1.135), (-.60, z + 1.135)): [C.knob(I, (-.02, y + a, e + b), .055, 6, 4) for a, b in ((0, .03), (.055, -.02), (-.055, -.02))]
        for i in range(4): r = math.pi / 4 + i * math.pi / 2; d, s = np.array([math.cos(r), math.sin(r)]), np.array([-math.sin(r), math.cos(r)]) * .018; c = np.array([0, z + 1.135]); I.add([(-.02 + o, *(c + d * l + s * k)) for o in (-.018, .018) for l, k in ((.05, -1), (.05, 1), (.30, .2), (.30, -.2))], [[4, 7, 6, 5], [0, 1, 2, 3]])
    return m.join(I)
def front(lod=0): m = porch(lod); m.join(upper(lod)); return m.join(top(lod))


if __name__ == '__main__':
    import pathlib, look; from PIL import Image
    out = pathlib.Path(__file__).resolve().parent / 'cache/look'; out.mkdir(parents=True, exist_ok=True)
    for lod in (0, 1, 2): print('lod', lod, *(f'{f.__name__} {f(lod).count()}' for f in (porch, upper, top, garden_urn)))
    G = C.Piece('stone', (.78, .74, .67)); D = dict(tint=(.05, .05, .055)); C.block(G, -.5, 0, -4.5, 4.5, 0, 12.9); C.block(G, WALL - .3, WALL, -4.9, 4.9, .5, 5.8); C.block(G, WALL - 3, PORCH + .3, -4.9, 4.9, 0, .5); C.block(G, -6, -.6, -12, 12, 0, 12.2, .9)
    for k, o, c in (('window', .012, 0), ('niche', .012, 2.85), ('niche', .012, -2.85), ('arch', WALL + .012, 0), ('side', WALL + .012, 3.15), ('side', WALL + .012, -3.15)): G.add([(o, y + c, z) for y, z in HOLE[k]], [list(range(len(HOLE[k])))], **(D if k != 'niche' else dict(tint=(.35, .33, .3))))
    G.join(front()); G.join(garden_urn(), (PORCH + 3, 7.5, 0)); im = look.draw(G, 1300, -7, -6, False, sun=(.6, -.55, .62))[0]; f = out / 'necessidades.png'; Image.fromarray((im * 255).astype('uint8')).save(f); print(f, im.shape)
