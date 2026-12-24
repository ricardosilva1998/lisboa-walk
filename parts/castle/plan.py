# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Castelo de São Jorge: every wall and tower once, for the far version (far.py) and the near one (build.py). Project metres, z = height above sea - 10.3.
Plan and levels are read from the 50 cm laser scan (fitted boxes and cross sections), outlines checked with OpenStreetMap, battlements with photo sky-758 through a solved camera. NOTES.md says how sure each one is."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]

# ---- towers: corners against the clock (seen from above), floor, sill of the battlement, top, kind: open = battlement round, gorge = no wall on the side towards the yard (its index), hip = tiled roof (sill = eaves, top = ridge)
TOWERS = {
    'west':   ([(440.57, -165.08), (447.80, -169.01), (452.38, -160.59), (445.14, -156.66)], 99.3, 99.85, 101.2, 'open'),
    'keep':   ([(470.85, -177.69), (481.08, -180.74), (483.90, -171.31), (473.67, -168.25)], 99.65, 100.35, 101.5, 'open'),       # Torre de Ulisses, with the periscope
    'south':  ([(504.20, -182.00), (512.40, -183.60), (513.43, -174.92), (507.00, -174.20)], 98.6, 100.3, 101.6, 'open'),
    'gate':   ([(512.55, -154.31), (520.17, -156.95), (523.23, -148.12), (515.61, -145.48)], 96.4, 97.4, 98.6, 'open'),
    'east':   ([(523.90, -130.50), (530.60, -132.90), (533.10, -126.10), (526.00, -123.40)], 94.85, 95.8, 97.0, 'open'),
    'bell':   ([(499.75, -115.18), (505.30, -119.00), (509.18, -113.38), (503.62, -109.55)], 97.9, 97.9, 99.4, 'hip'),
    'north':  ([(482.73, -108.39), (488.44, -107.86), (488.01, -103.20), (482.30, -103.73)], 97.5, 97.6, 99.1, 'hip'),
    'flag':   ([(464.10, -116.40), (467.60, -118.60), (470.60, -114.90), (466.75, -112.40)], 94.5, 98.38, 99.32, 1),
    'flag2':  ([(453.72, -133.49), (457.90, -135.40), (460.00, -131.40), (455.68, -129.52)], 96.4, 98.83, 99.93, 1),
    'third':  ([(449.22, -147.52), (452.10, -148.80), (454.60, -143.90), (451.30, -142.60)], 94.65, 99.0, 100.2, 1),
    'middle': ([(489.79, -134.07), (494.2, -136.8), (496.6, -133.1), (492.19, -130.26)], 96.9, 97.6, 98.6, 'open'),
    'lourenco': ([(443.80, -54.10), (448.90, -62.20), (456.00, -58.10), (450.90, -49.80)], 65.6, 66.6, 67.7, 1),             # at the foot of the long stairs, which come in on side 1
}
# ---- walls: from, to, how far they reach left and right of that line, wall walk (or two: at the start and at the end), battlement on L, R or none
WALLS = {
    'w1': ((449, -158), (453.5, -147), 1.25, 1.25, 94.5, 'L'), 'w2': ((454, -143), (458.6, -134.5), .6, 1.95, 94.5, 'L'), 'w3': ((460, -130.8), (467.5, -118.5), .75, 1.7, 94.45, 'L'), 'w4': ((469.5, -114.8), (483.8, -107.3), .5, 2.1, 94.45, 'L'),
    'n1': ((487.6, -107.3), (501.2, -113.9), .2, 2.3, 94.4, 'L'), 'n2': ((506.5, -116.2), (525, -128.4), 0, 2.5, 92.6, 'L'), 'e1': ((524.6, -130.4), (516.3, -146.8), .8, 1.65, 93.9, 'L'), 'e2': ((515.2, -154.4), (508.9, -175.4), 1.7, 2.7, 94.1, 'L'),
    's1': ((450.5, -160.6), (474.6, -168.9), 2.2, 1.05, 96.7, 'R'), 's2': ((483, -171.8), (506.2, -176.7), 1.8, 1.2, 94.1, 'R'),
    'mid': ((468.2, -165), (500.6, -115), 1.9, 1.4, 94.3, 'R'), 'ruin1': ((456, -150.5), (470.4, -157.2), .4, 1.0, 93.9, ''), 'ruin2': ((473, -158), (485.2, -162), .9, .7, 94.1, ''), 'stub': ((486, -164.5), (484.5, -172), 2.5, -1.0, 94.1, ''),
    'court': ((489.4, -100.6), (505.4, -109.4), .9, .6, 87.6, ''), 'link1': ((532, -131.6), (541.9, -132.4), 1.1, 1.2, 86.8, ''), 'link2': ((541.9, -132.4), (569.6, -128.2), 1.1, 1.1, (86.5, 85.2), ''), 'link3': ((569, -126.4), (575.4, -126.4), 2.5, 2.5, 86.2, ''), 'link4': ((575, -128.3), (592.2, -128.3), .9, .9, 84.8, ''), 'link5': ((592, -128.2), (606.4, -135.5), .9, .9, (84.8, 84), ''),
}
# the long wall with the stairs down to the São Lourenço tower: from the outer face of w4 to the tower's edge, half its width, the walk on top at both ends, metres of landing, steps (laser: walk within .3 m all along, 1.9 m between the parapets; 149 steps: OpenStreetMap 83388706)
STAIR = dict(a=(476.07, -110.79), b=(451.83, -60.40), half=1.5, z=(94.35, 65.6), landing=1.0, steps=149)
def stair_pieces(n=8):
    """The wall under the stairs in pieces, each with its own foot: from, to, height of the walk at both."""
    A, B, L, t, _ = unit(STAIR['a'], STAIR['b']); (z0, z1), d = STAIR['z'], STAIR['landing']; c = np.r_[0, np.linspace(d, L, n + 1)]; z = np.r_[z0, np.linspace(z0, z1, n + 1)]
    return [(A + t*p, A + t*q, float(u), float(v)) for p, q, u, v in zip(c, c[1:], z, z[1:])]
