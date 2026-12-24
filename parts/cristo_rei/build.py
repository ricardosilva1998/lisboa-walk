# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cristo Rei, near version. blender -b --factory-startup -P parts/cristo_rei/build.py      (first tex.py and figure.py, see NOTES.md)
Own frame: origin in the middle of the base at the project's height 0, +Y true north (the front), +X east, metres; near.js puts it in its place.
Writes part.blend, part.glb (ground, base, doors, figure), saints.glb (the evangelists, for visitors near the doors) and deck.glb (what only visitors on the platform see). Sizes: shape.py, sources: NOTES.md."""
import math, pathlib, sys
import bpy
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from shape import *
TEX, FONT = HERE/'tex', '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
# builder material: (texture, tile in metres or None = own coordinates, colour)
lin = lambda h: tuple((v/12.92 if v < .04045 else ((v + .055)/1.055)**2.4) for v in (int(h[i:i + 2], 16)/255 for i in (0, 2, 4)))
MAT = {'stone': ('stone', 4., (1, 1, 1)), 'figure': ('stone', 2.5, (1.12, 1.05, .95)), 'terracotta': ('plain', 2., lin('c27d52')), 'marble': ('plain', 2., lin('f0ece3')), 'cement': ('plain', 2., lin('b9b2a4')), 'dark': ('plain', 2., lin('35332f')), 'metal': ('plain', 2., lin('8b8d8e')), 'iron': ('plain', 2., lin('3a3d40')),
       'steel': ('plain', 2., lin('2f4644')), 'black': ('plain', 2., lin('17181a')), 'cream': ('plain', 2., lin('c6a878')), 'redbrick': ('plain', 2., lin('b25f3e')), 'roof': ('plain', 2., lin('8d5c44')), 'lead': ('plain', 2., lin('4b4845')), 'cobble': ('cobble', 1.2, (1, 1, 1)), 'blocks': ('blocks', 2.4, (1, 1, 1)), 'plinth': ('plain', 2., lin('dcd2c0')), 'gold': ('plain', 2., lin('a8741f')), 'ochre': ('plain', 2., lin('c99a45')), 'white': ('plain', 2., lin('e9e6df')), 'slabs': ('slabs', 2.4, (1, 1, 1)), 'pale': ('slabs', 2.4, (1.25, 1.27, 1.3)), 'brick': ('brick', 1.6, (1, 1, 1)), 'ground': ('ground', 3., (1, 1, 1)), 'grass': ('grass', 3., (1, 1, 1)), 'tiles': ('tiles', None, (1, 1, 1)), 'rail': ('rail', None, (1, 1, 1)), 'bronze': ('bronze', None, (1, 1, 1)), 'glass': ('glass', 1., (1, 1, 1))}
KEYS = list(MAT); sm = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((np.asarray(x, float) - a)/(b - a), 0, 1)); ground = lambda r: np.interp(r, *zip(*GROUND))
rng = np.random.default_rng(11); LATTICE = rng.standard_normal((32, 32, 32))
def cloud(p, size, seed=0):
    """Smooth random value in space, spread about 1; size in metres per axis."""
    q = p/np.array(size) + seed*7.31; i = np.floor(q).astype(int); f = q - i; f = f*f*(3 - 2*f); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out + LATTICE[(i[:, 0] + a) % 32, (i[:, 1] + b) % 32, (i[:, 2] + c) % 32]*np.where(a, f[:, 0], 1 - f[:, 0])*np.where(b, f[:, 1], 1 - f[:, 1])*np.where(c, f[:, 2], 1 - f[:, 2])
    return out*1.6

class B:
    """Collects quads (triangles repeat their last corner). turn: quarter turns about the axis for everything added."""
    def __init__(s): s.q, s.m, s.uv, s.c, s.turn = [], [], {}, {}, 0
    def quad(s, pts, mat, out=None, uv=None, col=None):
        P = np.array(pts, float); P = P if len(P) == 4 else P[[0, 1, 2, 2]]
        if out is not None and np.dot(np.cross(P[2] - P[0], P[3] - P[1]), out) < 0: P = P[::-1]; uv = uv[::-1] if uv is not None else None
        if np.allclose(P[0], P[1]): P = P[[2, 3, 0, 1]]; uv = [uv[i] for i in (2, 3, 0, 1)] if uv is not None else None      # finish() looks for the repeated corner at the end
        for _ in range(s.turn): P = np.stack([-P[:, 1], P[:, 0], P[:, 2]], 1)
        if uv is not None: s.uv[len(s.q)] = uv
        if col is not None: s.c[len(s.q)] = col
        s.q.append(P); s.m.append(KEYS.index(mat))
    def patch(s, g, mat, out):
        """g: corners on a grid, rows x columns x 3; out: direction it faces, or a function of its middle."""
        g = np.asarray(g, float)
        for a in range(len(g) - 1):
            for b in range(len(g[0]) - 1): q = [g[a][b], g[a][b + 1], g[a + 1][b + 1], g[a + 1][b]]; s.quad(q, mat, out(np.mean(q, 0)) if callable(out) else out)
    def box(s, x0, y0, z0, x1, y1, z1, mat, top=None, inset=0, bottom=False):
        k = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; t = [(x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset)]
        for i in range(4): j = (i + 1) % 4; s.quad([(*k[i], z0), (*k[j], z0), (*t[j], z1), (*t[i], z1)], mat, (k[i][0] + k[j][0] - x0 - x1, k[i][1] + k[j][1] - y0 - y1, 0))
        s.quad([(*p, z1) for p in t], top or mat, (0, 0, 1))
        if bottom: s.quad([(*p, z0) for p in k], mat, (0, 0, -1))
    def sheet(s, x0, x1, z0, z1, y, tex, field, sag=None):
        """A field of a picture sheet on a wall that looks to +y (seen from the front, x runs to the left)."""
        u0, v0, u1, v1 = FIELD[tex][field]; s.quad([(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], tex, (0, 1, 0), uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    def rod(s, pts, r, mat, n=4):
        """A bar through points; its section is fixed in space, enough for thin upright or level bars."""
        P = [np.array(p, float) for p in pts]; rings = []
        for i, p in enumerate(P):
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); rings.append([p + r*(a*math.cos(t) + b*math.sin(t)) for t in np.arange(n)*2*math.pi/n + math.pi/n])
        for (p, a), (q, b) in zip(zip(P, rings), zip(P[1:], rings[1:])):
            for i in range(n): j = (i + 1) % n; s.quad([a[i], a[j], b[j], b[i]], mat, (a[i] + a[j])/2 - p)
    def disc(s, c, r, mat, axis, n=16, ring=None, deep=.06):
        """Round plate looking along axis; ring: (inner radius, material) for its middle, which lies deep metres back."""
        axis = np.array(axis, float); a = np.cross(axis, (0, 0, 1) if abs(axis[2]) < .8 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(axis, a); at = lambda q, t: np.array(c) + q*(a*math.cos(t) + b*math.sin(t)); T = np.linspace(0, 2*math.pi, n + 1); inner = ring[0] if ring else 0
        for t, u in zip(T, T[1:]):
            s.quad([at(r, t), at(r, u), at(inner, u), at(inner, t)] if ring else [at(r, t), at(r, u), np.array(c)], mat, axis)
            if ring: s.quad([at(inner, t), at(inner, u), np.array(c) - deep*axis], ring[1], axis)
SRC = (HERE/'tex.py').read_text(); SHEET = eval(SRC[SRC.index('SHEET = ') + 8:SRC.index('def flow(')])          # the fields as tex.py drew them
FIELD = {t: {k: ((a + 1.5)/2048, 1 - (d - 1.5)/2048, (c - 1.5)/2048, 1 - (b + 1.5)/2048) for k, (a, b, c, d) in f.items()} for t, f in SHEET.items()}
QUARTERS = range(4)                                        # 0 looks north, 1 west, 2 south, 3 east

# ---- base ----
def base(b):
    spring = ARCH - GATE; rows = np.linspace(PLAZA - .3, spring, 82); arc = [(GATE*math.cos(a), spring + GATE*math.sin(a)) for a in np.linspace(0, math.pi, 25)]; top = TOP - .16
    for k in QUARTERS:
        b.turn = k
        for s in (1, -1):
            b.patch([[(s*(GATE + (half(z) - GATE)*t), half(z), z) for t in np.linspace(0, 1, 10)] for z in rows], 'stone', (0, 1, 0))
            b.patch([[(s*GATE, GATE + (half(z) - GATE)*t, z) for t in np.linspace(0, 1, 8)] for z in rows], 'stone', (-s, 0, 0))
            b.patch([[(s*(GATE + (half(z) - GATE)*t), half(z), z) for t in np.linspace(0, 1, 10)] for z in np.linspace(spring, top, 9)], 'stone', (0, 1, 0))
            for z in np.linspace(127, 169, 7): b.disc((s*(GATE - .02), GATE + (half(z) - GATE)*.5, z), .40, 'cement', (-s, 0, 0), 16, (.31, 'dark'))      # portholes of the stairs and the lift
            b.quad([(s*(half(177.6) - .75 + dx), half(177.6 + dz) + .01, 177.6 + dz) for dx, dz in ((-.14, -.17), (.14, -.17), (.14, .17), (-.14, .17))], 'dark', (0, 1, 0))
        for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
            b.patch([[(x, half(z), z), (x, half((z + top)/2), (z + top)/2), (x, half(top), top)] for x, z in ((x0, z0), (x1, z1))], 'stone', (0, 1, 0))
            b.patch([[(x, abs(x) + (half(z) - abs(x))*t, z) for t in np.linspace(0, 1, 8)] for x, z in ((x0, z0), (x1, z1))], 'stone', lambda c: (-c[0], 0, spring - 1 - c[2]))
        for s in (1, -1):                                                                       # the two tunnels meet in sharp creases, photos 34, 51 and 57
            C = [(x, abs(x), z) for x, z in arc if s*x > -.01]; w = .035; b.patch([[(x, y, z - .012), (x - s*w, y + w, z - .03), (x - 2*s*w, y + 2*w, z - .005)] for x, y, z in C], 'stone', (0, .2, -1))
        e, f = SLIM + .03, SLIM - .34                                                     # parapet: pale coping, tiles on the inside
        b.box(-e, f, top, e, e, TOP, 'cement', bottom=True); b.quad([(-SLIM, half(top), top), (SLIM, half(top), top), (SLIM, SLIM + .03, top), (-SLIM, SLIM + .03, top)], 'cement', (0, 0, -1))
    b.turn = 0; b.quad([(-f, -f, FLOOR), (f, -f, FLOOR), (f, f, FLOOR), (-f, f, FLOOR)], 'slabs', (0, 0, 1))

# ---- chapel between the pillars, doors ----
def coffers(b, y, z0, z1, w=2.45, cols=3, rows=7):
    """Terracotta panel with double stepped squares."""
    mx, mz = .3, .28; cw, ch = (2*w - 2*mx)/cols, (z1 - z0 - 2*mz)/rows; ring = lambda x, z, q, d: [(x + sx*q*cw/2, y - d, z + sz*q*ch/2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for r in ((-w, -w + mx, z0, z1), (w - mx, w, z0, z1), (-w + mx, w - mx, z0, z0 + mz), (-w + mx, w - mx, z1 - mz, z1)): b.quad([(r[0], y, r[2]), (r[1], y, r[2]), (r[1], y, r[3]), (r[0], y, r[3])], 'terracotta', (0, 1, 0))
    for i in range(cols):
        for j in range(rows):
            x, z = -w + mx + cw*(i + .5), z0 + mz + ch*(j + .5); L = [ring(x, z, q, d) for q, d in ((1, 0), (.90, 0), (.87, .10), (.74, .10), (.71, .20), (.58, .20), (.55, .32))]
            for a, c in zip(L, L[1:]):
                for k in range(4): m = (k + 1) % 4; b.quad([a[k], a[m], c[m], c[k]], 'terracotta', (0, .3, 0) + (np.array([x, y, z]) - np.mean([a[k], a[m]], 0))*(1, 0, 1))
            b.quad(L[-1], 'terracotta', (0, 1, 0))
    for s in (1, -1): b.quad([(s*w, y, z0), (s*w, y - .5, z0), (s*w, y - .5, z1), (s*w, y, z1)], 'terracotta', (s, 0, 0))
    b.quad([(-w, y, z1), (w, y, z1), (w, y - .5, z1), (-w, y - .5, z1)], 'terracotta', (0, 0, 1))
def frame(b, w, h, y0, y1, ow, oh, mat):
    """Wall front of width 2w and height h above the door step with an opening 2ow x oh, from y0 out to y1."""
    z = DOORSTEP
    for x0, x1, a, c in ((-w, -ow, 0, h), (ow, w, 0, h), (-ow, ow, oh, h)): b.quad([(x0, y1, z + a), (x1, y1, z + a), (x1, y1, z + c), (x0, y1, z + c)], mat, (0, 1, 0))
    for s in (1, -1): b.quad([(s*ow, y0, z), (s*ow, y1, z), (s*ow, y1, z + oh), (s*ow, y0, z + oh)], mat, (-s, 0, 0)); b.quad([(s*w, y0, z), (s*w, y1, z), (s*w, y1, z + h), (s*w, y0, z + h)], mat, (s, 0, 0))
    b.quad([(-ow, y0, z + oh), (ow, y0, z + oh), (ow, y1, z + oh), (-ow, y1, z + oh)], mat, (0, 0, -1)); b.quad([(-w, y0, z + h), (w, y0, z + h), (w, y1, z + h), (-w, y1, z + h)], mat, (0, 0, 1))
def plaque(b, x, z, y, i, q=.29): b.box(x - q, y, z - q, x + q, y + .05, z + q, 'iron'); b.sheet(x - q, x + q, z - q, z + q, y + .052, 'bronze', f'plaque{i % 16}')
def chapel(b, words):
    z = DOORSTEP
    for k in QUARTERS:
        b.turn = k; y = 11.66; back = y - .55; h = DOOR - DOORSTEP
        b.quad([(-GATE, 9.4, z), (GATE, 9.4, z), (GATE, 9.4, CHAPEL - .1), (-GATE, 9.4, CHAPEL - .1)], 'dark', (0, 1, 0)); b.quad([(-GATE, 9.4, z), (GATE, 9.4, z), (GATE, 11.7, z), (-GATE, 11.7, z)], 'pale', (0, 0, 1)); coffers(b, half(CHAPEL) - .42, DOOR - .1, CHAPEL)
        b.box(-GATE, GATE if k % 2 else -.01*(k == 0), CHAPEL - .3, GATE, half(CHAPEL) - .7, CHAPEL + .12, 'dark')
        for a in np.linspace(-2.6, 2.6, 9): b.rod([(a, 9.9, CHAPEL + .1), (a, 9.9, CHAPEL + 1.1)], .02, 'iron')
        for c in (.6, 1.1): b.rod([(-GATE, 9.9, CHAPEL + c), (GATE, 9.9, CHAPEL + c)], .025, 'iron')
        frame(b, 2.76, h, back, y - .1, 2.4, h - .3, 'blocks'); [b.box(*sorted((s*2.45, s*2.78))[:1], half(z0) - .62, z0, sorted((s*2.45, s*2.78))[1], half(z0) - .40, z1, 'terracotta') for s in (1, -1) for z0, z1 in ((DOOR - .1, (DOOR + CHAPEL)/2), ((DOOR + CHAPEL)/2, CHAPEL))]        # orange strips close the gap beside the panel, photo 66
        if k == 0:                                                                          # north: wide glass door under 'Eu sou a porta'
            frame(b, 2.42, h - .28, back - .4, y, 1.58, 4.42, 'blocks'); d = y - .5
            b.quad([(-1.58, d, z), (1.58, d, z), (1.58, d, z + 3.3), (-1.58, d, z + 3.3)], 'glass', (0, 1, 0)); b.box(-1.58, d - .1, z + 3.28, 1.58, d + .1, z + 4.42, 'iron'); b.sheet(-1.56, 1.56, z + 3.3, z + 4.4, d + .102, 'bronze', 'lintel_n')
            b.box(-.44, d, z, .44, d + .16, z + 3.28, 'iron'); b.sheet(-.42, .42, z + .05, z + 3.24, d + .162, 'bronze', 'post')
            for x in (-1.55, -1.0, -.47, .47, 1.0, 1.55): b.box(x - .025, d, z, x + .025, d + .05, z + 3.28, 'iron')
            for c in (.05, 1.05, 2.3): b.box(-1.56, d, z + c, 1.56, d + .045, z + c + .05, 'iron')
            for i in range(10): plaque(b, (2, -2)[i % 2], z + 1.07 + .81*(i//2), y, i)
            words.append(('“VÓS SEREIS O MEU POVO”', 0, 4.70, y, .235, k))
        else:                                                                               # the other three: marble hall with a small door between bronze leaves
            frame(b, 2.52, h - .28, back - .7, y, 1.54, 3.62, 'blocks'); d = y - 1.15
            b.quad([(-1.54, d, z), (1.54, d, z), (1.54, d, z + 3.62), (-1.54, d, z + 3.62)], 'blocks', (0, 1, 0)); b.box(-1.32, d, z + 2.42, 1.32, d + .05, z + 3.28, 'iron'); b.sheet(-1.31, 1.31, z + 2.43, z + 3.27, d + .052, 'bronze', 'lintel_s')
            for s in (1, -1): x = s*.9; b.box(x - .41, d, z + .38, x + .41, d + .05, z + 2.36, 'iron'); b.sheet(x - .4, x + .4, z + .39, z + 2.35, d + .052, 'bronze', f'leaf{(s + 1)//2}')
            for a in ((-.56, -.42, 0, 2.4), (.42, .56, 0, 2.4), (-.42, .42, 2.2, 2.4)): b.box(a[0], d, z + a[2], a[1], d + .2, z + a[3], 'marble', bottom=True); b.box(a[0] + .05*(a[0] < 0), d + .2, z + a[2], a[1] - .05*(a[1] > 0), d + .24, z + a[3] - .05, 'marble', bottom=True)        # stepped frame, photo 291
            b.quad([(-.42, d + .03, z), (.42, d + .03, z), (.42, d + .03, z + 2.2), (-.42, d + .03, z + 2.2)], 'glass', (0, 1, 0))
            for q in ((-.42, -.37, 0, 2.2), (.37, .42, 0, 2.2), (-.37, .37, 0, .1), (-.37, .37, 2.13, 2.2)): b.box(q[0], d + .03, z + q[2], q[1], d + .06, z + q[3], 'iron')
            for i in range(6): plaque(b, (2.04, -2.04)[i % 2], z + 1.1 + 1.1*(i//2), y, i + 5*k)
            plaque(b, 0, z + 4.18, y, 9 + k)
            if k == 2: words += [('“VIGIAI', 1.42, 4.18, y, .27, k), ('E ORAI”', -1.42, 4.18, y, .27, k)]
        # step, side steps and the stone ramp; the laser shows them on all four sides
        b.box(-5, half(PLAZA) - .3, PLAZA - .1, 5, 13.2, DOORSTEP, 'pale')
        for i in (1, 2):
            t = DOORSTEP - .2*i; e = .34*i; b.box(-5 - e, 11.7, PLAZA - .1, 5 + e, 13.2 + e, t, 'pale')
        R = [(13.2, DOORSTEP + .004, 1.9), (16, 103.97, 2.3), (19, 103.78, 2.75), (22.05, PLAZA + .015, 3.15)]
        b.patch([[(x*w, r, a) for x in np.linspace(-1, 1, 5)] for r, a, w in R], 'pale', (0, 0, 1))
        for s in (1, -1): b.patch([[(s*w, r, PLAZA - .1), (s*w, r, a)] for r, a, w in R], 'pale', (s, .1, 0))
        b.quad([(-3.15, 22.05, PLAZA - .1), (3.15, 22.05, PLAZA - .1), (3.15, 22.05, PLAZA + .015), (-3.15, 22.05, PLAZA + .015)], 'pale', (0, 1, 0))
    b.turn = 0; oval(b, 11.68); cross(b)
def oval(b, y):
    """Bronze relief over the north door, pointed at both ends."""
    u0, v0, u1, v1 = FIELD['bronze']['oval']; z, w, h = 111.05, 2.62, 1.8; T = np.linspace(0, 2*math.pi, 49); edge = np.stack([w*np.cos(T), h*np.sin(T)*(1 - .16*abs(np.cos(T))**3)], 1); at = lambda p, d: (p[0], y + d, z + p[1]); uv = lambda p: (u1 - (p[0]/w + 1)/2*(u1 - u0), v0 + (p[1]/h + 1)/2*(v1 - v0))
    for p, q in zip(edge, edge[1:]):
        for f, g, d0, d1 in ((0, .55, .17, .13), (.55, 1, .13, .02)): P = [p*g, q*g, q*f, p*f]; D = [d1, d1, d0, d0]; b.quad([at(a, d) for a, d in zip(P, D)], 'bronze', (0, 1, 0), uv=[uv(a) for a in P])
        b.quad([at(p, .02), at(q, .02), at(q, -.14), at(p, -.14)], 'iron', (p[0], 0, p[1]))
def cross(b):
    """Steel cross on the chapel's roof, north side."""
    z = CHAPEL - .4; y = half(CHAPEL) - .3
    for x0, x1, a, c in ((-.13, .13, 0, 3.75), (-.85, .85, 2.75, 3.01)): b.box(x0, y - .1, z + a, x1, y + .1, z + c, 'iron', bottom=True); m = .09; b.box(x0 + m, y + .1, z + a + m, x1 - m, y + .112, z + c - m, 'metal', bottom=True)

