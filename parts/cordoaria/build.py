# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cordoaria Nacional. Building frame while building: u along the river front (east), v towards Rua da Junqueira (north), z project height; sizes from measure.py and the laser scan (NOTES.md).
blender -b --factory-startup -P parts/cordoaria/build.py -- --far     far version: tex/far_c.webp, far.blend, far.glb (one material, one picture); without --far the near version: part.blend, part.glb (shapes near.py, pictures maps.py and dry.py --maps, both before this)."""
import itertools, json, math, pathlib, sys, zlib
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'buildings'))
sys.path.insert(0, str(HERE))
from mesh import Mesh, box, strip, tube, lathe, build, wall
import mats, paint, near, street
from paint import Patch, WIDE
FAR = '--far' in sys.argv; NAME = 'far' if FAR else 'part'; L = lambda near, far: far if FAR else near
PLACE = Matrix.Translation((-4759.98, -359.66, 0)) @ Matrix.Rotation(math.radians(-6.45), 4, 'Z')
K = json.loads((HERE/'cameras.json').read_text())['measures']; D, H, C = K['D'], K['h'], K['c']; P = (D - H - K['aw'] - C - K['wa'])/34      # step of the wing windows, not rounded
ZB, G = -8., -6.75                                               # foot of all walls, usual ground
VP, VC, VW, VN = K['vp'], K['vc'], K['vw'], K['nv']               # river faces of end pavilions, middle pavilion, wings; street face in the north
VB, VBC = 36.3, 37.4                                             # back of the pavilions
ZE, ZEC, ZR, VAL = 3.02 if not FAR else 3.15, 2.85, 7.5, (12., 24.)                   # pavilions: eave, eave of the middle one, ridges, valleys between the three roofs
WR = [(VW, 13.9), (22.7, 36.9)]; ZW, ZWR = -2.0, 2.9              # the two pairs of wings: wall lines, eave, ridge
PER = L(9, 12)                                                    # windows of a wing after which its picture repeats: one section of the near version
TOP = L(.68, .3)                                                  # walls of the pavilions go up behind the cornice so far
LIP = .68                                                        # the tiles of the pavilions stand out this far
NE0, NE1, NM0, NM1, NC = 14., K['nE'], 64., 122., 93.              # street house: ends, three storey part, middle

# ---------- helpers ----------
TURN = dict(S=lambda o, y, z, at: (y, at - o, z), N=lambda o, y, z, at: (-y, at + o, z), E=lambda o, y, z, at: (at + o, y, z), W=lambda o, y, z, at: (at - o, -y, z))
def shape(kind, w, z0, z1, n):
    """Outline seen from outside, against the clock. arch: straight jambs and a flat arch; oval: ellipse."""
    if kind == 'rect': return np.array([(-w, z0), (w, z0), (w, z1), (-w, z1)])
    if kind == 'oval': t = np.arange(n)*math.tau/n; return np.c_[w*np.cos(t), (z0 + z1)/2 + (z1 - z0)/2*np.sin(t)]
    r = min(w, kind[1]); t = np.linspace(0, math.pi, n - 2); return np.array([(-w, z0), (w, z0)] + [(w*math.cos(a), z1 - r + r*math.sin(a)) for a in t])
def onto(p, w, z0, z1, c):
    """Push an outline out to the rectangle around it, seen from height c."""
    r = []
    for y, z in p: d = max(abs(y)/w, (z - c)/(z1 - c) if z > c else (z - c)/(z0 - c)); r.append((y/d, c + (z - c)/d))
    return np.array(r)
def ring(m, a, b, oa, ob, mat): n = len(a); m.add([(oa, *p) for p in a] + [(ob, *p) for p in b], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], mat)
def opening(m, y, w, z0, z1, f, wallmat, kind='rect', fill='glass', depth=.22):
    """Hole of half width w from z0 to z1 (outside of the stone frame, f wide) with frame, reveal and what fills it."""
    n = L(28, 16); door = fill in ('gate', 'door', 'leaf'); A, B0, B1 = w - f, z0 + (0 if door else f), z1 - f; k = zlib.crc32(str(next(COUNT)).encode()); look = PATCH.get((fill, k % dict(glass=16, bars=8).get(fill, 1))); on = lambda q: [look.uv(np.clip((a + A)/2/A, .02, .98)*look.w, look.z0 + np.clip((b - B0)/(B1 - B0), .02, .98)*(look.z1 - look.z0)) for a, b in q] if look else None; O = shape(kind, w, z0, z1, n); I = shape(('arch', kind[1]*.8) if kind[0] == 'arch' else kind, w - f, z0 + (0 if door else f), z1 - f, n); s = Mesh()
    if kind != 'rect': B = onto(O, w, z0, z1, (z0 + z1)/2); ring(s, B, O, 0, 0, wallmat); c = [(p, q) for p, q in zip(B, np.roll(B, -1, 0)) if abs(p[0] - q[0]) > 1e-4 and abs(p[1] - q[1]) > 1e-4]; [s.add([(0, *p), (0, math.copysign(w, p[0] + q[0]), z1 if p[1] + q[1] > z0 + z1 else z0), (0, *q)], [[0, 1, 2]], wallmat) for p, q in c]      # corners
    st = 'old' if fill == 'recess' else 'stone'; depth = .03 if fill == 'bars' else depth; ring(s, O, I, 0, 0, st); ring(s, I, I, 0, -depth, 'frame' if fill == 'bars' else st)      # seen along the wall a deep pale reveal hid the dark pane
    if fill == 'glass' and kind == 'rect':                        # two sashes with a white post and rail
        a, t = w - f, .05; ys = [-a, -a + t, -t, t, a - t, a]; r = z0 + f + (z1 - z0 - 2*f)*.74; zs = [z0 + f, z0 + f + t, r - t/2, r + t/2, z1 - f - t, z1 - f]
        for i in range(5):
            for j in range(5):
                if i % 2 and j % 2: q = [(ys[i], zs[j]), (ys[i + 1], zs[j]), (ys[i + 1], zs[j + 1]), (ys[i], zs[j + 1])]; s.add([(-depth, *p) for p in q], [[0, 1, 2, 3]], 'glass', uv=on(q))
        for i in (0, 2, 4): s.add([(-depth, ys[i], zs[0]), (-depth, ys[i + 1], zs[0]), (-depth, ys[i + 1], zs[5]), (-depth, ys[i], zs[5])], [[0, 1, 2, 3]], 'sash' if i == 2 else 'frame')
        for j in (0, 2, 4):
            for i in (1, 3): s.add([(-depth, ys[i], zs[j]), (-depth, ys[i + 1], zs[j]), (-depth, ys[i + 1], zs[j + 1]), (-depth, ys[i], zs[j + 1])], [[0, 1, 2, 3]], 'frame')
    else: s.add([(-depth, *p) for p in I], [list(range(len(I)))], fill, uv=on(I))
    if fill == 'glass' and kind[0] == 'arch':
        r = z1 - f - min(w - f, kind[1]*.8)
        for a, b, lo, hi in ((-.05, .05, z0 + f, z1 - f), (f - w, w - f, r - .04, r + .04)): s.add([(.02 - depth, a, lo), (.02 - depth, b, lo), (.02 - depth, b, hi), (.02 - depth, a, hi)], [[0, 1, 2, 3]], 'sash')
    m.join(s, (0, y, 0))
def dress(m, key, mat, y0, y1, top, ops, extra, flip, per, wear, fine):
    """Give the flat wall pieces of m their place in the wall's own patch; walls with the same key share one. flip: mirrored; per: repeats after so many metres, counted from the side of the first window."""
    ref = min(o[0] - o[1] for o in ops if o[1] == ops[0][1]) if per else y0; q = lambda y: (y1 - y if flip else y - ref); span = per or y1 - y0; ins = lambda y: not per or 0 <= y < per
    if span > 60: key = mat                                       # too long for a patch of its own: the strip that repeats
    if key not in PATCH: PATCH[key] = Patch(key, span, FOOT, top, mat, 0., [(q(o[0]), *o[1:4]) for o in ops if ins(q(o[0]))], [(*sorted((q(a), q(b))), lo, hi) for a, b, lo, hi, *_ in extra if b - a > span or ins(q((a + b)/2))], bool(per), wear, fine=fine)
    p = PATCH[key]; p.foot = FEET.get(key, -6.1)
    for i, f in enumerate(m.f):
        if m.m[i] != mat or i in m.uv or np.ptp([m.v[a][0] for a in f]) > 1e-6: continue
        y = np.array([q(m.v[a][1]) for a in f])
        if p.full: m.uv[i] = [p.uv(a, FOOT + (max(m.v[b][2], FOOT) - FOOT)/(top - FOOT)*6) for a, b in zip(y, f)]; continue
        y = y - math.floor(y.mean()/per)*per if per else y*p.w/span; m.uv[i] = [p.uv(a, m.v[b][2]) for a, b in zip(y, f)]