# ---- the outer wall of the barbican: corners, clockwise, as (line of the parapet's outer edge), foot of the batter outwards, height where the batter ends, sill, merlon top, thickness
BARBICAN = [((449.0, -168.2), (470.4, -180.2), 2.6, 88.4, 91.5, 92.6, 1.7), ((470.3, -180.9), (481.2, -183.0), 0, 0, 91.1, 92.1, 1.6), ((481.2, -182.0), (502.0, -185.3), 1.6, 86.1, 88.0, 89.1, 1.5), ((502.0, -186.6), (516.9, -189.3), .3, 80, 88.0, 89.2, 2.0),
            ((516.9, -189.3), (521.6, -166.4), 1.7, 83.6, 88.2, 89.2, 1.7), ((521.6, -166.4), (531.0, -134.8), 2.0, 84.4, 87.7, 88.8, 1.7)]
BRIDGE = dict(a=(482.65, -183.2), b=(483.25, -198.5), width=3.6, deck=(84.3, 82.95), parapet=.75, arches=((3.2, 2.0, 82.6), (8.3, 2.7, 82.7)))     # over the moat to the gate: brick arches at (metres from a, half span, crown)
# ---- walls that hold the terraces: line with the outside on its right, height over the ground inside, thickness
TERRACES = {'west': ([(466.2, -92.7), (456.6, -103.6), (441.7, -124.9), (433.3, -136.0), (423.8, -153.7), (414.8, -172.7), (408.4, -192.0), (404.7, -201.0)], .75, .9), 'park': ([(404.7, -201.0), (394.3, -198.3), (379.5, -258.2), (385.9, -259.3), (383.0, -283.3)], .75, .9),
    'square': ([(383.0, -283.3), (391.1, -294.6), (400.7, -305.5), (406.4, -323.9), (412.0, -336.7), (421.3, -362.4), (428.9, -365.4), (438.5, -359.2), (444.1, -358.3), (443.3, -356.1), (465.85, -342.25), (470.7, -325.5), (473.9, -314.4), (477.0, -303.4)], .65, .9),
    'moura': ([(479.4, -341.0), (499.2, -342.9), (522.0, -343.4), (544.1, -343.9), (566.9, -345.3)], 2.0, 1.4), 'north': ([(616.5, -138.8), (606.4, -134.8)], 1.0, 1.0), 'eastend': ([(614.7, -194.6), (629.7, -155.8), (629.3, -150.0), (626.3, -143.1), (614.4, -137.9)], 1.0, .9)}