# ---- ground: disc, lawn slope, four paths, south steps ----
def terrain(b):
    T = np.linspace(0, 2*math.pi, 129); at = lambda r, t, d=0: (r*math.sin(t), r*math.cos(t), float(ground(r)) + d)
    for R, mat, d in ((np.array((11, 13.2, 15.4, 17.6, 19.8, 22, 22.35)), 'ground', 0), ((22.25, 25, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 47.0), 'grass', .03)): b.patch([[at(r, t, d) for t in T] for r in R], mat, (0, 0, 1))
    wide = (3.65, 3.65, 3.15, 3.65)                                                         # the round kerbs stop at the four paths
    for k in QUARTERS:
        b.turn = k
        for r0, w, d0, h, d1 in ((22, .25, 0, .06, .03), (47, .2, .03, .1, .02)):
            A = np.linspace(math.asin(wide[k]/r0), math.pi/2 - math.asin(wide[(k + 3) % 4]/r0), 26); up = lambda c, m=r0 + w/2: (*(np.array(c[:2])*(math.hypot(*c[:2]) - m)), .3)
            b.patch([[at(r, a, d) for a in A] for r, d in ((r0, d0 - .05), (r0, h), (r0 + w, h), (r0 + w, d1 - .05))], 'cement', up)
            for a in (A[0], A[-1]): b.quad([at(r0, a, -.05), at(r0, a, h), at(r0 + w, a, h), at(r0 + w, a, -.05)], 'cement', np.subtract(at(1, a), at(1, .785))*(1, 1, 0))
    b.turn = 0; b.patch([[at(r, t, .02) for t in T] for r in (47.15, 48)], 'cement', (0, 0, 1)); b.patch([[at(48, t, d) for t in T] for d in (.02, -1.2)], 'cement', lambda c: (c[0], c[1], 0))
    for k in (0, 1, 3):
        b.turn = k; R = [22.1, 26, 30, 33, 36, 39, 42, 45, 47.3, 49.2]; lift = lambda r: float(ground(min(r, 48))) + (.07 if r < 48 else -.03)
        b.patch([[(x, r, lift(r)) for x in np.linspace(-3.5, 3.5, 5)] for r in R], 'brick', (0, 0, 1))
        for x0, x1, d in ((-3.5, 3.5, 0), (-3.66, -3.5, .04), (3.5, 3.66, .04)): b.box(x0, 22, PLAZA - .4, x1, 22.12, lift(22) + d - .004, 'cement')     # the round kerb runs on in front of the path
        for s in (1, -1):
            for x0, x1 in ((3.5, 3.65),): b.patch([[(s*x0, r, lift(r) - .1), (s*x0, r, lift(r) + .04), (s*x1, r, lift(r) + .04), (s*x1, r, lift(r) - .2)] for r in R[:-1]], 'cement', lambda c: (s*(abs(c[0]) - (x0 + x1)/2)*20, 0, .1)); b.quad([(s*x0, 47.3, lift(47.3) - .15), (s*x0, 47.3, lift(47.3) + .04), (s*x1, 47.3, lift(47.3) + .04), (s*x1, 47.3, lift(47.3) - .15)], 'cement', (0, 1, 0))
    b.turn = 2; z = 103.55; w = 7.5                                                          # south: white terrace wall with an ochre foot, steps in its middle
    b.box(-w + .1, 22, PLAZA - .4, w - .1, 35.9, z, 'slabs'); g = float(ground(37)) + .02
    for s in (1, -1):
        a, c = sorted((s*2.2, s*w)); b.box(a, 35.7, 101.8, c, 36.02, z + .42, 'white'); b.box(a - .02, 36, 101.8, c + .02, 36.05, g + .24, 'ochre'); b.box(a - .03, 35.67, z + .42, c + .03, 36.06, z + .47, 'pale')
        c = s*w; b.box(*sorted((c, c - s*.3))[:1], 28, 101.9, sorted((c, c - s*.3))[1], 35.7, z + .42, 'white')
    H = lambda r: float(ground(r)) + .07; n = 5; dz = (z - H(37.4))/n
    for i in range(1, n): b.box(-2.2, 35.9 + .36*(i - 1) + .1*(i > 1), 101.8, 2.2, 36 + .36*i, z - dz*i, 'pale')
    R = [37.3, 39, 42, 45, 47.3]
    b.patch([[(x, r, H(r) if r < 48 else float(ground(48)) - .03) for x in np.linspace(-3, 3, 5)] for r in R + [49.2]], 'brick', (0, 0, 1))
    for s in (1, -1): b.patch([[(s*3, r, H(r) - .3), (s*3, r, H(r) + .04), (s*3.15, r, H(r) + .04), (s*3.15, r, H(r) - .4)] for r in R], 'cement', lambda c: (s*(abs(c[0]) - 3.075)*20, 0, .1))
    b.turn = 0

