# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Elevador de Santa Justa. Tower frame while building: u away from Carmo (about east), v about north, z project height; measures from measure.py (NOTES.md).
blender -b --factory-startup -P parts/lift/build.py            near version: part.blend, part.glb
blender -b --factory-startup -P parts/lift/build.py -- --far   far version: far.blend, far.glb (same shapes, coarser, plain colours)"""
import math, pathlib, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE/'tex'; sys.path.insert(0, str(HERE.parent/'buildings'))
from mesh import Mesh, box, strip, tube, lathe, ball, build
sys.path.insert(0, str(HERE)); from iron import CAST, bend, solid, curl, STRAPS, ON, RING, DISCS, LEAVES, KNOBS, ENDS, leaf
FAR = '--far' in sys.argv; NAME = 'far' if FAR else 'part'; L = lambda near, far: far if FAR else near
PLACE = Matrix.Translation((-58.4, -177.5, 0)) @ Matrix.Rotation(math.radians(-1.7), 4, 'Z')
# measures
HU, HV, PO, MI, MO = 4.3, 2.05, .55, .35, .95                    # shaft half sizes, post width, middle post from-to
F = [(None, 3.79), (7.61, 8.42), (12.26, 13.11), (16.90, 17.71), (21.47, 22.27), (26.01, 26.82), (30.64, None)]      # belts, bottom and top
CAP = [5.78, 10.76, 15.32, 19.91, 24.44, 29.15]                  # height of the capitals
SU, SV, EU, EV, ZS, ZH, ZE = 7.44, 4.07, 7.61, 4.26, 31.26, 32.51, 34.32            # big platform: rail, eave, floor, hand rail, eave height
SOF, BTOP = 31.03, 31.20                                                      # underside of the big platform
D1 = dict(w=5.80, e=5.80, v=3.39, z=35.82, top=36.97); D2 = dict(w=5.78, e=5.67, v=3.38, z=40.27, top=41.49)        # decks above
WV, WE = 1.63, -27.9                                             # walkway half width and west end
WB = [(-7.44, 30.87), (-10.6, 30.53), (-12.7, 30.20), (-16.75, 29.75), (-18.4, 29.98), (-22.2, 30.25), (-27.9, 30.40)]                   # lower edge of its girders
WP = [-8.51, -10.4, -12.42, -14.39, -16.33, -18.28, -20.25, -22.2, -24.15, -26.12]                                    # its posts
rects = np.load(HERE/'cache/plates.npz'); rows = np.load(HERE/'cache/lace.npz')

# ---------- helpers ----------
def bx(m, u0, u1, v0, v1, z0, z1, mat='iron', b=0.): return box(m, min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1), z0, z1, mat, b, True)
def turned(src, u, v, a, z=0.):
    """A Mesh in the kit's facade frame (o out, y right, z up) stood at (u, v) looking towards angle a."""
    c, s = round(math.cos(a), 9), round(math.sin(a), 9); d = Mesh(); d.join(src); d.v = [(u + c*o - s*y, v + s*o + c*y, z + h) for o, y, h in d.v]; return d
def post(m, u, v, z0, z1, wu=PO, wv=PO, mat='post'):
    """Riveted post: each face shows the whole width of the picture."""
    c = [(u - wu/2, v - wv/2), (u + wu/2, v - wv/2), (u + wu/2, v + wv/2), (u - wu/2, v + wv/2)]
    for i in range(4): p, q = c[i], c[(i + 1) % 4]; m.add([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [[0, 1, 2, 3]], mat, uv=[(0, z0/1.1), (1, z0/1.1), (1, z1/1.1), (0, z1/1.1)])
    m.add([(*p, z1) for p in c] + [(*p, z0) for p in c], [[0, 1, 2, 3], [7, 6, 5, 4]], 'iron')
def girder(m, p, q, prof, w=.24, t=.03, mat='plate', top=True):
    """Upright plate from p to q (u, v); prof = [(share of the length, lower z, upper z)...]; flanges w wide along both edges."""
    fl = mat if mat in ('rust', 'inner') else 'iron'; p, q = np.array(p, float), np.array(q, float); d = q - p; ln = np.hypot(*d); d /= ln; n = np.array((d[1], -d[0])); at = lambda s, o, z: (*(p + d*s*ln + n*o), z)
    for g in (1, -1): k = prof[::g]; m.add([at(s, g*t/2, z) for s, a, b in k for z in (a, b)], [[2*i, 2*i + 2, 2*i + 3, 2*i + 1] for i in range(len(k) - 1)], mat, uv=[(s*ln/2, e) for s, a, b in k for e in (0, 1)])
    for on, (j, sg) in ((True, (1, -1)), (top, (2, 1))):
        if on and w:
            a, b = [at(k[0], -w/2, k[j]) for k in prof], [at(k[0], w/2, k[j]) for k in prof]; h = .035*sg; lo = [(x, y, z + h) for x, y, z in a], [(x, y, z + h) for x, y, z in b]
            if sg < 0 and not FAR and mat not in ('rust', 'inner'): j_ = len(k); m.add([(x, y, z - .001) for r in lo for x, y, z in r], [[i, i + 1, j_ + i + 1, j_ + i] for i in range(j_ - 1)], 'flange', uv=[(e[0]*ln, r) for r in (0, 1) for e in k])
            if sg < 0: strip(m, *lo, fl); strip(m, b, a, fl); strip(m, a, lo[0], fl); strip(m, lo[1], b, fl)
            else: strip(m, lo[1], lo[0], fl); strip(m, a, b, fl); strip(m, lo[0], a, fl); strip(m, b, lo[1], fl)
PUT = {}                                                         # castings: name -> places. near.js draws the real iron close by and the picture of it (lift_card_*) farther away
def put(x, name, a, b, z0, h=None):
    """One casting from a to b (u, v), its foot at z0, h metres high (as cast if not given)."""
    c = CAST[name]; d = np.subtract(b, a); ln = np.hypot(*d); d = d/ln; M = Matrix(((d[0]*ln/c['p']*100, -d[1], 0, a[0]), (d[1]*ln/c['p']*100, d[0], 0, a[1]), (0, 0, h/c['h']*100 if h else 1, z0), (0, 0, 0, 1)))
    if FAR: card(x, name, M)
    else: PUT.setdefault(name, []).append(M)
def card(m, name, M=Matrix()):
    v0, dv, lo, hi, w, n = rows[name]; m.add([tuple(M @ Vector((a, 0, b))) for a, b in ((0, lo), (w, lo), (w, hi), (0, hi))], [[0, 1, 2, 3]], 'lace', uv=[(a/n, v0 + b*dv) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
def line_up(x, name, a, b, z0, h=None, n=None):
    """As many castings side by side as fit from a to b."""
    a, b = np.array(a, float), np.array(b, float); n = n or max(1, round(np.hypot(*(b - a))/CAST[name]['p']*100)); [put(x, name, a + (b - a)*i/n, a + (b - a)*(i + 1)/n, z0, h) for i in range(n)]
def cast(m, name, f):
    """A casting built into m, every point moved by f(x, y, z); for places that are bent or slanting."""
    v, q = solid(name); m.add([f(*c) for c in v.tolist()], q, 'iron', True)
def ribbon(m, pts, z0, h):
    """Wire net along a line of (u, v) points."""
    pts = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]/.52; n = len(pts); m.add([(*p, z0) for p in pts] + [(*p, z0 + h) for p in pts], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'wire', uv=[(x, z/.36) for z in (z0, z0 + h) for x in s])
def outline(d, g=0., seg=None):
    """Upper decks: a rectangle with round bays at the two east corners, from the south-west corner round to the north-west, g metres outside."""
    seg = seg or L(40, 11); cu, cv, r = 4.95, 2.55, 1.25 + g; e, v = d['e'] + g, d['v'] + g; a0, a1 = math.acos((e - cu)/r), math.asin((v - cv)/r)
    arc = [(cu + r*math.cos(a), cv + r*math.sin(a)) for a in np.linspace(-a0, math.pi - a1, seg)]
    return [(-d['w'] - g, -v)] + [(x, -y) for x, y in arc[::-1]] + arc + [(-d['w'] - g, v)]
def along(P, k, n):
    """n + 1 points at equal steps between two places (k = their distances from the start) on a line of points."""
    P = np.array(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.linspace(*k, n + 1); return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]
def cross(a, b): return a[0]*b[1] - a[1]*b[0]
def slab(m, poly, z0, z1, side='iron', under='iron', top='iron'):
    n = len(poly); poly = poly if sum(cross(poly[i - 1], poly[i]) for i in range(n)) > 0 else poly[::-1]; tri = [[a for a in t] for t in tessellate_polygon([[Vector((*p, 0)) for p in poly]])]; up = lambda t: t if cross(np.subtract(poly[t[1]], poly[t[0]]), np.subtract(poly[t[2]], poly[t[0]])) > 0 else t[::-1]
    tri = [up(t) for t in tri]; m.add([(*p, z1) for p in poly], tri, top); m.add([(*p, z0) for p in poly], [t[::-1] for t in tri], under); q = list(poly) + [poly[0]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(q), axis=0).T))]
    m.add([(*p, z0) for p in q] + [(*p, z1) for p in q], [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], side, uv=[(x/2, 0) for x in s] + [(x/2, 1) for x in s] if side in ('plate', 'deck') else None, smooth=n > 20)
def pierced(rings, w, h, t, mat, uv=None, back=True, sides=True):
    """Plate w x h standing in the facade frame (front at o = 0, lower left corner at y = -w/2), with holes; rings inside holes are iron again."""
    rs = [np.array(r, float) for r in rings]
    for r in rs: r[r[:, 1] < .02, 1] = .0005             # openings that run out at the capitals
    def inside(p, r): x, y = p; a, b = r, np.roll(r, -1, 0); c = (a[:, 1] > y) != (b[:, 1] > y); return np.count_nonzero(c & (x < (b[:, 0] - a[:, 0])*(y - a[:, 1])/np.where(c, b[:, 1] - a[:, 1], 1) + a[:, 0])) % 2
    dep = [sum(inside(r[0], q) for j, q in enumerate(rs) if j != i) for i, r in enumerate(rs)]; m = Mesh(); outer = np.array([(0, 0), (w, 0), (w, h), (0, h)], float)
    for i in [-1] + [i for i, d in enumerate(dep) if d % 2]:
        o = outer if i < 0 else rs[i]; holes = [r for j, r in enumerate(rs) if dep[j] == (0 if i < 0 else dep[i] + 1) and (i < 0 or inside(r[0], o))]; al = [o] + holes; pts = np.vstack(al); tri = tessellate_polygon([[Vector((*p, 0)) for p in r] for r in al]); f = []
        for a, b, c in tri: s = cross(pts[b] - pts[a], pts[c] - pts[a]); f += [[a, b, c] if s > 0 else [a, c, b]] if abs(s) > 1e-9 and max(pts[a][1], pts[b][1], pts[c][1]) > .001 else []            # nothing may stay across the openings at the capitals
        q = [(uv[0] + x/w*uv[2], uv[1] + z/h*uv[3]) for x, z in pts] if uv is not None else None; m.add([(0, x - w/2, z) for x, z in pts], f, mat, uv=q)
        if back: m.add([(-t, x - w/2, z) for x, z in pts], [t_[::-1] for t_ in f], 'inner' if mat == 'orn' else mat)
        if sides:
            for k, r in enumerate(al):
                ccw = np.sum(r[:, 0]*np.roll(r[:, 1], -1) - r[:, 1]*np.roll(r[:, 0], -1)) > 0; r = r if ccw == (k == 0) else r[::-1]; n = len(r); u = [(uv[0] + x/w*uv[2], uv[1] + z/h*uv[3]) for x, z in r]*2 if uv is not None else None
                m.add([(0, x - w/2, z) for x, z in r] + [(-t, x - w/2, z) for x, z in r], [[i_, n + i_, n + (i_ + 1) % n, (i_ + 1) % n] for i_ in range(n) if max(r[i_][1], r[(i_ + 1) % n][1]) > .001], mat, uv=u)
    return m