def stones(m, a0, a1, lo, hi, out, mat, rough):
    """Stone strip on a wall: upright ones get grooves (rough) or stay plain, lying ones show their joints."""
    s = Mesh(); box(s, 0, out, a0, a1, lo, hi, mat); up = hi - max(lo, G) > a1 - a0
    if not up or rough and a1 - a0 < 1.35:
        p = PATCH['quoin' if up else 'band']; s.uv = {i: [p.uv(s.v[a][2] + 9, s.v[a][1] - a0 + s.v[a][0]) if up else p.uv(s.v[a][1], p.z1 - np.clip(hi - s.v[a][2] + s.v[a][0], 0, p.z1)) for a in f] for i, f in enumerate(s.f)}
    m.join(s)
def face(M, d, at, a0, a1, z0, z1, mat, ops=(), extra=(), back=0., key=None, flip=False, per=0, wear=1., fine=1., rough=True, gable=None):
    """One wall looking S, N, E or W at line `at`, from a0 to a1 (u or v). ops: (middle, half width, z0, z1, frame[, kind[, fill]]); extra: stone boxes (a0, a1, z0, z1, out[, material]) on the wall; back: thickness of a parapet to close from behind; gable (middle, half width, rise): triangle on top; key, flip, per, wear, fine: see dress(); rough: grooves in the upright stones."""
    g = 1 if d in 'SE' else -1; m = Mesh(); y0, y1 = sorted((g*a0, g*a1)); w = Mesh(); wall(w, y0, y1, z0, z1, [L(near.hole, lambda y, w, a, b, *_: (y - w, y + w, a, b))(g*o[0], *o[1:]) for o in ops], mat, 1e9); w.s = [False]*len(w.f); m.join(w)
    k0 = len(near.PLACES)
    for c, w, b, t, f, *k in ops: L(near.opening, opening)(m, g*c, w, b, t, f, mat, *k)
    if gable: c, k, h = gable; m.add([(0, g*c - k, z1), (0, g*c + k, z1), (0, g*c, z1 + h)], [[0, 1, 2]], mat)
    ex = [(*sorted((g*a, g*b)), *t) for a, b, *t in extra]
    for a, b, lo, hi, out, *k in ex: L(lambda *q: near.stones(*q, y0, y1), stones)(m, a, b, lo, hi, out, k[0] if k else 'stone', rough)
    if back: zb = z1 - 1.6 if z1 > 3 else ZB; strip(m, [(0, y0, z1), (0, y1, z1)], [(-back, y0, z1), (-back, y1, z1)], 'stone'); strip(m, [(-back, y0, z1), (-back, y1, z1)], [(-back, y0, zb), (-back, y1, zb)], mat)
    if ops or key and not per: dress(m, key or (mat, d, round(at), round(a0), round(z0)), mat, y0, y1, z1 + (gable[2] if gable else 0), [(g*o[0], *o[1:]) for o in ops], ex, flip, per, wear, fine)
    m.v = [TURN[d](*p, at) for p in m.v]; M.join(m)
    for p in near.PLACES[k0:]: p[1:] = [*TURN[d](0, *p[1:], at), dict(S=-90, E=0, N=90, W=180)[d]]
def plinth(a0, a1, top, doors=(), z0=ZB, out=.05): c = [a0] + [x for u, w in sorted(doors) for x in (u - w, u + w)] + [a1]; return [(p, q, z0, top, out) for p, q in zip(c[::2], c[1::2]) if q - p > .05]
def cornice(m, pts, prof, mat='white'):
    """Moulding swept along pts (u, v, lift, du, dv), where (du, dv) is the way out; prof = [(out, z)...] from bottom to top."""
    for (o0, z0), (o1, z1) in zip(prof, prof[1:]): strip(m, [(u + o0*a, v + o0*b, z0 + h) for u, v, h, a, b in pts], [(u + o1*a, v + o1*b, z1 + h) for u, v, h, a, b in pts], mat)
def eave(m, pts, prof, mat, o, z): cornice(m, pts, prof + [(o - .13, z - .1)], mat); cornice(m, pts, [(o - .13, z - .1), (o, z - .1), (o, z)], 'tiles')      # moulding with the edge of the tiles on it
def around(u0, u1, v0, v1, gable=()): return [(u0, v1, 0, -1, 1), (u0, v0, 0, -1, -1), *gable, (u1, v0, 0, 1, -1), (u1, v1, 0, 1, 1)]
def hip(m, u0, u1, v0, v1, ze, zr, a=None, mat='tiles', cut=None):
    """Hipped roof on a rectangle, ridge along the longer side; a = how far the ridge stays back from the ends; cut (u, half width, rise): notch in the front slope for a small gable."""
    turn = v1 - v0 > u1 - u0
    if turn: u0, u1, v0, v1 = v0, v1, u0, u1
    a = (v1 - v0)/2 if a is None else a; c = (v0 + v1)/2; p = [(u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze), (u0 + a, c, zr), (u1 - a, c, zr)]; f = [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]]
    if cut: u, k, h = cut; p += [(u - k, v0, ze), (u, v0 + h*(c - v0)/(zr - ze), ze + h), (u + k, v0, ze)]; f[0] = [0, 6, 7, 8, 1, 5, 4]
    m.add([(v, u, z) for u, v, z in p] if turn else p, [q[::-1] for q in f] if turn else f, mat)
def gablet(m, u, v0, k, ze, rise, slope, mat='tiles'): t = v0 + rise/slope; m.add([(u - k, v0, ze), (u, v0, ze + rise), (u + k, v0, ze), (u, t, ze + rise)], [[0, 1, 3], [1, 2, 3]], mat)      # small roof behind a raised eave; it dies into the big slope
def ext(m, u0, u1, prof, mat, roof='tiles', ends=(True, True), sides=(True, True)):
    """House with the same section all along u: prof = [(v, z)...] of its roof from south to north."""
    a, b = [(u0, v, z) for v, z in prof], [(u1, v, z) for v, z in prof]; strip(m, b, a, roof)
    (v0, z0), (v1, z1) = prof[0], prof[-1]
    if sides[0]: m.add([(u0, v0, ZB), (u1, v0, ZB), (u1, v0, z0), (u0, v0, z0)], [[0, 1, 2, 3]], mat)
    if sides[1]: m.add([(u1, v1, ZB), (u0, v1, ZB), (u0, v1, z1), (u1, v1, z1)], [[0, 1, 2, 3]], mat)
    for on, u, s in ((ends[0], u0, 1), (ends[1], u1, -1)):
        if on: q = [(u, v, z) for v, z in prof] + [(u, v1, ZB), (u, v0, ZB)]; m.add(q, [list(range(len(q)))[::s]], mat)