def steelcross(b):
    """The leaning steel cross on the lawn north of the monument, its white stone and the lamp posts. Sizes from photos 21, 35 and 70: arm 4.2 m wide and 3.8 m up, long beam down to the north."""
    g = 101.58; lo, hi = np.array((0, 75.4, g + 1.5)), np.array((0, 63.6, g + 3.75)); d = (hi - lo)/np.linalg.norm(hi - lo); up = np.cross((1, 0, 0), d); up = up*np.sign(up[2])
    def bar(a, c, u, v, w0, h0, w1, h1):                                                       # a tapering beam from a to c, u and v across it
        A, C = ([p + u*sx*w/2 + v*sz*h/2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, w, h in ((a, w0, h0), (c, w1, h1))); m = (a + c)/2
        for i in range(4): j = (i + 1) % 4; q = [A[i], A[j], C[j], C[i]]; b.quad(q, 'steel', np.mean(q, 0) - m)
        b.quad(A, 'steel', a - c); b.quad(C, 'steel', c - a)
    x, y, z = np.eye(3); bar(lo, hi + d*.6, x, up, .42, .48, .30, .30)
    for s in (1, -1): bar(hi + s*.05*x, hi + s*2.1*x, y, up, .30, .30, .26, .22)
    for foot, head, w in (((0, 69.6, g - .5), hi - d*2.2, .34), ((0, 71.2, g - .5), hi - d*7.4, .34)): foot = np.array(foot); q = head - foot; q /= np.linalg.norm(q); v = np.cross(x, q); bar(foot, head, x, v, w, w, w*.9, w*.9)
    c = np.array((-3.6, 69., g)); b.patch([[c + (sx*.3, .10*h, h) for sx in (-1, 1)] for h in (-.2, 1.)], 'marble', (0, 1, 0)); b.patch([[c + (sx*.3, .10*h - .06, h) for sx in (-1, 1)] for h in (-.2, 1.)], 'marble', (0, -1, 0)); [b.quad([c + (sx*.3, -.08, -.2), c + (sx*.3, -.02, -.2), c + (sx*.3, .10, 1.), c + (sx*.3, .04, 1.)], 'marble', (sx, 0, 0)) for sx in (-1, 1)]; b.quad([c + (-.3, .10, 1.), c + (.3, .10, 1.), c + (.3, .04, 1.), c + (-.3, .04, 1.)], 'marble', (0, 0, 1))
    P = [(-11, 54), (11, 54), (15, 84), (-15, 84)]; O = [(-12.3, 52.7), (12.3, 52.7), (16.6, 85.6), (-16.6, 85.6)]; h = lambda p: float(np.interp(p[1], (52, 64, 75, 86), (101.6, 101.62, 101.55, 101.3)) + .2*min(max((p[1] - 70)/14, 0), 1)*max(p[0], 0)/15) + .06          # its lawn, border of small white stones, low kerb
    for i in range(4):
        j = (i + 1) % 4; at = lambda A, t: [A[i][k] + (A[j][k] - A[i][k])*t for k in (0, 1)]; T = np.linspace(0, 1, 7); row = lambda A, dz: [(*at(A, t), h(at(A, t)) + dz) for t in T]; mid = np.array((0, 69, 0)); face = lambda c: ((c - mid)*(1, 1, 0)).tolist()
        b.patch([row(P, 0), row(O, 0)], 'cobble', (0, 0, 1)); b.patch([row(O, 0), row(O, -.35)], 'cement', face)
    b.patch([[(a*(11 + 4*(y - 54)/30), y, h((a*(11 + 4*(y - 54)/30), y)) + .02) for a in np.linspace(-1, 1, 7)] for y in np.linspace(54, 84, 11)], 'grass', (0, 0, 1))
    for x, y in ((-21, 53.5), (21, 53.5), (-52.5, 19), (52.5, 19), (-52.5, -19), (52.5, -19)):                              # lamp posts, photo 297
        z = 101.2; b.rod([(x, y, z - .5), (x, y, z + 5)], .055, 'iron', 8); b.box(x - .16, y - .16, z + 5, x + .16, y + .16, z + 5.32, 'white', inset=-.05); b.box(x - .27, y - .27, z + 5.32, x + .27, y + .27, z + 5.38, 'iron', inset=.1, bottom=True)
def centre(b):
    """The pilgrims' house south of the monument, photos 312 and 10: cream and red brick, open halls on both long sides, gables, two striped towers with dark pyramid roofs. Outline and heights from the laser scan."""
    C, H, g, e, n, s0 = 1.5, 32.5, 98.6, 111., -165., -175.4; ridge = (n + s0)/2
    for s, y in ((1, n), (-1, s0)):
        wall = lambda x0, x1, z0, z1, d, m: b.quad([(C + x0, y + s*d, z0), (C + x1, y + s*d, z0), (C + x1, y + s*d, z1), (C + x0, y + s*d, z1)], m, (0, s, 0)); block = lambda x0, x1, z0, z1, d, m: b.box(C + min(x0, x1), min(y, y + s*d), z0, C + max(x0, x1), max(y, y + s*d), z1, m, bottom=True)
        window = lambda x, z, w, h: (block(x - w/2 - .14, x + w/2 + .14, z - .16, z + h + .16, .05, 'redbrick'), wall(x - w/2, x + w/2, z, z + h, .06, 'dark'), wall(x - .03, x + .03, z, z + h, .07, 'white'))
        wall(-6, 6, g, e, 0, 'cream'); wall(-H, H, e - .1, e, .02, 'cream')
        for m in (1, -1):
            a, c = 6., 21.3; wall(*sorted((m*a, m*c)), g + 7.4, e, .02, 'cream'); wall(*sorted((m*c, m*H)), g, e, 0, 'cream')
            for i in range(9): wall(*sorted((m*a, m*c)), g + 7.4/9*i, g + 7.4/9*(i + 1), -2.6, 'glass' if i in (3, 4, 5, 6) else 'cream')        # the open hall, its wall in the shade
            for x in np.arange(a + 1.9, c - 1, 1.9): wall(*sorted((m*(x - .05), m*(x + .05))), g + 7.4/9*3, g + 7.4/9*7, -2.57, 'white')      # window frames in the hall
            wall(*sorted((m*a, m*c)), g + 4.1, g + 4.2, -2.56, 'white')
            b.quad([(C + m*a, y - s*2.6, g + 7.4), (C + m*c, y - s*2.6, g + 7.4), (C + m*c, y, g + 7.4), (C + m*a, y, g + 7.4)], 'cement', (0, 0, -1))
            for x in (a, c): b.quad([(C + m*x, y - s*2.6, g), (C + m*x, y, g), (C + m*x, y, g + 7.4), (C + m*x, y - s*2.6, g + 7.4)], 'cream', (m if x == a else -m, 0, 0))
            for x in (a + .5, a + 5.1, a + 10.2, c - .5): b.rod([(C + m*x, y - s*.45, g), (C + m*x, y - s*.45, g + 7)], .33, 'cement', 10); b.box(C + m*x - .45, y - s*.45 - .45, g + 7, C + m*x + .45, y - s*.45 + .45, g + 7.4, 'cement', bottom=True)
            for i in range(3):
                x = m*(a + 2.55 + 5.1*i); block(x - 1.15, x + 1.15, g + 8.1, g + 10.7, .08, 'redbrick'); b.disc((C + x, y + s*.10, g + 9.4), .95, 'cream', (0, s, 0), 8, (.72, 'dark')); window(x, g + 11.1, 1., .4)
                p = [(C + x - 2.3, y - s*2.3, e + 1.9), (C + x + 2.3, y - s*2.3, e + 1.9), (C + x, y - s*2.3, e + 4.1)]; back = (C + x, ridge, e + 4.1); b.quad(p, 'redbrick', (0, s, 0)); q = [np.array((C + x, y - s*2.26, e + 2.75)) + v for v in ((-1.3, 0, -.6), (1.3, 0, -.6), (0, 0, .75))]; b.quad(q, 'cream', (0, s, 0)); b.disc((C + x, y - s*2.24, e + 2.55), .36, 'dark', (0, s, 0), 10)
                for k in (0, 1): f = np.array((p[k][0], ridge, p[k][2])); b.quad([(p[k][0], y - s*2., p[k][2]), (p[2][0], y - s*2., p[2][2]), back, f], 'roof', (2*k - 1, 0, 1)); u, v = np.array(p[k]), np.array(p[2]); b.quad([u + (0, s*.32, .02), v + (0, s*.32, .02), v + (0, s*.32, .3), u + (0, s*.32, .3)], 'redbrick', (0, s, 0)); b.quad([u + (0, s*.32, .3), v + (0, s*.32, .3), v + (0, -s*.1, .3), u + (0, -s*.1, .3)], 'redbrick', (0, 0, 1))
            for x in (c + .35, c + 3.4, c + 7.4, H - .45): block(m*(x - .42), m*(x + .42), g, e, .10, 'redbrick')
            block(m*(c + 4.5), m*(c + 6.3), g - .4, g + .2, .7, 'marble'); wall(*sorted((m*(c + 4.7), m*(c + 6.1))), g + .2, g + 3., .12, 'dark'); wall(*sorted((m*(c + 5.37), m*(c + 5.43))), g + .2, g + 3., .13, 'white')      # a door in each wing
            for x in (c + 1.9, c + 5.4, c + 9.1): [window(m*x, g + z, 1.3, 1.25) for z in ((5.2, 8.9) if x == c + 5.4 else (1.6, 5.2, 8.9))]
            for x in (4.4,): [window(m*x, g + z, .8, 1.5) for z in (1.4, 5., 8.6)]
        for z, h, d, m in ((e - 1.05, .22, .12, 'redbrick'), (e - .62, .3, .22, 'redbrick'), (e - .32, .32, .42, 'redbrick')): block(-H - .1, H + .1, z, z + h, d, m)
        b.quad([(C - H - .3, y + s*.55, e - .02), (C + H + .3, y + s*.55, e - .02), (C + H + .3, y - s*2.4, e + 1.7), (C - H - .3, y - s*2.4, e + 1.7)], 'roof', (0, 0, 1)); wall(-H, H, e + 1.7, e + 2.6, -2.4, 'redbrick')
        for x in np.arange(-30, 31, 3.): wall(x - .8, x + .8, e + 1.95, e + 2.35, -2.37, 'dark')
        b.quad([(C - H - .3, y - s*2., e + 2.5), (C + H + .3, y - s*2., e + 2.5), (C + H + .3, ridge, e + 4.1), (C - H - .3, ridge, e + 4.1)], 'roof', (0, 0, 1))
        if s > 0:                                                                                # the porch with its gable, towards the monument
            b.box(C - 2.8, n, g, C + 2.8, n + 2.6, e - .2, 'cream'); p = [(C - 3.1, n + 2.9, e - .2), (C + 3.1, n + 2.9, e - .2), (C, n + 2.9, e + 2.6)]; b.quad(p, 'redbrick', (0, 1, 0)); y = n + 2.6; b.disc((C, y + .33, e + .75), .45, 'dark', (0, 1, 0), 12)
            for k in (0, 1): b.quad([p[k], p[2], (C, n - 2.4, e + 2.6), (p[k][0], n - 2.4, e - .2)], 'roof', (2*k - 1, 0, 1))
            for x in (-2.5, 2.5): block(x - .3, x + .3, g, e - .2, .08, 'redbrick')
            window(0, g + 9.6, 1.6, 1.3); b.disc((C, y + .06, g + 7.6), .8, 'redbrick', (0, 1, 0), 16, (.55, 'dark')); wall(-1.1, 1.1, g + 1.2, g + 4.6, .06, 'dark'); b.box(C - 4, y, g - .5, C + 4, y + 2.4, g + 1.2, 'marble'); [b.box(C - 4, y + 2.4, g - .5, C + 4, y + 2.4 + .36*(4 - k), g + .24*(k + 1), 'marble') for k in range(4)]
        else:                                                                                    # and the striped bow on the other side
            for i in range(14): b.box(C - 3.4, s0 - 1.3, g + .85*i, C + 3.4, s0, g + .85*i + .5, 'white'); b.box(C - 3.42, s0 - 1.32, g + .85*i + .5, C + 3.42, s0, g + .85*i + .85, 'redbrick')
    for m in (1, -1):
        x = C + m*H; b.quad([(x, n, g), (x, s0, g), (x, s0, e), (x, n, e)], 'cream', (m, 0, 0)); [b.box(min(x, x + m*.1), y - .45, g, max(x, x + m*.1), y + .45, e, 'redbrick') for y in (n - .4, ridge, s0 + .4)]
        for s, y in ((1, n), (-1, s0)): b.quad([(x, y, e), (x, y - s*2.4, e + 1.7), (x, y - s*2.4, e), (x, y, e)][:3], 'cream', (m, 0, 0)); b.quad([(x, y - s*2.4, e), (x, y - s*2.4, e + 2.6), (x, ridge, e + 4.1), (x, ridge, e)], 'cream', (m, 0, 0))
        for q in (9.5, 26.): b.box(C + m*q - .55, ridge - .55, e + 3.4, C + m*q + .55, ridge + .55, e + 5.3, 'cream'); b.box(C + m*q - .7, ridge - .7, e + 5.3, C + m*q + .7, ridge + .7, e + 5.55, 'redbrick', bottom=True)
        tx, ty, w = C + m*27.7, -184., 4.5; b.box(tx - 3, ty + w, g, tx + 3, s0, 108.4, 'cream', top='cement'); [b.box(tx - 3.06, ty + w, g + z, tx + 3.06, s0, g + z + .35, 'redbrick') for z in (3., 6.4, 9.)]
        for i in range(12): z = g + 1.*i; b.box(tx - w, ty - w, z, tx + w, ty + w, z + .62, 'white'); b.box(tx - w - .03, ty - w - .03, z + .62, tx + w + .03, ty + w + .03, z + 1., 'redbrick')
        for a in (1, -1):
            for c in (1, -1): b.rod([(tx + a*(w + .25), ty + c*(w + .25), g), (tx + a*(w + .25), ty + c*(w + .25), g + 12)], .36, 'cement', 10)
            b.quad([(tx + a*(w + .05), ty - .6, g + 4), (tx + a*(w + .05), ty + .6, g + 4), (tx + a*(w + .05), ty + .6, g + 9), (tx + a*(w + .05), ty - .6, g + 9)], 'dark', (a, 0, 0)); b.quad([(tx - .6, ty + a*(w + .05), g + 4), (tx + .6, ty + a*(w + .05), g + 4), (tx + .6, ty + a*(w + .05), g + 9), (tx - .6, ty + a*(w + .05), g + 9)], 'dark', (0, a, 0))
        z = g + 12; b.box(tx - w - .6, ty - w - .6, z, tx + w + .6, ty + w + .6, z + .3, 'cement', bottom=True); b.box(tx - w - 1.1, ty - w - 1.1, z + .3, tx + w + 1.1, ty + w + 1.1, z + .75, 'cement', bottom=True); top = (tx, ty, z + 9.); k = w + .9; Q = [(-k, -k), (k, -k), (k, k), (-k, k)]
        for i in range(4):
            j = (i + 1) % 4; A, D = (np.array((tx + q[0], ty + q[1], z + .75)) for q in (Q[i], Q[j])); o = np.array(((Q[i][0] + Q[j][0])/2, (Q[i][1] + Q[j][1])/2, 3.)); b.quad([A, D, np.array(top)], 'lead', o); f = o/np.linalg.norm(o)*.05; at = lambda u, v: (A + (D - A)*u)*(1 - v) + np.array(top)*v + f
            b.quad([at(.42, .24), at(.58, .24), at(.60, .38), at(.40, .38)], 'cement', o); [b.quad([at(u, .0), at(u + .012, .0), at(u + .012, min(u, 1 - u)*1.9), at(u, min(u, 1 - u)*1.9)], 'dark', o) for u in np.arange(.08, .95, .105)]

# ---- platform ----
def table(b):
    """The block under the figure with its bronze edge."""
    lo, hi, s0, s1 = FLOOR + .13, TABLE - .4, 3.65, 3.3; e = 4.33
    for k in QUARTERS:
        b.turn = k; b.box(-s0 - .05, 3, FLOOR, s0 + .05, s0 + .05, lo, 'pale'); u0, v0, u1, v1 = FIELD['tiles'][f'table{k % 2}']
        b.quad([(s0, s0, lo), (-s0, s0, lo), (-s1, s1, hi), (s1, s1, hi)], 'tiles', (0, 1, 0), uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        b.quad([(-e, e, hi), (e, e, hi), (s1, s1, hi), (-s1, s1, hi)], 'cement', (0, 0, -1)); b.sheet(-e, e, hi, TABLE, e, 'bronze', f'edge{k}')
        for x in (-2.45, 0, 2.45): zz = hi - .3; yy = s1 + (s0 - s1)*(hi - zz)/(hi - lo); b.disc((x, yy + .03, zz), .16, 'cement', (0, 1, .2), 18, (.105, 'dark'), .02)
        for x in (0,) if k % 2 else (-3.3, 0, 3.3):                                      # floodlights on the edge
            c = np.array((x, e - .5, TABLE + .22)); up = np.array((0, -.45, .893)); to = np.array((0, .893, .45)); n = 28; out = [(np.cos(a), np.sin(a)) for a in np.arange(n)*2*math.pi/n]; sq = lambda v: math.copysign(abs(v)**.6, v)        # a low rounded lamp tilted to the figure, photos 81 and 28
            L = [[c + np.array((.26*m*sq(u), 0, 0)) + to*.17*m*sq(v) + up*d for u, v in out + out[:1]] for m, d in ((.45, -.13), (.72, -.115), (.9, -.08), (.98, -.03), (1, .02), (1, .06), (.9, .07))]; b.patch(L, 'black', lambda m, c=c: m - c); [b.quad([c + up*.07, L[-1][i], L[-1][i + 1]], 'dark', up) for i in range(n)]; [b.quad([c - up*.13, L[0][i], L[0][i + 1]], 'black', -up) for i in range(n)]
            for s in (1, -1): b.box(*sorted((x + s*.25, x + s*.285))[:1], e - .53, TABLE, sorted((x + s*.25, x + s*.285))[1], e - .47, c[2] + .05, 'black')                                # the bracket touches the lamp on both sides
            b.box(x - .285, e - .53, TABLE, x + .285, e - .47, TABLE + .02, 'black')
    b.turn = 0; T = np.linspace(0, 2*math.pi, 49); q = [(3.75, 0), (3.6, .12), (3.3, .26), (2.7, .36), (1.5, .4)]        # the lump of concrete the robe stands in, photo 28
    b.quad([(-e, -e, TABLE), (e, -e, TABLE), (e, e, TABLE), (-e, e, TABLE)], 'cement', (0, 0, 1)); b.patch([[(r*math.cos(t), r*math.sin(t), TABLE + h) for t in T] for r, h in q], 'cement', (0, 0, 1))
    for s, z0, z1 in ((1, TABLE, TABLE + 2.4), (-1, TABLE, TABLE + 2.4)): b.rod([(s*(e - .25), -e + .25, z0), (s*(e - .25), -e + .25, z1)], .02, 'metal'); b.rod([(s*(e - .25), -e + .25, z1), (s*(e - .25), -e + .25, z1 + .5)], .008, 'metal', 3)
    for x, y in ((-3.45, 1.1), (3.45, 1.1)): b.box(x - .55, y - .9, TABLE, x + .55, y + .9, TABLE + .85, 'white')
    for x, y, z, h in ((-.13, .35, 208.1, 1.75), *((k*8.9, -.0, 202.35, .85) for k in (-1, 1)), *((k*11., .54, 202.2, .5) for k in (-1, 1))): b.rod([(x, y, z), (x, y, z + h)], .03, 'iron'); b.rod([(x, y, z), (x, y, z + .45)], .06, 'iron', 6)      # lightning rods on head, sleeves and hands, photo 28
def fence(b):
    """The bent railing on the parapet; near.js draws it a little thicker from afar, or it would vanish."""
    f = SLIM - .34
    for k in QUARTERS:
        b.turn = k
        y = f - .09; prof = lambda x: [(x, y, TOP + .1), (x, y, TOP + 1.35), (x, y - .12, TOP + 1.7), (x, y - .38, TOP + 1.95)]; P = np.linspace(-f + .1, f - .1, 9)
        for x in P[:-1]: b.rod([(x, y + .02, FLOOR + .3), *[(p[0], p[1] + .02, p[2]) for p in prof(x)[1:]]], .04, 'metal', 8)
        for a, c in zip(P, P[1:]):
            for x in (a + .1, c - .1): b.rod(prof(x), .02, 'metal')
            for q in (0, 3): b.rod([(a + .1, *prof(0)[q][1:]), (c - .1, *prof(0)[q][1:])], .02, 'metal')
            for x in np.linspace(a + .1, c - .1, 13)[1:-1]: b.rod(prof(x), .008, 'metal', 3)
    b.turn = 0
def deck(b):
    """Only for visitors up there: tiles on the parapet, desk, drains."""
    f = SLIM - .34; top = TOP - .16
    for k in QUARTERS:
        b.turn = k
        for i in range(4): u0, v0, u1, v1 = FIELD['rail'][f'low{(2*k + i) % 8}']; x0, x1 = (i - 2)*f/2, (i - 1)*f/2; b.quad([(x0, f, FLOOR + .12), (x1, f, FLOOR + .12), (x1, f, top), (x0, f, top)], 'rail', (0, -1, 0), uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        b.box(-f, f - .06, FLOOR, f, f, FLOOR + .12, 'pale')
        for x in (-5, 5): b.disc((x, 5.2, FLOOR + .004), .09, 'metal', (0, 0, 1), 14, (.06, 'dark'))
    b.turn = 3; b.box(-6.3, 6.1, FLOOR, -1.9, 6.6, FLOOR + .1, 'pale'); u0, v0, u1, v1 = FIELD['tiles']['desk']; b.quad([(-6.25, 6.15, FLOOR + .1), (-1.95, 6.15, FLOOR + .1), (-1.95, 6.15, FLOOR + .95), (-6.25, 6.15, FLOOR + .95)], 'tiles', (0, -1, 0), uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    b.box(-6.25, 6.16, FLOOR + .1, -1.95, 6.55, FLOOR + .95, 'white'); b.box(-6.32, 6.08, FLOOR + .95, -1.88, 6.62, FLOOR + 1.03, 'pale', bottom=True); b.turn = 0

# ---- colours, materials, meshes ----
def weather(P, N, kind):
    """Colour multiplier by place: stains that run down, lichen on the shady north and weather sides, dirt under edges."""
    n = len(P); c = np.ones((n, 3)); big, mid, run = cloud(P, (9, 9, 11)), cloud(P, (1.7, 1.7, 1.2), 1), cloud(P, (.8, .8, 16), 2)
    if kind in ('stone', 'figure'):
        pour = cloud(P*(0, 0, 1), (1, 1, 1.6), 3); c *= (1.10 + .05*big + .04*mid + .015*run + .05*pour)[:, None]; stain = sm(.7, 2.2, run + .35*big)*sm(.6, .1, abs(N[:, 2])); c *= (1 - .17*stain)[:, None]*(1, .985, .96)**stain[:, None]
        moss = sm(.8, 2.3, cloud(P, (2.6, 2.6, .55), 4) + .6*cloud(P, (6, 6, 9), 5) + .55*N[:, 1])*sm(-.5, .2, N[:, 2] + .25); c = c*(1 - .34*moss[:, None]) + np.array(lin('b5a14f'))*2.2*.34*moss[:, None]
    if kind == 'stone':
        x, y = abs(P[:, 0]), abs(P[:, 1]); deep = np.where((np.minimum(x, y) < GATE + .1), np.clip(half(P[:, 2]) - np.maximum(x, y), 0, 9), 0); c *= (1 - .26*sm(0, 5, deep))[:, None]; vault = sm(ARCH - GATE - .3, ARCH - .8, P[:, 2])*(deep > .05); c *= (1 - .34*vault)[:, None]*(1, .97, .92)**vault[:, None]
        r = np.maximum(x, y); c *= (1 - .20*sm(1.4, 0, P[:, 2] - PLAZA)*(.6 + .4*np.clip(mid, -1, 1)))[:, None]; c *= (1 - .20*sm(3.5, 0, TOP - P[:, 2])*sm(-.2, 1.4, run))[:, None]
        for z in np.linspace(127, 169, 7): below = sm(-.2, .5, z - P[:, 2])*np.exp(-np.clip(z - P[:, 2], 0, 99)/1.9)*np.exp(-((deep - (half(z) - GATE)*.5)/.75)**2)*(deep > .3); c *= (1 - .25*below)[:, None]
    elif kind == 'plinth': c *= (1 - .30*sm(.9, 0, P[:, 2] - 103.4)*(.5 + .5*np.clip(mid + .3, 0, 1)))[:, None]*(1, .97, .9)**sm(.9, 0, P[:, 2] - 103.4)[:, None]
    elif kind == 'figure':
        c *= (1 - .30*sm(-.2, -.95, N[:, 2]))[:, None]; c *= (1 + .10*sm(.3, .95, N[:, 2]))[:, None]
    elif kind in ('ground', 'grass', 'slabs', 'brick', 'pale'): c *= (1 + .06*big + .05*mid)[:, None]
    else: c *= (1 + .025*mid - .05*sm(.4, 2, run))[:, None]
    return c
def material(tex):
    m = bpy.data.materials.new('cristo_' + tex); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; new, link = nt.nodes.new, nt.links.new
    if tex == 'glass': p.inputs['Base Color'].default_value = (.012, .015, .017, 1); p.inputs['Roughness'].default_value = .08; return m
    def img(kind, cs): n = new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(TEX/f'{tex}_{kind}.webp'), check_existing=True); n.image.colorspace_settings.name = cs; return n.outputs[0]
    nm = new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; link(img('normal', 'Non-Color'), nm.inputs['Color']); link(nm.outputs[0], p.inputs['Normal'])
    sep = new('ShaderNodeSeparateColor'); link(img('orm', 'Non-Color'), sep.inputs[0]); link(sep.outputs['Green'], p.inputs['Roughness']); link(sep.outputs['Blue'], p.inputs['Metallic'])
    mx = new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; at = new('ShaderNodeVertexColor'); at.layer_name = 'wear'
    col = [s for s in mx.inputs if s.type == 'RGBA']; link(img('base', 'sRGB'), col[0]); link(at.outputs['Color'], col[1]); link([s for s in mx.outputs if s.type == 'RGBA'][0], p.inputs['Base Color']); return m
def unfolded(t): _, i, c = np.unique(np.sort(t, 1), axis=0, return_inverse=True, return_counts=True); return t[c[i.ravel()] == 1]   # the simplifier leaves a few triangles folded flat on each other
MADE = {}
def finish(name, V, F, kind, smooth, uv=None, shade=None):
    """One mesh of one material: V corners, F faces (n x 3 or 4, a quad may repeat a corner), kind per face."""
    tri = F.shape[1] == 3 or None; faces = [tuple(f) if F.shape[1] == 3 or f[2] != f[3] else tuple(f[:3]) for f in F.tolist()]; me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], faces); me.update(); assert not me.validate(), name + ': broken faces'; nl = len(me.loops); nf = len(me.polygons)
    get = lambda c, k, n, t=np.float32: (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t)); tot = get(me.polygons, 'loop_total', nf, np.int32); f = np.repeat(np.arange(nf), tot); li = get(me.loops, 'vertex_index', nl, np.int32); P = V[li]; N = get(me.polygons, 'normal', 3*nf).reshape(-1, 3)
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(nf, bool)); VN = get(me.vertices, 'normal', 3*len(V)).reshape(-1, 3)[li]
    else: VN = N[f]
    ax = np.argmax(abs(N) + (0, .0, .15) if smooth else abs(N) - (0, 0, .2), 1)[f]; sg = np.sign(N[f, ax]); q = np.where(ax[:, None] == 0, np.stack([P[:, 1]*sg, P[:, 2]], 1), np.where(ax[:, None] == 1, np.stack([-P[:, 0]*sg, P[:, 2]], 1), np.stack([P[:, 0]*sg, P[:, 1]], 1)))
    tile = np.array([MAT[k][1] or 1 for k in KEYS])[kind][f]; q = q/tile[:, None]; start = np.cumsum(tot) - tot
    for i, u in (uv or {}).items(): q[start[i]:start[i] + tot[i]] = u[:tot[i]]
    c = np.zeros((nl, 3))
    for k in np.unique(kind): s = kind[f] == k; c[s] = np.array(MAT[KEYS[k]][2])*weather(P[s].astype(float), VN[s], KEYS[k])
    if shade is not None: c *= shade[li][:, None]
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', q.astype(np.float32).ravel()); ca = me.color_attributes.new('wear', 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set('color', np.concatenate([np.clip(c, 0, 1), np.ones((nl, 1))], 1).astype(np.float32).ravel()); me.color_attributes.active_color = ca
    tex = MAT[KEYS[kind[0]]][0]; me.materials.append(MADE.setdefault(tex, None) or MADE.__setitem__(tex, material(tex)) or MADE[tex]); o = bpy.data.objects.new(name, me); COL.objects.link(o); return o