# ---------- materials ----------
def image(n, data=False): im = bpy.data.images.load(str(TEX/f'{n}.webp')); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return im
def material(name, maps=None, color=(1, 1, 1), rough=.45, metal=0., alpha=False, two=False, bump=1., glow=0):
    m = bpy.data.materials.new('lift_' + name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; p.inputs['Base Color'].default_value = (*color, 1); m.use_backface_culling = not two; m['tint'] = False
    def tex(n, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(n, data); return t
    if maps and (alpha or name == 'orn' or not FAR):
        t = tex(maps + ('_c' if not FAR or maps == 'wire' else '_f'), False); nt.links.new(t.outputs[0], p.inputs['Base Color'])
        if glow: nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
        if alpha: nt.links.new(t.outputs[1], p.inputs['Alpha']); m.surface_render_method = 'BLENDED'
    if maps and not FAR:
        if (TEX/f'{maps}_n.webp').exists(): t = tex(maps + '_n', True); n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value = bump; nt.links.new(t.outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], p.inputs['Normal'])
        if (TEX/f'{maps}_r.webp').exists(): t = tex(maps + '_r', True); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], p.inputs['Roughness'])
    return m
IRON = (.285, .287, .268)
def materials():
    k = {n: material(n, n, c, r) for n, c, r in (('iron', IRON, .45), ('soffit', (.76, .63, .46), .55), ('concrete', (.56, .545, .50), .85), ('floor', (.155, .185, .205), .5), ('cheq', (.15, .158, .16), .5), ('wood', (.17, .075, .032), .4), ('stone', (.40, .345, .275), .7))}
    k.update({n: k['iron'] if FAR else material(n, n) for n in ('post', 'postr', 'plate', 'flange', 'deck')}); k['rust'] = material('rust', 'rust', (.115, .050, .030), .7); k['bridge'] = k['rust'] if FAR else material('bridge', 'bridge'); k['cast'] = material('cast', None, (.20, .196, .180), .6) if FAR else material('cast', 'cast'); k['eave'] = material('eave', None, (.070, .060, .051), .8); k['grime'] = material('grime', None, (.150, .138, .122), .8); k['inner'] = material('inner', None, (.034, .031, .029), .8); k['office'] = material('office', None if FAR else 'office', (.3, .32, .45), .3, glow=0 if FAR else 1.1); k['ochre'] = material('ochre', None, (.36, .25, .135), .85); k['notice'] = material('notice', None if FAR else 'notice', (.6, .6, .57), .6); k['lamp'] = material('lamp', None, (.80, .79, .74), .4); k['orn'] = material('orn', 'orn', IRON, two=True); k['lace'] = material('lace', 'lace', alpha=True, two=True); k['wire'] = material('wire', 'wire', alpha=True, two=True)
    k['riser'] = material('riser', 'riser', (.20, .17, .135), .8); k['core'] = material('core', 'core', (.040, .031, .027), .5); k['yellow'] = material('yellow', None, (.72, .55, .20), .5); k['glass'] = material('glass', None, (.018, .022, .026), .06); k['dark'] = material('dark', None, (.055, .055, .058), .6); k['plaque'] = material('plaque', 'plaque', (.5, .27, .065), .36); k['kiosk'] = material('kiosk', None, (.40, .41, .41), .55); k['pane'] = material('pane', None, (.40, .42, .44), .12)
    return k
SIZE = dict(cast=1., iron=2., soffit=8.1, concrete=4., wood=2., stone=2., notice=.42)            # metres a picture covers, 2 for all others
def autouv(mat):
    s = SIZE.get(mat, 2.)
    def f(co, n): a = np.abs(n); k = a.argmax(1); return np.where((k == 2)[:, None], co[:, :2], np.where((k == 0)[:, None], co[:, [1, 2]], co[:, [0, 2]]))/s
    return f

# ---------- parts ----------
FACES = [(HU, 0, 0, 2*(HV - PO)), (-HU, 0, math.pi, 2*(HV - PO))] + [(s*(MO + HU - PO)/2, g*HV, g*math.pi/2, HU - PO - MO) for g in (1, -1) for s in (1, -1)]                  # middle of each open bay: u, v, outward angle, width
def plate(k, zc, zt):
    """The pierced arcade plate of storey k from height zc to zt, its front at o = -.06."""
    r = rects[f'P{k}_rect']; pl = rects[f'P{k}_{"f" if FAR else "n"}']; p = pierced([pl[pl[:, 0] == i][:, 1:] for i in np.unique(pl[:, 0])], r[4], r[5], L(.045, .09), 'orn', r[:4], back=not FAR, sides=not FAR); g = (zt - zc)/r[5]; p.v = [(o - .06, y, zc + z*g) for o, y, z in p.v]; return p
def capital(m, y, zc, k, cut=0):
    """Curved moulded top plate on thin corner scrolls, two rows of fine leaves (302, 112). cut = 1 or -1: only the half on the other side of the post's edge."""
    q = Mesh(); w = .112*k; O = [(a*s_ - b*c_, a*c_ + b*s_) for s_, c_ in ((0, 1), (1, 0), (0, -1), (-1, 0)) for a, b in ((-.86, 1), (-.45, .84), (0, .78), (.45, .84), (.86, 1))]            # sides curve in, corners cut off
    for z0, z1, r0, r1 in ((-.040, -.026, .80, .93), (-.026, -.014, .93, .90), (-.014, .004, 1., 1.04)): n = len(O); q.add([(a*w*r0, b*w*r0, z0) for a, b in O] + [(a*w*r1, b*w*r1, z1) for a, b in O], [[i, i + 1 - n*(i == n - 1), n + i + 1 - n*(i == n - 1), n + i] for i in range(n)] + [list(range(n, 2*n)), list(range(n - 1, -1, -1))], 'iron')
    for a in (-1, 1):
        for b in (-1, 1): c = np.array((a, b))*.707; tube(q, [(*(c*w*r_), z) for r_, z in ((.70, -.150), (.85, -.095), (1.12, -.048), (1.32, -.046), (1.36, -.068), (1.25, -.082), (1.17, -.068))], .0085, 'iron', 4)
    for n, z, l, e0, turn in ((8, -.196, .075, .052, 0.), (8, -.150, .085, .056, .39)):
        for i in range(n):
            t = i*math.tau/n + turn; c, s = math.cos(t), math.sin(t); v = []
            for e, h, r_ in ((e0*k, 0, .016), (e0*k + .012, l*.45, .022), (e0*k + .030, l*.92, .016), (e0*k + .046, l*.82, .004)): v += [(e*c + r_*k*s, e*s - r_*k*c, z + h), ((e + .008)*c, (e + .008)*s, z + h), (e*c - r_*k*s, e*s + r_*k*c, z + h)]
            q.add(v, [[3*i_ + j, 3*i_ + j + 1, 3*i_ + j + 4, 3*i_ + j + 3] for i_ in range(3) for j in (0, 1)], 'iron', True)
    for a in (0, 1, 2, 3): t = a*math.pi/2; ball(q, (w*.80*math.cos(t), w*.80*math.sin(t), -.030), (.016, .016, .016), 'iron', 5, 3)            # flower in the middle of each side
    q.v = [(o - .085, y + (min(v, .012) if cut > 0 else max(v, -.012) if cut < 0 else v), zc + z) for o, v, z in q.v]; m.join(q)
def turn_in(m, y, z):
    """Leafy flower of eight pointed, notched leaves on the front of the arcade plate."""
    for i in range(16):                                   # eight leaves, eight small ones on top
        t = i*math.pi/4 + (i > 7)*math.pi/8; c, s = math.cos(t), math.sin(t); r = .066 if i > 7 else .128 - .014*(i % 2); up = .018*(i > 7); v = []
        for q, w, h in ((.10, .3, .030), (.40, .92, .040), (.60, .66, .036), (.70, .80, .030), (1., .04, .010)): v += [(-.058 + h + up - d, y + r*(q*c - e*w*.42*s), z + r*(q*s + e*w*.42*c)) for e, d in ((-1, .026), (-.5, 0), (0, .015), (.5, 0), (1, .026))]
        m.add(v, [[5*j + a, 5*j + a + 1, 5*j + a + 6, 5*j + a + 5] for j in range(4) for a in range(4)], 'iron', True)
    ball(m, (-.004, y, z), (.012, .017, .017), 'iron', 8, 5)
def bay(k, z=None):
    """One storey between two posts: five columns and the pierced arcade plate."""
    z0, zc, zt = z or (F[k][1], CAP[k], F[k + 1][0]); w = rects[f'P{k}_rect'][4]; m = plate(k, zc, zt); h = zc - z0; e = .05
    for i in range(5):
        y = (i - 2)*w/4*.985; q = 1.15 if i == 2 else 1.
        lathe(m, L([(.086*q, .05), (.086*q, .07), (.060*q, .115), (.066*q, .125), (.066*q, .14), (e*q, .15), (e*q, h - .215), (.066*q, h - .21), (.066*q, h - .19), (.054*q, h - .18), (.060*q, h - .11), (.095*q, h - .035)], [(.07, 0), (.055, .3), (.055, h - .2), (.09, h + .03)]), (-.085, y, z0), 'iron', L(12, 4))
        if not FAR: capital(m, y, zc, q, (i == 4) - (i == 0)); a = .098*q; box(m, -.085 - a, -.085 + a, y - a, y + a, z0, z0 + .05, 'iron', .008, True)
    for g in () if FAR else (-1, 1): box(m, -.17, -.02, *sorted((g*(w/2 - .018), g*w/2)), z0, zt, 'iron', 0, True); box(m, -.035, -.02, *sorted((g*(w/2 - .065), g*w/2)), z0, zc + .02, 'iron', 0, True)            # angle iron that cuts the outer columns (302)
    if k == 5 and not FAR: g = (zt - zc)/rects['P5_rect'][5]; [turn_in(m, y*w/4, zc + 1.05*g) for y in (-1, 0, 1)]            # flower that joins the four lobes, real iron (112)
    if k in (1, 5) and not FAR:                                    # pendants that hang between the small lancets (112)
        for i in range(4): y = (i - 1.5)*w/4; lathe(m, [(.040, .02), (.042, 0), (.030, -.012), (.036, -.030), (.040, -.055), (.026, -.085), (.010, -.100), (0, -.104)], (-.083, y, zc), 'iron', 9)            # short knobs
    if not FAR and z0 < 30: box(m, -.32, -.19, -.10, .10, z0, zc + .1, 'iron', 0, True)           # flat post behind the middle column (110)
    return m
