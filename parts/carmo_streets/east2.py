# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""East row, second file: E6 (with its side to Rua de Santa Justa) and E8, Armazéns do Chiado, in two pieces -> east2.blend, east2.glb (tex/east2_*).
python3 tools/slot.py blender -b --factory-startup -P parts/carmo_streets/east2.py [-- quick | -- walls]      look: east_look.py -- east2 <names>
E6 after photos 0, 147, 148 and lift 231; E8 after photo 0, heights from its proportions with the balustrade at 30.4 (docs/city/carmo-streets.md). Ground floors are guesses in size and place."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from east import *
import east_out
H.update(E6=dict(zs=11.2, top=23.95, plaster='e6dcbb', stone='d2c9b9', base='ddd5c6'), E8=dict(zs=18.35, top=29.3, plaster='f0f2e0', stone='d6c8b8', base='e8decc'), E8a=dict(zs=15.4, top=29.3, plaster='f0f2e0', stone='d6c8b8', base='e8decc'))
GR = 'greeniron'; YE = [1.56, 4.68, 7.8, 10.93, 14.05, 17.17, 20.29]
def layout(HS):      # pixels: E6 and E8 side by side above, one under the other at street level
    o = east_out; o.UP, o.ST = 70, 111; e6, e6n, e8, e8a = HS; o.UPPER.update(E6=(4, 4, 11.2, 13.1), E8=(1545, 4, 18.35, 12.2), E6n=(4, 926, 11.2, 13.1), E8a=(1545, 926, 15.4, 15.2)); o.STREET.update(E6=(4, 4, 5.2, 6.0), E8=(4, 676, 11.24, 7.11), E6n=(4, 1472, 6.1, 5.1), E8a=(2305, 1472, 10.3, 5.1))
    for S, k in ((o.UPPER, o.UP), (o.STREET, o.ST)):
        b = [(S[h.k][0], S[h.k][1], S[h.k][0] + h.ln * k, S[h.k][1] + S[h.k][3] * k) for h in HS]; assert all(q[2] < o.W and q[3] < o.HT for q in b), b; assert not any(p is not q and p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3] for p in b for q in b), 'pictures overlap'
def consoles(h, u0, u1, z, step=.78, out=.42):      # small brackets under a long balcony (231)
    for u in np.linspace(u0, u1, round((u1 - u0) / step) + 1): bracket(h, u, z, out)
def bracket(h, u, z, out):
    q = [(0, z - .42), (out * .35, z - .36), (out, z - .12), (out, z), (0, z)]; v = [(o, u + s * .06, zz) for s in (-1, 1) for o, zz in q]; h.m.add(v, [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5], [0, 5, 6, 1], [1, 6, 7, 2], [2, 7, 8, 3]], 'stone')
def floors6(h, U, whole):
    for u in U:
        win(h, u, 11.5, 14.0, 1.12); win(h, u, 14.95, 16.85, 1.12); win(h, u, 18.0, 19.75, 1.12); win(h, u, 20.62, 23.0, 1.12, .17, t=.17)
    balcony(h, .05, h.ln - .05, 20.58, 'lace', .74, GR, th=.24); consoles(h, .4, h.ln - .4, 20.36); [hook(h, (a + b) / 2, 21.3, GR) for a, b in zip(U, U[1:])]
    if whole: balcony(h, .5, h.ln - .5, 11.46, 'lace', .62, GR, th=.30, fine=True)
    else: [balcony(h, u - 1.1, u + 1.1, 11.46, 'lace', .6, GR, th=.30) for u in U]
    strings(h, 14.35, .2); strings(h, 17.45, .2); strings(h, 23.42, .16, .07); ground(h, h.zs, (.8, 1.3), .5); upper(h); run(h.m, [(0, 23.6), (.07, 23.62), (.12, 23.75), (.3, 23.85), (.3, 23.95), (0, 23.98)], 0, h.ln, 'stone', step=4); h.ops += [('soot', 0, h.ln, 20.3, .6, .25), ('drip', 0, h.ln, 20.3, 1.6, .35), ('soot', 0, h.ln, 23.4, .4, .3)]
