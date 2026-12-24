# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared street pieces, drawn once with the kit in parts/buildings (imported read-only) and written to city/shared/pieces.bin.gz + pieces.json.
python3 tools/slot.py blender -b --python-exit-code 1 --python city/pieces.py [-- piece,piece]      only the named pieces are drawn again, the rest comes from city/cache
Local frame as in the kit: o out of the wall, y right, z up, z = 0 at the sill, balcony floor or pavement. A piece has parts:
  fac    stonework that the browser melts into the house wall, so it shares the wall's dirt     solid  everything else that is opaque
  glass  upstairs panes (uv inside the window, colour red = pane number)                        pane   see-through shop glass
Vertex, 20 bytes: position 3 x uint16 in the piece's box, normal 2 x int8 (octahedral), colour 4 x uint8 (square root of the linear colour, then shade),
kind 4 x uint8 (detail map, roughness, 0 plain / 1 metal / 2 colour is light, takes the house's colour), uv 2 x uint16 (0..1)."""
import sys, pathlib, math, json, gzip, hashlib, pickle, random, time, bpy, numpy as np; HERE = pathlib.Path(__file__).resolve().parent; KIT = HERE.parent / 'parts/buildings'
sys.dont_write_bytecode = True; sys.path.insert(0, str(KIT)); from mathutils.bvhtree import BVHTree; from mathutils import Vector
import mesh, elements, fronts, tex, mats; from mesh import *; from elements import *; from fronts import C, G, glazing, leaf, room, goods, spot_items, rail_of_clothes, pendant, lights, TABLE, CHAIR, parasol_open, turned
import drape; drape.CACHE = HERE / 'cache'; (HERE / 'cache').mkdir(exist_ok=True); (HERE / 'shared').mkdir(exist_ok=True)
ONLY = set(sys.argv[sys.argv.index('--') + 1].split(',')) if '--' in sys.argv else None
bpy.ops.wm.read_factory_settings(use_empty=True); MATS = mats.materials(); T0 = time.time()
LAYER = dict(stone=1, edge=1, marble=1, plaster=2, clay=3, wood=4, wares=5); BASE = dict(stone='d5d1c8', edge='cdc6b8', marble='ddd8cc', plaster='dcd5bf', clay='b4694a', wood='6a341b', cloth='e4e1d8', rattan='c9a672')      # mean colours of the kit's maps
TINTED = {'green', 'greeniron', 'house'}      # these take the colour the data file gives the house
def look(name):
    """linear colour, roughness, kind, detail layer, tinted?"""
    if name == 'house': return (1, 1, 1), .42, 0, 0, 255
    p = MATS[name].node_tree.nodes['Principled BSDF'].inputs; c = C(BASE[name]) if name in BASE else (1, 1, 1) if name == 'wares' or MATS[name].get('tint') else tuple(p['Base Color'].default_value)[:3]
    e = p['Emission Strength'].default_value; em = tuple(p['Emission Color'].default_value)[:3]; ec = MATS[name].node_tree.nodes['Principled BSDF'].inputs['Emission Color']
    lit = name in ('cove', 'covewarm', 'glow', 'opal', 'cool', 'lit'); r = .62 if name in ('stone', 'edge') else p['Roughness'].default_value
    return (tuple(v * e for v in em) if lit else (1, 1, 1) if name in TINTED else c), r, 2 if lit else 1 if p['Metallic'].default_value > .5 else 0, LAYER.get(name, 0), 255 if name in TINTED else 0

# ---------------------------------------------------------------- shade: what every corner sees of the light, by casting rays
def rays(n): u = (np.arange(n) + .5) / n; a = np.arange(n) * 2.3999632; return np.stack([np.sqrt(u) * np.cos(a), np.sqrt(u) * np.sin(a), np.sqrt(1 - u)], 1)
DIRS, FINE = rays(40), rays(160)
DAY = np.array([.30, .31, .33])      # what a room sees of the street through its opening
def tris(m):
    P = np.array(m.v, float); return P, [np.array([m.v[a] for a in f], float) for f in m.f]
def newell(p): q = np.roll(p, -1, 0); n = np.cross(p, q).sum(0); return n / (np.linalg.norm(n) + 1e-12)
def pack(m, inside=False, extra=None, reach=1.6):
    """Mesh -> vertex rows. inside: rooms get their finished light (lamps + daylight + one bounce); everything else gets shade 0..1. extra: Mesh that throws shade but is not drawn."""
    P, polys = tris(m); nf = [newell(p) for p in polys]; vn = np.zeros_like(P)
    for f, p, n in zip(m.f, polys, nf): a = np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) + 1e-9; vn[f] += n * a
    vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; L = {k: look(k) for k in set(m.m)}; V = list(map(tuple, P)); F = [list(f) for f in m.f]; own = list(range(len(F))); see = [k not in ('shopglass', 'glass', 'lampglass') for k in m.m]
    keep = [i for i in own if see[i]]; bf = [F[i] for i in keep]
    if extra: n0 = len(V); V += [tuple(p) for p in extra.v]; bf += [[n0 + a for a in f] for f in extra.f]
    bvh = BVHTree.FromPolygons(V, bf) if bf else None; col = [np.array(L[k][0]) for k in m.m]; tint = np.array(m.t, float); done = {}; rows, idx, seen = [], [], {}
    fc = [col[i] * tint[m.f[i]].mean(0) for i in keep] + [np.array([.4, .38, .33])] * (len(extra.f) if extra else 0); lit = [L[m.m[i]][2] == 2 for i in keep] + [False] * (len(extra.f) if extra else 0)
    def light(p, n, room_, at):      # in rooms one value per corner, shared by the squares round it: otherwise walls look like patchwork
        k = (*np.round(at if room_ else p, 3), *np.round(n, 1), room_)
        if k in done: return done[k]
        t = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0)); t /= np.linalg.norm(t); b = np.cross(n, t); s = np.zeros(3); D = (FINE if room_ else DIRS) @ np.stack([t, b, n]); o = Vector(p + n * .004)
        for d in D:
            hit = bvh.ray_cast(o, Vector(d), 12 if room_ else reach); j = hit[2]
            if room_: s += DAY if j is None else fc[j] if lit[j] else fc[j] * .22
            else: s += 1 if j is None else .15 + .75 * min(1, hit[3] / reach) ** 1.0
        done[k] = s / len(D); return done[k]
    for i, (f, p) in enumerate(zip(m.f, polys)):
        c, rough, kind, layer, tk = L[m.m[i]]; ctr = p.mean(0); uv = m.uv.get(i); gl = m.m[i] in ('glass', 'shopglass', 'lampglass'); room_ = inside and ctr[0] < -.40 and kind != 2; ids = []
        for j, a in enumerate(f):
            n = vn[a] if m.s[i] else nf[i]; n = n if np.dot(n, nf[i]) > .1 else nf[i]; q = p[j] + (ctr - p[j]) * min(.3, .03 / (np.linalg.norm(ctr - p[j]) + 1e-9)); g = np.ones(3) if gl or kind == 2 or bvh is None else light(q, n, room_, p[j])
            rgb = np.array(c) * tint[a] if kind != 2 else np.array(c); sh = 1.
            if room_: rgb = rgb * g; kd = 2
            else: kd = kind; sh = float(g[0])
            if kd == 2: rgb = rgb / 4      # light: stored to 4
            ax = n / (np.abs(n).sum() + 1e-12); ox, oy = (ax[0], ax[1]) if ax[2] >= 0 else ((1 - abs(ax[1])) * (1 if ax[0] >= 0 else -1), (1 - abs(ax[0])) * (1 if ax[1] >= 0 else -1)); u = uv[j] if uv else (0, 0)
            row = (*np.round(p[j], 4), round(ox * 127), round(oy * 127), *(int(round(255 * math.sqrt(min(1, max(0, v))))) for v in rgb), int(round(255 * sh)), layer, int(rough * 255), kd, tk, round(min(1, max(0, u[0])) * 65535), round(min(1, max(0, u[1])) * 65535))
            if row not in seen: seen[row] = len(rows); rows.append(row)
            ids.append(seen[row])
        if len(f) < 5: idx += [t for j in range(1, len(f) - 1) for t in (ids[0], ids[j], ids[j + 1])]
        else:
            from mathutils.geometry import tessellate_polygon
            tr = tessellate_polygon([[Vector(v) for v in p]])
            for t in tr: t = list(t); idx += [ids[k] for k in (t if np.dot(np.cross(p[t[1]] - p[t[0]], p[t[2]] - p[t[0]]), nf[i]) > 0 else t[::-1])]
    return np.array(rows, float).reshape(-1, 15), np.array(idx, np.uint32)
def decimate(m, ratio):
    """Light version of a heavy shape: Blender's decimate, one material at a time so colours stay."""
    out = Mesh()
    for name, sub in m.split(lambda mat, c: mat).items():
        me = bpy.data.meshes.new('d'); me.from_pydata(sub.v, [], sub.f); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.array(sub.t, float), np.ones(len(sub.v))].ravel()); ob = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(ob)
        w = ob.modifiers.new('w', 'WELD'); w.merge_threshold = .0005; d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = ratio if len(sub.f) > 60 else 1; r = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); t = np.zeros(len(r.vertices) * 4); a = r.color_attributes[0]
        if a.domain == 'POINT': a.data.foreach_get('color', t)
        out.add([v.co[:] for v in r.vertices], [list(p.vertices) for p in r.polygons], name, False, t.reshape(-1, 4)[:, :3].tolist() if len(t) else (1, 1, 1)); bpy.data.objects.remove(ob)
    return out
def cut(m, size=.45):
    """Split big quads so that light painted on corners has corners to live on."""
    o = Mesh()
    for i, (f, mat, sm) in enumerate(zip(m.f, m.m, m.s)):
        p = np.array([m.v[a] for a in f], float); t = np.array([m.t[a] for a in f], float); nu, nv = (max(1, math.ceil(max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[3])) / size)), max(1, math.ceil(max(np.linalg.norm(p[3] - p[0]), np.linalg.norm(p[2] - p[1])) / size))) if len(f) == 4 else (1, 1)
        if nu * nv == 1 or i in m.uv: o.add(p.tolist(), [list(range(len(f)))], mat, sm, t.tolist(), m.uv.get(i)); continue
        w = [((1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b) for b in np.linspace(0, 1, nv + 1) for a in np.linspace(0, 1, nu + 1)]; w = np.array(w); k = nu + 1
        o.add((w @ p).tolist(), [[r * k + c, r * k + c + 1, (r + 1) * k + c + 1, (r + 1) * k + c] for r in range(nv) for c in range(nu)], mat, sm, (w @ t).tolist())
    return o

# ---------------------------------------------------------------- the pieces. Each returns {part: Mesh}, light parts or None, options for pack
quad = lambda m, o, y0, y1, z0, z1, mat, t=(1, 1, 1): m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat, tint=t)
def hood(m, w, h, rise, t, plain=False, key=False, deep=1):
    """Moulded stone band round an arched opening, with the corners above the arch filled (photo 232)."""
    a = w / 2; top = arc(-a, a, h - rise, rise, 6 if plain else 14); top = sorted(top, key=lambda p: p[0]); P = np.array([(-a, 0)] + top + [(a, 0)], float); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; q = np.vstack([d[:1], d[:-1] + d[1:], d[-1:]]); q /= np.linalg.norm(q, axis=1)[:, None]; N = np.stack([-q[:, 1], q[:, 0]], 1); N[0] = (-1, 0); N[-1] = (1, 0)
    prof = [(-.22, 0), (.07, 0), (.07, t), (0, t)] if plain else [(-.22, 0), (.045, 0), (.085, .12 * t), (.085, .30 * t), (.05, .38 * t), (.05, .66 * t), (.13, .76 * t), (.15, .92 * t), (.10, t), (0, t)]; prof = [(o * deep if o > .06 else o, r) for o, r in prof]; rows = [[(o, *(p + n * r)) for p, n in zip(P, N)] for o, r in prof]
    for x, y in zip(rows, rows[1:]): strip(m, x, y, 'stone')
    strip(m, [(.004, y, z) for y, z in top], [(.004, y, h + .03) for y, z in top], 'stone')
    if key: m.join(tinted_key(t, h))
def tinted_key(t, h):
    k = Mesh(); prism(k, [(-.09, h - .06), (.09, h - .06), (.15, h + t + .10), (-.15, h + t + .10)], 0, .20, 'stone', .015); ball(k, (.20, 0, h + t * .55), (.06, .07, .12), 'stone', 8, 6); return k