def gusset(m, p, d, s, z): n = np.array((-d[1], d[0]))*.006; p, d = np.array(p), np.array(d)*s; a = [(*(p + g*n), z) for g in (1, -1)]; b = [(*(p + d + g*n), z) for g in (1, -1)]; c = [(*(p + g*n), z - s) for g in (1, -1)]; m.add([a[0], b[0], c[0], a[1], b[1], c[1]], [[0, 1, 2], [5, 4, 3], [1, 4, 5, 2]], 'iron')
def shaft(m):
    top = 31.26
    for su in (-1, 1):
        for sv in (-1, 1):
            cut = [-1.1, F[3][1] + .3] + [z for k in (4, 5) for z in (F[k][0] - .35, F[k][1] + .3)] + [top]          # full of rivets on the lower floors and at the belts, else only along the edges
            for i, (z0, z1) in enumerate(zip(cut, cut[1:]) if not FAR else [(-1.1, top)]): post(m, su*(HU - PO/2), sv*(HV - PO/2), z0, z1, mat='post' if i % 2 else 'postr'); post(m, su*(MI + MO)/2, sv*(HV - PO/2), z0, z1, MO - MI, mat='post' if i % 2 else 'postr')
    for k in range(1, 7):
        a, b = F[k][0], F[k][1] or BTOP
        for u, v, an, w in FACES:                                 # belt plates between the posts
            q = Mesh(); r = rects[f'B{k - 1}_rect']; uv = [(r[0], r[1]), (r[0] + r[2], r[1]), (r[0] + r[2], r[1] + r[3]), (r[0], r[1] + r[3])]; q.add([(-.05, -w/2, a), (-.05, w/2, a), (-.05, w/2, b), (-.05, -w/2, b)], [[0, 1, 2, 3]], 'orn', uv=uv); q.add([(-.11, -w/2, a), (-.11, w/2, a), (-.11, w/2, b), (-.11, -w/2, b)], [[3, 2, 1, 0]], 'iron')
            for z in (a - .02, b - .03) if k < 6 else (a,): box(q, -.30, .10, -w/2, w/2, z, z + .02, 'iron', 0, True)
            m.join(turned(q, u, v, an))
        if k < 6:                                                 # flanges reach out over the posts
            for z in (a - .02, b - .03):
                for su in (-1, 1):
                    for sv in (-1, 1):
                        u, v = su*HU, sv*HV; c = .10; x = .22; P = [(u - su*.62, v - sv*.02), (u - su*.62, v + sv*(x - c)), (u - su*(.62 - c), v + sv*x), (u + su*(x - c), v + sv*x), (u + su*x, v + sv*(x - c)), (u + su*x, v - sv*(.62 - c)), (u + su*(x - c), v - sv*.62), (u - su*.02, v - sv*.62), (u - su*.02, v - sv*.02)]
                        slab(m, P, z, z + .02)
                        a0, a1 = su*(MI - .07), su*(MO + .07); lo, hi = min(a0, a1), max(a0, a1); P = [(lo, v), (hi, v), (hi, v + sv*(x - c)), (hi - c, v + sv*x), (lo + c, v + sv*x), (lo, v + sv*(x - c))]; slab(m, P, z, z + .02)
                        if not FAR: bx(m, u - su*.55, u + su*.05, v, v + sv*.05, z - .06, z); bx(m, u, u + su*.05, v - sv*.55, v, z - .06, z); bx(m, su*MI, su*MO, v, v + sv*.05, z - .06, z); [gusset(m, (a_, v), (0, sv), .19, z) for a_ in (u - su*.16, u - su*.42, su*(MI + .12), su*(MO - .12))]; [gusset(m, (u, v - sv*a_), (su, 0), .19, z) for a_ in (.16, .42)]            # angle iron and gussets under the thin plate
    see = lambda z: .3 + (z - .3)*1.05                             # heights read on the front of photo 110, moved to a sheet 1.3 m behind it
    for g in (1, -1):                                             # dark dirty sheets, riveted frames and lamps behind the arcades (110, 112, 302)
        for z0, z1 in ((4.6, 7.5), (8.3, 9.95), (10.4, 11.9), (12.4, 13.4), (14.35, 15.4), (16.3, 18.5), (18.2, 20.1), (21.2, 24.7), (25.6, 27.1)): bx(m, g*2.95 - .015, g*2.95 + .015, -1.36, 1.36, see(z0), min(see(z1), 31.1), 'core')
        for u0, u1 in ((-3.0, -.42), (.42, 3.0)): [bx(m, u0, u1, g*.62 - .012, g*.62 + .012, a, b, 'inner') for a, b in ((4.6, 12.6), (13.6, 17.9), (18.9, 24.9), (25.7, 31.1))]
        for k in range(6):
            zt = CAP[k] - (.35, .30, .75, 1.35, 1.8, 1.1)[k]                # two cross bars, a lamp above and below at each side
            for z in (zt, zt - .20): bx(m, g*3.30 - .05, g*3.30 + .05, -1.42, 1.42, z, z + .085, 'grime'); bx(m, -HU + .5, HU - .5, g*1.36 - .04, g*1.36 + .04, z + .02, z + .10, 'grime')
            if not FAR: [(bx(m, g*3.42 - .05, g*3.42 + .05, y - .13, y + .13, z + .03, z + .10, 'grime'), bx(m, g*3.42 - .035, g*3.42 + .035, y - .09, y + .09, z - .005, z + .03, 'lamp')) for y in (-1.02, 1.02) for z in (zt - .03, zt - .42)]; [(bx(m, x_ - .13, x_ + .13, g*1.46 - .05, g*1.46 + .05, zt, zt + .07, 'grime'), bx(m, x_ - .09, x_ + .09, g*1.46 - .035, g*1.46 + .035, zt - .035, zt, 'lamp')) for x_ in (-2.9, 2.9)]
        for v in (-1.22, 1.22):                                   # guide posts with a toothed rack over the full height
            bx(m, g*3.45 - .10, g*3.45 + .10, v - .055, v + .055, 3.8, 31.15, 'dark'); FAR or bx(m, g*3.57 - .02, g*3.57 + .02, v - np.sign(v)*.11, v - np.sign(v)*.055, 3.8, 31.15, 'dark')
        for v in (-1.34, 1.34): bx(m, g*.40 - .05, g*.40 + .05, v - .05, v + .05, 3.8, 31.15, 'dark')
        r_ = np.random.default_rng(12 + g)
        for i, v in enumerate(np.linspace(-.95, .95, L(13, 5))): tube(m, [(g*(3.05 + .30*(i % 3)/2), v + r_.uniform(-.04, .04), 3.8), (g*(3.05 + .30*(i % 3)/2), v + r_.uniform(-.04, .04), 31.15)], L((.011, .016, .024)[i*5 % 3], .022), ('dark', 'grime', 'rust')[i*7 % 3], L(5, 3))            # cables, pipes, rods
        for i, u in enumerate(np.linspace(-3.1, 3.1, L(20, 6))): tube(m, [(u + r_.uniform(-.05, .05), g*(1.0 + .30*(i % 3)/2), 3.8), (u + r_.uniform(-.05, .05), g*(1.0 + .30*(i % 3)/2), 31.15)], L((.011, .024, .016)[i*5 % 3], .022), ('grime', 'rust', 'dark')[i*7 % 3], L(5, 3))
    bx(m, -HU + .1, HU - .1, -HV + .1, HV - .1, 31.12, 31.18, 'inner')            # dark under the platform
TZ, ST = 1.55, -1.15                                             # terrace and street, from the laser scan
def base(m):
    """Below the first belt: closed riveted plates with a band of little pointed arches, down into the street."""
    for u, v, an, w in FACES:
        q = Mesh(); [q.add([(-.05, -w/2, a), (-.05, w/2, a), (-.05, w/2, b), (-.05, -w/2, b)], [[0, 1, 2, 3]], 'plate', uv=[(0, 0), (w/2, 0), (w/2, 1), (0, 1)]) for a, b in ((-1.4, 1.6), (1.6, 2.70), (2.70, 3.79))]; box(q, -.25, .10, -w/2, w/2, 3.76, 3.79, 'iron', 0, True); box(q, -.06, .0, -w/2, w/2, 2.70, 2.76, 'iron', 0, True)
        if not FAR:
            n = 12
            for i in range(n):
                y = -w/2 + (i + .5)*w/n; h = w/n/2; tube(q, [(-.045, y + h*c, 3.42 + r) for c, r in ((-1, -.10), (-1, 0), (-.72, .10), (0, .20), (.72, .10), (1, 0), (1, -.10))], .012, 'iron', 4)
        m.join(turned(q, u, v, an))
    for su in (-1, 1):                                            # the top flange reaches out over the posts like the ones above
        for sv in (-1, 1): bx(m, su*(HU - .6), su*(HU + .2), sv*(HV - .02), sv*(HV + .2), 3.76, 3.79); bx(m, su*(HU - .02), su*(HU + .2), sv*(HV - .6), sv*(HV - .02), 3.76, 3.79)
    if not FAR:
        for v, k in ((-.55, 0), (.55, 1)): bx(m, HU - .06, HU - .037, v - .33, v + .33, 2.96, 3.46, 'iron'); m.add([(HU - .036, v + a*.33, 3.21 + b*.25) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]], 'plaque', uv=[(0, k/2), (1, k/2), (1, k/2 + .5), (0, k/2 + .5)])
def flight(m, ua, ub, za, h, n, v0, v1):
    """Plain steps for the far version, at the heights of the near one: down from the floor at (ua, za) over n treads that end at ub, and the last riser."""
    d = (ub - ua)/n
    for i in range(n + 1): u, z = ua + i*d, za - (i + 1)*h; m.add([(u, v0, z), (u, v1, z), (u, v1, z + h), (u, v0, z + h), (u + d, v0, z), (u + d, v1, z)], [[0, 1, 2, 3], [0, 4, 5, 1]][:2 if i < n else 1], 'stone')
def tread(m, u0, u1, v0, v1, z, seed):
    """Worn stone tread in blocks; the joints change from step to step."""
    r = np.random.default_rng(seed); n = max(2, round((v1 - v0)/1.15)); e = [v0] + [v0 + (i + r.uniform(-.28, .28))*(v1 - v0)/n for i in range(1, n)] + [v1]
    for a, b in zip(e, e[1:]):                                    # 6 cm slab, round worn nose, chips at some joints
        z1, u, g = z - r.uniform(0, .005), u1 - r.uniform(0, .012), .003; P = [(u0, z1), (u - .034, z1 - .002), (u - .012, z1 - .009), (u - .001, z1 - .024), (u - .003, z1 - .042), (u - .018, z1 - .058), (u0, z1 - .060)]; n = 5; Y = np.r_[a + g, np.sort(r.uniform(a + .05, b - .05, n - 2)), b - g]; bite = r.uniform(0, .010, n)*(r.random(n) > .45); bite[[0, -1]] += r.uniform(0, .016, 2)*(r.random(2) > .5)
        m.add([(x_ - c*(0 < i < 6), y, z_ - c*.5*(0 < i < 4)) for y, c in zip(Y, bite) for i, (x_, z_) in enumerate(P)], [[7*j + i, 7*j + i + 1, 7*j + i + 8, 7*j + i + 7] for j in range(n - 1) for i in range(6)], 'stone', True); m.add([(x_, y, z_) for y in (a + g, b - g) for x_, z_ in P], [[0, 6, 5, 4, 3, 2, 1], [7, 8, 9, 10, 11, 12, 13]], 'stone')