def E6():
    h = House('E6'); U = YE
    for u, k in zip(U, ('clothes', 'clothes', 'door', 'bags', 'bags', 'shutter', 'perfume')): w = .66 if k == 'door' else 1.0; opening(h, u - w, u + w, 10.55 if k != 'door' else 10.1, k, t=.24, bars=1 if k not in ('door', 'shutter') else 0)
    floors6(h, U, True)
    for a, b in ((0, .76), (h.ln - .74, h.ln)): h.block(0, .06, a, b, 11.2, 20.2, course=(.62, 1.1)); h.block(0, .06, a, b, 20.6, 23.4, course=(.62, 1.1))
    # hip 4.6 m from the corner, not 6.4: the two streets do not meet square
    P = [(.46, 23.92), (-6.4, 27.8)]; tiles(h.m, P, lambda i: -.33 if i == 0 else 4.6, lambda i: h.ln, .45); ridge(h.m, (-6.4, 4.6, 27.85), (-6.4, h.ln, 27.85)); ridge(h.m, (.42, -.30, 23.98), (-6.4, 4.6, 27.85)); rail(h.air, [(.02, .4), (.02, h.ln - .1)], 24.18, .78, 'bars', GR, 1.1)
    for u in (9.4, 15.6): dormer(h, u, -1.0, 24.75, 1.95, 1.75, 4.4, side=(.56, .235, .13), rise=.62)      # cheeks hung with red tiles
    h.m.add([(-.0, h.ln, 23.5), (-6.4, h.ln, 23.5), (-6.4, h.ln, 27.8), (0, h.ln, 24.15)], [[0, 1, 2, 3]], 'tint', tint=(.45, .41, .33))
    lantern(h, 20.9, 13.7); pipe(h, .9, 11.2, 23.4); hang(h, 6.03, .1, .7, 10.2, 11.0, 'MODA', (.72, .70, .64))
    return h
def E6n():
    """E6 towards Rua de Santa Justa, under the lift: the same floors (231 shows the two windows next to the corner, the rest carries on)"""
    s = House('E6'); a, b = np.array([-57.6, -181.8]), np.array([-78.2, -181.4]); s.k, s.a, s.ln = 'E6n', a, math.dist(a, b); s.t = (b - a) / s.ln; s.n = np.array([s.t[1], -s.t[0]]); s.a = s.a + s.n * .03; s.z = [1.9, 2.6, 3.4, 4.6, 5.8]; U = [s.ln - 2.35 - 3.25 * i for i in range(6)][::-1]
    for u in U[:-1]: opening(s, u - .6, u + .6, s.g(u) + 3.3, 'door' if u == U[3] else 'shutter', t=.22)
    floors6(s, U, False); s.block(0, .06, s.ln - .95, s.ln, 11.2, 20.2, course=(.62, 1.1)); s.block(0, .06, s.ln - .95, s.ln, 20.6, 23.4, course=(.62, 1.1)); tiles(s.m, [(.46, 23.92), (-6.4, 27.8)], lambda i: 0, lambda i: s.ln + .33 if i == 0 else s.ln - 4.6, .2); rail(s.air, [(.02, .1), (.02, s.ln - .4)], 24.18, .78, 'bars', GR, 1.1)
    return s
def E8():
    h = House('E8'); return front8(h, D['E8']['bays'], ('clothes', 'clothes', 'red', 'door', 'perfume', 'perfume', 'home', 'gold', 'door', 'bags', 'shoes'), 11)
def E8a():
    """The first piece of the same house, before the front bends (s 153 to 163): three bays, seen from the whole street below Grandella"""
    h = House('E8a'); return front8(h, D['E8a']['bays'], ('books', 'door', 'books'), 3)