MOURA_TOP = (70.4, 70.3, 69.8, 67.5, 65.2)       # its top at each corner: the city's ground behind it falls to the street between x 485 and 508, the wall does not
FLAGS = (((465.9, -114.9), 106.85, 'pt'), ((457.3, -131.9), 107.35, 'lisboa'))
POLES = ((445.6, -157.6, 103.0), (441.6, -165.0, 103.4), (447.2, -168.1, 102.9))
OUTLINE = [(453, -48), (470, -86), (500, -84), (540, -93), (624, -118), (641, -153), (628, -196), (533, -199), (484, -211), (464, -220), (449, -227), (453, -255), (481, -249), (487, -265), (461, -281), (476, -300), (466, -343), (429, -367), (411, -337), (391, -295), (383, -283), (379, -258), (394, -198), (413, -172), (441, -125), (466, -93)]    # inside it all trees are ours (agreed with far/)
# ---- where the walks go on behind a tower or meet: outline, height (laser; the first four and the seventh to a few centimetres)
LINKS = [([(457.9, -135.4), (460.32, -135.43), (461.5, -131.68), (460.0, -131.4)], 94.5), ([(452.1, -148.8), (454.66, -147.47), (455.7, -143.93), (454.6, -143.9)], 94.55), ([(467.6, -118.6), (468.95, -119.4), (470.6, -116.8), (470.6, -114.9)], 94.45), ([(482.73, -108.39), (484.0, -109.7), (485.4, -110.4), (487.6, -110.1), (488.44, -107.86)], 94.45),
         ([(515.61, -145.48), (516.7, -143.2), (515.3, -142.6), (513.9, -145.0), (511.1, -153.6), (510.5, -155.6), (512.2, -156.0), (512.55, -154.31)], 94.0), ([(469.3, -164.8), (475.4, -166.9), (477.0, -168.0), (478.6, -168.2), (477.6, -165.7), (470.7, -163.2)], 94.2), ([(453.2, -151.0), (456.0, -151.5), (456.4, -150.1), (453.6, -148.9)], 94.0), ([(448.9, -158.2), (450.2, -161.6), (451.3, -158.4), (450.3, -157.8)], 96.7),
         ([(504.6, -174.5), (506.6, -175.0), (507.1, -174.0), (507.3, -171.4), (505.9, -171.8)], 94.1)]      # the last: ours; really the way goes through the south tower
STATUE = (441.2, -339.0)       # D. Afonso Henriques: with his pedestal 5.1 m (laser)
BOLLARDS = ((418.5, -293.5), (430.2, -308.8), (422, -310.5), (427, -311), (421, -312), (426.5, -312.5), (420, -313), (437, -314), (421, -316.5), (419.5, -317), (432.5, -317), (419, -319.5), (413, -330.5), (412, -333.5))      # laser, .8 to 1.1 m
LAMPS = ((441, -302.5), (437.5, -324), (409.5, -322), (416.5, -341), (424, -359), (446, -350), (470.5, -190), (433, -150), (424, -170))      # the first by laser, the others by eye along the paths
MERLON = dict(wall=(.85, .52, 1.05, .9), tower=(1.15, .55), thick=.55)      # wall: width, gap, sill over the walk, height; tower: width, gap (photo sky-758, 25 px per metre)

def unit(a, b):
    a, b = np.array(a[:2], float), np.array(b[:2], float); L = math.dist(a, b); t = (b - a)/L; return a, b, L, t, np.array([-t[1], t[0]])