def make(name, *fns):
    b = B(); [f(b) for f in fns]; Q = np.array(b.q); kind = np.array(b.m); tex = np.array([MAT[KEYS[k]][0] for k in kind]); out = []
    for t in dict.fromkeys(tex):
        i = np.nonzero(tex == t)[0]; V, inv = np.unique(np.round(Q[i].reshape(-1, 3), 4), axis=0, return_inverse=True); out.append(finish(f'{name}_{t}', V, inv.reshape(-1, 4), kind[i], False, {n: b.uv[j] for n, j in enumerate(i) if j in b.uv}))
    return out
def letters(words):
    parts = []
    for text, x, z, y, size, k in words:
        c = bpy.data.curves.new('text', 'FONT'); c.body = text; c.size = size*1.45; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .012; c.resolution_u = 3; c.font = bpy.data.fonts.load(FONT, check_existing=True); o = bpy.data.objects.new('text', c); COL.objects.link(o); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.calc_loop_triangles(); V = np.array([v.co for v in me.vertices]); F = np.array([t.vertices for t in me.loop_triangles]); V = np.stack([x - V[:, 0], y + .02 + V[:, 2], DOORSTEP + z + V[:, 1]], 1)
        for _ in range(k): V = np.stack([-V[:, 1], V[:, 0], V[:, 2]], 1)
        parts.append((V, F))
    n = np.cumsum([0] + [len(v) for v, _ in parts]); V = np.vstack([v for v, _ in parts]); F = np.vstack([f + a for (_, f), a in zip(parts, n)]); return finish('letters_plain', V, F, np.full(len(F), KEYS.index('iron')), False)