def front8(h, U, K, n):
    first = h.k == 'E8a'
    for u, k in zip(U, K): w = .62 if k == 'door' else .92; opening(h, u - w, u + w, min(h.g(u) + (3.45 if k != 'door' else 3.1), h.zs - .2 if first else 99), k, t=.12, frame='iron', proud=.02, bars=0 if k == 'door' else 1)
    ground(h, h.zs, (1.05, 1.55), .4); h.block(0, .05, 0, h.ln, 18.13, 18.35)
    if first: h.ops.insert(0, ('stone', (0, h.ln, h.zs, 18.35), h.base, (1.05, 1.55)))
    for u in U:
        win(h, u, 18.9, 21.15, 1.22, t=.20, trans=.3); [h.block(0, .055, *sorted((u + s * .62, u + s * .93)), 21.02, 21.42) for s in (-1, 1)]      # stone ears
        win(h, u, 23.2, 26.25, 1.22, rows=3, t=.20, trans=.24, panel=.3); h.block(0, .07, u - .74, u + .74, 26.45, 27.2)
        run(h.m, [(0, 27.18), (.08, 27.18), (.14, 27.28), (.30, 27.36), (.34, 27.40), (.34, 27.50), (0, 27.62)], u - .98, u + .98, 'stone', step=4); h.ops += [('stone', (u - .98, u + .98, 27.1, 27.64), h.stone), ('drip', u - .7, u + .7, 26.4, 1.2, .35)]
        balcony(h, u - 1.12, u + 1.12, 23.15, 'lace', .66, GR, th=.46)
    upper(h, *(('stone', ((18.35, 'wall'),)) if first else ())); h.block(0, .05, 0, .42, 18.35, 28.4, course=(.7, 1.)); h.block(0, .045, 0, h.ln, 28.35, 28.6); el.cornice(h, 0, h.ln, 29.4, .72, .55); h.ops += [('soot', 0, h.ln, 28.3, .5, .4), ('drip', 0, h.ln, 28.3, 1.6, .5)]
    h.block(-.24, .06, 0, h.ln, 29.4, 29.58); h.block(-.26, .10, 0, h.ln, 30.22, 30.4); e = np.linspace(0, h.ln, n + 1)      # balustrade: piers, and between them two bands that cross
    for a, b in zip(e, e[1:]):
        h.block(-.22, .05, max(0, a - .16), a + .16, 29.58, 30.22); t = np.linspace(a + .16, b - .16, 41); f = 5 * math.pi * (t - t[0]) / (t[-1] - t[0])
        for s in (-1, 1): z = 29.9 + s * .27 * np.sin(f); sl = np.gradient(z, t); d = .05 * np.sqrt(1 + sl * sl).clip(1, 1.9); strip(h.m, [(-.05, y, q - w) for y, q, w in zip(t, z, d)], [(-.05, y, q + w) for y, q, w in zip(t, z, d)], 'white+', True)
    B = -8 if first else -11; h.m.add([(-.0, 0, 29.42), (0, h.ln, 29.42), (B, h.ln, 29.42), (B, 0, 29.42)], [[0, 1, 2, 3]], 'tint', tint=(.42, .40, .36)); h.m.add([(B, 0, 12), (B, 0, 29.42), (B, h.ln, 29.42), (B, h.ln, 12)], [[0, 1, 2, 3]], 'tint', tint=(.6, .58, .5))      # flat roof and back
    if first: h.m.add([(0, 0, 10), (0, 0, 30.2), (B, 0, 30.2), (B, 0, 10)], [[0, 1, 2, 3]], 'tint', tint=(.56, .52, .43)); cable(h, [(0, 22.8), (4, 22.92), (8, 22.86), (h.ln, 22.9)]); return h      # its side shows above Grandella's roof
    lantern(h, 3.3, 22.4); pipe(h, 12.4, 18.4, 28.3); cable(h, [(.6, 22.9), (6, 22.86), (12, 22.92), (18, 22.85), (24, 22.9), (30, 22.87), (33.5, 22.9)]); [hang(h, u, .12, .82, 19.0, 21.9, s, (.70, .68, .62), (.012, .012, .014), True) for u, s in ((1.085, 'MODA'), (17.135, 'CASA'))]      # hanging banners with words of our own
    return h
if __name__ == '__main__': east_out.NAME = 'east2'; east_out.layout = layout; east_out.main([E6(), E6n(), E8(), E8a()], SHOPS, QUICK)