def win(w, h, rise=0, surround='eared', sill=True, brown=False, band=0, key=False, deep=1, **kw):      # band: width of the moulding round an arch
    b = Building('w', -3, 3, 9); b.fac = 'stone'; rnd.seed(5); window(b, 0, 0, h, w, rise, 'none' if band else surround, sill=sill, cell=0, **kw); band and hood(b.m, w, h, rise, band, key=key, deep=deep); m, panes = sash(w, h, rise, **kw); a = w / 2
    paint = lambda x: 'house' if x == 'green' or brown and x == 'white' else x; s = Mesh(); s.join(m); s.m = [paint(x) for x in s.m]; g = Mesh(); r = random.Random(7)
    for i, (y0, y1, z0, z1) in enumerate(panes): t, u = r.gauss(0, .003), r.gauss(0, .003); g.add([(-.17 + t * j + u * k, y, z) for j, k, y, z in ((-1, -1, y0, z0), (1, -1, y1, z0), (1, 1, y1, z1), (-1, 1, y0, z1))], [[0, 1, 2, 3]], 'glass', tint=((i + .5) / len(panes),) * 3, uv=[(.02 + .96 * (.5 + y / w), .01 + .98 * z / h) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))])
    back = Mesh(); wall(back, -2, 2, -1, h + 1, [(-a, a, 0, h)], 'stone'); quad(back, -.2, -a, a, 0, h, 'stone')
    # light version: the same outlines as flat strips
    ls, lg, lf = Mesh(), Mesh(), Mesh(); f = kw.get('frame', 'green'); f = 'house' if f == 'green' else f; W = 'house' if brown else 'white'; tr = kw.get('trans', .32); zm = h * (1 - tr); quad(lg, -.17, -a, a, 0, h, 'glass', (.3, .3, .3)); lg.uv[0] = [(.02, .01), (.98, .01), (.98, .99), (.02, .99)]
    for y0, y1, z0, z1, mat in ((-a, -a + .05, 0, h, f), (a - .05, a, 0, h, f), (-a, a, h - .05 - rise * .5, h, f), (-a, a, 0, .05, f), (-a, a, zm - .05, zm + .04, W), (-.06, .06, 0, h, W), (-a + .05, -a + .11, 0, h, W), (a - .11, a - .05, 0, h, W)): quad(ls, -.14, y0, y1, z0, z1, mat)
    n = kw.get('rows', 2); pn = kw.get('panel', 0)
    if pn: quad(ls, -.139, -a, a, 0, pn, W)
    for i in range(1, n): z = pn + (zm - pn) * i / n; quad(ls, -.145, -a, a, z - .015, z + .015, W)
    t = .2; e = t + .05
    if band: hood(lf, w, h, rise, band, True, deep=deep); sill and box(lf, -.2, .06, -a - .1, a + .1, -.12, 0, 'stone', 0, True)
    else:
     for y0, y1, z0, z1 in ((-a - t, -a, 0, h), (a, a + t, 0, h), (-a - e, a + e, h - rise, h + .25), *(((-a - e, a + e, -.16, 0),) if sill else ())): box(lf, -.2, .045, y0, y1, z0, z1, 'stone', 0, True)
    return dict(fac=b.m, solid=s, glass=g), dict(fac=lf, solid=ls, glass=lg), dict(extra=back)
def tri():
    """Three narrow arched lights in one opening of 3.9 x 2.95 m, middle bay of the Internacional (photo 232)."""
    out = None
    for i, y in enumerate((-1.35, 0, 1.35)):
        one = win(1.0, 2.62, .30, sill=False, rows=3, trans=.26, panel=.4, band=.18)
        if out is None: out = ({k: Mesh() for k in one[0]}, {k: Mesh() for k in one[1]})
        for a, b in zip(out, one[:2]): [a[k].join(b[k], (0, y, 0)) for k in b]
    for m in (out[0]['fac'], out[1]['fac']): box(m, -.2, .05, -1.98, 1.98, 2.78, 2.98, 'stone', .015, True); box(m, 0, .32, -2.05, 2.05, 2.98, 3.12, 'stone', .02, True); box(m, 0, .20, -2.0, 2.0, 2.90, 2.98, 'stone', .02, True); [box(m, -.2, .02, y - .2, y + .2, 0, 2.8, 'stone', 0, True) for y in (-.675, .675)]
    back = Mesh(); wall(back, -3, 3, -1, 4, [(-1.95, 1.95, 0, 2.95)], 'stone'); return *out, dict(extra=back)
def dormstone():      # arched stone dormer of the Internacional
    w, h, r, t = 1.0, 1.75, .42, .24; near, far, _ = win(w, h, r, sill=False, rows=2, trans=.3, band=t, key=True); res = []
    for part, plain in ((near, False), (far, True)):
        m = part.pop('fac'); o = Mesh(); top = sorted(arc(-w / 2, w / 2, h - r, r, 6 if plain else 14)); P = [(-w / 2 - t, 0), (-w / 2 - t, h - r)] + [(y * (1 + 2 * t / w), h - r + (z - h + r) * (r + t) / r) for y, z in top[1:-1]] + [(w / 2 + t, h - r), (w / 2 + t, 0)]; strip(o, [(.02, *p) for p in P], [(-2.0, *p) for p in P], 'stone', tint=(.8, .8, .8)); box(o, -.2, .16, -w / 2 - t - .05, w / 2 + t + .05, -.14, 0, 'stone', .02, True); m.join(o); m.join(part['solid']); res.append(dict(solid=m, glass=part['glass']))
    return *res, {}
def bell(w, out, bow, th):
    """The belly under a bowed balcony: stone running back to the wall, with a drop in the middle, and scrolls in the railing."""
    def f(m):
        u = np.linspace(-1, 1, 15); rows = [[((out + bow * (1 - v * v)) * so - .03 * (so > .9), v * w / 2 * sy, -th - dz) for v in u] for so, sy, dz in ((.98, .985, 0), (.95, .96, .07), (.86, .90, .10), (.80, .86, .22), (.60, .74, .36), (.34, .60, .46), (.0, .50, .52))]
        for a, b in zip(rows, rows[1:]): strip(m, b, a, 'stone', True)
        ball(m, (.24, 0, -th - .50), (.10, .11, .13), 'stone', 10, 6); ball(m, (.24, 0, -th - .64), (.05, .05, .07), 'stone', 8, 5)
        for v in np.linspace(-.86, .86, 9):
            o, y = out - .07 + bow * (1 - v * v), v * w / 2
            for s in (-1, 1): tube(m, [(o, y + s * .10 + s * .085 * (1 - .75 * k) * math.cos(3.5 * math.pi * k), .50 + s * .16 + s * .085 * (1 - .75 * k) * math.sin(3.5 * math.pi * k)) for k in np.linspace(0, 1, 13)], .007, 'house', 3, up=(1, 0, 0))
    return f
def curls(m):      # scrolls in one metre of railing
    [tube(m, [(.48, y + s * .10 + s * .085 * (1 - .75 * k) * math.cos(3.5 * math.pi * k), .50 + s * .16 + s * .085 * (1 - .75 * k) * math.sin(3.5 * math.pi * k)) for k in np.linspace(0, 1, 13)], .008, 'house', 3, up=(1, 0, 0)) for y in (-.25, .25) for s in (-1, 1)]