def saints():
    """The four evangelists: plinth of pale stone, two marble steps, gold name, figure from saints.py; each turned outwards on its corner."""
    z = np.load(HERE/'cache/saints.npz'); foot = float(ground(SAINT_AT*math.sqrt(2))) - .05; V, F, A, n, out = [], [], [], 0, []; b = B(); names = []
    for who, (text, sx, sy) in SAINTS.items():
        a = math.atan2(-sx, sy); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); put = lambda P: P@R.T + (sx*SAINT_AT, sy*SAINT_AT, foot)
        c = B(); c.box(-.5, -.5, 0, .5, .5, 2.03, 'plinth'); c.box(-.5, -.5, 2.03, .5, .5, 2.05, 'plinth', inset=.02); c.box(-.46, -.44, 2.05, .46, .44, 2.14, 'marble', inset=.004); c.box(-.41, -.4, 2.14, .41, .4, 2.23, 'marble', inset=.004)
        for q, m in zip(c.q, c.m): b.q.append(put(q)); b.m.append(m)
        for part in ('body', 'face', 'hands'): v, t, s = (z[f'{who}_{part}_{k}'] for k in 'vta'); V.append(put(v.astype(float) + (0, .02, 2.22))); F.append(unfolded(t) + n); A.append(s); n += len(v)
        q = bpy.data.curves.new('text', 'FONT'); q.body = text; q.size = .23; q.align_x = 'CENTER'; q.align_y = 'CENTER'; q.extrude = .002; q.resolution_u = 2; q.font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Apple Chancery.ttf', check_existing=True); o = bpy.data.objects.new('text', q); COL.objects.link(o); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.calc_loop_triangles(); L = np.array([v.co for v in me.vertices]); names.append((put(np.stack([-L[:, 0], .502 + L[:, 2], 1.72 + L[:, 1]], 1)), np.array([t.vertices for t in me.loop_triangles])))
    out.append(finish('saints_figures', np.vstack(V), np.vstack(F), np.full(sum(map(len, F)), KEYS.index('white')), True, shade=np.concatenate(A)))
    Q = np.array(b.q); kind = np.array(b.m); P, inv = np.unique(np.round(Q.reshape(-1, 3), 4), axis=0, return_inverse=True); out.append(finish('saints_plinths', P, inv.reshape(-1, 4), kind, False))
    k = np.cumsum([0] + [len(v) for v, _ in names]); f = np.vstack([t + a for (_, t), a in zip(names, k)]); return out + [finish('saints_names', np.vstack([v for v, _ in names]), f, np.full(len(f), KEYS.index('gold')), False)]