def terrace(m, x):
    """Landing before the tower on iron beams, the stone steps up from the street, the long side stairs up the hill."""
    u1, v0, v1 = 8.0, -4.45, 4.8
    bx(m, HU - .1, u1, v0, v1, TZ - .10, TZ, 'stone'); girder(m, (u1 - .06, v0), (u1 - .06, v1), [(0, TZ - .52, TZ - .13), (1, TZ - .52, TZ - .13)], .20, .12); bx(m, u1 - 1.3, u1 - 1.2, v0, v1, ST - .3, TZ - .1, 'dark')
    n = 17; h = (TZ - ST)/n; d = (13.1 - u1)/(n - 1); side = lambda g, u: g*(1.72 + .04*(u - u1)/5.1) + .12*(g > 0)            # edges of the steps, measured in 110
    if FAR: flight(m, u1, 13.1, TZ, h, n - 1, -1.74, 1.86)
    else:
        for i in range(n - 1): e = 13.1 - i*d; q = side(-1, e), side(1, e); bx(m, u1 - .01, e, *q, ST + i*h - (.3 if not i else .06), ST + (i + 1)*h - .055, 'riser'); tread(m, u1 - .01, e + .035, *q, ST + (i + 1)*h, i)
    for g in (1, -1):                                             # smooth side walls that grow wider towards the street, railings, square foot blocks
        N = 6; q = Mesh(); sec = []
        for i in range(N + 1): f = i/N; u = u1 + 5.1*f; a, b = side(g, u), side(g, u) + g*(.15 + .24*f); zt = TZ + .07 + f*(ST + .20 - TZ - .07); sec += [(u, a, zt - .6), (u, a, zt), (u, b, zt), (u, b, zt - .6)]
        q.add(sec, [[4*i + j, 4*i + 4 + j, 4*i + 5 + j, 4*i + 1 + j][::g] for i in range(N) for j in range(3)], 'ochre'); m.join(q); a = side(g, 13.1) - g*.02; bx(m, 12.98, 13.52, a, a + g*.54, ST - .3, ST + .27, 'ochre', .04)
        s0, s1 = np.array((u1, side(g, u1) + g*.06)), np.array((13.1, side(g, 13.1) + g*.12)); dz = ST + .13 - TZ - .10; k_ = round(5.1/.13)
        if FAR: v_, dv, lo, hi, w_, n_ = rows['bars']; s = k_/n_; x.add([(*s0, TZ + .10), (*s1, TZ + .10 + dz), (*s1, TZ + 1.0 + dz), (*s0, TZ + 1.0)], [[0, 1, 2, 3]], 'lace', uv=[(0, v_), (s, v_), (s, v_ + dv), (0, v_ + dv)])
        else: [cast(m, 'bars', lambda a_, b_, c_, i=i: (*(s0 + (s1 - s0)*(i + a_/.13)/k_ + np.array((0, b_))), TZ + .10 + dz*(i + a_/.13)/k_ + c_)) for i in range(k_)]
        P = [(*s0, TZ + 1.0), (*s1, ST + 1.03), (13.24, g*2.0, ST + .97)]; tube(m, P, .028, 'iron', L(8, 3)); P = P[2]
        e = v1 if g > 0 else v0; line_up(x, 'bars', (u1 - .05, s0[1]), (u1 - .05, e), TZ + .02); tube(m, [(u1 - .05, s0[1], TZ + .92), (u1 - .05, e, TZ + .92)], .03, 'iron', L(8, 3)); tube(m, [(u1 - .05, s0[1], TZ - .1), (u1 - .05, s0[1], TZ + 1.0)], .04, 'iron', L(8, 4))
        if not FAR:                                           # glazed ticket office under the terrace, cast post at the foot of the steps
            p, q = side(g, u1) + g*.15, e; bx(m, u1 - 1.19, u1 - 1.17, p, q, ST, TZ - .55, 'glass'); bx(m, u1 - 1.20, u1 - 1.10, p, q, ST - .1, ST + .10); bx(m, u1 - 1.20, u1 - 1.10, p, q, .95, 1.05)
            for t in (0, .42, 1): y = p + (q - p)*t; bx(m, u1 - 1.20, u1 - 1.10, y - .035, y + .035, ST, TZ - .55)
            bx(m, u1 - .16, u1 - .02, q - g*.12, q, ST - .1, TZ - .55); at_ = lambda t: p + (q - p)*t
            bx(m, u1 - 1.165, u1 - 1.15, *sorted((at_(.03), at_(.39))), ST + .02, ST + 2.02, 'inner'); y = at_(.34); tube(m, [(u1 - 1.15, y, ST + .85), (u1 - 1.09, y, ST + .85), (u1 - 1.09, y, ST + 1.25), (u1 - 1.15, y, ST + 1.25)], .012, 'iron', 6)            # dark doorway beside the steps
            for y, z, w, h_, (a_, b_, c_, d_) in ((at_(.75), .185, .60, 1.07, (0, .5, 0, 1)), (at_(.50), .74, .17, .27, (.516, .75, .609, .984)), (at_(.50), .42, .17, .29, (.766, .984, .609, .984)), (at_(.75), .83, .62, .14, (.51, .99, .36, .47))): m.add([(u1 - 1.12, y + e*w/2, z + f_*h_/2) for e, f_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]], 'office', uv=[(a_, c_), (b_, c_), (b_, d_), (a_, d_)]); bx(m, u1 - 1.165, u1 - 1.121, y - w/2 - .01, y + w/2 + .01, z - h_/2 - .01, z + h_/2 + .01, 'inner')            # lit screen, yellow warning sign, notice, lettering on the glass (110)
            lathe(m, [(.085, -.02), (.085, .04), (.055, .07), (.060, .10), (.040, .14), (.034, .40), (.046, .42), (.046, .45), (.034, .47), (.032, .68), (.050, .70), (.050, .74), (.030, .77), (.042, .82), (.034, .87), (0, .90)], (13.24, g*2.0, ST + .27), 'iron', 14)
        a, b, n2, top = .7, -21.0, 28, 6.1; h2 = (top - TZ)/n2; d2 = (a - b)/n2; v2, v3 = g*(HV + .05), e
        end = b - .3
        if g > 0: n2, top, b, end = n2 - 2, top - 2*h2, b + 2*d2, b + 2*d2 + .3          # north: the street is 40 cm lower there (laser 5.79), its two top steps stood across the pavement of Rua do Carmo
        if FAR: p, q = sorted((v2, v3)); m.add([(end, p, top), (b + d2, p, top), (b + d2, q, top), (end, q, top)], [[0, 1, 2, 3]], 'stone'); flight(m, b + d2, a, top, h2, n2 - 1, p, q)
        else:
            for i in range(n2): bx(m, a - i*d2, end, v2, v3, TZ + i*h2 - .25, TZ + (i + 1)*h2 - .055, 'riser'); tread(m, end, a - i*d2 + .035, min(v2, v3), max(v2, v3), TZ + (i + 1)*h2, i + 50)
        bx(m, a, HU, v2, v3, TZ - .1, TZ, 'stone')
def cabins(m):
    bx(m, -3.35, -.35, -1.3, 1.3, 1.6, 4.5, 'wood')              # the other cabin stands at the big platform, inside the closed house
SP = [(s*u, g*SV) for g in (1, -1) for u in (SU, 4.0, .58) for s in (1, -1)] + [(SU, 1.68), (SU, -1.68), (-SU, WV + .05), (-SU, -WV - .05)]                         # posts of the big platform
def sheet(m, u0, u1, v0, v1, z, mat): m.add([(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)], [[0, 1, 2, 3]], mat)
def platform(m, x):
    """The big lower platform: floor on cantilevers, railing, wire, fringe, tin roof."""
    bx(m, -SU + .16, SU - .16, -SV + .16, SV - .16, BTOP, ZS - .02); gu, gv = HU + .27, HV + .27            # the tower's top band shows its full height in a gap of 27 cm (112)
    for u0, u1, v0, v1 in ((-SU + .1, -gu, -SV + .1, SV - .1), (gu, SU - .1, -SV + .1, SV - .1), (-gu, gu, -SV + .1, -gv), (-gu, gu, gv, SV - .1)): bx(m, u0, u1, v0, v1, SOF + .055, SOF + .10); m.add([(u0, v0, SOF + .054), (u0, v1, SOF + .054), (u1, v1, SOF + .054), (u1, v0, SOF + .054)], [[0, 1, 2, 3]], 'soffit')
    bx(m, -SU - .06, SU + .06, -SV - .06, SV + .06, ZS - .05, ZS + .02); sheet(m, -SU, SU, -SV, SV, ZS + .022, 'floor')
    for g in (1, -1):
        for u in (-4.0, -.58, .58, 4.0): cantilever(m, (u, g*HV), (u, g*SV)); bracket(m, x, (u, g*HV), g*math.pi/2, 1.0, -.08)
        for u in (-1, 1): cantilever(m, (u*HU, g*1.68), (u*SU, g*1.68)); u > 0 and bracket(m, x, (HU, g*1.75), 0, 1.30, -.08)
        for q, r, k in (((HU + .10, g*1.80), (6.85, g*4.05), 1.4), ((-HU + .1, g*(HV - .1)), (-SU + .80, g*(SV - .12)), 1.15)):            # the diagonals meet the long side before the corner (112, 322, 085)
            cantilever(m, q, r); k < 1.4 and bx(m, r[0] - .05, r[0] + .05, *sorted((g*(SV - .04), g*(SV + .05))), SOF - .22, ZS + .05); d = np.subtract(r, q); d = d/np.hypot(*d); bracket(m, x, tuple(np.array(q) + d*(.20 if k > 1.2 else .10)), math.atan2(d[1], d[0]), 1.12 if k > 1.2 else 1.05, -.20, True)
        e = 6.27; bx(m, -e, e, g*(SV - .60), g*(SV - .50), SOF - .10, SOF + .05); bx(m, -SU + .05, SU - .05, g*(SV - .19), g*(SV - .05), SOF - .06, ZS - .04); bx(m, g*(SU - .19), g*(SU - .05), -SV + .05, SV - .05, SOF - .06, ZS - .04)
    for a, b in ((SU, HU + 1.6), (-SU, -HU - 1.6)): bx(m, b - .05, b + .05, -SV, SV, SOF - .10, SOF + .05)
    if not FAR:                                                   # riveted beams on the cream panels, seen from below
        for g in (1, -1): riveted(m, (-e, g*(SV - .55)), (e, g*(SV - .55)), SOF - .102, .13); riveted(m, (-SU, g*(SV - .12)), (SU, g*(SV - .12)), SOF - .062); riveted(m, (g*(SU - .12), -SV), (g*(SU - .12), SV), SOF - .062); riveted(m, (g*(HU + 1.6), -SV), (g*(HU + 1.6), SV), SOF - .102, .13)
    for g in (1, -1): girder(m, (-SU, g*(SV + .012)), (SU, g*(SV + .012)), [(0, ZS - .11, ZS + .08), (1, ZS - .11, ZS + .08)], 0, .03); girder(m, (g*(SU + .012), -SV), (g*(SU + .012), SV), [(0, ZS - .11, ZS + .08), (1, ZS - .11, ZS + .08)], 0, .03)
    for u, v in SP: a, b = (.055, .035) if abs(abs(v) - SV) < .01 else (.035, .055); bx(m, u - a, u + a, v - b, v + b, SOF - .25, ZE)
    for g in (1, -1):
        U = [-SU, -4.0, -.58, .58, 4.0, SU]; [rail(m, x, (a, g*SV), (b, g*SV), ZS + .08, ZH, *(('quad', 1) if a == -.58 else ())) for a, b in zip(U, U[1:])]
        rail(m, x, (-SU, g*(WV + .05)), (-SU, g*SV), ZS + .08, ZH); rail(m, x, (SU, g*1.68), (SU, g*SV), ZS + .08, ZH)
    rail(m, x, (SU, -1.68), (SU, 1.68), ZS + .08, ZH)
    for g in (1, -1):                                             # roof
        m.add([(-EU, g*EV, ZE), (EU, g*EV, ZE), (D1['e'], g*D1['v'], 35.08), (-D1['w'], g*D1['v'], 35.08)], [[0, 1, 2, 3][::-g]], 'iron'); e, i = (EU, D1['e']) if g > 0 else (-EU, -D1['w']); m.add([(e, -EV, ZE), (e, EV, ZE), (i, D1['v'], 35.08), (i, -D1['v'], 35.08)], [[0, 1, 2, 3][::g]], 'iron')
        if not FAR:
            for u in np.arange(-7.2, 7.3, .6): c = np.clip(u, -5.7, 5.7); tube(m, [(u, g*EV, ZE + .02), (c, g*D1['v'], 35.10)], .018, 'iron', 4)
            for v in np.arange(-3.9, 4, .6): tube(m, [(g*EU, v, ZE + .02), (g*D1['e'], np.clip(v, -3.3, 3.3), 35.10)], .018, 'iron', 4)
        bx(m, -EU, EU, g*EV - .05, g*EV + .02, ZE - .13, ZE + .01); [bx(m, g*EU - .03, g*EU + .02, a, b, ZE - .13, ZE + .01) for a, b in (((-EV, EV),) if g > 0 else ((-EV, -WV - .28), (WV + .28, EV)))]
        FAR or [bx(m, u - .02, u + .02, g*EV - .02, g*EV + .029, ZE - .135, ZE + .018) for u in np.arange(-5.8, 6, 1.93)]; FAR or [bx(m, EU - .02, EU + .029, v - .02, v + .02, ZE - .135, ZE + .018) for v in (g*.95, g*2.85)]            # joints of the metal edge
        FAR or [tube(m, P, .05, 'iron', 9) for P in ([(-SU - .11, g*(WV + .19), ZE - .08), (-SU - .11, g*(WV + .19), ZE - .28), (-SU - .09, g*(WV + .13), ZE - .42), (-SU - .09, g*(WV + .13), 31.10), (-SU - .06, g*(WV + .13), 30.96), (-SU + .16, g*(WV + .13), 30.80)], [(-HU - .11, g*(HV - .12), 29.42), (-HU - .11, g*(HV - .12), 26.9)])]; FAR or [bx(m, -SU - .15, -SU, g*(WV + .13) - .06, g*(WV + .13) + .06, z, z + .03) for z in (31.6, 32.6, 33.6)]            # rain pipe down the corner post (085)
    m.add([(a*EU, b*EV, ZE - .02) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))], [[0, 1, 2, 3]], 'core'); core(m, -HU, HU, HV, ZS, ZE - .02)
    if not FAR: [bx(m, u - .012, u + .012, *b, ZE - .045, ZE - .018, 'dark') for u in np.arange(-7.2, 7.3, 1.2) for b in (((HV, EV - .1), (-EV + .1, -HV)) if abs(u) < HU else ((-EV + .1, EV - .1),))]            # joints of the ceiling panels