def row(c, n, step): return [c + (i - (n - 1)/2)*step for i in range(n)]

# ---------- colours (linear, set beside the photos), patches of the picture, last touch ----------
COLOUR = dict(cream=(.86, .75, .36), street=(.52, .51, .36), pale=(.88, .79, .48), gold=(.64, .43, .12), ochre=(.61, .41, .19), olive=(.33, .25, .085), worn=(.54, .37, .155), stone=(.65, .595, .50), stained=(.65, .595, .50), white=(.74, .72, .67), tiles=(.215, .140, .105), sash=(.66, .67, .66), glass=(.02, .02, .02), iron=(.02, .022, .022), brick=(.50, .165, .08), cement=(.24, .215, .17), gate=(.009, .023, .019), door=(.06, .125, .068), leaf=(.10, .14, .13))
TINT = dict(old=(.78, .73, .64), dark=(.46, .52, .56), sheet=(.36, .38, .39), recess=(.80, .79, .78), frame=(.035, .065, .055)); SAME = dict(old='stone', dark='tiles', sheet='tiles', recess='worn', frame='sash')      # the same picture, darker
FEET = {'low wall': -5.6, 'west corner': -4.4, 'west side': -4.9}                      # where the wet foot of a wall lies: Rua da Junqueira falls from -4.8 in the west to -7.4 in the east (ground.json)
FOOT = -7.3; PATCHES = [{}, {}]; PATCH = PATCHES[0];                 # near version: river side and street side have a picture each
COUNT = itertools.count()
def patches():
    """Strips that run across the whole picture and repeat, and the panes; the walls add their own while they are built."""
    P = [Patch('quoin', WIDE, 0, 1.45, 'stone', kind='quoin'), Patch('band', WIDE, 0, 1.3, 'stone', kind='band'), Patch('stained', WIDE, 0, .7, 'stained', kind='stain'), Patch('tiles', WIDE, 0, 9.5, 'tiles', kind='tiles')] + [Patch(n, WIDE, FOOT, FOOT + 6, n, kind='blank', fine=q) for n, q in dict(cream=1, ochre=1, street=.4, pale=.4, olive=.4, worn=.4).items()] + [Patch(n, WIDE, 0, .1, n, kind='plain') for n in ('stone', 'white', 'sash', 'iron', 'cement')] + [Patch('brick', 8.5, -2, 20, 'brick', kind='brick', fine=.45)]
    pane = lambda n, i, w, h: Patch((n, i), w/paint.S, 0, h/paint.S, n, kind='pane'); P += [pane('glass', i, 48, 72) for i in range(16)] + [pane('bars', i, 56, 56) for i in range(8)] + [pane(n, 0, 64, 90) for n in ('gate', 'door', 'leaf')]; COLOUR.setdefault('bars', COLOUR['glass']); PATCH.update({p.key: p for p in P})
def finish(m):
    """Place in the picture for everything that has none yet; tint; one material for all."""
    tint = {}
    for i, f in enumerate(m.f):
        if m.m[i] in TINT: tint.update((a, TINT[m.m[i]]) for a in f)
        if i in m.uv: continue
        mat = SAME.get(m.m[i], m.m[i]); p = PATCH[mat]; v = np.array([m.v[a] for a in f]); n = np.zeros(3)
        for a, b in zip(v, np.roll(v, -1, 0)): n += np.cross(a - v[0], b - v[0])
        n /= max(np.linalg.norm(n), 1e-9); h = math.hypot(n[0], n[1]); t = np.array([-n[1], n[0], 0])/h if h > .03 else np.eye(3)[int(np.ptp(v[:, 1]) > np.ptp(v[:, 0]))]; u = v @ t; w = v @ np.cross(n, t)
        if mat == 'brick':                                                      # round the chimney in the yard
            a = np.arctan2(v[:, 1] - 38.9, v[:, 0] + 164.5) % math.tau; a[a < a.max() - math.pi] += math.tau; m.uv[i] = [p.uv(q*8/math.tau, z) for q, z in zip(a, v[:, 2])]; continue
        m.uv[i] = [p.uv(a, b) for a, b in zip(u, (w - w.min()) if p.kind == 'tiles' else FOOT + (np.maximum(v[:, 2], FOOT) - FOOT)/(max(v[:, 2].max(), -2) - FOOT)*6 if p.kind == 'blank' else np.full(len(f), .05) if p.kind == 'plain' else w - w.min())]
    for i, c in tint.items(): m.t[i] = c
    m.m = ['far']*len(m.f)

# ---------- parts ----------
def flank(m, U, s, vf, vb, zc, mat, outer, top):
    """Side wall of a pavilion; s = -1 west, 1 east. Outer sides have nine axes with a gate in the fifth, sides over the wings only the upper windows."""
    ax = [VP + K['s1'] + i*(VB - VP - 2*K['s1'])/8 for i in range(9)]; f = K['fw']; ops = [(v, f, *top, .2) for v in ax]; q = K['qw']
    if outer: ops += [(v, f, K['l0'], K['l1'], .2, 'rect', 'bars' if s < 0 else 'glass') if i != 4 else (v, K['do'], G - .3, K['dk'], .32, ('arch', 1.), 'gate') for i, v in enumerate(ax)]
    ex = [(vf, vb, -2.0, -1.8, .14)] + ([(vf, vf + q, ZB, zc, .06), (vb - q, vb, ZB, zc, .06)] + (plinth(vf + q, vb - q, -6.1, [(ax[4], K['do'])]) if s > 0 else []) if outer else [(vf, vf + q, ZB, zc, .06)])
    face(m, 'E' if s > 0 else 'W', U, vf, vb, ZB, zc + TOP, 'street' if outer else mat, ops, ex, key='street side' if outer else 'inner ' + mat, flip=s < 0, wear=L(1., 1.5) if outer else 1., fine=1. if outer else .5)