def light(o):
    """Second texture coordinates without overlaps, for baked light."""
    m = o.data; bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); m.uv_layers.active = m.uv_layers.new(name='lightmap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0008); bpy.ops.object.mode_set(mode='OBJECT'); m.uv_layers.active = m.uv_layers['UVMap']; m.uv_layers['UVMap'].active_render = True
def main():
    global COL
    bpy.ops.wm.read_factory_settings(use_empty=True); COL = bpy.data.collections.new('cristo_rei'); bpy.context.scene.collection.children.link(COL); words = []
    near = make('base', base) + make('doors', lambda b: chapel(b, words)) + make('ground', terrain) + make('table', table) + make('fence', fence) + make('lawncross', steelcross) + make('centre', centre) + [letters(words)]; four = saints(); up = make('deck', deck)
    z = np.load(HERE/'cache/figure.npz')
    for n in ('robe', 'belt', 'blouse', 'heart', 'bars', 'cuffs', 'hands', 'head'): v, t = z[n + '_v'].astype(float) + (0, 0, TOP), unfolded(z[n + '_t']); near.append(finish('figure_' + n, v, t, np.full(len(t), KEYS.index('figure')), True, shade=z[n + '_a']))
    next(o for o in near if o.name == 'ground_grass')['olives'] = [round(float(v), 2) for x, y, h in OLIVES for v in (x, y, np.interp(math.hypot(x, y), *zip(*GROUND)) - .03, h)]     # near.js puts the castle's olive trees there
    quick = '--quick' in sys.argv
    if not quick: [light(o) for o in near + four + up]
    tris = lambda L: sum(len(p.vertices) - 2 for o in L for p in o.data.polygons); print('TRI', {o.name: tris([o]) for o in near + four + up}); assert tris(near + four + up) < 380000
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'part.blend'), compress=True)
    for file, L in (('part.glb', near), ('saints.glb', four), ('deck.glb', up)):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]
        bpy.ops.export_scene.gltf(filepath=str(HERE/file), export_format='GLB', export_yup=True, export_extras=True, use_selection=True, export_image_format='AUTO', export_vertex_color='MATERIAL', export_all_vertex_colors=False); print(file, tris(L), 'triangles', round((HERE/file).stat().st_size/1e6, 1), 'MB')
if __name__ == '__main__': main()