def core(m, u0, u1, v, z0, z1, doors=True):
    """Closed brown-grey middle of a level: framed panels, double doors, joints, notices."""
    bx(m, u0, u1, -v, v, z0, z1, 'core')
    if FAR: return
    def face(f, w, ds):                                   # f(o, y, z0, z1): box parts on one side, w wide
        n = max(2, round(w/.95)); Y = np.linspace(-w/2, w/2, n + 1)
        for y in Y: f(0, .035, y - .045, y + .045, z0, z1)
        for z in (z0, z0 + 1.02, z1 - .72, z1 - .12): f(0, .028, -w/2, w/2, z, z + .11)
        for y in (Y[:-1] + Y[1:])/2: f(0, .012, y - .006, y + .006, z0, z1)
        for y in ds:
            f(0, .055, y - .66, y + .66, z0, z0 + 2.22); f(.055, .062, y - .008, y + .008, z0, z0 + 2.16, 'dark'); [f(.055, .062, y + g*.30 - .21, y + g*.30 + .21, z0 + a, z0 + b, c) for g in (-1, 1) for a, b, c in ((.15, .95, 'dark'), (1.12, 2.02, 'glass'))]; [(f(.062, .066, y + g*.075 - .022, y + g*.075 + .022, z0 + .92, z0 + 1.14, 'iron'), f(.066, .105, y + g*.075 - .008, y + g*.075 + .008, z0 + 1.04, z0 + 1.056, 'iron'), f(.092, .105, *sorted((y + g*.075, y + g*.19)), z0 + 1.04, z0 + 1.056, 'iron')) for g in (-1, 1)]            # levers
        for i, (y, h) in enumerate(((-w*.31, .42), (w*.36, .30), (w*.12, .36))): f(.036, .046, y - .15, y + .15, z0 + 1.42, z0 + 1.42 + h, 'kiosk'); f(.046, .047, y - .14, y + .14, z0 + 1.43, z0 + 1.41 + h, 'notice')
    for g in (1, -1):
        face(lambda a, b, y0, y1, za, zb, c='core': bx(m, g*y0 + (u0 + u1)/2, g*y1 + (u0 + u1)/2, g*(v + a), g*(v + b), za, zb, c), u1 - u0, (-(u1 - u0)*.23, (u1 - u0)*.23) if doors else ())
        face(lambda a, b, y0, y1, za, zb, c='core': bx(m, (u1 if g > 0 else u0) + g*a, (u1 if g > 0 else u0) + g*b, y0, y1, za, zb, c), 2*v, (0,) if doors else ())
def flood(m, p, d, z, h=.55, k=.62):
    """Floodlight: ribbed housing in a bracket on an arm, with its cable (112). p foot, d direction it looks to, z of the foot."""
    p, d = np.array(p, float), np.array(d, float); n = np.array((-d[1], d[0])); e = p + d*.22; at = lambda o, s, b: (*(e + d*o + n*s), z + h + b); tube(m, [(*p, z), (*(p + d*.04), z + h*.75), (*e, z + h - .16)], .016, 'iron', 6); tube(m, [at(0, -.12, .02), at(0, -.12, -.10), at(0, 0, -.16), at(0, .12, -.10), at(0, .12, .02)], .010, 'iron', 4); tube(m, [(*(p + n*.03), z), (*(p + n*.05 + d*.02), z + h*.5), at(-.07, .05, -.10), at(-.05, .03, -.02)], .007, 'dark', 5)
    S = [[at(o*k + .22*b, s*a*k, b*k) for s, b in ((-1, -c), (1, -c), (1, c), (-1, c))] for o, a, c in ((-.10, .10, .05), (-.05, .15, .09), (.07, .17, .115), (.09, .17, .115))]; m.add([q for r in S for q in r], [[4*i + j, 4*i + (j + 1) % 4, 4*i + 4 + (j + 1) % 4, 4*i + 4 + j] for i in range(3) for j in range(4)] + [[3, 2, 1, 0]], 'kiosk'); m.add([at(.0911*k + .22*b, s*k, b*k) for s, b in ((-.145, -.097), (.145, -.097), (.145, .097), (-.145, .097))], [[0, 1, 2, 3]], 'pane')

def riveted(m, p, q, z, w=.16):
    """Riveted flat iron seen from below, from p to q (u, v)."""
    p, q = np.array(p, float), np.array(q, float); d = q - p; ln = np.hypot(*d); n = np.array((d[1], -d[0]))/ln*w/2; m.add([(*c, z) for c in (p - n, q - n, q + n, p + n)], [[0, 1, 2, 3]], 'flange', uv=[(0, 0), (ln, 0), (ln, 1), (0, 1)])