def pavilion_end(m, U, s):
    """End pavilion: five axes, balcony and raised eave in the middle, three roofs behind one another."""
    a, b, f, q, k, rise = U - H, U + H, K['fw'], K['qw'], K['k'], K['zg'] - K['zq']; zc = K['zq']; x = (-K['x1'], -K['x2'], K['x2'], K['x1'])
    ops = [(U + d, f, z0, z1, .2) for z0, z1 in ((K['l0'], K['l1']), (K['t0'], K['t1'])) for d in x] + [(U, K['do'], G - .3, K['dk'], .36, ('arch', 1.), 'door' if s < 0 else 'leaf'), (U, .94, -1.8, 1.75, .22)]
    face(m, 'S', VP, a, b, ZB, zc + TOP, 'cream', ops, [(a, a + q, ZB, zc, .06), (b - q, b, ZB, zc, .06), (a, b, -2.0, -1.8, .14)] + plinth(a + q, b - q, -6.1, [(U, K['do'])]), key='end', wear=.45, gable=(U, k, rise))
    for d in (-1, 1): flank(m, U + d*H, d, VP, VB, zc, 'cream', d == s, (K['T0'], K['T1']))
    face(m, 'N', VB, a, b, ZB, zc + TOP, 'ochre', [(U + d, f, K['T0'], K['T1'], .2) for d in (-5, 0, 5)], key='end back', fine=.5)
    if not FAR: return near.end_extras(m, U, s, K, VP, H, LIP, ZE, ZR, VAL, VB, around, G)
    box(m, U - 1.5, U + 1.5, VP - .72, VP, -2.05, -1.85, 'stone', 0, True)                                                 # balcony
    for p, r in (((U - 1.45, VP - .68), (U + 1.45, VP - .68)), ((U - 1.45, VP), (U - 1.45, VP - .68)), ((U + 1.45, VP - .68), (U + 1.45, VP))):
        n = max(2, round(math.dist(p, r)/L(.13, .24))); [tube(m, [(*c, -1.85), (*c, -.98)], L(.012, .016), 'iron', 3) for c in np.linspace(p, r, n + 1)]; tube(m, [(*p, -.98), (*r, -.98)], .025, 'iron', 3)
    pts = around(a, b, VP, VB, [(U - k, VP, 0, 0, -1), (U, VP, rise, 0, -1), (U + k, VP, 0, 0, -1)]); pts = pts + pts[:1]; eave(m, pts, [(0, zc + .05), (.12, zc + .12), (.12, zc + .3), (.5, zc + .75)], 'white', LIP, ZE)
    v0 = VP - LIP; roofs(m, a - LIP, b + LIP, v0, VB + LIP, ZE, (U, k, rise)); gablet(m, U, v0, k, ZE, rise, (ZR - ZE)/((VAL[0] - v0)/2))
def roofs(m, a, b, v0, v1, ze, cut=None):
    for p, q in zip((v0, *VAL), (*VAL, v1)): hip(m, a, b, p, q, ze, ZR, 6.6, cut=cut if p == v0 else None)
def pavilion_mid(m):
    """Middle pavilion: three axes between four rusticated piers, pediment, urns and weather vane to the river; the same without pediment to the yard."""
    zc, w, i, o = K['zc'], K['cw'], K['pi'], K['po']; pier = [(p, r, ZB, zc, .10) for p, r in ((-C, -C + 1), (-o, -i), (i, o), (C - 1, C))]
    for d, at, mat in (('S', VC, 'pale'), ('N', VBC, 'ochre')):
        ops = [(x, w, z0, z1, .22, 'rect', q) for x in (-K['cx'], K['cx']) for z0, z1, q in ((K['b0'], K['b1'], 'bars'), (K['a0'], K['a1'], 'glass'))] + [(0, K['cd'] + .5, G - .4, K['ck'], .5, ('arch', 1.3), 'gate'), (0, .95, -1.0, 1.65, .16, ('arch', .35))]
        face(m, d, at, -C, C, ZB, zc + TOP, mat, ops, pier + [(-C, C, -2.0, -1.8, .2), (-1.45, 1.45, -1.8, -1.0, .05)] + plinth(-C + 1, C - 1, -6.1, [(0, K['cd'] + .5), (-(i + o)/2, (o - i)/2), ((i + o)/2, (o - i)/2)]), key='mid ' + mat, wear=.45)
    for s in (-1, 1): flank(m, s*C, s, VC, VBC, zc, 'pale', False, (K['a0'], K['a1']))
    if not FAR: return near.mid_extras(m, K, VC, VBC, C, LIP, ZEC, ZR, VAL, around, G)
    pts = around(-C, C, VC, VBC); eave(m, pts + pts[:1], [(0, zc - .25), (.12, zc - .1), (.12, zc + .25), (.5, zc + .65)], 'stone', LIP, ZEC); e = LIP; v0 = VC - e; roofs(m, -C - e, C + e, v0, VBC + e, ZEC)
    k, zt = 5.35, 6.3; r = zt - ZEC; gablet(m, 0, v0, k, ZEC, r, (ZR - ZEC)/((VAL[0] - v0)/2)); m.add([(-k, VC - .06, ZEC), (k, VC - .06, ZEC), (0, VC - .06, zt - .1)], [[0, 1, 2]], 'stone')
    box(m, -k, k, v0 - .08, v0 + .25, ZEC - .36, ZEC + .01, 'stained', 0, True); n = math.hypot(k, r); t = .5*n/k                                                                                                 # raking cornice
    for s, (o, a, b) in itertools.product((-1, 1), ((-.08, 0, .62), (.17, .62, 1.05), (.42, 1.05, 1.45))): q = [(s*(k - a*t*k/r), ZEC), (0, zt - a*t), (0, zt - b*t), (s*(k - b*t*k/r), ZEC)]; m.add([(u, v0 + o, z) for u, z in q] + [(u, VC - .06, z) for u, z in q], ([[0, 1, 2, 3], [3, 2, 6, 7], [1, 0, 4, 5]] if s > 0 else [[3, 2, 1, 0], [7, 6, 2, 3], [5, 4, 0, 1]]), 'stained' if a < 1 else 'stone')
    for s in (-1, 1): box(m, s*(C - .6) - .42, s*(C - .6) + .42, VC - .15, VC + .69, ZEC, 3.6, 'stone', 0, True); lathe(m, [(.18, 0), (.12, .15), (.27, .5), (.44, .82), (.42, .92), (.16, 1.), (.17, 1.12), (.07, 1.25), (.0, 1.42)], (s*(C - .6), VC + .27, 3.6), 'stone', L(16, 7))      # urns
    lathe(m, [(.5, 0), (.28, .35), (.26, .55), (0, .6)], (0, VC - .1, zt - .25), 'stone', 4); tube(m, [(0, VC - .1, zt + .3), (0, VC - .1, 9.)], .04, 'iron', 3); box(m, -.3, .3, VC - .12, VC - .08, 8.3, 8.8, 'iron', 0, True)            # weather vane
    tube(m, [(0, VC - .1, -1.9), (.1, VC - 1.5, 6.4)], .06, 'white', L(8, 4))                                                           # flagpole
def wings(m):
    """River wings and the pair behind them: one low storey under a long hipped roof; 35 windows and a gate each to the river."""
    for s in (-1, 1):
        a, b = sorted((s*(D - H), s*C)); far, gate = s*(D - H - K['aw']), s*(C + K['wa'] - P); ops = [(far - s*i*P, K['ww'], K['w0'], K['w1'], .22, 'rect', 'bars') for i in range(35)] + [(gate, K['wo'], G - .3, K['wk'], .34, ('arch', .9), 'gate')]
        assert abs(far - s*35*P - gate) < .01, (far, gate)                                    # windows and gate stand in one even row
        for j, (v0, v1) in enumerate(WR):
            face(m, 'S', v0, a, b, ZB, ZW + .1, 'cream', ops if not j else (), plinth(a, b, -6.15, [(gate, K['wo'])]) if not j else (), key='wing', per=PER*P, wear=.65); face(m, 'N', v1, a, b, ZB, ZW + .1, 'cream' if not j else 'ochre', [(gate, K['wo'], G - .3, K['wk'], .34, ('arch', .9), 'gate')] if j else ())
            for v, d in ((v0, -1), (v1, 1)): c = [(a, v, 0, 0, d), (b, v, 0, 0, d)][::-d]; eave(m, c, [(0, ZW - .15)], 'stone', .42, ZW)
            hip(m, a, b, v0 - .42, v1 + .42, ZW, ZWR, K['rw'])