class Mesh:
    """Flat faces with a tag each; far.py paints them, build.py replaces them by stone."""
    def __init__(s): s.f = []; s.name = ''
    def face(s, pts, tag): s.f.append((np.array(pts, float), tag, s.name))
    def loft(s, lo, hi, tag, top=None, base=False):       # two outlines against the clock with the same number of corners
        n = len(lo)
        for i in range(n): j = (i + 1) % n; s.face([lo[i], lo[j], hi[j], hi[i]], tag)
        s.face(hi, top or tag)
        if base: s.face(lo[::-1], tag)
    def prism(s, plan, z0, z1, tag, top=None, base=False):
        up = lambda z: z if np.ndim(z) else [z]*len(plan)
        s.loft([(*p, z) for p, z in zip(plan, up(z0))], [(*p, z) for p, z in zip(plan, up(z1))], tag, top, base)
    def strip(s, a, b, left, right, z0, z1, tag, top=None, base=False):      # a wall along a -> b; z0 and z1: one height or (at a, at b)
        a, b, L, t, m = unit(a, b); pair = lambda z: z if np.ndim(z) else (z, z); (p, q), (r, u) = pair(z0), pair(z1)
        s.prism([a - m*right, b - m*right, b + m*left, a + m*left], [p, q, q, p], [r, u, u, r], tag, top, base)
    def teeth(s, a, b, inward, sill, top, wide, gap, thick, tag, corner):    # merlons along a -> b; inward = thickness lies on the left side (+1) or the right (-1)
        a, b, L, t, m = unit(a, b); n = max(1, round((L - wide)/(wide + gap))) if corner else max(1, round(L/(wide + gap))); pair = lambda z: z if np.ndim(z) else (z, z); s0, s1 = pair(sill); h0, h1 = pair(top)
        for i in range(n + 1 if corner else n):
            c = i*(L - wide)/n if corner else (i + .5)*L/n - wide/2; k = (c + wide/2)/L; z0, z1 = s0 + (s1 - s0)*k, h0 + (h1 - h0)*k
            s.strip(a + t*c, a + t*(c + wide), thick if inward > 0 else 0, 0 if inward > 0 else thick, z0 - .03, z1, tag)