def balcony(w, out, style, gap=.115, bow=0, th=.2, ends=True, one=None):
    b = Building('b', -3, 3, 9); p = slab(b, -w / 2, w / 2, 0, th, out, bow=bow, drip=0); m = b.m; q = p if ends else [(out - .07, -w / 2), (out - .07, w / 2)]; railing(m, q, 0, 1.0, style, 'house', gap, 'house')
    if one: one(m)
    back = Mesh(); quad(back, 0, -3, 3, -3, 3, 'stone'); l = Mesh(); box(l, 0, out, -w / 2, w / 2, -th, 0, 'stone', 0, True); V = np.array(p[:-1] if ends else q); n = max(2, round(w / gap / (2 if style == 'turned' else 1)))
    for (oa, ya), (ob_, yb) in zip(q, q[1:]): [l.add([(oa, ya, z0), (ob_, yb, z0), (ob_, yb, z1), (oa, ya, z1)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'house') for z0, z1 in ((.97, 1.02), (.06, .085), (.85, .87))]
    t = .035 if style == 'turned' else .016; of = out - .07
    for i in range(n + 1): y = -w / 2 + .07 * ends + (w - .14 * ends) * i / n; u = 2 * y / w; o = of + bow * (1 - u * u); l.add([(o, y - t / 2, 0), (o, y + t / 2, 0), (o, y + t / 2, .97), (o, y - t / 2, .97)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'house')
    return dict(solid=m), dict(solid=l), dict(extra=back)
def end(style):
    def f():
        m = Mesh(); railing(m, [(.02, 0), (.48, 0)], 0, 1.0, style, 'house', .115, 'house'); return dict(solid=m), dict(solid=decimate(m, .15)), {}
    return f
def mannequin(m, o, y, z, col, legs):
    lathe(m, [(.17, 0), (.17, .012), (.012, .02), (.012, .75)], (o, y, z), 'alu', 10); n = 20; P = [(.150, .74, .10), (.165, .86, .115), (.135, 1.02, .095), (.155, 1.20, .11), (.185, 1.36, .095), (.10, 1.43, .07), (.045, 1.47, .045), (.045, 1.56, .045)]
    if legs: P = [(.10, .10, .09), (.13, .45, .10)] + P
    K = np.array(P); T_ = np.linspace(0, len(P) - 1, 3 * (len(P) - 1) + 1); g = np.gradient(K, axis=0); P = [tuple(sum(c * v for c, v in zip((2 * x ** 3 - 3 * x * x + 1, x ** 3 - 2 * x * x + x, 3 * x * x - 2 * x ** 3, x ** 3 - x * x), (K[i], g[i], K[min(i + 1, len(K) - 1)], g[min(i + 1, len(K) - 1)])))) for t in T_ for i in (min(int(t), len(K) - 2),) for x in (t - i,)]      # a smooth curve through the measured rings
    r = [[(o + d * math.cos(w), y + a * math.sin(w), z + h) for w in np.linspace(0, math.tau, n + 1)] for a, h, d in P]
    for i, (a, c) in enumerate(zip(r, r[1:])): strip(m, a, c, 'matte', True, col[0] if P[i][1] > 1.0 and P[i][1] < 1.42 else col[1] if P[i][1] <= 1.0 else (.55, .47, .40))
    for s in (-1, 1): tube(m, [(o, y + s * .17, z + 1.36), (o + .02, y + s * .23, z + 1.12), (o + .06, y + s * .22, z + .86)], [.05, .042, .032], 'matte', 12, tint=col[0])
WHITE, INK = (.62, .60, .55), (.03, .03, .035)
NOTES = dict(      # width, height, paper, words (text, size, height, ink), plates of food, printed lines
    menu1=(.40, .62, (.55, .53, .47), [('MENU', .07, .535, INK)], 6, 0), menu2=(.46, .70, (.05, .20, .19), [('PEIXE', .075, .60, WHITE), ('DO DIA', .045, .54, WHITE)], 4, 0), menu3=(.30, .42, (.60, .58, .53), [('EMENTA', .045, .355, INK)], 0, 11), menu4=(.60, .42, (.40, .05, .04), [('PRATOS', .05, .345, WHITE)], 6, 0),
    aberto=(.30, .20, (.05, .16, .12), [('ABERTO', .055, .075, WHITE)], 0, 0), hours=(.21, .30, (.60, .59, .55), [('HORÁRIO', .032, .25, INK)], 0, 7), saldos=(.52, .26, (.42, .03, .03), [('SALDOS', .11, .08, WHITE)], 0, 0), novo=(.44, .60, (.50, .47, .41), [('NOVA', .10, .34, INK), ('COLEÇÃO', .07, .24, INK)], 0, 0),
    lisboa=(.60, .20, (.05, .12, .30), [('LISBOA', .11, .05, WHITE)], 0, 0), pasteis=(.56, .30, (.04, .10, .16), [('PASTÉIS', .085, .17, WHITE), ('DE NATA', .085, .05, WHITE)], 0, 0), ouro=(.58, .30, (.50, .40, .16), [('COMPRAMOS', .075, .17, INK), ('OURO', .10, .05, INK)], 0, 0), arrenda=(.60, .42, (.50, .48, .43), [('ARRENDA', .10, .24, INK), ('SE', .10, .08, INK)], 0, 0), circo=(.42, .60, (.06, .20, .28), [('CIRCO', .09, .42, WHITE)], 0, 5))
def note(name):
    def f():
        w, h, col, words, plates, lines = NOTES[name]; m, r = Mesh(), random.Random(name); quad(m, 0, -w / 2, w / 2, 0, h, 'matte', col); disc = lambda o, y, z, R, c, n, wild=0: m.add([(o, y + R * r.uniform(1 - wild, 1) * math.cos(k), z + R * r.uniform(1 - wild, 1) * math.sin(k)) for k in np.arange(n) * math.tau / n], [list(range(n))], 'matte', tint=c)
        low = min([q[2] for q in words] or [h]) - .02; nc = 3 if w > h else 2; nr = max(1, plates // nc)
        for i in range(plates):
            y, z, R = -w / 2 + w * (i % nc + .5) / nc, .03 + (low - .03) * (i // nc + .5) / nr, .43 * min(w / nc, (low - .03) / nr); disc(.002, y, z, R, (.62, .61, .58), 16)
            for c, e in ((r.choice([(.42, .20, .07), (.36, .11, .05), (.50, .34, .12), (.45, .26, .16)]), .55), (r.choice([(.10, .20, .04), (.46, .36, .16), (.40, .06, .03)]), .36), (r.choice([(.50, .44, .28), (.16, .24, .06)]), .30)): t = r.uniform(0, 6.3); disc(.003 + .001 * (.6 - e), y + R * .34 * math.cos(t), z + R * .30 * math.sin(t), R * e, c, 9, .35)
        for i in range(lines): z = low - .02 - (low - .05) * i / lines; quad(m, .002, -w * .40, w * r.uniform(-.05, .22), z - .006, z, 'matte', (.12, .12, .12)); quad(m, .002, w * .30, w * .40, z - .006, z, 'matte', (.12, .12, .12))
        for text, size, z, ink in words: t = Mesh(); fronts.lettering(t, text, 0, z, size, .004, 'matte', 'Arial Bold.ttf', tint=ink, grow=.0005); m.join(t)
        return dict(solid=m), None, {}
    return f
TERRA = C('8f4a35')
def pan(m, at, face, R, turn=0.):
    """Copper pan hung up by its handle, open side towards `face` (photo 045). Rooms have baked light without shine, so the shine is in its colours."""
    f = np.array(face, float); e = np.cross((0, 0, 1.), f); at = np.array(at, float); prof = [(0, 0), (.80, 0), (.90, .06), (1, .34), (.965, .34), (.86, .07), (.77, .03), (0, .03)]; tone = (.4, .4, .5, 1.3, 1.5, .55, .8, .95); n = 22; t = Mesh(); lathe(t, [(r * R, z * R) for r, z in prof], (0, 0, 0), 'gloss', n)
    col = [tuple(c * tone[i] * (.62 + .75 * max(0, math.cos(2 * (k * math.tau / n - .8 - turn))) ** 3) for c in (.50, .165, .06)) for i in range(len(prof)) for k in range(n)]; m.add([tuple(at + e * a + np.array((0, 0, b)) + f * c) for a, b, c in t.v], t.f, 'gloss', True, tint=col)
    w = R * .13; bar = lambda y, z, d: tuple(at + e * y + np.array((0, 0, z)) + f * d); q = [(-w, R * .97), (w, R * .97), (w * .7, R * 2.2), (-w * .7, R * 2.2)]; m.add([bar(y, z, R * .30) for y, z in q], [[0, 1, 2, 3]], 'gloss', tint=[(.55, .19, .07)] * 2 + [(.30, .10, .04)] * 2); m.add([bar(y, z, R * .28) for y, z in q], [[3, 2, 1, 0]], 'gloss', tint=(.22, .07, .03)); tube(m, [bar(0, R * 2.12, R * .31), bar(0, R * 2.32, R * .22), bar(0, R * 2.42, R * .05)], .006, 'iron', 4)
def counter(m, o0, o1, y0, y1, front, seed=3):
    """Food counter: coloured front, glass case with trays of food, white top (photo 232)."""
    r = random.Random(seed); box(m, o0, o1, y0, y1, G, G + .86, 'matte', .01, True, front); box(m, o0 - .02, o1 + .02, y0 - .02, y1 + .02, G + .86, G + .90, 'marble', .006, True); [quad(m, o1 + .001, y0 + .04 + (y1 - y0) * k / 3, y0 - .04 + (y1 - y0) * (k + 1) / 3, G + .12, G + .74, 'matte', tuple(min(1, v * 1.35) for v in front)) for k in range(3)]
    n = max(1, round((o1 - o0) / .28)); k = max(1, round((y1 - y0) / .34))
    for i in range(n):
        for j in range(k):
            a, b = o0 + (o1 - o0) * i / n + .02, y0 + (y1 - y0) * j / k + .02; c, e = a + (o1 - o0) / n - .04, b + (y1 - y0) / k - .04; box(m, a, c, b, e, G + .90, G + .93, 'matte', 0, True, (.50, .50, .48)); col = r.choice([(.46, .22, .06), (.52, .34, .10), (.36, .10, .04), (.16, .26, .05), (.55, .42, .22)])
            for _ in range(7): ball(m, (r.uniform(a + .04, c - .04), r.uniform(b + .04, e - .04), G + .945), (.036, .042, .026), 'matte', 7, 4, tuple(v * r.uniform(.75, 1.2) for v in col))
    m.add([(o1, y0, G + .90), (o1, y1, G + .90), (o1 - .10, y1, G + 1.26), (o1 - .10, y0, G + 1.26)], [[0, 1, 2, 3]], 'shopglass'); box(m, o0, o1 - .08, y0, y1, G + 1.26, G + 1.285, 'alu', .004, True)
def walls(m, a, b, deep, kind):
    """What hangs and stands along the side walls, after the trade: menus with dishes, stock on shelves, jewels in frames, copper pans. Flat things stay thinner than the .004 m at which light rays start, or the wall behind them turns black in blotches."""
    r = random.Random(sum(map(ord, kind)))
    for s, y0, y1 in ((1, a - .345, a - .32), (-1, b + .32, b + .345)):      # s: which way the wall looks
        dark = kind in ('cafe', 'gold'); box(m, -deep, -.42, y0, y1, G, G + 1.0, 'wood' if dark else 'matte', 0, True, (.55, .5, .45) if dark else (.16, .15, .14)); w0 = y1 if s > 0 else y0
        pane = lambda o0, o1, z0, z1, d, c: box(m, o0, o1, y0 - (d if s < 0 else 0), y1 + (d if s > 0 else 0), G + z0, G + z1, 'matte', 0, True, c)
        def disc(o, z, R, d, c, n=12): p = [(o + R * math.cos(k * math.tau / n), w0 + s * d, G + z + R * math.sin(k * math.tau / n)) for k in range(n)]; m.add(p, [list(range(n))[::-s]], 'matte', tint=c)
        if kind == 'cakes':      # copper pans on a tiled wall (photo 045)
            box(m, -deep, -.42, y0 - (.002 if s < 0 else 0), y1 + (0 if s < 0 else .002), G + 1.0, G + 2.2, 'matte', 0, True, (.34, .35, .33)); box(m, -3.3, -.6, *sorted((w0 + s * .05, w0 + s * .065)), G + 2.17, G + 2.20, 'iron', 0, True)
            for i in range(5): R = (.17, .20, .15, .19, .16)[i]; pan(m, (-.82 - .52 * i, w0 + s * .02, G + 2.18 - 2.42 * R), (0, s, 0), R, i)
        elif kind == 'cafe':      # a row of lit menu boards in the colours of photo 232
            o, i = -.60 if s > 0 else -.95, 0; inks = [((.05, .26, .24), (.62, .60, .52)), ((.42, .05, .035), (.64, .60, .50)), ((.58, .55, .46), (.05, .16, .15)), ((.56, .33, .05), (.10, .04, .02)), ((.03, .035, .04), (.60, .42, .12))]
            while o > -deep + 1:
                w, h, z = r.choice([(.62, 1.10, 1.16), (.95, .72, 1.40), (.50, 1.10, 1.16)]); bg, ink = inks[(i + (s > 0) * 2) % 5]; pane(o - w, o, z, z + h, .0008, tuple(v * .5 for v in bg)); pane(o - w + .015, o - .015, z + .015, z + h - .015, .0014, bg); pane(o - w * .82, o - w * .18, z + h - .115, z + h - .05, .002, ink); nc = 3 if w > .8 else 2; nr = max(1, int((h - .16) / .29))
                for c in range(nc):
                    for q in range(nr):
                        u, v, R = o - w * (c + .5) / nc, z + .07 + (h - .20) * (q + .56) / nr, .088; disc(u, v, R, .0020, (.62, .61, .57), 14); t = r.uniform(0, 6.3); du, dv = .026 * math.cos(t), .026 * math.sin(t); disc(u + du, v + dv, R * r.uniform(.45, .62), .0026, r.choice([(.44, .20, .06), (.50, .32, .10), (.38, .10, .04)]), 9); disc(u - 1.2 * du, v - 1.2 * dv, R * r.uniform(.28, .44), .0031, r.choice([(.12, .24, .04), (.52, .40, .16), (.50, .09, .04)]), 8); pane(u - .08, u + .08, v - .125, v - .108, .002, ink)
                o -= w + r.uniform(.05, .16); i += 1
        elif kind == 'clothes':      # folded stock, then a big picture of the season's colours and a mirror
            fronts.shelves(m, -1.35, w0, 1.9, .45, 2.35, 5, ['2c3038', 'a89a84', 'c9c0b0', '7a2a2a', '4c5a4a', 'e6e2d8', '8fa3b0', 'c08a3a'], -s, .94, (.24, .31))
            pane(-4.45, -3.45, .95, 2.35, .001, (.60, .59, .56)); pane(-4.40, -3.50, 1.0, 2.30, .0018, (.40, .10, .06) if s > 0 else (.07, .16, .24)); pane(-4.12, -3.80, 1.0, 1.72, .0026, (.62, .58, .50)); disc(-3.96, 1.90, .13, .0026, (.42, .27, .18), 14); pane(-5.3, -4.7, .35, 2.2, .001, (.30, .31, .31)); pane(-5.27, -4.73, .38, 2.17, .002, (.48, .50, .51))
        elif kind == 'souvenir' and s < 0: fronts.shelves(m, -1.35, w0, 3.0, .45, 2.45, 6, ['1f4e79', 'e8e2d0', 'c79a35', 'b3261e', '8fb0c8', '386641', 'd96f32'], -s, .95, (.15, .22), True)      # postcards, tiles and magnets on racks; the other wall has its own shelves
        elif kind == 'gold':      # flat show cases: chains and medals on velvet
            o = -.7
            while o > -deep + .9:
                w = r.uniform(.62, .85); pane(o - w, o, 1.10, 2.10, .0008, (.12, .06, .025)); pane(o - w + .05, o - .05, 1.15, 2.05, .0016, r.choice([(.40, .37, .30), (.05, .07, .16), (.30, .03, .035)]))
                for q in range(3):
                    for c in range(5): u, v = o - .11 - (w - .22) * c / 4, 1.32 + .27 * q; disc(u, v, .032, .0024, (.62, .44, .13), 10); disc(u, v, .017, .0031, (.70, .60, .34) if q % 2 else (.30, .18, .05), 8); pane(u - .003, u + .003, v + .03, v + .13, .0024, (.55, .40, .13))
                o -= w + .14
def silver(m, o, a, b):
    """The jeweller's back wall: dark cabinet, trays, bowls and candlesticks in silver and gold."""
    r = random.Random(12)
    for i in range(5): box(m, o, o + .34, a, b, G + 1.0 + i * .42 - .012, G + 1.0 + i * .42 + .012, 'matte', 0, tint=(.05, .03, .02))
    for i in range(4):
        y, z = a + .15, G + 1.012 + i * .42
        while y < b - .2:
            c = (.62, .62, .60) if r.random() < .7 else (.60, .42, .14); k = r.random(); w = r.uniform(.05, .11); at = (o + .18, y + w, z)
            lathe(m, *(([(w * .5, 0), (.012, .04), (.012, .22), (.03, .24), (.03, .26), (0, .26)], at) if k < .35 else ([(w * .4, 0), (w * .4, .02), (w, .10), (w * 1.02, .11), (0, .09)], at) if k < .7 else ([(w * .5, 0), (w * .9, .08), (w * .7, .17), (w * .25, .22), (0, .25)], at)), 'gloss', 9, c); y += 2 * w + r.uniform(.05, .22)
def wide(kind):
    """Shopfront of the whole room's width, 4.8 x 3.2 m, thin dark frame (photos 232, 334)."""
    def f():
        m, a, b, d = Mesh(), -2.4, 2.4, G + 3.2; fronts.q.seed(31); posts = dict(empty=(-1.15, .1, 1.0), gold=(-1.6, -.8, 0, .8, 1.6), cafe=(-1.3, -.1, .85))[kind]; door = (-.1, .85) if kind == 'cafe' else None
        glazing(m, a, b, G + .02, d, -.24, 'green' if kind == 'gold' else 'iron', posts=posts, rail=2.55, door=door, kick=dict(empty=.45, gold=.70, cafe=.10)[kind], swing=80, side=-1); r = lambda dep, wall_, fl, ce, li: room(m, a - .2, b + .2, d + .15, -.3, dep, wall_, fl, ce, light=li)
        if kind == 'empty':
            r(4, (.10, .095, .09), (.09, .08, .07), (.10, .10, .10), None); [quad(m, -.268 - .002 * i, y0, y1, z0, z1, 'matte', c) for i, (y0, y1, z0, z1, c) in enumerate(((-1.12, .08, .5, 2.2, (.30, .20, .10)), (.12, .98, .5, 2.5, (.33, .225, .115)), (1.02, 2.3, .5, 2.05, (.28, .185, .09)), (-2.3, -1.6, .5, 1.5, (.40, .37, .31))))]
        elif kind == 'gold': r(4.4, (.10, .045, .035), (.10, .07, .05), (.22, .20, .17), 'covewarm'); [spot_items(m, 'gold', y0 + .04, y1 - .04) for y0, y1 in ((a, -.82), (-.78, .78), (.82, b))]; silver(m, -4.6, a, b); [pendant(m, -1.8, y, 2.2, d + .1) for y in (-1.5, 0, 1.5)]
        else:
            r(7, (.24, .15, .09), (.10, .075, .05), (.20, .18, .15), 'covewarm'); box(m, -4.9, -4.3, a, .9, G, 1.14, 'wood', .02, True); goods(m, 'bottles', -7.2, a, b, 1.3, 2.7, 4, ['1c2a14', '2a1408', '3a0f0c', '5a4a20'])
            counter(m, -1.35, -.75, 1.02, 2.40, (.05, .24, .22))
            for o, y in ((-1.0, -1.9), (-2.6, -1.7), (-2.7, 1.5), (-3.9, 1.6)): m.join(TABLE(False, C('8a7a62')), (o, y, 0)); m.join(CHAIR(3), (o, y + .67, 0)); pendant(m, o, y, 2.25, d + .1)
        walls(m, a + .15, b - .15, 4 if kind != 'cafe' else 6.5, kind); m = cut(m); m.v = [(o, y, z - G) for o, y, z in m.v]; parts = m.split(lambda mat, c: 'pane' if mat == 'shopglass' else 'solid')
        near = parts['solid'].split(lambda mat, c: 'near' if c[0] > -.42 else 'far'); l = Mesh(); l.join(decimate(near['near'], .35)); l.join(decimate(near['far'], .06)); return parts, dict(solid=l, pane=parts['pane']), dict(inside=True)
    return f
def shop(kind, door):
    """One opening with its shopfront and the room behind it, 2.2 x 3.2 m; door: one half is an open door."""
    def f():
        fronts.q.seed(sum(map(ord, kind)) + 7 * door); w = 1.1; m, a, b, d = Mesh(), -w, w, G + 3.2; frame = dict(clothes='iron', souvenir='wood', gold='green', cafe='wood', cakes='grey', empty='grey', display='iron')[kind]
        p = a + 2 * w * .52; glazing(m, a, b, G + .02, d, -.24, frame, posts=(p,) if door or kind != 'clothes' else (), rail=2.5, door=(p, b) if door else None, kick=.12 if kind in ('clothes', 'cafe') else .34, swing=80, side=-1); left = p if door else b
        r = lambda dep, wall_, fl, ce, li, **k: room(m, a - .35, b + .35, d + .15, -.3, dep, wall_, fl, ce, light=li, **k)
        if kind == 'display': r(.85, (.30, .27, .22), (.24, .20, .15), (.5, .48, .45), 'cove'); mannequin(m, -.62, -.35, G + .06, ((.10, .14, .24), (.42, .36, .28)), 0); mannequin(m, -.62, .35, G + .06, ((.62, .60, .55), (.05, .06, .09)), 1); box(m, -.85, -.33, a + .02, b - .02, G, G + .06, 'matte', .005, True, (.45, .43, .40))
        elif kind == 'clothes':
            r(6, (.50, .48, .45), (.22, .18, .14), (.55, .54, .52), 'cove'); cs = [((.55, .10, .08), (.05, .06, .09)), ((.62, .60, .55), (.10, .14, .24)), ((.10, .20, .16), (.42, .36, .28))]; [mannequin(m, -.75 - .12 * (i % 2), y, G + .06, cs[(i + door) % 3], i % 2) for i, y in enumerate((a + .35, a + .95) if door else (a + .4, a + 1.1, a + 1.8))]
            box(m, -1.15, -.33, a + .02, left - .03, G, G + .06, 'matte', .005, True, (.45, .43, .40)); rail_of_clothes(m, -2.3, a + .1, b - .9); rail_of_clothes(m, -3.6, a + .7, b); goods(m, 'shirts', -6.2, a - .3, b + .3, .4, 2.5, 5, ['2c3038', 'a89a84', 'c9c0b0', '7a2a2a', '4c5a4a', 'e6e2d8']); lights(m, 0, d + .1, -1.0, -5.0, 4, w=.5)
        elif kind == 'souvenir':
            r(5, (.42, .33, .22), (.20, .16, .12), (.48, .46, .42), 'cove'); goods(m, 'plates', -5.2, a - .3, b + .3, .4, 2.7, 6, []); spot_items(m, 'plates', a + .04, left - .06); lights(m, 0, d + .1, -1.0, -4.4, 3, w=.5); sd = Mesh(); fronts.souvenirs(sd, 0, 0, 3.6, .4, 2.3, 5, 4, True); q_ = Mesh(); q_.join(sd); q_.v = [(-1.0 - y, a - .33 + o, z) for o, y, z in sd.v]; m.join(q_)
            if door: [box(m, .02, .30, a + .04, p - .1, G + .25 + .42 * i, G + .27 + .42 * i, 'grey', 0, True) for i in range(3)]; [fronts.CARD(m, .30, a + .08 + .125 * j, G + .30 + .42 * i, .11, .16) for i in range(3) for j in range(7)]; [box(m, .02, .04, y - .012, y + .012, G, G + 1.3, 'grey', 0, True) for y in (a + .05, p - .11)]
        elif kind == 'gold': r(4.4, (.20, .07, .06), (.16, .11, .08), (.40, .37, .32), 'covewarm'); spot_items(m, 'gold', a + .04, left - .06); silver(m, -4.6, a, b); box(m, -3.0, -2.5, a, .5, G, 1.0, 'wood', .02, True); [pendant(m, -2.7, y, 2.2, d + .1) for y in (-.7, .1, .9)]
        elif kind == 'cafe':
            r(7, (.36, .25, .15), (.14, .10, .07), (.36, .32, .26), 'covewarm'); box(m, -5.9, -5.3, a - .3, b + .3, G, 1.14, 'wood', .02, True); goods(m, 'bottles', -7.2, a - .3, b + .3, 1.3, 2.7, 3, ['1c2a14', '2a1408', '3a0f0c', '5a4a20'])
            for o in (-1.1, -2.7, -4.2): m.join(TABLE(False, C('8a7a62')), (o, a + .45, 0)); m.join(CHAIR(3), (o, a + 1.12, 0)); pendant(m, o, a + .5, 2.25, d + .1); pendant(m, o, b - .3, 2.25, d + .1)
            counter(m, -3.6, -1.6, b - .26, b + .30, (.42, .07, .04) if door else (.05, .24, .22))
        elif kind == 'cakes':
            r(5, (.50, .46, .38), (.24, .20, .16), (.52, .50, .46), 'cove'); case = Mesh(); spot_items(case, 'cakes', a + .04, left - .06); case.v = [(o, y, z + .28) for o, y, z in case.v]; m.join(case); [box(m, -.23, -.188, y0, y1, G + .06, G + .78, 'matte', .008, True, TERRA) for y0, y1 in (((a + .05, p - .03),) if door else ((a + .05, p - .03), (p + .03, b - .05)))]
            tube(m, [(-.62, a, d - .42), (-.62, left, d - .42)], .010, 'iron', 5); [pan(m, (-.66, y, d - .44 - 2.42 * R), (1, 0, 0), R, y) for y, R in ((a + .30, .17), (a + .78, .21))]; box(m, -3.2, -2.62, a, .45, G, .86, 'matte', .01, True, TERRA); box(m, -3.22, -2.58, a, .47, .86, .9, 'marble', .008, True, (.9, .88, .84)); quad(m, -2.6, a, .45, .9, 1.32, 'shopglass'); box(m, -3.2, -2.58, a, .45, 1.32, 1.36, 'alu', .008, True); goods(m, 'jars', -5.1, a, b, 1.2, 2.6, 4, ['b08a3a', '5a3a22', 'e6dcc0', '7a1f1a']); lights(m, 0, d + .1, -1.0, -4.4, 3, w=.5)
            [lathe(m, [(.026, .92), (.036, .955), (0, .955)], (-2.78 - .13 * j, a + .12 + i * .11, 0), 'matte', 7, ((.52, .27, .06), (.45, .20, .05), (.58, .38, .12))[(i + j) % 3]) for i in range(12) for j in range(3)]
        else: r(4, (.16, .155, .15), (.12, .11, .10), (.16, .155, .15), None); [quad(m, -.264 - .002 * i, y0, y1, z0, z1, 'matte', c) for i, (y0, y1, z0, z1, c) in enumerate(((a + .06, a + .80, .5, 2.1, (.30, .21, .11)), (a + .76, a + 1.40, .5, 1.75, (.34, .24, .13)), (b - .8, b - .1, .5, 2.0, (.27, .18, .09))))]
        walls(m, a, b, dict(clothes=5.5, souvenir=4.5, gold=4, cafe=6.5, cakes=4.5, empty=3.5, display=.7)[kind], kind); m = cut(m); m.v = [(o, y, z - G) for o, y, z in m.v]; parts = m.split(lambda mat, c: 'pane' if mat == 'shopglass' else 'solid')
        l = Mesh(); near = parts['solid'].split(lambda mat, c: 'near' if c[0] > -.42 else 'far'); l.join(decimate(near['near'], .3)); far = near['far']; l.join(decimate(far, .06)); return parts, dict(solid=l, pane=parts['pane']), dict(inside=True)
    return f
ARCADE = 6.7      # height of the opening to the crown, as in build.js
def arcade(kind, door):
    """One stone arch over two storeys, 2.2 x 6.7 m, with dark glazing (photos 218, 275): the shop, a dark band for its name, a show window with figures above."""
    def f():
        h, rise, res = ARCADE, .92, []; low, up = shop(kind, door)(), shop('display', 0)()
        for i in (0, 1):
            parts = {k: Mesh() for k in ('solid', 'pane')}; [(parts[k].join(low[i][k]), parts[k].join(up[i][k], (0, 0, h - 3.2))) for k in parts]; m = parts['solid']; box(m, -.34, -.13, -1.1, 1.1, 3.12, 3.72, 'iron', .012, True); [box(m, -.13, -.115, -1.06, 1.06, z, z + .03, 'iron', .004, True) for z in (3.15, 3.66)]
            tube(m, [(-.20, y, z) for y, z in sorted(arc(-1.07, 1.07, h - rise - .03, rise, 6 if i else 16))], .035, 'iron', 4); parts['fac'] = Mesh(); hood(parts['fac'], 2.2, h, rise, .16, bool(i), deep=.6); res.append(parts)
        return *res, dict(inside=True)
    return f
def kiosk(m):
    """Newspaper kiosk of painted metal in the side street, shut, its narrow end to +o (photos 318, 206): a frame for the poster on the left, a steel door on the right, stickers, a flat roof that juts out."""
    pale, steel, dark = (.33, .335, .32), (.23, .23, .225), (.05, .055, .06); box(m, -3.0, -.03, -.98, .98, 0, .10, 'matte', .01, True, dark); box(m, -2.98, -.05, -.95, .95, .10, 2.42, 'matte', .02, True, pale); box(m, -3.12, .28, -1.12, 1.30, 2.42, 2.52, 'matte', .02, True, pale); box(m, -3.0, .0, -.98, .98, 2.52, 2.60, 'matte', .02, True, steel)
    box(m, -.05, -.015, -.90, .02, .28, 2.34, 'matte', .012, True, steel); box(m, -.05, -.02, .10, .92, .16, 2.02, 'matte', .012, True, steel); box(m, -.02, .02, .17, .20, .95, 1.10, 'alu', .004, True); box(m, -.05, -.02, .10, .92, 2.08, 2.36, 'matte', .01, True, (.28, .285, .28)); r = random.Random(4)
    for i in range(9): y, z, w, h = r.uniform(.16, .74), r.choice((r.uniform(1.2, 1.9), 2.13)), r.uniform(.06, .15), r.uniform(.05, .10); quad(m, -.0185 + .0006 * i, y, y + w, z, z + h, 'matte', r.choice([(.05, .16, .24), (.45, .08, .05), (.55, .54, .50), (.06, .06, .07), (.10, .28, .14), (.50, .36, .06)]))
    for s in (-1, 1):      # long sides: the shut counter, ribbed
        [box(m, -2.80, -.25, *sorted((s * .95, s * .972)), 1.02 + .105 * i, 1.115 + .105 * i, 'matte', .006, True, steel) for i in range(12)]; box(m, -2.85, -.20, *sorted((s * .95, s * 1.10)), .94, .99, 'alu', .008, True)
    return m
def litter(m):
    """Black litter bin with a slot under its round hood (photo 318), 1.05 m high."""
    c = (.014, .015, .016); box(m, -.20, .20, -.25, .25, .04, .78, 'gloss', .03, True, c); box(m, -.17, .17, -.22, .22, 0, .05, 'gloss', .01, True, c); box(m, -.20, -.12, -.25, .25, .78, .92, 'gloss', .01, True, c); [box(m, -.20, .20, *sorted((s * .25, s * .20)), .78, .92, 'gloss', .01, True, c) for s in (-1, 1)]
    top = [(.21 * math.cos(w), .92 + .13 * math.sin(w)) for w in np.linspace(0, math.pi, 9)]; strip(m, [(o, .26, z) for o, z in top], [(o, -.26, z) for o, z in top], 'gloss', True, c); [m.add([(o, s * .26, z) for o, z in top], [list(range(9))[::-s]], 'gloss', tint=c) for s in (-1, 1)]; box(m, .20, .206, -.10, .10, .44, .62, 'matte', .002, True, (.48, .48, .46)); return m
def cabinet(m):
    """Grey cabinet for cables or meters on a concrete foot, two doors."""
    c = (.27, .29, .28); box(m, -.20, .20, -.55, .55, 0, .14, 'stone', .01, True, (.7, .7, .7)); box(m, -.18, .17, -.52, .52, .14, 1.24, 'matte', .012, True, c); box(m, -.21, .21, -.56, .56, 1.24, 1.30, 'matte', .015, True, c)
    [box(m, .17, .185, *sorted((s * .015, s * .49)), .18, 1.20, 'matte', .006, True, tuple(v * 1.12 for v in c)) for s in (-1, 1)]; [box(m, .185, .19, *sorted((s * .12, s * .40)), .26 + .04 * i, .275 + .04 * i, 'matte', 0, True, (.05, .05, .05)) for s in (-1, 1) for i in range(4)]; box(m, .185, .21, .03, .06, .66, .80, 'alu', .004, True); return m
def fit(m, true, piece): m.v = [(o, y * piece / true, z) for o, y, z in m.v]; return m      # build.js stretches a front to its opening: drawn at its true width, stored at the piece's
def panels(true, bays, door):
    """A jeweller's closed front (photo 206): dark green steel in bays with cross seams, one bay a door down to the ground, stone foot under the others."""
    def f():
        m = Mesh(); a = true / 2; g = C('1c4634'); w = true / bays; box(m, -.30, -.10, -a, a, 3.12, 3.2, 'gloss', .006, True, g)
        for i in range(bays):
            y0, y1 = -a + i * w, -a + (i + 1) * w; low = .05 if i == door else .50; o = -.15 if i == door else -.20; box(m, -.32, o, y0 + .035, y1 - .035, low, 3.12, 'gloss', .004, True, tuple(v * (.85, 1.0, .92)[i % 3] for v in g)); [box(m, -.30, o + .045, *sorted((y, y + .05)), low, 3.12, 'gloss', .006, True, g) for y in (y0, y1 - .05)]
            for z in np.arange(low + .06, 3.1, .52): box(m, -.25, o + .022, y0 + .05, y1 - .05, z, z + .035, 'gloss', .006, True, tuple(v * 1.25 for v in g))
            if i != door: box(m, -.32, -.10, y0, y1, 0, .50, 'stone', .008, True, (.86, .83, .76)); i == 0 and [box(m, -.10, -.092, y0 + .30, y0 + .62, .20 + .03 * k, .216 + .03 * k, 'gilt', 0, True) for k in range(5)]
        l = Mesh(); l.join(m); return dict(solid=fit(m, true, 4.8)), dict(solid=fit(l, true, 4.8)), {}
    return f
def fabric():
    """The empty fabric shop under the long canopy (photo 334): one dark front, stone foot, brown paper behind the glass, a set-back door."""
    W = 10.6; m, a, r = Mesh(), W / 2, random.Random(6); d0, d1 = -3.05, -1.65; dark = (.018, .017, .017); room(m, -a - .1, a + .1, 3.3, -.45, 1.1, (.05, .045, .04), (.06, .05, .045), (.03, .03, .03), light=None); box(m, -.45, -.13, -a, a, 2.74, 3.25, 'matte', .008, True, dark)
    for y0, y1, posts in ((-a, d0, (-4.15,)), (d1, a, (-.05,))):
        box(m, -.45, -.11, y0, y1, 0, .46, 'stone', .01, True, (.80, .77, .70)); ed = [y0, *posts, y1]; box(m, -.28, -.18, y0, y1, .46, .52, 'iron', .004, True); box(m, -.28, -.18, y0, y1, 2.68, 2.74, 'iron', .004, True); [box(m, -.28, -.18, *q, .46, 2.74, 'iron', .004, True) for q in ((y0, y0 + .05), (y1 - .05, y1), *((p - .02, p + .02) for p in posts))]; quad(m, -.235, y0 + .05, y1 - .05, .52, 2.68, 'shopglass')
        for p, q in zip(ed, ed[1:]):      # paper in hanging lengths, with a buckle here and there
            y, i = p + .04, 0
            while y < q - .10:
                w = min(r.uniform(.85, 1.15), q - .04 - y); top = 2.34 + r.uniform(-.05, .05); n = 7; k = r.uniform(.88, 1.08); o = -.300 - .006 * (i % 2); rows = [[(o + .010 * math.sin(u * 5 + v * 3 + i * 2) * (1 - v * .6), y + w * u, .50 + (top - .50) * v + .02 * math.sin(3 * u + i) * (v == 1)) for u in np.linspace(0, 1, n)] for v in np.linspace(0, 1, 6)]; tint = [tuple(c * k * (.86 + .14 * math.sin(u * 5 + v * 3 + i * 2 + .8)) for c in (.33, .215, .115)) for v in np.linspace(0, 1, 6) for u in np.linspace(0, 1, n)]
                m.add([p_ for row in rows for p_ in row], [[j * n + e, j * n + e + 1, (j + 1) * n + e + 1, (j + 1) * n + e] for j in range(5) for e in range(n - 1)], 'matte', True, tint=tint); y += w - .02; i += 1
    for y in (d0, d1): box(m, -1.05, -.18, *sorted((y, y + (.04 if y == d0 else -.04))), .03, 2.74, 'matte', 0, True, dark)
    box(m, -1.1, .0, d0, d1, -.02, .03, 'stone', .006, True, (.62, .59, .54)); box(m, -.28, -.18, d0, d1, 2.32, 2.37, 'iron', .004, True); quad(m, -.235, d0, d1, 2.37, 2.70, 'shopglass'); quad(m, -.30, d0, d1, 2.37, 2.70, 'matte', (.035, .03, .028)); L = leaf(d1 - d0 - .09, .035, 2.32, 'iron'); turned(m, L, -1.0, d0 + .045, 0, 1); quad(m, -1.06, d0 + .1, d1 - .1, .3, 2.25, 'matte', (.27, .175, .095))
    m = cut(m, .6); fit(m, W, 4.8); parts = m.split(lambda mat, c: 'pane' if mat == 'shopglass' else 'solid'); return parts, dict(solid=decimate(parts['solid'], .3), pane=parts['pane']), dict(inside=False, reach=.8)
def vitrine(lantern):
    """Shallow show window beside a street corner, stone panels under and over it (photo 318). lantern: with the wall lamp above it."""
    def f():
        W = .9; m = Mesh(); a = W / 2; st = (.76, .73, .64); box(m, -.36, -.03, -a, a, 0, .95, 'stone', .01, True, st); rim = lambda z0, z1, o, t=.05, e=0: [box(m, o - .03, o + .022, *q, 'stone', .008, True, st) for q in ((-a + .06 - e, a - .06 + e, z0, z0 + t), (-a + .06 - e, a - .06 + e, z1 - t, z1), (-a + .06 - e, -a + .06 - e + t, z0 + t, z1 - t), (a - .06 + e - t, a - .06 + e, z0 + t, z1 - t))]; rim(.20, .80, -.03); rim(3.54, 4.04, .050, .05, .2)
        box(m, -.36, -.35, -a, a, .95, 3.2, 'matte', 0, True, (.022, .022, .024)); [box(m, -.22, -.15, *q, 'iron', .004, True) for q in ((-a, a, .95, 1.0), (-a, a, 3.14, 3.2), (-a, -a + .04, 1.0, 3.14), (a - .04, a, 1.0, 3.14))]; g = Mesh(); quad(g, -.18, -a + .04, a - .04, 1.0, 3.14, 'shopglass'); far = Mesh(); far.join(m)
        if lantern: n, l, _ = lamp(); m.join(n['solid'], (0, .25, 6.6)); g.join(n['pane'], (0, .25, 6.6)); far.join(l['solid'], (0, .25, 6.6))
        return dict(solid=fit(m, W, 2.2), pane=fit(g, W, 2.2)), dict(solid=fit(far, W, 2.2)), {}
    return f
def house_door():
    m = Mesh(); a = .65; h = 3.2; zt = 2.45; box(m, -.30, -.10, -a, -a + .07, 0, h, 'house', .006); box(m, -.30, -.10, a - .07, a, 0, h, 'house', .006); box(m, -.30, -.10, -a, a, h - .07, h, 'house', .006); box(m, -.30, -.08, -a, a, zt - .06, zt + .06, 'house', .01)
    for s in (-1, 1):
        y0, y1 = sorted((s * .006, s * (a - .07))); box(m, -.26, -.20, y0, y1, .02, zt - .06, 'house', .004)
        for z0, z1 in ((.12, .62), (.74, 1.45), (1.57, zt - .16)): box(m, -.20, -.175, y0 + .07, y1 - .07, z0, z1, 'house', .012); box(m, -.175, -.16, y0 + .12, y1 - .12, z0 + .05, z1 - .05, 'house', .01)
    ball(m, (-.135, .07, 1.08), (.03, .03, .03), 'gilt', 8, 6); tube(m, [(-.2, .07, 1.08), (-.14, .07, 1.08)], .010, 'gilt', 6); box(m, -.2, -.172, .045, .095, .86, 1.0, 'gilt', .003); box(m, -.34, .03, -a, a, -.02, .03, 'stone', .01, tint=(.7, .68, .64)); g = Mesh(); quad(g, -.24, -a + .07, a - .07, zt + .06, h - .07, 'glass', (.4, .4, .4)); g.uv[0] = [(.1, .05), (.9, .05), (.9, .35), (.1, .35)]
    for i in range(7): y = -a + .07 + (2 * a - .14) * (i + .5) / 7; tube(m, [(-.18, y, zt + .06), (-.18, y, h - .07)], .009, 'iron', 5)
    tube(m, [(-.18, -a + .07, zt + .33), (-.18, a - .07, zt + .33)], .009, 'iron', 5); return dict(solid=m, glass=g), dict(solid=decimate(m, .3), glass=g), {}
def lamp():
    """Lantern on its wall bracket, 2.3 m out (photos 223, 235, 319, 334); z = 0 where the arm meets the wall."""
    m = Mesh(); I = 'iron'; L = 2.3; tube(m, [(0, 0, 0), (L, 0, .10)], .024, I, 7, True); tube(m, [(0, 0, .62), (.35, 0, .55), (.9, 0, .30), (1.5, 0, .13)], .017, I, 6); box(m, 0, .05, -.05, .05, -.42, .75, I, .01); tube(m, [(.03, 0, -.38), (.30, 0, -.34), (.62, 0, -.16), (.80, 0, .02)], .017, I, 6)
    def curl(x, z, r, s, turns=1.4, w=.012): tube(m, [(x + s * r * (1 - .8 * k) * math.cos(math.pi / 2 + k * turns * math.tau), 0, z + r * (1 - .8 * k) * math.sin(math.pi / 2 + k * turns * math.tau)) for k in np.linspace(0, 1, 22)], w, I, 5)
    for x, z, r, s in ((.22, .18, .17, 1), (.58, .16, .14, -1), (.90, .13, .10, 1), (1.14, .11, .075, -1), (.30, -.14, .12, -1), (.52, -.07, .08, 1), (.18, .40, .10, -1)): curl(x, z, r, s)
    for x in (1.42, 1.66, 1.9): ball(m, (x, 0, .16 + .02 * x), (.026, .026, .034), I, 8, 6)
    # the little ship of Lisbon's arms on the arm
    x = 1.05; z = .30; prism_ = lambda pts, h=.012: [m.add([(x + p, s * h, z + r) for p, r in pts], [list(range(len(pts)))[::-s]], I) for s in (-1, 1)]; prism_([(-.16, .06), (-.11, -.02), (.11, -.02), (.17, .08), (.10, .05), (-.08, .05)]); prism_([(-.10, .09), (.09, .07), (.10, .27), (-.07, .29)]); tube(m, [(x, 0, z), (x, 0, z + .36)], .008, I, 5); tube(m, [(x, 0, z - .08), (x, 0, z)], .014, I, 5)
    cx, top = L, -.02; tube(m, [(cx, 0, .16), (cx, 0, top)], .016, I, 6); ball(m, (cx, 0, .17), (.03, .03, .045), I, 8, 6); n = 6; q = lambda r, zz: [(cx + r * math.cos(w), r * math.sin(w), zz) for w in np.arange(n + 1) * math.tau / n]; rg = lambda r0, z0, r1, z1, mt: strip(m, q(r0, z0)[::-1], q(r1, z1)[::-1], mt)
    for r0, z0, r1, z1 in ((.045, -.10, .025, -.02), (.10, -.17, .045, -.10), (.10, -.20, .10, -.17), (.245, -.34, .10, -.20), (.255, -.37, .245, -.34), (.11, -.93, .135, -.90), (.02, -1.06, .11, -.93)): rg(r0, z0, r1, z1, I)
    m.add(q(.255, -.37)[:-1], [list(range(n))[::-1]], I)
    for w in np.arange(n) * math.tau / n: e = lambda r, zz: (cx + r * math.cos(w), r * math.sin(w), zz); tube(m, [e(.13, -.91), e(.235, -.37)], .011, I, 5); tube(m, [e(.245, -.34), e(.29, -.29), e(.265, -.24)], .009, I, 4)
    for zz, r in ((-.905, .135), (-.385, .238)): tube(m, q(r, zz), .012, I, 5)
    lathe(m, [(.012, -.90), (.018, -.80), (.045, -.74), (.05, -.60), (.03, -.52), (0, -.50)], (cx, 0, 0), 'matte', 10, (.62, .60, .52)); ball(m, (cx, 0, -1.08), (.022, .022, .035), I, 7, 5); g = Mesh(); strip(g, q(.128, -.90), q(.232, -.385), 'lampglass'); milk = Mesh(); strip(milk, q(.120, -.895), q(.224, -.39), 'matte', tint=(.50, .49, .44)); far = decimate(m, .3); far.join(milk); m.join(milk); return dict(solid=m, pane=g), dict(solid=far), {}      # milky panes: you see no bulb by day
def eave():
    m = Mesh(); rnd.seed(3); tile_roof(m, -.5375, .5375, .42, 0, -.55, .52, .35, ends=False); box(m, 0, .34, -.5375, .5375, -.13, -.03, 'plaster', .02, False, (.8, .78, .74)); l = Mesh(); box(l, 0, .34, -.5375, .5375, -.13, -.03, 'plaster', 0, False, (.8, .78, .74)); n = 5
    for i in range(n): y = -.43 + i * .215; l.add([(.42, y - .078, .03), (.42, y, .11), (.42, y + .078, .03), (-.55, y - .07, .55), (-.55, y, .62), (-.55, y + .07, .55), (.42, y + .108, .0), (-.55, y + .108, .52)], [[4, 3, 0, 1], [5, 4, 1, 2], [7, 5, 2, 6], [2, 1, 0]], 'clay', tint=(.8, .74, .7))
    w = .5375; l.add([(.42, -w, -.1), (.42, w, -.1), (.42, w, .032), (.42, -w, .032), (.42, -w, -.002), (.42, w, -.002), (-.55, w, .5), (-.55, -w, .5)], [[0, 1, 2, 3], [4, 5, 6, 7]], 'clay', tint=(.4, .4, .4))      # dark boards behind the tiles' edge and under them, or the sky shows between cornice and roof
    back = Mesh(); quad(back, 0, -3, 3, -3, 0, 'stone'); return dict(solid=m), dict(solid=l), dict(extra=back)
def dorm():
    b = Building('d', -3, 3, 9); rnd.seed(4); dormer(b, 0, 0, 1.36, 1.85, 0, 2.4, mat='lead', face='white'); m = b.m; s, _, _, o = b.inst[0][0], 0, 0, b.inst[0][4]; m.join(s, (o, 0, .09)); g = b.glass; g.uv = {i: [((u * 4) % 1, (v * 4) % 1) for u, v in q_] for i, q_ in g.uv.items()}; l = Mesh(); a = .68
    box(l, -2.4, 0, -a, a, 0, 1.92, 'lead', 0); quad(l, .005, -a, a, 0, 1.85, 'white'); lg = Mesh(); quad(lg, .01, -.52, .52, .14, 1.68, 'glass', (.3, .3, .3)); lg.uv[0] = [(.02, .01), (.98, .01), (.98, .99), (.02, .99)]; [quad(l, .015, y0, y1, z0, z1, 'white') for y0, y1, z0, z1 in ((-.05, .05, .1, 1.7), (-.5, .5, 1.1, 1.17))]; return dict(solid=m, glass=g), dict(solid=l, glass=lg), {}
def simple(draw, ratio=.25, **k):
    def f(): m = draw(Mesh()); return dict(solid=m), dict(solid=decimate(m, ratio)) if ratio else None, k
    return f
def shutbox(m): box(m, 0, .20, -.68, .68, 0, .26, 'house', .02, True); box(m, .04, .16, -.66, .66, -.03, 0, 'grey', 0, True); return m
def blind(m): [box(m, -.10 + .004, -.085 + .012, -.6, .6, i / 22, (i + .86) / 22, 'house', .003) for i in range(22)]; return m
def leaves(m):
    """Pair of louvred shutters folded back against the wall, for an opening 1.2 wide and 2.1 high; z = 0 at the sill."""
    for s, tilt in ((-1, .02), (1, .06)):
        a, b = .80, 1.36; o = lambda y: .09 + tilt * (y - a) / (b - a); q = Mesh(); box(q, 0, .035, a, a + .06, 0, 2.1, 'house', .004); box(q, 0, .035, b - .06, b, 0, 2.1, 'house', .004); [box(q, 0, .035, a, b, z, z + .08, 'house', .004) for z in (0, .98, 2.02)]
        for z0, z1 in ((.09, .97), (1.07, 2.01)): n = round((z1 - z0) / .048); [q.add([(.030, a + .06, z0 + i * .048), (.030, b - .06, z0 + i * .048), (.006, b - .06, z0 + i * .048 + .045), (.006, a + .06, z0 + i * .048 + .045)], [[0, 1, 2, 3]], 'house') for i in range(n)]
        box(q, -.002, .004, a + .05, b - .05, .05, 2.05, 'house', 0); q.v = [(u + o(y), s * y, z) for u, y, z in q.v]
        if s < 0: q.f = [f[::-1] for f in q.f]
        m.join(q); [box(m, .02, .11, *sorted((s * .77, s * .81)), z, z + .05, 'iron', 0, True) for z in (.25, 1.8)]
    return m
def wash(which):
    """A washing line on two rods, 1.6 m wide, 0.32 m out; things hang from z = 0 down."""
    def f(m):
        r = random.Random(which + 5); [tube(m, [(0, y, -.02), (.34, y, 0)], .010, 'iron', 4) for y in (-.82, .82)]
        for o in (.20, .32): tube(m, [(o, y, -.02 * (1 - (y / .8) ** 2)) for y in np.linspace(-.82, .82, 7)], .003, 'matte', 3, tint=(.5, .5, .48))
        y = -.76; C_ = [[(.60, .60, .57), (.62, .61, .57), (.10, .18, .36), (.58, .55, .48)], [(.45, .08, .07), (.60, .60, .57), (.05, .06, .09), (.50, .42, .20)], [(.30, .42, .50), (.61, .60, .56), (.60, .60, .57), (.14, .26, .20)]][which]; i = 0
        while y < .60:
            k = ('towel', 'shirt', 'sheet', 'trousers', 'small')[(i * 2 + which) % 5]; w = dict(towel=.40, shirt=.46, sheet=.70, trousers=.36, small=.22)[k]; w = min(w, .78 - y); h = dict(towel=.62, shirt=.62, sheet=.85, trousers=.86, small=.28)[k] * r.uniform(.85, 1.1); c = C_[i % 4]; o0 = .32 if i % 3 else .20; n, p = 13, r.uniform(0, 6)
            if w > .15:
                for (u0, u1, z0, z1) in {'shirt': [(.16, .84, 0, 1), (0, .18, 0, .42), (.82, 1, 0, .42)], 'trousers': [(0, 1, 0, .28), (0, .46, .27, 1), (.54, 1, .27, 1)]}.get(k, [(0, 1, 0, 1)]):
                    R = [[(o0 + (.006 + .030 * t) * math.sin(u * w * 26 + p + 1.5 * t) + .02 * t * math.sin(p), y + w * u + .010 * math.sin(9 * u + p) * t, -.004 - h * t - .012 * math.sin(u * 7 + p) * t) for u in np.linspace(u0, u1, n)] for t in np.linspace(z0, z1, 6)]
                    for a, b in zip(R, R[1:]): m.add(a + b, [[n + j, n + j + 1, j + 1, j] for j in range(n - 1)], 'matte', True, tint=c); m.add(a + b, [[j, j + 1, n + j + 1, n + j] for j in range(n - 1)], 'matte', True, tint=tuple(v * .9 for v in c))
            y += w + r.uniform(.02, .09); i += 1
        return m
    return f
def shutter(m):
    for i in range(32): box(m, -.22, -.20 + .012, -1.025, 1.025, i * .1, i * .1 + .088, 'house', .012)
    quad(m, -.215, -1.05, 1.05, 0, 3.2, 'house', (.45, .45, .45))      # the joints between the slats are dark: a sunny wall 1.7 m behind shone through them
    [box(m, -.24, -.12, *sorted((s * 1.03, s * 1.1)), 0, 3.2, 'grey', .005) for s in (-1, 1)]; box(m, -.22, -.17, -1.05, 1.05, 0, .09, 'grey', .006); return m
def far_shutter():
    """From far one plate in the mean colour of slats and joints: thinned-out slats left jagged black gaps (Rua do Alecrim, 23 December)."""
    l = Mesh(); quad(l, -.20, -1.03, 1.03, 0, 3.2, 'house', (.93, .93, .93)); [box(l, -.24, -.12, *sorted((s * 1.03, s * 1.1)), 0, 3.2, 'grey', 0) for s in (-1, 1)]; return l
def flowers(m):
    """Geraniums in a grey box hooked on the railing (photo 232): round leaves low down, full heads of small petals above."""
    r = random.Random(8); box(m, .05, .23, -.42, .42, 0, .17, 'matte', .015, True, (.10, .11, .12)); box(m, .035, .245, -.43, .43, .145, .175, 'matte', .008, True, (.12, .13, .14))
    def petal(c, n, s, t, k=5, back=True): n = np.array(n, float); n /= np.linalg.norm(n) + 1e-9; u = np.cross(n, (.3, .5, .81)); u /= np.linalg.norm(u) + 1e-9; v = np.cross(n, u); c = np.array(c); p = [tuple(c + s * (math.cos(w) * u + math.sin(w) * v)) for w in np.arange(k) * math.tau / k]; m.add(p, [list(range(k)), list(range(k))[::-1]][:1 + back], 'matte', tint=t)
    for _ in range(240):      # a dense mound of round leaves that hangs over the box
        y, u = r.uniform(-.49, .49), r.uniform(-1, 1); top = .27 * math.sqrt(1 - u * u * .85) * (1 - .35 * abs(y / .49) ** 3); k = r.uniform(.65, 1.45); petal((.14 + .19 * u, y, .15 + top * r.uniform(.45, 1.0)), (1.1 * u + r.gauss(0, .3), y + r.gauss(0, .3), .8), r.uniform(.030, .046), (.075 * k, .160 * k, .026 * k), 8)
    for i in range(11):      # heads the size of a fist, one in four white
        c = np.array((r.uniform(.04, .27), -.43 + .86 * i / 10 + r.gauss(0, .02), r.uniform(.38, .52))); tube(m, [(.14, float(c[1]) * .92, .17), tuple(c)], .005, 'matte', 3, tint=(.07, .14, .03)); white = i % 4 == 2; R = r.uniform(.052, .070); base = (.62, .60, .56) if white else (.58, .012, .022); ball(m, tuple(c), R * .86, 'matte', 7, 5, tuple(v * .55 for v in base))
        for q in range(80): z = 1 - 1.75 * (q + .5) / 80; a = q * 2.39996; b = math.sqrt(1 - z * z); n = np.array((b * math.cos(a), b * math.sin(a), z)); k = r.uniform(.62, 1.12); petal(c + n * R * (1, 1, .85) * r.uniform(.84, 1.16), n + np.array([r.gauss(0, .55) for _ in range(3)]), R * r.uniform(.19, .27), tuple(v * k for v in base), 5, False)
    return m
def far_parasol():      # from far: the cloth's own outline as a plain tent with a hem, and a pole. Thinning out the real one left spikes
    m = parasol(Mesh()); V = np.array([m.v[a] for f, mat in zip(m.f, m.m) if mat == 'house' for a in f]); n = 24; ang = np.arctan2(V[:, 1], V[:, 0]); R = np.hypot(V[:, 0], V[:, 1]); rim = []
    for k in range(n): w = k * math.tau / n; near = np.abs((ang - w + math.pi) % math.tau - math.pi) < math.pi / n * 1.2; i = np.flatnonzero(near)[np.argmax(R[near])]; rim.append((R[i] * math.cos(w), R[i] * math.sin(w), V[near & (R > R[i] - .05)][:, 2].max()))
    l = Mesh(); top = (0, 0, float(V[:, 2].max())); low = [(x, y, z - .10) for x, y, z in rim]; fan = [[0, 1 + k, 1 + (k + 1) % n] for k in range(n)]; l.add([top] + rim, fan, 'house'); l.add([top] + rim, [f[::-1] for f in fan], 'house'); l.add(rim + low, [q for k in range(n) for q in ([k, n + k, n + (k + 1) % n, (k + 1) % n], [(k + 1) % n, n + (k + 1) % n, n + k, k])], 'house'); lathe(l, [(.025, 0), (.025, top[2])], (0, 0, 0), 'grey', 6); lathe(l, [(.28, 0), (.28, .07), (.03, .09)], (0, 0, 0), 'grey', 10); return dict(solid=m), dict(solid=l), dict(reach=.9)
def rail(m):
    [tube(m, [(0, -.5, z), (0, .5, z)], .013, 'house', 4) for z in (.35, .7, 1.05)]; tube(m, [(0, 0, 0), (0, 0, 1.05)], .016, 'house', 4); return m
def garland(m, pts, size, seed=2):      # leaves and fruit strung along a line
    r = random.Random(seed); P_ = np.array(pts, float); t = np.linspace(0, len(P_) - 1, int(5 * (len(P_) - 1)) + 1)
    for a in t: i = min(int(a), len(P_) - 2); p = P_[i] + (P_[i + 1] - P_[i]) * (a - i); s = size * r.uniform(.65, 1.15) * (1 + .6 * math.sin(math.pi * a / (len(P_) - 1))) * .7; ball(m, (float(p[0]) + s * .3, float(p[1]) + r.gauss(0, s * .3), float(p[2]) + r.gauss(0, s * .3)), (s * .8, s * r.uniform(.7, 1.2), s * r.uniform(.7, 1.2)), 'stone', 7, 4)
def swag(m):
    """Garland between two bows with hanging ends (photo 232)."""
    garland(m, [(.02, -.42 + .84 * k / 8, .42 - .26 * math.sin(math.pi * k / 8)) for k in range(9)], .055); [garland(m, [(.02, s * .46, .44), (.02, s * .47, .28), (.02, s * .46, .08)], .042, 3) for s in (-1, 1)]; [tube(m, [(.03, s * .45 + .07 * math.cos(w), .47 + .055 * math.sin(w)) for w in np.linspace(0, math.tau, 9)], .018, 'stone', 5) for s in (-1, 1)]; return m
def parasol(m): p = parasol_open(1.75, 2.12, 2.72); p.m = ['house' if x in ('cloth', 'canvas') else x for x in p.m]; p.v = [(o, y, z - G) for o, y, z in p.v]; m.join(p); return m
def table(m): t = Mesh(); t.join(TABLE(False, C('b9b2a2'))); t.v = [(o, y, z - G) for o, y, z in t.v]; m.join(t); lathe(m, [(.03, .735), (.034, .80), (.030, .80)], (.1, .12, 0), 'gloss', 8, (.5, .5, .48)); box(m, -.05, .05, -.03, .03, .735, .82, 'matte', .003, True, (.05, .05, .06)); box(m, -.30, -.10, -.32, -.18, .735, .742, 'matte', 0, True, (.55, .52, .45)); return m
def chair(m):      # the woven shell is one sheet: it gets a second one facing the other way, or one looks through the chair from the front
    c = Mesh(); c.join(CHAIR(7)); back = Mesh(); w = [f for f, x in zip(c.f, c.m) if x == 'rattan']; ix = {a: i for i, a in enumerate(sorted({a for f in w for a in f}))}; back.add([(c.v[a][0], c.v[a][1] + .002, c.v[a][2] + .002) for a in ix], [[ix[a] for a in f[::-1]] for f in w], 'rattan', True); assert w; c.join(back)
    c.m = ['house' if x in ('rattan', 'matte') else x for x in c.m]; c.t = [(1, 1, 1)] * len(c.v); c.v = [(o, y, z - G) for o, y, z in c.v]; m.join(c); return m
def cloth(m):
    """Table cloth: flat on the table, falling in soft folds, longest at the corners."""
    a, n = .37, 48; W_ = [k * math.tau / n for k in range(n)]; sq = lambda w: 1 / max(abs(math.cos(w)), abs(math.sin(w))); e = [(sq(w) - 1) / (math.sqrt(2) - 1) for w in W_]; at = lambda k, r, z: (r * sq(W_[k]) * math.cos(W_[k]), r * sq(W_[k]) * math.sin(W_[k]), z)
    fold = [math.sin(W_[k] * 12) * .5 + math.sin(W_[k] * 7 + 1) * .5 for k in range(n)]; R = [[at(k, a, .752) for k in range(n)], [at(k, a + .010, .744) for k in range(n)], [at(k, a + .018 + .010 * fold[k], .67) for k in range(n)], [at(k, a + .022 + .024 * fold[k] + .02 * e[k], .56 - .10 * e[k]) for k in range(n)]]
    m.add([(0, 0, .752)] + R[0], [[0, 1 + k, 1 + (k + 1) % n] for k in range(n)], 'house'); [m.add(p + q, [[k, n + k, n + (k + 1) % n, (k + 1) % n] for k in range(n)], 'house', True) for p, q in zip(R, R[1:])]; m.add(R[2] + R[3], [[(k + 1) % n, n + (k + 1) % n, n + k, k] for k in range(n)], 'house', True); return m
def setting(m):      # two people have eaten here
    for s in (-1, 1): lathe(m, [(.10, .764), (.125, .772), (.118, .774), (.07, .766), (0, .766)], (0, s * .19, 0), 'gloss', 16, (.62, .61, .58)); lathe(m, [(.030, .754), (.006, .758), (.005, .83), (.032, .87), (.034, .92), (.029, .95)], (s * .10 + .08, s * .10, 0), 'gloss', 10, (.40, .42, .42)); box(m, -.17, -.13, s * .19 - .09, s * .19 + .09, .754, .757, 'matte', 0, True, (.55, .52, .46))
    lathe(m, [(.034, .754), (.036, .90), (.013, .97), (.014, 1.03), (0, 1.03)], (-.24, .05, 0), 'gloss', 10, (.03, .06, .03)); [ball(m, (.02 * i - .02, .19 + .03 * (i % 2), .785), (.03, .025, .016), 'matte', 7, 4, c) for i, c in enumerate(((.42, .20, .07), (.12, .20, .05), (.45, .34, .14)))]; return m
def screen(m):
    """Wind screen round a terrace: dark planter foot, glass above (photo 235)."""
    box(m, -.12, .12, -.77, .77, -.02, .60, 'house', .015, True); box(m, -.13, .13, -.78, .78, .60, .63, 'house', .008, True); [box(m, .118, .124, y - .32, y + .32, .10, .50, 'house', .01, True) for y in (-.38, .38)]; box(m, -.03, .03, -.77, .77, 1.52, 1.56, 'grey', .005, True); [box(m, -.025, .025, *sorted((s * .8, s * .76)), .62, 1.56, 'grey', .004, True) for s in (-1, 1)]; [box(m, -.10, .10, *sorted((s * .75, s * .6)), 0, .04, 'rubber', 0, True) for s in (-1, 1)]; return m
def screen_(): m = screen(Mesh()); g = Mesh(); quad(g, 0, -.76, .76, .62, 1.52, 'shopglass'); quad(g, -.005, .76, -.76, .62, 1.52, 'shopglass'); return dict(solid=m, pane=g), dict(solid=decimate(m, .4), pane=g), {}
MENUS = [('Bradley Hand Bold.ttf', ['Menu do dia', 'Sopa 2', 'Sardinhas 9', 'Bacalhau 12', 'Polvo 14', 'Bitoque 8', 'Vinho 3', 'Sangria 4']), ('Chalkduster.ttf', ['Almoço', 'Caldo verde', 'Arroz de pato', 'Prego 6', 'Imperial 2']), ('Comic Sans MS Bold.ttf', ['HAPPY HOUR', 'Caipirinha 5', 'Mojito 6', 'Aperol 6', 'Porto 4', '16h às 19h'])]
def board(m, words=True, which=0):
    for s in (-1, 1): v = lambda y, z: (s * (.24 - .22 * z / 1.15), y, z); q_ = [v(-.32, .05), v(.32, .05), v(.32, 1.15), v(-.32, 1.15)]; m.add(q_, [[0, 1, 2, 3][::s]], 'matte', tint=(.022, .022, .024)); m.add([(o - s * .02, y, z) for o, y, z in q_], [[0, 1, 2, 3][::-s]], 'matte', tint=(.08, .05, .03)); [tube(m, [v(y, 0), v(y, 1.17)], .016, 'wood', 5) for y in (-.33, .33)]; tube(m, [v(-.33, 1.16), v(.33, 1.16)], .016, 'wood', 5)
    if words:      # chalk on the slate; from far a few pale lines do
        for s in (-1, 1):
            for i, w in enumerate(MENUS[which][1]): t = Mesh(); fronts.lettering(t, w, 0, 0, min(.10 if i else .125, .95 / len(w)), 0, 'matte', MENUS[which][0], tint=(.50, .48, .44) if i % 3 else (.55, .42, .16), grow=.0012); z = .98 - i * .94 / len(MENUS[which][1]); m.add([(s * (.245 - .22 * (z + c) / 1.15), s * b, z + c) for a, b, c in t.v], t.f, 'matte', tint=t.t)
        return m
    r = random.Random(3)
    for s in (-1, 1):
        for i in range(8): z = 1.02 - i * .11; y = -.26; n = r.uniform(.25, .5); o = lambda zz: s * (.245 - .22 * zz / 1.15); m.add([(o(z), y, z), (o(z), y + n, z), (o(z + .035), y + n, z + .035), (o(z + .035), y, z + .035)], [[0, 1, 2, 3][::s]], 'matte', tint=(.30, .29, .26))
    return m
def photoboard():      # printed board with pictures of the dishes (photo 232)
    m = Mesh(); board(m, False); n, _, _ = note('menu1')(); k = 1.0; n = n['solid']
    for s in (-1, 1): m.add([(s * (.262 - .22 * (z * 1.7 + .08) / 1.15 + o), s * y * 1.45, z * 1.7 + .08) for o, y, z in n.v], n.f, 'matte', tint=n.t)
    return dict(solid=m), dict(solid=decimate(m, .3)), {}
def awn(m): awning(m, -1.5, 1.5, 0, 1.25, .45, (1, 1, 1), .22); m.m = ['house' if x == 'cloth' else x for x in m.m]; m.v = [(o, y, z) for o, y, z in m.v]; k = Mesh(); k.join(m); k.f = [f[::-1] for f in k.f]; keep = [i for i, x in enumerate(k.m) if x == 'house']; k.f, k.m, k.s = [k.f[i] for i in keep], ['house'] * len(keep), [k.s[i] for i in keep]; k.v = [(o, y, z - .004) for o, y, z in k.v]; k.t = [(.55, .55, .55)] * len(k.v); m.join(k); return m
def pipe(m): tube(m, [(.09, 0, z) for z in np.linspace(0, 1, 3)], .048, 'pipe', 8); tube(m, [(.09, 0, .5), (.09, 0, .525)], .06, 'pipe', 8); box(m, 0, .09, -.012, .012, .5, .53, 'pipe'); return m
def urn(m): lathe(m, [(.16, 0), (.16, .10), (.07, .16), (.06, .22), (.20, .42), (.24, .58), (.20, .66), (.13, .70), (.16, .76), (.05, .92), (.03, 1.0), (0, 1.05)], (0, 0, 0), 'stone', 14); return m
def cartouche(m):
    """Carved shield in scrolls, shell on top, garlands at both sides (photos 232, 1138), 1.5 wide and 1.35 high."""
    ball(m, (.03, 0, .62), (.13, .25, .34), 'stone', 16, 10); spiral = lambda y, z, r, s, a0, turns, w: tube(m, [(.06 + .05 * k, y + s * r * (1 - .82 * k) * math.cos(a0 + turns * math.tau * k), z + r * (1 - .82 * k) * math.sin(a0 + turns * math.tau * k)) for k in np.linspace(0, 1, 20)], w, 'stone', 6)
    tube(m, [(.07, .33 * math.cos(w), .62 + .43 * math.sin(w)) for w in np.linspace(0, math.tau, 25)], .045, 'stone', 7)
    for s in (-1, 1):
        spiral(s * .40, 1.02, .17, s, 2.6, -1.3, .040); spiral(s * .42, .30, .16, s, 3.6, 1.3, .038); spiral(s * .20, .10, .11, s, 1.6, 1.2, .030); garland(m, [(.03, s * .50, .98), (.03, s * .62, .84), (.03, s * .69, .62), (.03, s * .66, .36), (.03, s * .64, .12)], .072, 4)
    [ball(m, (.09, .20 * math.sin(w), 1.10 + .16 * math.cos(w)), (.07, .045, .10), 'stone', 7, 5) for w in np.linspace(-1.2, 1.2, 7)]; ball(m, (.12, 0, 1.08), (.07, .07, .06), 'stone', 8, 5); garland(m, [(.05, -.14, .10), (.05, 0, .0), (.05, .14, .10)], .06, 5); return m
def console(m): b = Building('c', -1, 1, 1); b.fac = 'stone'; corbel(b, 0, 0, .22, .5, .55); m.join(b.m); return m
def drain(m): box(m, -.16, .16, -.3, .3, -.01, .006, 'iron', .002, True); [box(m, -.13, .13, -.26 + i * .065, -.235 + i * .065, .006, .010, 'rubber', 0, True) for i in range(9)]; return m
def cover(m):
    """Square iron cover in the paving, its middle filled with small stones (photo 232)."""
    box(m, -.34, .34, -.34, .34, -.02, .004, 'iron', .003, True); r = random.Random(3); [box(m, -.30 + i * .1, -.21 + i * .1, -.30 + j * .1, -.21 + j * .1, .004, .009, 'matte', .004, True, tuple(v * r.uniform(.75, 1.1) for v in (.36, .29, .19))) for i in range(6) for j in range(6)]; return m
def letter(ch, font):
    """One raised capital, 1 m type size; its box in pieces.json is followed by how far the next letter starts."""
    def f(): m = Mesh(); fronts.lettering(m, ch, 0, 0, 1, 0, 'house', FONTS[font], depth=.06, align='LEFT'); return dict(solid=m), None, {}
    return f
FONTS = dict(s='Times New Roman Bold.ttf', g='Arial Bold.ttf', n='Arial Narrow Bold.ttf', i='Georgia Bold Italic.ttf'); CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÓÇÃÁÉÍÊÚ&'0123456789"
def advance(ch, font):
    w = lambda t: (lambda m: max(v[1] for v in m.v) - min(v[1] for v in m.v))((lambda m: (fronts.lettering(m, t, 0, 0, 1, 0, 'house', FONTS[font], align='LEFT'), m)[1])(Mesh())); return round(w(f'H{ch}H') - w('HH'), 3)
PIECES = {
 'fr': lambda: win(1.25, 2.75, 0, sill=False, rows=3, trans=.24, panel=.5), 're': lambda: win(1.2, 2.1), 'lo': lambda: win(1.2, 1.8), 'sg': lambda: win(1.15, 1.75, .13), 'mz': lambda: win(2.0, 2.65, .22, 'plain', leaves=3, rows=1, trans=.3),
 'bk': lambda: win(1.5, 2.75, .34, 'plain', sill=False, rows=3, trans=.26, panel=.4), 'br': lambda: win(1.15, 2.75, 0, 'plain', sill=False, rows=5, trans=.22, panel=.3, brown=True), 'brw': lambda: win(1.3, 2.25, 0, 'plain', rows=5, trans=.26, brown=True),
 'bal_turned': lambda: balcony(1.95, .55, 'turned', .125), 'bal_bars': lambda: balcony(1.95, .55, 'bars'), 'bal_lace': lambda: balcony(1.95, .55, 'lace'), 'bow_bars': lambda: balcony(2.3, .5, 'lace', .11, bow=.28), 'run_turned': lambda: balcony(1.0, .55, 'turned', .125, ends=False), 'run_bars': lambda: balcony(1.0, .55, 'bars', ends=False), 'end_turned': end('turned'), 'end_bars': end('bars'),
 **{f'{k}{"d" * d}': shop(k, d) for k in ('clothes', 'souvenir', 'gold', 'cafe', 'cakes') for d in (0, 1)}, 'empty': shop('empty', 0), 'house': house_door, 'shutter': lambda: (dict(solid=shutter(Mesh())), dict(solid=far_shutter()), {}), 'lamp': lamp, 'eave': eave, 'dorm': dorm,
 'shutbox': simple(shutbox, 1), 'leaves': simple(leaves, .12), **{f'wash{i}': simple(wash(i), .4) for i in range(3)}, 'blind': simple(blind, .1), 'flowers': simple(flowers, .3), 'parasol': far_parasol, 'table': simple(table, .2), 'cloth': simple(cloth, .3), 'setting': simple(setting, .2), 'run_lace': lambda: balcony(1.0, .55, 'lace', .11, ends=False, one=curls), 'chair': simple(chair, .12), 'screen': screen_, **{f'board{i}': (lambda i=i: (dict(solid=board(Mesh(), True, i)), dict(solid=board(Mesh(), False)), {})) for i in range(3)}, 'board3': photoboard, **{f'note_{k}': note(k) for k in NOTES}, 'display': shop('display', 0), 'awning': simple(awn, .15), 'pipe': simple(pipe, .5),
 **{f'{k}_{ch}': letter(ch, k) for k in FONTS for ch in CHARS}, 'urn': simple(urn, .3), 'cartouche': simple(cartouche, .3), 'swag': simple(swag, .3), 'rail': simple(rail, .5), 'bow_wide': lambda: balcony(4.7, .5, 'lace', .13, bow=.42, one=bell(4.7, .5, .42, .2)), 'arch': lambda: win(3.7, 2.95, .85, sill=False, leaves=4, rows=2, trans=.36, band=.42, key=True, deep=2.6), 'bra': lambda: win(1.3, 2.35, .45, rows=5, trans=.30, brown=True, band=.24), 'hb': lambda: win(1.2, 2.75, .42, sill=False, rows=3, trans=.28, panel=.4, band=.26, key=True), 'tri': tri, 'dormstone': dormstone,
 **{f'w{k}': wide(k) for k in ('empty', 'gold', 'cafe')}, 'wpanels': panels(6.6, 5, 2), 'wpanels3': panels(4.2, 3, 1), 'wfabric': fabric, 'vitrine': vitrine(0), 'vitrine_lamp': vitrine(1), 'arcade': arcade('clothes', 1), 'arccafe': arcade('cafe', 1), 'arcshow': arcade('display', 0), 'kiosk': simple(kiosk, .5), 'litter': simple(litter, .5), 'cabinet': simple(cabinet, .5), 'console': simple(console, 1), 'drain': simple(drain, .3), 'cover': simple(cover, .1)}

# ---------------------------------------------------------------- write
KEY = hashlib.md5(pathlib.Path(__file__).read_bytes()).hexdigest(); index, blob, total = {}, bytearray(), 0
for name, f in PIECES.items():
    c = HERE / 'cache' / f'{name}.pkl'
    if c.exists() and (ONLY and name not in ONLY or not ONLY and pickle.loads(c.read_bytes())[0] == KEY): d = pickle.loads(c.read_bytes())[1]
    else:
        t = time.time(); full, light, k = f(); d = [{p: pack(m, **{**k, **({} if p != 'fac' else dict(inside=False))}) for p, m in lod.items() if m.f} for lod in (full, light) if lod]; c.write_bytes(pickle.dumps((KEY, d))); print(f'{name:12s} {time.time() - t:5.1f} s', [{p: len(i) // 3 for p, (_, i) in l.items()} for l in d], flush=True)
    index[name] = []
    for lod in d:
        e = {}
        for p, (v, i) in lod.items():
            lo, hi = v[:, :3].min(0), v[:, :3].max(0); sz = np.maximum(hi - lo, 1e-4); n = len(v); raw = np.zeros(n, np.dtype([('p', '<u2', 3), ('o', 'i1', 2), ('c', 'u1', 4), ('k', 'u1', 4), ('u', '<u2', 2), ('x', 'u1', 0)])); raw['p'] = np.round((v[:, :3] - lo) / sz * 65535); raw['o'] = v[:, 3:5]; raw['c'] = v[:, 5:9]; raw['k'] = v[:, 9:13]; raw['u'] = v[:, 13:15]
            while len(blob) % 4: blob.append(0)
            e[p] = dict(at=len(blob), n=n, i=len(i), lo=lo.round(4).tolist(), size=sz.round(5).tolist())
            for a in ('p', 'o', 'c', 'k', 'u'): blob += raw[a].tobytes()
            while len(blob) % 4: blob.append(0)
            blob += i.astype('<u4' if n > 65535 else '<u2').tobytes(); total += len(i) // 3
        index[name].append(e)
index['advance'] = {f'{k}_{ch}': advance(ch, k) for k in FONTS for ch in CHARS}; (HERE / 'shared/pieces.bin.gz').write_bytes(gzip.compress(bytes(blob), 9, mtime=0)); (HERE / 'shared/pieces.json').write_text(json.dumps(index, separators=(',', ':')))
# detail maps: slope x, slope y, brightness of one kit material under each other in one grey picture (colour pictures lose their fine slopes when compressed)
def grey(n):
    im = bpy.data.images.load(str(KIT / 'tex' / f'{n}.webp')); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[..., :3]
tex.TEX = HERE / 'cache'
for i, k in enumerate(('stone', 'plaster', 'clay', 'wood')):
    c = grey(k + '_c'); l = c.mean(2); l = l / l.mean() / 2; n = grey(k + '_n')[..., :2] if (KIT / 'tex' / f'{k}_n.webp').exists() else tex.normal(l * 2, .6)[..., :2]; s = 1024; fit = lambda a: a[(np.arange(s) * a.shape[0] // s)][:, (np.arange(s) * a.shape[1] // s)]; tex.save(np.concatenate([fit(n[..., 0]), fit(n[..., 1]), fit(l)], 0), f'../shared/{k}', 80)
import shutil; [shutil.copy(KIT / 'tex' / f'{n}.webp', HERE / 'shared' / f'{n}.webp') for n in ('interiors_c', 'wares_c')]
sizes = {f.name: f.stat().st_size for f in (HERE / 'shared').iterdir()}; print('triangles', total, 'raw MB', round(len(blob) / 1e6, 2), 'shared MB', round(sum(sizes.values()) / 1e6, 2), sizes, f'{time.time() - T0:.0f} s')
assert sum(sizes.values()) < 12e6