def wing_part(m, s, i):
    """Near version of one of the four pieces of a river wing, counted from the end pavilion: nine windows (the last one eight and the gate), eave and river slope of the roof."""
    far, gate = s*(D - H - K['aw']), s*(C + K['wa'] - P); a, b = sorted((s*(D - H) if not i else far - s*(PER*i - .5)*P, s*C if i == 3 else far - s*(PER*i + PER - .5)*P)); last = i == 3
    ops = [(far - s*j*P, K['ww'], K['w0'], K['w1'], .22, 'rect', 'bars') for j in range(PER*i, min(35, PER*i + PER))] + ([(gate, K['wo'], G - .3, K['wk'], .34, ('arch', .9), 'gate')] if last else [])
    v0, v1 = WR[0]; face(m, 'S', v0, a, b, ZB, -1.95, 'cream', ops, plinth(a, b, -6.15, [(gate, K['wo'] + .05)] if last else ()), key='wing', per=PER*P, wear=.65); near.sweep(m, [(a, v0, 0, 0, -1), (b, v0, 0, 0, -1)], near.EAVE, length=1.5)
    near.wing_roof(m, a, b, v0 - .42, v1 + .42, ZW, ZWR, K['rw'], (-1 if s < 0 else 1) if not i else (1 if s < 0 else -1) if last else 0)
def street_house(m):
    """House along Rua da Junqueira (naval institute): eight single axes, a three storey middle with a stone front and columns, eight single axes."""
    n, hw = 8, (NM0 - NE0)/8; zs = (-.9, -.35, 4.65, 5.25, 6.65); step3 = 8.95; single = [NE1 - (i + .5)*(NE1 - NM1)/n for i in range(n)] + [NM1 - 3.1, NM0 + 3.1] + [NE0 + (i + .5)*hw for i in range(n)]
    lines = [NE1 - i*(NE1 - NM1)/n for i in range(1, n + 1)] + [NM1 - 6.3, NM0 + 6.3] + [NE0 + i*hw for i in range(1, n + 1)]; tri = [NC + s*(17.05 + d) for s in (-1, 1) for d in (-2.85, 0, 2.85)]; S = 10.9
    ov = lambda us: [(u, .82, -4.95, -2.25, .27, 'oval') for u in us]; up = lambda us: [(u, 1.05, .6, 3.75, .28) for u in us]
    for a, b, us in ((NE0, NM0, single[10:]), (NM1, NE1, single[:8])): face(m, 'N', VN, a, b, ZB, zs[4], 'ochre', ov(us) + up(us), belts(a, b, zs) + [(u - .4, u + .4, ZB, zs[4], .08) for u in lines if a + 1 < u < b - 1] + [(a, a + .9, ZB, zs[4], .1), (b - .9, b, ZB, zs[4], .1)] + plinth(a, b, -6.1), .45, key='two storeys', rough=False, wear=.6)
    lune = [(u, 1.05 if u in single else .85, 6.05, 7.3, .25, ('arch', 1.0)) for u in single[8:10] + tri + [NC - 7.15, NC + 7.15]]
    for s in (-1, 1):
        a, b = sorted((NC + s*S, NM1 if s > 0 else NM0)); t = tri[3:] if s > 0 else tri[:3]; us = [single[8] if s > 0 else single[9]]
        face(m, 'N', VN, a, b, ZB, step3, 'ochre', ov(us) + up(us) + [(u, .95, -4.9, -2., .25) for u in t] + [(u, .95, .1, 3.8, .25) for u in t] + [o for o in lune if a < o[0] < b], belts(a, b, zs) + [(a, b, 8.15, 8.5, .22)] + [(u - .4, u + .4, ZB, step3, .08) for u in (NM1 - 6.3 if s > 0 else NM0 + 6.3, NM1 - .4 if s > 0 else NM0 + .4)] + plinth(a, b, -6.1), .45, key='three storeys', flip=s < 0, rough=False, wear=.6)
        face(m, 'E' if s > 0 else 'W', b if s > 0 else a, VN - .45, VN, zs[3], step3, 'ochre')
    a, b = NC - S, NC + S; g = 4.45; face(m, 'N', VN, a, b, ZB, zs[3], 'stone', [(NC + s*7.15, w, z0, z1, .2, *k) for s in (-1, 1) for w, z0, z1, *k in ((1.05, -4.7, -2.), (1.05, .25, 3.2, ('arch', .4)))] + [(NC, 1.15, -7., -2.9, .2, ('arch', .95), 'gate'), (NC, 1., -.3, 3.2, .15)], belts(a, b, zs), rough=False, wear=.3)
    for s in (-1, 1): p, q = sorted((NC + s*S, NC + s*g)); face(m, 'N', VN, p, q, zs[3], step3, 'ochre', [o for o in lune if p < o[0] < q], [(p, q, 8.15, 8.5, .22)], .45)
    vf = VN + .55; face(m, 'N', vf, NC - g, NC + g, zs[3], 9.4, 'stone', [(NC, .95, 5.5, 8., .15)], wear=.3); box(m, NC - g, NC + g, VN, vf, zs[2], zs[3], 'stone', 0, True)
    m.add([(NC + g, vf, 9.4), (NC - g, vf, 9.4), (NC, vf, 11.7)], [[0, 1, 2]], 'ochre'); [face(m, d, NC + s*g, 57., vf, 5., 9.4, 'ochre') for d, s in (('E', 1), ('W', -1))]
    for s in (-1, 1): q = [(NC + s*(g + .3), vf + .35, 10.0), (NC, vf + .35, 12.12), (NC, 57., 11.8), (NC + s*(g + .3), 57., 9.6), (NC + s*(g + .3), vf + .35, 9.35), (NC, vf + .35, 11.6), (NC, vf, 11.6), (NC + s*(g + .3), vf, 9.35)]; m.add(q[:4], [[0, 3, 2, 1][::-s]], 'tiles'); m.add(q, [[0, 1, 5, 4][::-s], [4, 5, 6, 7][::-s]], 'stone')
    m.add([(NC + g, 57., 5.), (NC - g, 57., 5.), (NC - g, 57., 9.3), (NC, 57., 11.7), (NC + g, 57., 9.3)], [[4, 3, 2, 1, 0]], 'ochre')
    vc = K['sf'] + .2
    for x in (-K['so'], -K['si'], K['si'], K['so']): box(m, NC + x - .5, NC + x + .5, vc - .5, vc + .5, ZB, -6., 'stone', 0, True); lathe(m, [(.40, -6.), (.34, -2.2), (.5, -1.85), (.5, -1.6)], (NC + x, vc, 0), 'stone', L(20, 7)); lathe(m, [(.27, -.3), (.23, 4.2), (.34, 4.4), (.34, 4.65)], (NC + x, VN + .3, 0), 'stone', L(16, 6))
    box(m, NC - 4.4, NC + 4.4, VN, vc + .7, -1.6, -1.05, 'stone', 0, True); box(m, NC - 4.3, NC + 4.3, vc + .4, vc + .6, -1.05, -.2, 'stone', 0, True); [box(m, NC + s*4.2 - .1, NC + s*4.2 + .1, VN, vc + .4, -1.05, -.2, 'stone', 0, True) for s in (-1, 1)]
    back = 52.4; p2 = [(back, 3.), (60., 6.6), (VN - .45, 5.2)]; ext(m, NE0 + 8.2, NM0, p2, 'ochre', ends=(False, False), sides=(True, False)); ext(m, NM1, NE1 - .3, p2, 'ochre', ends=(False, False), sides=(True, False)); ext(m, NM0, NM1, [(back, 3.), (57., 8.8), (VN - .45, 8.8)], 'ochre', sides=(True, False)); [cornice(m, [(u, 57., 8.8, d, 0), (u, VN, 8.8, d, 0)][::d], [(0, -.14), (.08, -.05), (.08, .15), (-.3, .16)], 'stone') for u, d in ((NM0, -1), (NM1, 1))]
    face(m, 'E', NE1, 55.6, VN, ZB, zs[4], 'ochre', (), [(VN - .9, VN, ZB, zs[4], .1), (55.6, 56.3, ZB, zs[4], .1), (55.6, VN, *zs[2:4], .25), (55.6, VN, *zs[:2], .1)], .4, rough=False); v_, z_ = zip(*street.SWEEP); n_ = len(v_); m.add([(NE1, q, ZB) for q in v_] + [(NE1, q, r) for q, r in street.SWEEP], [[i, i + 1, n_ + i + 1, n_ + i] for i in range(n_ - 1)], 'ochre'); cornice(m, [(NE1, q, r, 1, 0) for q, r in street.SWEEP], [(0, -.14), (.09, -.05), (.09, .04), (-.3, .06)], 'stone')
    va = WR[1][1]; ups = row((va + VN)/2, 7, 3.6); face(m, 'W', NE0, va, VN, ZB, zs[4], 'gold', [(v, .95, .6, 3.5, .25) for v in ups] + [(v, .5, -4.6, -2., .15) for v in (ups[0], ups[-1], ups[-2])], [(va, VN, *zs[2:4], .25), (va, VN, *zs[:2], .1), (VN - .9, VN, ZB, zs[4], .1)] + plinth(va, VN, -6.1), .45, rough=False)
    e = NE0 + 8.2; face(m, 'E', e, va, VN - .45, ZB, zs[4], 'ochre', (), (), .45); m.add([(NE0 + .4, va, 6.2), (e - .4, va, 6.2), (e - .4, VN - .4, 6.2), (NE0 + .4, VN - .4, 6.2)], [[0, 1, 2, 3]], 'sheet'); face(m, 'S', va, NE0, e, -1., zs[4], 'ochre', (), (), .45)
    ext(m, e, 33.5, [(va, 4.6), (41., 5.4), (45., 4.4)], 'ochre', ends=(False, True)); ext(m, 33.5, NM0, [(va, -2.), (45.2, -2.5)], 'ochre', 'sheet', ends=(False, True)); ext(m, NC - 7.5, NC + 7.5, [(45., 3.2), (48.7, 4.), (back, 3.1)], 'ochre')
    ext(m, NM1 - 1, 163.5, [(va, -1.7), (41.2, .9), (45., -2.)], 'ochre'); ext(m, 163.5, NE1, [(va, 4.8), (40.5, 6.5), (44.5, 4.7)], 'ochre'); ext(m, 165.5, NE1, [(44.5, -1.6), (back, -1.6)], 'ochre', 'sheet')