def build(ground):
    """All stone, roofs, poles; ground(x, y) = height of the city's ground. Returns a Mesh."""
    M = Mesh(); w, g, sill, high = MERLON['wall']; tw, tg = MERLON['tower']; th = MERLON['thick']
    ring = [(r*math.cos(a), r*math.sin(a)) for r in (0, 1.5, 3) for a in np.arange(0, 6.2, .785)]
    foot = lambda p: min(float(ground(p[0] + x, p[1] + y)) for x, y in ring) - 1.5
    for M.name, (q, floor, z, top, kind) in TOWERS.items():
        c = np.mean(q, 0); q = [np.array(p) for p in q]
        M.prism(q, [foot(p) for p in q], floor if kind != 'hip' else z, 'stone', 'floor')
        if kind == 'hip':
            e = [c + (p - c)*(1 + .45/math.dist(p, c)) for p in q]; M.prism(e, z - .12, z, 'roof', base=True)
            for i in range(4): M.face([(*e[i], z), (*e[(i + 1) % 4], z), (*c, top)], 'roof')
            continue
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            if i == kind: continue
            M.strip(a, b, th, 0, floor - .05, z, 'stone'); M.teeth(a, b, 1, z, top, tw, tg, th, 'stone', True)
    M.name = 'west'; q = TOWERS['west'][0]; c = np.mean(q, 0); r = [c + (np.array(p) - c)*.5 for p in q]; M.prism(r, 99.2, 99.9, 'stone'); [M.face([(*r[i], 99.9), (*r[(i + 1) % 4], 99.9), (*c, 101)], 'roof') for i in range(4)]
    M.name = 'keep'; c = np.mean(TOWERS['keep'][0], 0); M.prism([c + (.38*math.cos(a), .38*math.sin(a)) for a in np.arange(0, 6.2, 1.0472)], 99.6, 104.3, 'metal')
    for M.name, (a, b, l, r, z, side) in WALLS.items(): wall(M, a, b, l, r, z, side, foot)
    for p, q, *z in stair_pieces(): M.name = 'long'; wall(M, p, q, STAIR['half'], STAIR['half'], z, 'LR', foot)
    for k, (a, b, out, zb, z, top, thick) in enumerate(BARBICAN):
        M.name = f'barbican{k}'; A, B, L, t, m = unit(a, b); f = [foot(A - m*3), foot(B - m*3)]        # outside on the right
        if out: M.loft([(*(A - m*out), f[0]), (*(B - m*out), f[1]), (*(B + m*thick), f[1]), (*(A + m*thick), f[0])], [(*A, zb), (*B, zb), (*(B + m*thick), zb), (*(A + m*thick), zb)], 'batter')
        M.strip(A, B, thick, 0, zb if out else f, z - .85, 'stone', 'floor'); M.strip(A, B, .45, 0, z - .9, z, 'plaster'); M.teeth(A, B, 1, z, top, 1.35, .42, .45, 'plaster', False)
    # from away: the city's ground runs up to the wall in spikes and folds; the wall stands before them (from close by near.py has its own wall)
    def profile(p, q, t, m): return np.array([max(float(ground(*(p + (q - p)*u - m*d))) for u in (.1, .3, .5, .7, .9)) for d in np.arange(.5, 15, .5)])
    def humps(cut):
        H = np.array([profile(*c) for c in cut]); D = np.arange(.5, 15, .5); out = []
        for i, h in enumerate(H):
            fold = [d + .4 for d, z in zip(D, h) if d < 6.6 and z > h[[11, 15, 19]].min() + 1.2]; round_ = np.median(H[max(0, i - 4):i + 5], 0); spike = [d + .5 for d, z, r in zip(D, h, round_) if d < 11 and z > r + 2.5]
            out.append(max(fold + spike + [0.]))
        return [max(max(0., o - 1.3*abs(i - k)) for k, o in enumerate(out)) for i in range(len(out))]      # no sudden corners
    M.name, chain, over = 'terrace', [*TERRACES['west'][0], *TERRACES['park'][0][1:], *TERRACES['square'][0][1:]], .75      # one run from the west tower round to the gate: no slits and steps between its pieces
    legs = [unit(a, b) for a, b in zip(chain, chain[1:])]; cut = [(A + t*L*i/n, A + t*L*(i + 1)/n, t, m) for A, B, L, t, m in legs for n in [max(1, round(L/6))] for i in range(n)]; wide = humps(cut); node = []
    for i in range(len(cut) + 1):
        a, b = cut[max(0, i - 1)], cut[min(i, len(cut) - 1)]; e = b[0] if i < len(cut) else a[1]; m = a[3] + b[3]; m = m/np.linalg.norm(m) if np.linalg.norm(m) > .3 else b[3]; k = min(1.5, 1/max(.5, float(m@b[3])))
        node.append((e, m*k, max(.45, *wide[max(0, i - 2):i + 2]), max(float(ground(*(e + q*d))) for q in (a[3], b[3], m) for d in (2, 3))))
    top = [float(np.median([q[3] for q in node[max(0, i - 1):i + 2]])) + over for i in range(len(node))]; M.edge = [(e - m*d, m, z) for (e, m, d, _), z in zip(node, top)]
    foots = [foot(e - m*d) for e, m, d, _ in node]; foots = [min(foots[max(0, i - 2):i + 3]) for i in range(len(foots))]; top = [z + .09*math.sin(i*2.3) for i, z in enumerate(top)]
    for i in range(len(node) - 1):
        (a, m, d, _), (b, n, r, _) = node[i], node[i + 1]
        for more, z0, z1, tag in ((0, foots[i:i + 2], [z - .62 for z in top[i:i + 2]], 'old'), (-.12, [z - .64 for z in top[i:i + 2]], [z - .38 for z in top[i:i + 2]], 'joint'), (.18, [z - .40 for z in top[i:i + 2]], top[i:i + 2], 'coping')): p, q = a - m*(d + more), b - n*(r + more); M.prism([p, q, b + n*.45, a + m*.45], [z0[0], z0[1], z0[1], z0[0]], [z1[0], z1[1], z1[1], z1[0]], tag)
    for M.name in ('moura', 'north', 'eastend'):
        line, over, thick = TERRACES[M.name]
        for k, (a, b) in enumerate(zip(line, line[1:])):
            A, B, L, t, m = unit(a, b); n = max(1, round(L/6))
            for i in range(n):
                p, q = A + t*L*i/n, A + t*L*(i + 1)/n; M.strip(p - t*.02, q + t*.02, thick/2, thick/2, (foot(p), foot(q)), [MOURA_TOP[k] + (MOURA_TOP[k + 1] - MOURA_TOP[k])*j/n for j in (i, i + 1)] if M.name == 'moura' else [float(ground(*(e + m*2))) + over for e in (p, q)], 'old')
    M.name = 'moura'
    for x in (502.6, 524.5): M.prism([(x + 3.0*math.cos(a), -342.6 + 3.4*math.sin(a)) for a in np.arange(math.pi, 2*math.pi + .1, math.pi/6)], foot((x, -345)), 74.0, 'old')
    bridge(M, foot)
    M.name = 'poles'
    for x, y, z in [(*p, z) for p, z, _ in FLAGS] + list(POLES): r = .07 if z < 104 else .1; M.prism([(x + r*math.cos(a), y + r*math.sin(a)) for a in (0, 2.094, 4.189)], z - (12.4 if z > 104 else 3.4), z, 'pole')
    return M