def rail(m, x, a, b, z0, z1, name='skirt', k=None):
    """Railing of a roofed level from post to post (a, b lie along u or v): castings between flat bolted bands, wire net in flat bars, hoops under the eave with a scroll at each post (085, 112, 322)."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; ln = np.hypot(*d); d /= ln; n = np.array((d[1], -d[0])); k = k or max(1, round(ln/.464)); e = .045; flat = lambda w, lo, hi: bx(m, *sorted((a[0] - abs(n[0])*w, b[0] + abs(n[0])*w)), *sorted((a[1] - abs(n[1])*w, b[1] + abs(n[1])*w)), lo, hi)
    line_up(x, name, a + d*e, b - d*e, z0, z1 - .115 - z0, k); flat(.014, z1 - .115, z1 - .012); flat(.034, z1 - .014, z1); ribbon(x, [a, b], ZH + .24, 33.72 - ZH - .24)
    for z, w in ((ZH + .23, .035), (33.72, .04)): flat(L(.006, .012), z, z + w)
    for p, q in ((a + d*e, d), (b - d*e, -d)): put(x, 'corner', p, p + q*.27, 33.90)
    line_up(x, 'frieze', a + d*(e + .27), b - d*(e + .27), 33.90); flat(L(.006, .012), 34.13, 34.16)
    if FAR: return
    q = 3 if name == 'walk' else max(1, round(ln/.81)); up = lambda c, w, t, lo, hi: bx(m, *sorted((c[0] - abs(d[0])*w - abs(n[0])*t, c[0] + abs(d[0])*w + abs(n[0])*t)), *sorted((c[1] - abs(d[1])*w - abs(n[1])*t, c[1] + abs(d[1])*w + abs(n[1])*t)), lo, hi); [up(a + d*ln*i/q, .015, .005, ZH, 33.74) for i in range(1, q)]            # flat uprights of the net
    for i in range(k + 1):                                 # flat uprights with double bolts between the castings, bolts through the bands
        c = a + d*(e + (ln - 2*e)*i/k)
        if 0 < i < k: up(c, .021, .012, z0, z1 - .10); [tube(m, [(*(c + d*s - n*.021), z), (*(c + d*s + n*.021), z)], .007, 'iron', 5, True) for z in (z0 + .06, z0 + .35, z0 + .65, z0 + .94) for s in (-.010, .010)]
        if i < k: c = c + d*(ln - 2*e)/k/2; [tube(m, [(*(c - n*.040), z), (*(c + n*.040), z)], .010, 'iron', 5, True) for z in (z1 - .065, z0 - .045)]
def cantilever(m, p, q): girder(m, p, q, [(t, 30.62 + .26*t**2.2, SOF) for t in np.linspace(0, 1, L(9, 4))], .22)            # lower edge from 322 and 112 laid flat
def band(m, pts, w, y=0., t=.030):
    """Flat iron band, w wide across the facade, bent along points (o, z)."""
    p = np.asarray(pts, float); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; n = np.c_[-d[:, 1], d[:, 0]]*t/2; w = np.broadcast_to(np.asarray(w, float)*L(.90, 1.2), (len(p),)); at = lambda q, g: [(o, y + g*h/2, z) for (o, z), h in zip(q, w)]
    a, b, c, e = at(p + n, -1), at(p + n, 1), at(p - n, -1), at(p - n, 1); strip(m, a, b, 'iron', True); strip(m, e, c, 'iron', True)
    if not FAR: strip(m, b, e, 'iron'); strip(m, c, a, 'iron')
BR, SHAPE = {}, {}                                              # brackets: places and shapes
def smooth(q, k=1.): return bend(np.array(q, float)*(100*k, 100), 8)/100
def ring(c, r, a=0., t=1., n=18): return [(c[0] + r*math.cos(a + i*math.tau*t/n), c[1] + r*math.sin(a + i*math.tau*t/n)) for i in range(n + 1)]
def bracket(m, x_, p, a, k, dz=0., long=False):
    """Flower bracket under a cantilever (112, 322): flat riveted straps that end in open Cs, a ring, two many-petalled rosettes facing out, deeply cut acanthus heads. o out from the post, z; k stretches it outwards."""
    if not FAR:
        BR.setdefault((k, dz, long), []).append((p, a))
        if len(BR[k, dz, long]) > 1: return                       # same shape again: main() places a copy
    q = Mesh(); w = .118; S = STRAPS + (ON if long else [])
    if FAR:
        for i in (0, 2, 11) + ((17, 19) if long else ()): s = smooth(S[i][0], k); n = min(len(s), 6 + 3*(S[i][2] == 1)); band(q, s[np.linspace(0, len(s) - 1, n).round().astype(int)], .11, 0, .035)
        heads = [([(x*k + r*(1, .80)[i % 2]*math.cos(i*math.pi/9), z + r*(1, .80)[i % 2]*math.sin(i*math.pi/9)) for i in range(18)], (x*k, z)) for x, z, r in DISCS + KNOBS]            # full heads, for the view along the bracket: flat flowers, leaves with five tips
        for x, z, t, l, r in LEAVES[:6]: o = [(p[-1], p[len(p)//2]) for p, _ in sorted(leaf(l, r), key=lambda p_: p_[0][-1][1])]; h = [(0, 0)] + [p for i, (tip, half) in enumerate(o) for p in ([tip] if i == 4 else [tip, (half + o[i + 1][1])/2])]; heads.append(([(x*k + a_*math.cos(t) - b_*math.sin(t), z + a_*math.sin(t) + b_*math.cos(t)) for a_, b_ in h], (x*k + .45*l*math.cos(t), z + .45*l*math.sin(t))))
        for h, (x, z) in heads: n = len(h); [q.add([(a_, 0, b_) for a_, b_ in h] + [(x, -g*.075, z)], [[i, (i + 1) % n, n][::g] for i in range(n)], 'iron', True) for g in (1, -1)]
        ca, sa = math.cos(a), math.sin(a); [card(x_, 'bracketlong' if long else 'bracket', Matrix(((ca*k, -sa, 0, p[0] - sa*o), (sa*k, ca, 0, p[1] + ca*o), (0, 0, 1, 28.8 + dz), (0, 0, 0, 1)))) for o in (-.055, 0, .055)]            # three pictures side by side fill the depth of the castings
        q.m = ['cast']*len(q.m); return m.join(turned(q, *p, a, dz))
    for i, (s, sh, end) in enumerate(S):
        P = smooth(s, k); W_ = np.full(len(P), w*sh); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; at = lambda t: np.array((np.interp(t, s_, P[:, 0]), np.interp(t, s_, P[:, 1])))
        if end: W_ = W_*np.clip(.45 + (s_[-1] - s_)/.10*.55, 0, 1)
        band(q, P, W_, 0, .012)
        for t in np.arange(.10, s_[-1] - .10, .36) if end != 2 else ():                            # pairs of rivets where the straps overlap
            c, e = at(t), at(t + .01) - at(t - .01); e = e/np.hypot(*e); n = np.array((-e[1], e[0])); [ball(q, (c[0] + g*n[0]*.007, y, c[1] + g*n[1]*.007), (.0085, .0085, .0085), 'cast', 4, 3) for g in (1, -1) for y in (-.026, .026)]; band(q, np.array([at(t - .035), at(t + .035)]), w*sh*1.05, 0, .024)
    x, z, r = RING; band(q, curl(x*k, z, r, 0, 360, 1., 18), w*.85, 0, .012)
    for i in range(4): t = (i + .5)*math.pi/2; band(q, curl(x*k + .056*math.cos(t), z + .056*math.sin(t), .047, 0, 360, 1., 9), w*.7, 0, .009)
    for x, z, r in DISCS: [rosette(q, (x*k, 0, z), r, g) for g in (1, -1)]
    for x, z, t, l, r in LEAVES: acanthus(q, (x*k, z), t, l, r)
    for x, z, t, l, r in ENDS(S, k): acanthus(q, (x, z), t, l, r, 1)
    for x, z, r in KNOBS:                                         # closed head of overlapping lobes at the end of the big acanthus
        n, h = 30, 9; v = [(x*k + r*1.15*math.cos(b)*math.cos(-.62) - r*f*math.sin(b)*math.sin(c)*math.sin(-.62), r*.95*f*math.sin(b)*math.cos(c), z + r*1.15*math.cos(b)*math.sin(-.62) + r*f*math.sin(b)*math.sin(c)*math.cos(-.62)) for j in range(h) for b in (math.pi*(.03 + .94*j/(h - 1)),) for i in range(n) for c in (i*math.tau/n + .9*j/h,) for f in ((.72, .97, .89, 1.05, .89, .97)[i % 6]*(1 + (.05 if (j + i//6) % 2 else 0)),)]            # five lobes, each with three flutes and a jagged edge
        q.add(v, [[j*n + i, (j + 1)*n + i, (j + 1)*n + (i + 1) % n, j*n + (i + 1) % n] for j in range(h - 1) for i in range(n)], 'cast', True)
    for z in (29.42, 29.86, 30.24): box(q, -.01, .016, -.075, .075, z - .05, z + .05, 'cast', 0, True); [ball(q, (.018, y_, z), (.012, .016, .016), 'cast', 6, 4) for y_ in (-.050, .050)]
    q.m = ['cast' if a_ == 'iron' else a_ for a_ in q.m]; SHAPE[k, dz, long] = q
def acanthus(m, c, a, l, r, lobes=5):
    """Flat, deeply notched acanthus leaf lying along a strap, one plate on each side of it, tips bent out or in (112, 322)."""
    ca, sa = math.cos(a), math.sin(a); n = 8; T = (-1, -.55, 0, .55, 1); H_ = .064 if l > .2 else .050
    for i, (q, w) in enumerate(leaf(l, r, lobes, n)):
        d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; s = np.linspace(0, 1, n); mid = i == lobes - 1; hi = H_ + .010*mid + ((.026, -.024)[i // 2 % 2] if not mid else -.028)*s**2            # lower pair curls out, upper pair and the middle tip in
        at = lambda j, e, y: (c[0] + (x := q[j, 0] - e*w[j]*d[j, 1])*ca - (z := q[j, 1] + e*w[j]*d[j, 0])*sa, y, c[1] + x*sa + z*ca)
        for g in (1, -1):
            m.add([at(j, e, g*(hi[j] + (-.024, .005, -.019, .005, -.024)[k]*min(1, w[j]/.022))) for j in range(n) for k, e in enumerate(T)], [[5*j + k, 5*j + k + 1, 5*j + k + 6, 5*j + k + 5][::-g] for j in range(n - 1) for k in range(4)], 'cast', True)
            m.add([at(n - 1, e, y) for e in (-1, 1) for y in (g*(hi[-1] - .024*min(1, w[-1]/.022)), 0.)], [[0, 1, 3, 2][::-g]], 'cast')            # end of the lobe
            for e in (-1, 1): m.add([at(j, e, y) for j in range(n) for y in (g*(hi[j] - .024*min(1, w[j]/.022)), 0.)], [[2*j, 2*j + 1, 2*j + 3, 2*j + 2][::g*e] for j in range(n - 1)], 'cast')
def rosette(m, c, r, g, up=.052, two=True):
    """Flat round flower facing side g: ten broad petals with a notched end and a hollow middle, seven smaller ones on top, a button (112, 322)."""
    T = (-1, -.5, 0, .5, 1)
    for count, size, h0, turn in ((10, 1., 0., 0.), (7, .56, .016, .2))[:1 + two]:
        for i in range(count):
            v = []; b = h0 + (.005 if i % 2 else 0)
            for q, h in ((.12, .0), (.48, .013), (.80, .016), (1., .004)):
                for k, e in enumerate(T): t = turn + (i + e*.52)*math.tau/count; p = r*size*q*(1 - (.13, .0, .09, .0, .13)[k]*(q > .9)); v.append((c[0] + p*math.cos(t), c[1] + g*(up + b + h - (.012, 0, .008, 0, .012)[k]*q), c[2] + p*math.sin(t)))
            m.add(v, [[5*j + k, 5*j + k + 1, 5*j + k + 6, 5*j + k + 5][::g] for j in range(3) for k in range(4)], 'cast', True)
            if size == 1: m.add([(p[0] if s_ else c[0] + (p[0] - c[0])*.90, p[1] if s_ else c[1], p[2] if s_ else c[2] + (p[2] - c[2])*.90) for p in v[15:] for s_ in (1, 0)], [[2*k, 2*k + 1, 2*k + 3, 2*k + 2][::-g] for k in range(4)], 'cast')            # rim: the two faces close at the middle
    ball(m, (c[0], c[1] + g*(up + .026), c[2]), (r*.13, .014, r*.13), 'cast', 8, 5)
def column(m, r0=.031, r1=.0145):
    """Twisted column of the middle deck, 2.93 m from foot to star: a flat bar wound up tight, 15.5 cm for half a turn (112)."""
    if FAR: return tube(m, [(0, 0, 0), (0, 0, 2.93)], .026, 'iron', 4)
    n, k = 190, 8; s = []; uv = []
    for i in range(n):
        z = .10 + 2.80*i/(n - 1); w = math.pi*z/.155; c_, s_ = math.cos(w), math.sin(w)
        for a in np.arange(k + 1)*math.tau/k: x_, y_ = r0*math.cos(a), r1*math.sin(a); s.append((x_*c_ - y_*s_, x_*s_ + y_*c_, z)); uv.append((a*.012, z/2))
    m.add(s, [[j*(k + 1) + i, j*(k + 1) + i + 1, (j + 1)*(k + 1) + i + 1, (j + 1)*(k + 1) + i] for j in range(n - 1) for i in range(k)], 'iron', True, uv=uv); lathe(m, [(.058, 0), (.058, .022), (.040, .035), (.044, .055), (.030, .075), (.026, .11)], (0, 0, 0), 'iron', 10); lathe(m, [(.020, 2.86), (.034, 2.885), (.030, 2.91), (.018, 2.93)], (0, 0, 0), 'iron', 8)
    for a in (0, math.pi/2):                                      # star: five pointed rays and a round button with pearls, two of them crosswise so that every side shows one
        for g in (1, -1):
            c, s_ = math.cos(a), math.sin(a); T = lambda x, y, z: (x*c - g*y*s_, x*s_ + g*y*c, z + 2.95); v = [(0, .020, 0)] + [f for i in range(5) for t in (math.pi/2 + i*math.tau/5,) for f in ((.034*math.cos(t - .5), .010, .034*math.sin(t - .5)), (.098*math.cos(t), .004, .098*math.sin(t)))]; m.add([T(*q) for q in v], [[0, 1 + i, 1 + (i + 1) % 10][::-g] for i in range(10)], 'iron')
            v = [(0, .036, 0)] + [(.036*math.cos(i*math.pi/6), .018, .036*math.sin(i*math.pi/6)) for i in range(12)]; m.add([T(*q) for q in v], [[0, 1 + i, 1 + (i + 1) % 12][::-g] for i in range(12)], 'iron', True); [ball(m, T(.027*math.cos(i*math.tau/8), .026, .027*math.sin(i*math.tau/8)), (.007, .007, .007), 'iron', 4, 3) for i in range(8)]
def colonnade(m, x, P, Z0, Z1, screen=True):
    """Row of twisted columns at the points P with the thin scrolled screen above."""
    for u, v in P:
        if FAR: q = Mesh(); column(q); q.v = [(u + a, v + b, Z0 + c) for a, b, c in q.v]; m.join(q)
        else: PUT.setdefault('column', []).append(Matrix.Translation((u, v, Z0)) @ Matrix.Diagonal((1, 1, (Z1 - .75 - Z0)/2.95, 1)))
    if screen: [put(x, 'screen', a, b, Z1 - .75) for a, b in zip(P, P[1:])]
def deck_rail(m, x, d, lattice, scroll):
    """Openwork railing round an upper deck, in the order of 112, 322 and 272: scroll panels on the straight parts, lattice between them and round the corner bays."""
    P = outline(d); P = P + P[:1]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(P), axis=0).T))]; dist = lambda u, v: s[int(np.hypot(*(np.array(P[:-1]) - (u, v)).T).argmin())]; e, v = d['e'], d['v']; c0 = s[-2]            # south-west corner -> east -> north-west -> back
    S = [(0, 0)] + [(u + d['w'], k) for u, k in ((-3.95, 1), (-1.0, 0), (.90, 1), (3.75, 0))]; mid = s[np.argmin(np.abs(np.array(P)[1:-2, 1])) + 1]; c = np.array(P[:-1]); i = len(c)//2; mid = s[i - 1] + (s[i] - s[i - 1])*.5
    cuts = S + [(mid - 1.47, 1), (mid + 1.47, 0)] + [(c0 - (d['w'] + u), k) for u, k in ((3.75, 1), (.90, 0), (-1.0, 1), (-3.95, 0))] + [(c0, 0), (c0 + v - 1.5, 1), (c0 + v + 1.4, 0), (s[-1], None)]
    for (a, k), (b, _) in zip(cuts, cuts[1:]): n = max(1, round((b - a)/CAST[(lattice, scroll)[k]]['p']*100)); q = along(P, (a, b), n); [put(x, (lattice, scroll)[k], g, h, d['z'] + .005, d['top'] - d['z'] - .025) for g, h in zip(q, q[1:])]
    tube(m, [(*q, d['top']) for q in P], L(.022, .03), 'iron', L(7, 3)); return P, s
STAIR = 19, math.tau*1.15, .72                                    # steps, turn, radius
def stair_piece(kind, h, pic=False):
    """One step of the spiral stair ('step': riser and scalloped band outside; 'paling': railing with pointed arches) from angle 0, its foot at z 0. pic: flat picture of it."""
    n, turn, r = STAIR; m = Mesh(); f = lambda e, z0, k: (lambda a, b, c: ((r + .02 + b)*math.cos((e + a/.52)*turn/n), (r + .02 + b)*math.sin((e + a/.52)*turn/n), (e + a/.52)*h + z0 + c*k))
    def one(name, g):
        if not pic: return cast(m, name, g)
        v0, dv, lo, hi, w, n_ = rows[name]; m.add([g(a, 0, b) for a, b in ((0, lo), (w, lo), (w, hi), (0, hi))], [[0, 1, 2, 3]], 'lace', uv=[(a/n_, v0 + b*dv) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    if kind == 'step': [one('stair', lambda a, b, c, j=j: (.07 + .32*j + a/.26*.32, b, .01 + c*(h - .03)/.205)) for j in range(2)]
    for e in (0, .5): one('stair', f(e, .19, -1.25)) if kind == 'step' else one('gothic', f(e, .18, 1.75))
    return m
def cage(m, x, at_, Z0, Z1):
    """Spiral stair in its cage (272, 360): slim fluted post, steps, thin rods from step to roof beam, hand rail."""
    n, turn, r = STAIR; h = (Z1 - Z0)/n; at = lambda t, q: (q*math.cos(t), q*math.sin(t))
    for i in range(n):
        t0, t1 = i*turn/n, (i + 1.10)*turn/n; z = Z0 + (i + 1)*h; tm = (t0 + t1)/2; slab(m, [at(t0, .03), at(t0, r), at(tm, r + .01), at(t1, r), at(t1, .03)], z - .018, z, top=L('cheq', 'iron')); FAR or lathe(m, [(.058, -.045), (.066, -.03), (.052, -.01), (.058, .012), (.046, .03)], (0, 0, z), 'iron', 10)
        for kind in ('step', 'paling')[:1 + (z + .95 < Z1)]:
            M = Matrix.Translation((*at_, Z0 + i*h)) @ Matrix.Rotation(t0, 4, 'Z')
            if FAR: q = stair_piece(kind, h, True); q.v = [tuple(M @ Vector(c)) for c in q.v]; x.join(q)
            else: PUT.setdefault(kind, []).append(M)
        for e in () if FAR else (0, .5): t = (i + e)*turn/n; tube(m, [(*at(t, r + .05), Z0 + (i + e)*h - .05), (*at(t, r + .05), Z1)], .0095, 'iron', 5)            # rods
    if FAR: return tube(m, [(0, 0, Z0), (0, 0, Z1)], .05, 'iron', 4)
    k = 16; v = [(.040*(1 - .16*(i % 2))*math.cos(i*math.tau/k), .040*(1 - .16*(i % 2))*math.sin(i*math.tau/k), z) for z in (Z0, Z1) for i in range(k)]; m.add(v, [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], 'iron', True)
    R = [(*at(t*turn, r + .02), Z0 + .18 + .74 + t*(Z1 - Z0)) for t in np.linspace(0, 1, 40)]; tube(m, [q for q in R if q[2] < Z1 - .05], .016, 'iron', 6); lathe(m, [(.05, 0), (.05, .05), (.03, .08), (.036, .3), (.028, .6), (.04, .85), (.03, .92), (0, .96)], (*at(-.08, r + .02), Z0), 'iron', 10)
def upper(m, x):
    """Middle deck, room, round stair cages, top deck."""
    a, b = D1, D2; Z0, Z1 = a['z'], 39.63
    q = [(-a['w'], -a['v']), (a['e'], -a['v']), (a['e'], a['v']), (-a['w'], a['v'])]; slab(m, q, 35.06, Z0 - .05, 'deck'); slab(m, outline(a, .02), Z0 - .07, Z0 + .005, top='cheq')
    slab(m, [(-b['w'], -b['v']), (b['e'] - .15, -b['v']), (b['e'] - .15, b['v']), (-b['w'], b['v'])], Z1, b['z'] - .05, 'deck', 'iron'); slab(m, outline(b, .02), b['z'] - .065, b['z'] + .005, top='cheq'); [slab(m, [(b['e'] - 1.80, g*3.36), (b['e'] - 1.80, g*2.0), (b['e'] - .15, g*2.0), (b['e'] - .15, g*3.36)], b['z'] - .60, b['z'] - .1) for g in (1, -1)]
    deck_rail(m, x, a, 'spear', 'swirl'); o, s = deck_rail(m, x, b, 'star', 'palm')
    if not FAR: tube(m, [(*p, b['top'] + .11) for p in o], .016, 'iron', 6); [tube(m, [(*p, b['z']), (*p, b['top'] + .11)], .014, 'iron', 6) for p in along(o, (0, s[-1]), round(s[-1]/1.3))]            # thin hand rail above the top railing, an upright every 1.3 m
    bx(m, -5.58, -3.77, 2.0, 3.10, Z0, Z0 + 2.40, 'kiosk'); bx(m, -5.62, -3.73, 2.0, 3.14, Z0 + 2.38, Z0 + 2.45, 'kiosk')            # light grey kiosk on the north-west corner (231, 2022)
    for u in (-5.58, -4.69, -3.81): bx(m, u, u + .04, 3.10, 3.12, Z0, Z0 + 2.38, 'kiosk')
    for v in (2.02, 2.54, 3.08): bx(m, -5.60, -5.58, v, v + .04, Z0, Z0 + 2.38, 'kiosk')
    for z in (.02, 1.0, 2.28): bx(m, -5.58, -3.77, 3.10, 3.115, Z0 + z, Z0 + z + .07, 'kiosk'); bx(m, -5.595, -5.58, 2.0, 3.10, Z0 + z, Z0 + z + .07, 'kiosk')
    bx(m, -5.55, -3.6, -2.0, 2.0, Z0, Z1); bx(m, 5.15, 5.275, -1.67, 1.67, Z0, Z1); core(m, -3.55, 5.1, .95, Z0, Z1, False)          # boarded west end, window front, panelled room behind the arcades
    for g in (1, -1):                                             # the room between them is open: two arcades to each side
        arc = bay(2, (Z0, 38.09, Z1)); m.join(turned(arc, 2.55, g*2.0, g*math.pi/2)); m.join(turned(arc, -2.07, g*2.0, g*math.pi/2))
        bx(m, -.62, 1.10, g*1.92, g*1.96, Z0, Z1); bx(m, 3.98, 4.04, g*1.63, g*2.0, Z0, Z1); bx(m, 4.0, 5.35, g*1.63, g*1.67, Z0, Z1)
        [girder(m, q_, (-3.66, g*2.04), [(0, Z1 - .14, Z1 + .02), (1, Z1 - .30, Z1 + .02)], .12) for q_ in ((-5.7, g*3.3), (-3.66, g*3.35), (-5.7, g*2.04))]; bx(m, -3.74, -3.56, g*1.98, g*2.10, Z0, Z1); bx(m, -3.92, -3.40, g*2.10, g*2.125, Z1 - .42, Z1 + .0); FAR or [ball(m, (-3.66 + e*.10, g*2.127, Z1 - .08 - .11*j), (.016, .012, .016), 'iron', 6, 4) for e in (-2, -1, 1, 2) for j in range(3)]            # struts meet at a bolted plate on the corner post
    bx(m, 5.51, 5.65, -3.38, 3.38, 39.70, 40.20); girder(m, (5.58, -3.38), (5.58, 3.38), [(0, 39.70, 40.20), (1, 39.70, 40.20)], 0, .144, 'deck')
    p = plate(2, 38.09, Z1); FAR or [capital(p, (i - 2)*.725, 38.09, 1., (i == 4) - (i == 0)) for i in range(5)]; FAR or [bx(p, -.12, -.05, (i - 2)*.725 - .035, (i - 2)*.725 + .035, Z0, 37.90) for i in range(5)]; p.v = [(o, y*1.03, z) for o, y, z in p.v]; m.join(turned(p, 5.47, 0, 0))            # two great arches of tracery over the windows (112)
    for v0, v1, n, o in ((-1.38, -.84, 1, 0), (-.68, .68, 2, -.05), (.84, 1.38, 1, 0)):      # casements 1 - 2 - 1, four panes to a leaf, the middle pair deeper (112)
        w = (v1 - v0)/n; bx(m, 5.35 + o, 5.352 + o, v0, v1, 36.60, 37.88, 'pane'); [bx(m, 5.27, 5.415, y - .05, y + .05, 36.55, 37.90) for y in (v0 - .04, v1 + .04)]
        for i in range(n):
            y = v0 + i*w; [bx(m, 5.35 + o, 5.392 + o, a, b, 36.62, 37.88) for a, b in ((y, y + .045), (y + w - .045, y + w))]; [bx(m, 5.35 + o, 5.392 + o, y, y + w, a, b) for a, b in ((36.60, 36.66), (37.83, 37.88))]; bx(m, 5.35 + o, 5.378 + o, y + w/2 - .011, y + w/2 + .011, 36.62, 37.88); bx(m, 5.35 + o, 5.378 + o, y, y + w, 37.24, 37.262)
    [bx(m, 5.27, 5.352, a, b, Z0, Z1) for a, b in ((-1.67, -1.42), (-.80, -.76), (.76, .80), (1.42, 1.67))]; bx(m, 5.27, 5.352, -1.67, 1.67, Z0, 36.52); bx(m, 5.27, 5.352, -1.67, 1.67, 37.95, Z1)
    bx(m, 5.27, 5.40, -1.62, 1.62, 37.88, 38.175); bx(m, 5.27, 5.43, -1.62, 1.62, 37.97, 38.0); bx(m, 5.27, 5.44, -1.62, 1.62, 36.50, 36.60)            # flat painted beam under the yellow fields, sill
    for v in (-1.12, -.37, .37, 1.12): m.add([(5.36, v - .33, 38.17), (5.36, v + .33, 38.17), (5.36, v + .33, 38.46), (5.36, v - .33, 38.46)], [[0, 1, 2, 3]], 'yellow')       # yellow panels in the arches
    if not FAR:                                               # board walls
        for v in np.arange(-1.95, 2, .15): bx(m, -5.557, -5.54, v - .007, v + .007, Z0, Z1)
        for u in [*np.arange(-5.5, -3.6, .15), *np.arange(-.55, 1.1, .15)]: [bx(m, u - .007, u + .007, g*(1.99 if u < -3 else 1.95), g*(2.007 if u < -3 else 1.967), Z0, Z1) for g in (1, -1)]
    colonnade(m, x, [(-5.68, v) for v in (1.31, .615, -.08, -.775, -1.47)], Z0, Z1); colonnade(m, x, [(5.50, v) for v in (-1.49, -.745, 0, .745, 1.49)], Z0, Z1)
    for g in (1, -1):
        for u0, u1 in ((1.06, 4.05), (-3.55, -.60)): colonnade(m, x, [(u, g*3.25) for u in np.linspace(u0, u1, 5)], Z0, Z1)
        if g < 0 or FAR: line_up(x, 'screen', (-.60, g*3.25), (1.06, g*3.25), Z1 - .75)
        else: [bx(m, -.60, 1.06, 3.243, 3.257, z, z + .03) for z in (Z1 - .68, Z1 - .05)]; [bx(m, c - .006, c + .006, 3.244, 3.256, Z1 - .68, Z1 - .03) for c in np.linspace(-.58, 1.04, 28)]            # hanging panel of thin upright bars (322)
        q = Mesh(); cage(q, x, (4.70, g*2.52), Z0 + .02, 39.74); CAGE.append((4.70, g*2.52)); FAR and m.join(turned(q, 4.70, g*2.52, 0)); SHAPE['cage'] = q            # wholly behind the riveted beam, ends at its lower edge (112)
    if not FAR:                                                   # floodlights where 112 shows them, small, on thin arms
        flood(m, (b['e'] + .06, -.50), (1, 0), b['z'] - .06, 1.0); flood(m, (a['e'] + .06, .02), (1, 0), Z0 - .05, .70); tube(m, [(a['e'] + .10, .06, Z0 + .55), (a['e'] + .06, .06, a['top'])], .007, 'dark', 5); [flood(m, (4.95 + 1.28*math.cos(w), g*(2.55 + 1.28*math.sin(w))), (math.cos(w), g*math.sin(w)), Z0 - .05, h_, .9) for g in (1, -1) for w, h_ in ((1.05, .52), (1.75, .78))]            # two at each side, on the round corners (112)
       
    P = np.array(outline(b, -.035)); P = np.vstack([P, P[:1]]); z = b['z']; [strip(m, *[[(*p, h) for p in q] for h in (z, z + .145)], 'inner') for q in (P, P[::-1])]            # dark kerb behind the long ovals of the lowest row: from the street a row of black openings (112)
CAGE = []
def walkway(m, x):
    """Bridge to Carmo on two riveted girders."""
    bx(m, WE, -SU, -WV, WV, 31.16, 31.30, 'dark'); sheet(m, WE, -SU, -WV, WV, 31.302, 'floor')
    for g in (1, -1):
        e = g*WV; prof = [((u + SU)/(WE + SU), z, 31.32) for u, z in WB]; girder(m, (-SU, e), (WE, e), prof, .30)
        P = [-SU] + WP + [WE]; [rail(m, x, (a_, e), (b_, e), 31.40, ZH, 'walk') for a_, b_ in zip(P, P[1:])]; bx(m, WE, -SU, e - .02, e + .02, 31.30, 31.41); FAR or [bx(m, u - .02, u + .02, g*(WV + .24), g*(WV + .309), ZE - .135, ZE + .018) for u in np.arange(-26.5, -8, 1.95)]
        for u in WP:
            bx(m, u - .045, u + .045, e - .035, e + .035, 31.30, ZE); zb = np.interp(-u, [-p[0] for p in WB], [p[1] for p in WB]); bx(m, u - .05, u + .05, e + g*.02, e + g*.10, zb, 31.32); FAR or m.add([(u - g*.09, e + g*.102, zb), (u + g*.09, e + g*.102, zb), (u + g*.09, e + g*.102, 31.32), (u - g*.09, e + g*.102, 31.32)], [[0, 1, 2, 3][::-1]], 'flange', uv=[(zb, 0), (zb, 1), (31.32, 1), (31.32, 0)])
        m.add([(-EU, g*(WV + .28), ZE + .01), (WE, g*(WV + .28), ZE + .01), (WE, 0, 34.88), (-6.25, 0, 34.88)], [[0, 1, 2, 3][::g]], 'iron'); bx(m, WE, -EU + .03, g*(WV + .24), g*(WV + .30), ZE - .13, ZE + .01)            # same height as the eave of the platform, the ridge runs into its roof
    U = [-SU - .2] + WP + [WE + .1]; low = lambda u: np.interp(-u, [-p[0] for p in WB], [p[1] for p in WB])            # open dark underside with rust-red beams and braces (231, 322)
    for i, u in enumerate(U): girder(m, (u, -WV), (u, WV), [(0, low(u) + .22, low(u) + .44), (1, low(u) + .22, low(u) + .44)], .10, .02, 'inner')
    for a_, b_ in zip(U, U[1:]): girder(m, (a_, WV*.94), (b_, -WV*.94), [(0, low(a_) + .05, low(a_) + .13), (1, low(b_) + .05, low(b_) + .13)], .10, .012, 'rust')            # one rust-brown diagonal per bay, all the same way (322)
    for g in (1, -1): Q = [(-SU, 0)] + [(u, 0) for u, z in WB[1:]]; E = [z - .002 for u, z in WB]; m.add([(u, g*WV + s_*.15, z) for (u, _), z in zip(Q, E) for s_ in (-1, 1)], [[2*i, 2*i + 1, 2*i + 3, 2*i + 2][::-1] for i in range(len(Q) - 1)], 'bridge', uv=[(u + SU, s_) for u, _ in Q for s_ in (0, 1)]); FAR or [bx(m, u - .012, u + .012, g*WV + s_*.150, g*WV + s_*.160, low(u) - .004, low(u) + .020, 'bridge') for u in np.arange(-27.8, -7.5, .115) for s_ in (-1, 1)]; FAR or [m.add([(u, g*WV + s_*.152, z + e) for (u, _), z in zip(Q, E) for e in (-.012, .034)], [[2*i, 2*i + 1, 2*i + 3, 2*i + 2][::s_] for i in range(len(Q) - 1)], 'bridge', uv=[(u + SU, e) for u, _ in Q for e in (0, .4)]) for s_ in (-1, 1)]            # the flange seen from below, a rivet every 8 to 11 cm along both edges
    m.add([(-EU + .02, -WV - .28, ZE - .03), (WE, -WV - .28, ZE - .03), (WE, WV + .28, ZE - .03), (-EU + .02, WV + .28, ZE - .03)], [[0, 1, 2, 3][::-1]], 'eave')            # dark underside, net and frieze stand light against it (322, 245)
    FAR or [lathe(m, [(0, -.075), (.14, -.070), (.24, -.045), (.27, -.015), (.29, 0)], (u, 0, ZE - .035), 'lamp', 20) for u in (-9.4, -13.4, -17.3, -21.2, -25.1)]            # big round lamps
    if not FAR: [bx(m, u - .02, u + .02, -WV, WV, ZE - .055, ZE - .03, 'dark') for u in WP]            # joints of the ceiling
def brace(m):
    """West face under the walkway: riveted girder with two crosses over the whole width (085, 322)."""
    u = -HU - .13; bar = lambda v0, z0, v1, z1, h, o=0.: girder(m, (u + o, v0), (u + o, v1), [(0, z0 - h/2, z0 + h/2), (1, z1 - h/2, z1 + h/2)], 0, .03, 'iron')
    bx(m, -HU - .08, -HU - .06, -HV, HV, 29.80, SOF, 'dark'); girder(m, (u, HV + .12), (u, -HV - .12), [(0, 29.42, 29.80), (1, 29.42, 29.80)], .14, .05); girder(m, (u, HV), (u, -HV), [(0, SOF - .16, SOF), (1, SOF - .16, SOF)], .10, .04)
    for g in (1, -1):
        bar(0, 29.88, g*1.5, 30.84, .13, .035); bar(0, 30.84, g*1.5, 29.88, .13)
        girder(m, (u - .03, g*(HV + .05)), (u - .03, g*1.25), [(0, 29.78, SOF), (.30, 29.78, SOF), (.62, 30.12, SOF), (1, 30.86, SOF)], .07, .03, 'iron')            # gusset at the pier
    bx(m, u - .075, u - .03, -.26, .26, 29.66, 30.02); bx(m, u - .06, u - .02, -.22, .22, 30.72, SOF); FAR or [ball(m, (u - .078, y, z), (.012, .020, .020), 'iron', 6, 4) for y in (-.21, -.105, 0, .105, .21) for z in (29.71, 29.79, 29.97)]; FAR or [ball(m, (u - .05, g*y, z), (.012, .017, .017), 'iron', 6, 4) for g in (1, -1) for y, z in [(1.98, z_) for z_ in np.arange(29.9, 30.95, .13)] + [(1.42 - .02*j, 30.90) for j in (0, 6, 12)]]
def pillar(m):
    """Concrete ladder under the walkway."""
    b, zt, k = 2.82, 29.42, 2.42; w = 3.7; holes = []; z = 28.75
    while z - k > 4.6: a, c, d = .70, w - .70, .45; lo = z - k - 4; hi = z - 4; holes.append([(a + d, lo), (c - d, lo), (c, lo + d), (c, hi - d), (c - d, hi), (a + d, hi), (a, hi - d), (a, lo + d)]); z -= b
    q = pierced(holes, w, zt - 4, .92, 'concrete'); m.join(turned(q, -16.29, 0, 0, 4.0))
    for g in (1, -1):                                             # round hinge in a cast shoe under each girder, three-cornered plates beside it (231)
        v = g*WV; tube(m, [(-16.75, v - .14, 29.62), (-16.75, v + .14, 29.62)], .17, 'iron', L(20, 8), True); FAR or [tube(m, [(-16.75, v + s*.14, 29.62), (-16.75, v + s*.17, 29.62)], .055, 'iron', 10, True) for s in (1, -1)]; bx(m, -17.05, -16.45, v - .22, v + .22, 29.40, 29.50)
        for s in (1, -1): q = [(-16.75 + s*.13, 29.50), (-16.75 + s*.28, 29.50), (-16.75 + s*.85, 29.78), (-16.75 + s*.85, 29.86), (-16.75 + s*.10, 29.80)]; [m.add([(u, v + o, z) for u, z in q], [list(range(5))[::e*s]], 'iron') for o, e in ((-.08, 1), (.08, -1))]; m.add([(u, v + o, z) for o in (-.08, .08) for u, z in q], [[i, i + 1, i + 6, i + 5][::-s] for i in range(4)], 'iron')

# ---------- assembly ----------
def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    coll = bpy.data.collections.new('lift'); bpy.context.scene.collection.children.link(coll); mats = materials(); made = []
    def make(mesh, name): ob = build(mesh, 'lift_' + name, coll, mats, autouv, lightmap=False); made.append(ob); return ob
    solid, lace, wood = Mesh(), Mesh(), Mesh(); shaft(solid); base(solid); terrace(solid, lace); platform(solid, lace); upper(solid, lace); walkway(solid, lace); brace(solid); pillar(solid); cabins(wood)
    if FAR:
        solid.join(wood)
        for k in range(6):
            b = bay(k); [solid.join(turned(b, u, v, a)) for u, v, a, w in FACES]
        make(solid, 'body'); make(lace, 'lace')
    else:
        for n, part in solid.split(lambda mat, c: 'walkway' if c[0] < -SU - .02 else 'steps' if mat in ('stone', 'riser') else 'shaft' if c[2] < 28.5 else 'platform' if c[2] < 35.07 else 'upper').items(): make(part, n)
        make(lace, 'lace'); make(wood, 'cabins')
        for k in range(6):
            ob = make(bay(k), f'bay{k}')
            for i, (u, v, a, w) in enumerate(FACES): c = ob if not i else ob.copy(); i and (coll.objects.link(c), made.append(c)); c.matrix_world = Matrix.Translation((u, v, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((1, w/2.9, 1, 1))
        for i, (key, q) in enumerate((k_, q_) for k_, q_ in SHAPE.items() if k_ != 'cage'):
            ob = make(q, f'bay_bracket{i}')
            for n, (p, a) in enumerate(BR[key]): c = ob if not n else ob.copy(); n and (coll.objects.link(c), made.append(c)); c.matrix_world = Matrix.Translation((*p, key[1])) @ Matrix.Rotation(a, 4, 'Z')
        for ob in (make(SHAPE['cage'], 'bay_cage'),): c = ob.copy(); coll.objects.link(c); made.append(c); ob.matrix_world, c.matrix_world = (Matrix.Translation((*p, 0)) for p in CAGE)
        for name, places in PUT.items():
            q, far = Mesh(), Mesh(); h = (39.74 - D1['z'] - .02)/STAIR[0]; q = stair_piece(name, h) if name in ('step', 'paling') else q; column(q) if name == 'column' else name in CAST and cast(q, name, lambda *c: c)
            if name == 'column': tube(far, [(0, 0, 0), (0, 0, 2.93)], .026, 'iron', 5)
            elif name in CAST: card(far, name)
            else: far = stair_piece(name, h, True)
            ob = make(q, 'iron_' + name); lo = make(far, 'card_' + name); lo.hide_render = True; lo.matrix_world = PLACE @ places[0]
            for i, M in enumerate(places): c = ob if not i else ob.copy(); i and (coll.objects.link(c), made.append(c)); c.matrix_world = M
    bpy.context.view_layer.update(); tris = {}
    for o in made:
        o.data.calc_loop_triangles(); tris[o.name] = len(o.data.loop_triangles)
        if o.name.startswith(('lift_bay', 'lift_iron')): o.matrix_world = PLACE @ o.matrix_world
        elif not o.name.startswith('lift_card'): o.data.transform(PLACE)
    print('TRIS', sum(tris.values()), {k: v for k, v in tris.items() if '.' not in k})
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/f'{NAME}.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(HERE/f'{NAME}.glb'), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=82, export_tangents=False)
    if NAME == 'part': from pack import pack; pack(HERE/f'{NAME}.glb')          # not the far one: far.js melts it into one, and three single bytes in a row are slow for the graphics card
    print('GLB', round((HERE/f'{NAME}.glb').stat().st_size/1e6, 2), 'MB')
if __name__ == '__main__': main()