def belts(a, b, z): return [(a, b, *z[:2], .1), (a, b, *z[2:4], .25)]
def corner_houses(m):
    """One storey houses at the two street corners, the gates beside them, the big ventilation chimney of the western one."""
    e, v0, z = 200.2, VB, -1.9; a = NE1 + 5.6; N = [a + (i + .5)*(e - a)/4 for i in range(4)]; w = lambda u: (u, .85, -5.6, -2.6, .22)
    face(m, 'N', VN, a, e, ZB, z, 'olive', [w(u) for u in N], [(u - .45, u + .45, ZB, z, .08) for u in [a + i*(e - a)/4 for i in range(1, 4)]] + [(a, a + .9, ZB, z, .08), (e - .9, e, ZB, z, .08)] + plinth(a, e, -6.4))
    f = (VN - v0)/7; E = [v0 + (i + .55)*f for i in (0, 1, 2, 3.5, 4.5)]; face(m, 'E', e, v0, VN, ZB, z, 'olive', [w(v) for v in E] + [(VN - 2.6, .9, G - .6, -2.6, .22, 'rect', 'door')], [(v - .45, v + .45, ZB, z, .08) for v in (v0 + .45, v0 + 3.4*f, VN - .45)] + plinth(v0, VN, -6.3, [(VN - 2.6, .9)]))
    hip(m, a - .1, e + .4, 51., VN + .4, z, 2.2); hip(m, 186.5, e + .4, v0, VN + .4, z, 1.9); face(m, 'S', 51.2, a, 187., ZB, z, 'olive'); face(m, 'W', 186.9, v0, 51.2, ZB, z, 'olive'); face(m, 'W', a, 51.2, VN, ZB, z, 'olive'); cornice(m, [(e, v0, 0, 1, 0), (e, VN, 0, 1, 1), (a, VN, 0, 0, 1)][::1], [(0, z - .35), (.15, z - .2), (.4, z)], 'stone')
    x = NE1 + 2.8; face(m, 'N', VN - .1, NE1, a, ZB, -1.2, 'stone', [(x, 1.75, G - .8, -2.3, .3, ('arch', .7), 'gate')], (), .5)
    W, b, z = K['wW'], K['wg'] - 4.6, -1.05; f = (b - W)/4; N = [W + (i + .5)*f for i in range(4)]                        # west
    face(m, 'N', VN, W, b, ZB, z, 'worn', [(u, .95, -4.3, -1.75, .25, 'rect', 'bars') for u in N], [(W + i*f - .4, W + i*f + .4, ZB, z, .1) for i in range(1, 4)] + [(W, W + .9, ZB, z, .1), (b - .8, b, ZB, z, .1)], key='west corner')
    face(m, 'W', W, VB, VN, ZB, z, 'cream', [(VB + 9., .85, G, -2., .22, ('arch', .6), 'gate')], [(VN - 1., VN, ZB, z, .1)]); face(m, 'E', b, VB, VN, ZB, z, 'ochre'); cornice(m, [(b, VN, 0, 0, 1), (W, VN, 0, -1, 1), (W, VB, 0, -1, 0)], [(0, z - .3), (.15, z - .15), (.4, z)], 'stone')
    hip(m, W - .4, b + .3, 39.6, VN + .4, z, 2.8, 11., 'dark'); m.add([(W, VB, z - .1), (b, VB, z - .1), (b, 39.6, z - .1), (W, 39.6, z - .1)], [[0, 1, 2, 3]], 'sheet')
    c = (-188., K['kv'], 0); k = Mesh(); lathe(k, [(3.1, 1.2), (1.9, 8.15), (1.42, 8.16), (1.40, 10.25)], c, 'cement', 8); lathe(k, [(1.58, 10.25), (1.58, 10.5), (0, 10.52)], c, 'cement', 8); k.s = [False]*len(k.f); m.join(k)
    lathe(m, [(1.0, ZB), (.9, 4.4), (.74, 18.2), (.95, 18.5), (.95, 19.), (.8, 19.3), (0, 19.3)], (-164.5, 38.9, 0), 'brick', L(24, 10))
def yard_west(m):
    """Low street wall with blind round windows and the flat sheds behind it."""
    a, b = K['wg'], -14.5; z = -1.9; n = 25; p = (b - a)/n; x = a - 2.3
    face(m, 'N', VN, a, b, ZB, z, 'worn', [(a + (i + .5)*p, .975, -5.38, -3.74, .28, 'oval', 'recess', .27) for i in range(n)], [(a + i*p - .35, a + i*p + .35, ZB, z - .3, .08, 'old') for i in range(1, n)] + [(a, b, z - .3, z, .2, 'dark')], key='low wall', per=8*p, wear=1.6, back=.3)
    face(m, 'N', VN + .02, K['wg'] - 4.6, a, ZB, -1.2, 'stone', [(x, 1.6, G + .2, -1.85, .3, ('arch', .8), 'gate')], (), .5)
    va = WR[1][1]; r = [(va, -1.9)]                                                    # saw-tooth sheds
    for v in np.arange(41., 64., 5.7): r += [(v, -1.95), (v + 1.2, -1.2)]
    ext(m, -166., -96., r + [(VN, -1.9)], 'ochre', 'sheet', sides=(False, False)); ext(m, -96., b - .02, [q for q in r if q[0] < 50] + [(51.5, -2.2)], 'ochre', 'sheet', ends=(False, True), sides=(False, True)); ext(m, -96., b - .02, [(55.5, -4.6), (62.5, -1.6), (VN, -1.95)], 'ochre', ends=(False, True), sides=(True, False))
    face(m, 'E', b, va, VN, ZB, z + .4, 'ochre', [(va + 2.6, 1.45, G - .3, -2.2, .32, ('arch', .9), 'gate'), (va + 12., .95, -5., -3.1, .25, 'oval'), (va + 20., 2.4, G - .3, -2.6, .3, 'rect', 'gate')], plinth(va, VN, -6.1, [(va + 2.6, 1.45), (va + 20., 2.4)]), .4)
    ext(m, -173.5, -143.5, [(38.2, -.9), (43.7, 2.1), (49.8, -.9)], 'ochre', 'dark')