def wall(M, a, b, l, r, z, side, foot):
    w, g, sill, high = MERLON['wall']; th = MERLON['thick']; a, b, L, t, m = unit(a, b); z = np.array(z if np.ndim(z) else (z, z), float)
    M.strip(a, b, l, r, (foot(a), foot(b)), z, 'stone', 'floor')
    for s in side:
        o = m*l if s == 'L' else -m*r; k = -1 if s == 'L' else 1
        M.strip(a + o, b + o, 0 if s == 'L' else th, th if s == 'L' else 0, z - .05, z + sill, 'stone'); M.teeth(a + o, b + o, k, z + sill, z + sill + high, w, g, th, 'stone', False)

def bridge(M, foot):
    B = BRIDGE; M.name = 'bridge'; a, b, L, t, m = unit(B['a'], B['b']); W = B['width']/2; z = lambda s: B['deck'][0] + (B['deck'][1] - B['deck'][0])*s/L; low = min(foot(a + t*s) for s in (2, 6, 9))
    under = [(0., low)]                                                      # the outline from below: pier, arch, pier, arch, bank
    for c, r, crown in B['arches']: under += [(c - r, low)] + [(c - r*math.cos(k), crown - r + r*math.sin(k)) for k in np.linspace(0, math.pi, 9)] + [(c + r, low)]
    under += [(L, low)]
    P = lambda s, h, side: (*(a + t*s + m*W*side), h)
    for (s0, h0), (s1, h1) in zip(under, under[1:]):
        if s1 - s0 < 1e-6: M.face([P(s0, h0, -1), P(s0, h0, 1), P(s1, h1, 1), P(s1, h1, -1)], 'brick'); continue
        for e in (1, -1): q = [P(s0, h0, e), P(s0, z(s0), e), P(s1, z(s1), e), P(s1, h1, e)]; M.face(q[::-1] if e < 0 else q, 'stone')
        M.face([P(s0, h0, -1), P(s0, h0, 1), P(s1, h1, 1), P(s1, h1, -1)], 'brick')
    M.face([P(0, z(0), -1), P(L, z(L), -1), P(L, z(L), 1), P(0, z(0), 1)], 'floor')
    for e in (1, -1): M.strip(a + m*(W - .2)*e, b + m*(W - .2)*e, .2, .2, (z(0) - .05, z(L) - .05), (z(0) + B['parapet'], z(L) + B['parapet']), 'stone')

def city_ground():
    """Height of the city's ground, from our own copy (city.py freeze): far/ rebuilds its files all day, and tiles and grid of two builds do not fit together."""
    z = np.load(HERE/'data/ground.npz'); (X, Y), z = z['at'], z['grid']; NY, NX = z.shape
    def sample(x, y):
        x, y = np.asarray(x, float) - X, np.asarray(y, float) - Y; assert ((x >= 0) & (x < NX - 1) & (y >= 0) & (y < NY - 1)).all(), 'outside data/ground.npz'
        i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; return (z[j, i]*(1 - u) + z[j, i + 1]*u)*(1 - v) + (z[j + 1, i]*(1 - u) + z[j + 1, i + 1]*u)*v
    return sample

if __name__ == '__main__':
    M = build(city_ground()); area = 0
    for p, tag, name in M.f:
        n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)); assert np.isfinite(p).all() and np.linalg.norm(n) > 1e-6, (name, tag, p)
    # every loose body must have its faces outwards: signed volume of all closed bodies together is their sum, so test the pieces one by one in far.py
    print(len(M.f), 'faces')