# ---------- assembly ----------
def street_parts():
    """Sections of the street side: (name, function); drawn by street.py, sizes here."""
    a, p, va = K['wg'], (-14.5 - K['wg'])/25, WR[1][1]; PICK = street.PICK
    def shed(m):                                                                          # end of the sheds towards the garden
        U, z = -14.5, -1.5; door = [(va + 2.6, K['wo']), (va + 20., 2.5)]; face(m, 'E', U, va, VN, ZB, z, 'ochre', [(door[0][0], K['wo'], G - .3, K['wk'], .34, ('arch', .9), 'gate'), (va + 12., .9, -5., -3.1, .2, 'rect', 'y_ring'), (door[1][0], 2.5, -7., -2.8, .2, 'rect', 'y_door')], key='sheds', wear=.5, fine=.65)
        def fn(q): c = [0] + [v - va + s*w for v, w in door for s in (-1, 1)] + [VN - va]; [near.slabs(q, x, y, -7.5, -6.2, .05) for x, y in zip(c[::2], c[1::2])]; near.run(q, 0, VN - va, street.up(street.CAP, z), 'dirty', length=1.5)
        street.side('E', m, fn, U, va)
    def corner_e(m):
        b, e, z = 178.3, 200.2, -1.9; q = (e - b)/4; street.corner_wall(m, face, 'N', VN, b, e, z, 'olive', [(b + (i + .5)*q, .98, -6.35, -2.5, .2, 'rect', PICK('c_east', 3)) for i in range(4)], [b + .44, b + q, b + 2*q, b + 3*q, e - .44], 'east corner', -6.4, wear=.5, turn=(1, 0))
        f = (VN - VB)/7; street.corner_wall(m, face, 'E', e, VB, VN, z, 'olive', [(VB + (i + .55)*f, .98, -6.35, -2.5, .2, 'rect', PICK('c_east', 3)) for i in (0, 1, 2, 3.5, 4.5)] + [(VN - 2.6, .92, -7.3, -2.5, .2, 'rect', 'c_door')], [VB + .44, VB + 3.3*f, VN - .44], 'east side', -6.4, wear=.5, turn=(0, 1))
        near.hipped(m, b - .1, e + .4, 51., VN + .4, z, 2.2, 7.17, 'NWE'); street.quarter(m, lambda s: near.hipped(s, VB, VN + .4, -e - .4, -186.5, z, 1.9, 7.05, 'SEW')); street.gate_wall(m, face, VN, NE1, b, 175.7, 1.35, -2.84, .46, -1.75, -7.05, False)
    def corner_w(m):
        W, b, z = K['wW'], a - 4.6, -1.05; f = (b - W)/4; street.corner_wall(m, face, 'N', VN, W, b, z, 'worn', [(W + (i + .5)*f, .95, -4.4, -1.75, .2, 'rect', 'c_west') for i in range(4)], [W + .44, W + f, W + 2*f, W + 3*f, b - .44], 'west corner', old=True, turn=(0, 1))
        street.corner_wall(m, face, 'W', W, VB, VN, z, 'cream', [(VB + 9., .9, -6.4, -2.1, .2, 'rect', 'c_gate')], [VN - .44], 'west side', old=True, turn=(1, 0)); street.older(m, lambda: (near.hipped(m, W - .4, b + .3, 39.6, VN + .4, z, 2.8, 11., 'NWE'), near.slope(m, (W - .4, VB, z), (1, 0, 0), (0, .999, .04), round((b - W)/near.PITCH), lambda i: 3.4, eave=False)), .55, .86)
        street.gate_wall(m, face, VN, b, a, a - 2.3, 1.25, -2.95, .80, -1.2, -5.35, True); street.chimney(m, -188., K['kv']); street.vent(m, K['wW'] + 1.6, K['kv'] - 8.5)
    low = lambda i0, i1: lambda m: street.low_wall(m, face, VN, a, p, i0, i1, not i0, i1 == 25)
    return [('naval_w', lambda m: street.naval(m, face, VN, -1, NC, NC - NE0, 29., -6.65)), ('naval_m', lambda m: street.naval_middle(m, VN, NC)), ('naval_e', lambda m: street.naval(m, face, VN, 1, NC, NE1 - NC, 29., -6.95)), ('naval_end', lambda m: (street.naval_east(m, face, NE1, VN), street.sweep_down(m, face, NE1, PATCH))), ('chimney', lambda m: street.brick(m, -164.5, 38.9)),
            ('garden_e', lambda m: street.garden_west(m, face, NE0, va, VN)), ('garden_w', shed), ('corner_e', corner_e), ('corner_w', corner_w), *((f'low{i}', low(c, d)) for i, (c, d) in enumerate(((0, 6), (6, 12), (12, 18), (18, 25))))]
def near_shapes():
    """Near version: every section in its own Mesh and the places of the shared shapes in it: {section: (mesh, [(shape, u, v, z, turn)...])}."""
    global COUNT, PATCH
    COUNT = itertools.count(); paint.N, paint.S = 4096, 84.; near.R.seed(1779); near.SHAPES.clear(); near.library(K, G); street.library(); out = {}; river = [('west', lambda m: pavilion_end(m, -D, -1)), ('east', lambda m: pavilion_end(m, D, 1)), ('middle', pavilion_mid)] + [(f'wing_{"we"[s > 0]}{i}', lambda m, s=s, i=i: wing_part(m, s, i)) for s in (-1, 1) for i in range(4)]
    for k, todo in enumerate((river, street_parts())):
        PATCH = PATCHES[k]
        for name, f in todo:
            near.PLACES.clear(); m = Mesh(); f(m); g = PATCH.get('naval over the stone')
            for i, q in enumerate(m.f):
                if m.m[i] == 'gable': m.uv[i] = [g.uv((m.v[a][0] - NC + 4.5)/9*g.w, m.v[a][2] - 9) for a in q]; m.m[i] = 'ochre'      # yellow field with the arms: a clean piece of the wall below
            m.m = [('wall', 'wall2')[k] if q in ('cream', 'street', 'pale', 'ochre', 'olive', 'worn', 'gold') else q for q in m.m]; out[name] = (m, [tuple(p) for p in near.PLACES])
            assert not [i for i in range(len(m.f)) if i not in m.uv and m.m[i] != 'paint'], (name, {m.m[i] for i in range(len(m.f)) if i not in m.uv})
    p, w = PATCHES[1]['low wall'], (-14.5 - K['wg'])/25; edge = lambda i: .9 + (i + .5)*w; p.patched = [(edge(i) + x0, edge(i + 1) - x1, -9, z, k) for i, x0, x1, z, k in ((i, x0, x1, z, tuple(1 - (1 - c)*.35 for c in k)) for i, x0, x1, z, k in ((0, .4, .9, -4.25, (.80, .76, .60)), (0, 2.6, .4, -3.55, (.86, .83, .68)), (1, .4, .4, -4.05, (.76, .72, .56)), (3, .4, 1.8, -4.45, (.86, .84, .72)), (3, 2.4, .4, -3.75, (.78, .75, .62)), (4, .4, .4, -3.55, (1.08, 1.05, .98)), (5, .4, .4, -4.3, (.79, .74, .57)), (6, 1.2, .4, -4.7, (.84, .80, .66))))] + [(edge(2) + 1., edge(2) + 2.5, -5., -4.35, (1.25, 1.4, 1.9)), (edge(4) + .8, edge(4) + 2.9, -4.7, -4.1, (.93, .92, .89))]
    PATCH = PATCHES[0]; return out
def shapes():
    """All parts in one Mesh, and the triangles of each."""
    global COUNT
    COUNT = itertools.count(); m = Mesh(); count = {}
    for f, *a in ((pavilion_end, -D, -1), (pavilion_end, D, 1), (pavilion_mid,), (wings,), (street_house,), (corner_houses,), (yard_west,)): k = len(m.f); f(m, *a); count[f.__name__] = count.get(f.__name__, 0) + sum(len(q) - 2 for q in m.f[k:])
    return m, count
def near_main():
    """part.blend and part.glb: one empty per section, below it its walls, the rest, and linked copies of the shared shapes."""
    tex = HERE/'tex'; mat = lambda n, **k: mats._material('cordoaria_' + n, tex=tex, **k); M = {n: mat(n, img=n, rough=q, tint=True) for n, q in dict(stone=.82, clay=.88, gates=.55, rooms=.9).items()}
    M['paint'] = mat('paint', rough=.42, tint=True); M['glass'] = mat('glass', col=(.05, .07, .08), rough=.03, ior=1.9, alpha=.26)
    for name, img in (('wall', 'walls'), ('wall2', 'walls2')):
        w = M[name] = mat(name, img=img, rough=.92, tint=True); n, l = w.node_tree.nodes, w.node_tree.links; t, uv, k = (n.new('ShaderNode' + x) for x in ('TexImage', 'UVMap', 'NormalMap')); t.image = bpy.data.images.load(str(tex/'plaster_n.webp'), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; uv.uv_map = k.uv_map = 'fine'; l.new(uv.outputs[0], t.inputs[0]); l.new(t.outputs[0], k.inputs['Color']); l.new(k.outputs[0], n['Principled BSDF'].inputs['Normal'])
    for x in M.values(): x.use_backface_culling = True
    near_shapes(); [paint.pack(p.values()) for p in PATCHES]; parts = near_shapes(); zero = lambda _: lambda c, nrm: np.zeros((len(c), 2)); coll = bpy.data.collections.new('cordoaria'); bpy.context.scene.collection.children.link(coll); base = {}; total = 0; tris = lambda me: (me.calc_loop_triangles(), len(me.loop_triangles))[1]
    def fine(ob):
        me = ob.data; c = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co', c); v = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', v); c = c.reshape(-1, 3)[v]; nr = np.zeros(len(me.polygons)*3); me.polygons.foreach_get('normal', nr); side = np.repeat(np.abs(nr.reshape(-1, 3)[:, 0]) > .7, [p.loop_total for p in me.polygons])
        me.uv_layers.new(name='fine').data.foreach_set('uv', (np.c_[np.where(side, c[:, 1], c[:, 0]), c[:, 2]]/2).ravel()); me.uv_layers.active = me.uv_layers['UVMap']
    for name, (m, places) in parts.items():
        top = bpy.data.objects.new(name, None); coll.objects.link(top); drawn = 0
        for k, q in m.split(lambda x, c: 'wall' if x[:4] == 'wall' else 'rest').items():
            ob = build(q, f'{name}_{k}', coll, M, zero, lightmap=False); k == 'wall' and fine(ob); ob.data.transform(PLACE); ob.parent = top; drawn += tris(ob.data)
        for i, (s, u, v, z, turn) in enumerate(places):
            if s not in base: o = build(near.SHAPES[s], s, coll, M, zero, lightmap=False); base[s] = o.data; bpy.data.objects.remove(o)
            ob = bpy.data.objects.new(f'{name}_{s}_{i}', base[s]); coll.objects.link(ob); ob.parent = top; ob.matrix_world = PLACE @ Matrix.Translation((u, v, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); drawn += tris(base[s])
        print('SECTION', name, drawn); total += drawn
    print('TRIS drawn', total); blend = str(HERE/'part.blend'); bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    bpy.ops.export_scene.gltf(filepath=str(HERE/'part.glb'), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False, export_vertex_color='ACTIVE'); print('GLB', round((HERE/'part.glb').stat().st_size/1e6, 2), 'MB')
def cut(m):
    """Cut the river side of the wings and the low street wall where the sections of the near version meet, so that near.js can leave out whole sections."""
    for u, v0, v1 in sorted({(q, *v) for k, (a, b, *v) in json.loads((HERE/'sections.json').read_text()).items() if k[:3] in ('win', 'low') for q in (a, b)}):
        for i in range(len(m.f)):
            f, w = m.f[i], m.uv[i]; x = [m.v[a][0] - u for a in f]
            if min(x) > -.01 or max(x) < .01 or not v0 < np.mean([m.v[a][1] for a in f]) < v1 or v1 < 9 and (abs(u) > 177 or abs(u) < 10): continue
            two = ([], [])
            for k in range(len(f)):
                j = (k + 1) % len(f); [two[s].append((f[k], w[k])) for s in (0, 1) if (x[k] <= 0, x[k] >= 0)[s]]
                if x[k]*x[j] < 0: t = x[k]/(x[k] - x[j]); mix = lambda a, b: tuple(np.array(a)*(1 - t) + np.array(b)*t); m.v.append(mix(m.v[f[k]], m.v[f[j]])); m.t.append(mix(m.t[f[k]], m.t[f[j]])); [q.append((len(m.v) - 1, mix(w[k], w[j]))) for q in two]
            (m.f[i], m.uv[i]), new = ([list(q) for q in zip(*two[0])], [list(q) for q in zip(*two[1])]); m.uv[len(m.f)] = new[1]; m.f.append(new[0]); m.m.append(m.m[i]); m.s.append(m.s[i])
def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    if not FAR: return near_main()
    patches(); shapes(); paint.pack(PATCH.values()); paint.picture(PATCH.values(), COLOUR); m, count = shapes(); finish(m); cut(m)      # first round: which walls there are; second: with their place in the picture
    coll = bpy.data.collections.new('cordoaria'); bpy.context.scene.collection.children.link(coll); far = mats._material('cordoaria_far', rough=.9, tint=True, img='far', tex=HERE/'tex'); far.use_backface_culling = True; far.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.      # flat roofs and panes seen along them turned pale
    ob = build(m, 'cordoaria_far', coll, {'far': far}, lambda n: lambda co, nrm: co[:, :2], lightmap=False); ob.data.transform(PLACE); ob.data.calc_loop_triangles(); n = len(ob.data.loop_triangles); print('TRIS', n, count); assert n <= 30000, n
    blend = str(HERE/f'{NAME}.blend'); bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    bpy.ops.export_scene.gltf(filepath=str(HERE/f'{NAME}.glb'), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); print('GLB', round((HERE/f'{NAME}.glb').stat().st_size/1e6, 2), 'MB')
if __name__ == '__main__': main()
