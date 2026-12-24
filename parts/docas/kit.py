# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Helpers and materials of the near version (near.py). Everything is drawn in the row frame of build.py: o = out of the front to the water, y = along the row to the east, z = project height; near.py puts the objects in their place."""
import math, pathlib, random, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'buildings')]
from mesh import Mesh, box, strip, tube, lathe, ball, run, text
from tex import SIZE
TEX = HERE/'tex'
# tints, linear; they multiply the pictures of tex.py
T = dict(steel=(.105, .118, .120), rail=(.40, .42, .41), white=(.80, .79, .75), pale=(.47, .48, .46), black=(.022, .022, .024), brick=(.62, .60, .60), brick2=(.86, .80, .78), orange=(.66, .245, .10), pink=(.56, .235, .17), offwhite=(.80, .78, .72), tile=(.85, .52, .32), tile2=(.60, .44, .34), slate=(.34, .40, .46),
    canvas=(.84, .80, .70), grey=(.30, .315, .33), dark=(.045, .05, .055), red=(.50, .055, .035), blue=(.03, .10, .36), navy=(.02, .035, .09), green=(.03, .15, .10), wood=(.55, .40, .27), yellow=(.72, .44, .03), soffit=(.20, .13, .08), stone=(.86, .83, .76), brown=(.16, .062, .045), alu=(.62, .63, .64))
def noise(p, s=0.):
    """Smooth drift in space, -1 to 1: the big clouds of dirt that a small repeating picture cannot have."""
    x, y, z = p; s *= 1.7
    return (math.sin(x*.71 + y*.43 + z*1.1 + s) + math.sin(y*.93 - x*.57 + z*.61 + 2.1 + s*2.3) + math.sin(y*.27 + z*1.9 + x*.31 + 4.4 + s*.7) + .7*math.sin(y*2.3 + z*2.9 - x*1.7 + s*3.1) + .5*math.sin(y*5.1 - z*3.7 + x*4.3 + s))/3.4
def mul(c, k): return tuple(min(1., a*b) for a, b in zip(c, k if np.ndim(k) else (k, k, k)))
def mix(a, b, t): return tuple(x*(1 - t) + y*t for x, y in zip(a, b))
def aged(c, amount=.16, s=0., low=None, lowc=(.55, .50, .42), top=None):
    """Tint by place: clouds, and darker towards the height low (splash) or top (soot under an eave). low, top = (where fully dirty, where clean again)."""
    def f(p):
        k = 1 + amount*noise(p, s); t = mul(c, k)
        for q in (low, top):
            if q: a = min(1, max(0, (p[2] - q[1])/(q[0] - q[1]))); t = mul(t, mix((1, 1, 1), lowc, a*a*(.8 + .3*noise(p, s + 5))))
        return t
    return f
def tinted(m, c, verts): return [c(p) for p in verts] if callable(c) else c
def face(m, pts, mat, tint=(1, 1, 1), uv=None, both=False):
    """Flat face, seen from the side where the points run counter-clockwise."""
    n = len(pts); m.add(pts, [list(range(n))], mat, False, tinted(m, tint, pts), uv)
    if both: m.add(pts, [list(range(n))[::-1]], mat, False, tinted(m, tint, pts), uv)          # own points: Blender calls two faces on the same points broken
def grid(m, P, mat, tint=(1, 1, 1), uv=None, smooth=False, flip=False):
    """Sheet from a table of points P[i][j]. Seen from the side of (d/di) x (d/dj). uv: table of the same size."""
    n, k = len(P), len(P[0]); v = [tuple(p) for r in P for p in r]; f = [[i*k + j, (i + 1)*k + j, (i + 1)*k + j + 1, i*k + j + 1] for i in range(n - 1) for j in range(k - 1)]
    m.add(v, [q[::-1] for q in f] if flip else f, mat, smooth, tinted(m, tint, v), [tuple(u) for r in uv for u in r] if uv is not None else None)
def flat(m, o0, o1, y0, y1, z, mat, tint=(1, 1, 1), cell=1.2, up=True, smooth=True):
    """Level or gently sloping floor; z: number or function (o, y)."""
    a, b = (np.linspace(p, q, max(1, math.ceil(abs(q - p)/cell)) + 1) for p, q in ((o0, o1), (y0, y1))); h = z if callable(z) else lambda o, y: z; grid(m, [[(o, y, h(o, y)) for y in b] for o in a], mat, tint, None, smooth, not up)
def bx(m, o0, o1, y0, y1, z0, z1, mat, tint=(1, 1, 1), b=0., back=True):
    """Box; all six sides unless back=False."""
    k = len(m.v); box(m, o0, o1, y0, y1, z0, z1, mat, b, back)
    m.t[k:] = [tint(p) if callable(tint) else tuple(tint) for p in m.v[k:]]
def bar(m, a, b, w, h, mat='steel', tint=(1, 1, 1), up=(0, 0, 1), caps=True):
    """Square member from a to b: w across, h in the direction of up."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a)/np.linalg.norm(b - a); up = np.array(up, float)
    if abs(d @ up) > .97: up = np.array((1., 0, 0))
    s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d); c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; v = [tuple(p + s*w/2*i + u*h/2*j) for p in (a, b) for i, j in c]
    m.add(v, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i][::-1] for i in range(4)] + ([[0, 1, 2, 3], [7, 6, 5, 4]] if caps else []), mat, False, tinted(m, tint, v))
    # winding is checked once by selfcheck() below
def pipe(m, pts, r, mat='steel', tint=(1, 1, 1), n=6, caps=False):
    d = np.subtract(pts[-1], pts[0]); k = len(m.v); tube(m, pts, r, mat, n, caps, up=(1, .2, .1) if abs(d[2]) > .8*np.linalg.norm(d) else None); m.t[k:] = [tint(p) if callable(tint) else tuple(tint) for p in m.v[k:]]
def turned(m, prof, c, mat, tint=(1, 1, 1), n=12): k = len(m.v); lathe(m, prof, c, mat, n); m.t[k:] = [tint(p) if callable(tint) else tuple(tint) for p in m.v[k:]]
def clipped(poly, a, b):
    """Part of a (y, z) polygon under the line from a to b."""
    s = (b[1] - a[1])/(b[0] - a[0]); f = lambda p: a[1] + s*(p[0] - a[0]) - p[1]; out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        u, v = f(p), f(q)
        if u >= -1e-9: out.append(p)
        if (u > 1e-9 and v < -1e-9) or (u < -1e-9 and v > 1e-9): t = u/(u - v); out.append((p[0] + (q[0] - p[0])*t, p[1] + (q[1] - p[1])*t))
    return out
def wall(m, o, line, z0, holes, mat, tint, cell=1.1, flip=False, depth=.22, reveal=None):
    """Wall in the plane o under the roof line [(y, z)...] with rectangular holes (y0, y1, z0, z1) and their reveals, cut into cells for the tint by place."""
    ys = sorted({round(y, 4) for y, _ in line} | {round(h[i], 4) for h in holes for i in (0, 1)}); zt = max(z for _, z in line); zs = sorted({z0, zt} | {round(h[i], 4) for h in holes for i in (2, 3)}); fine = lambda k: [x for p, q in zip(k, k[1:]) for x in np.linspace(p, q, max(1, math.ceil((q - p)/cell)) + 1)[:-1]] + [k[-1]]; ys, zs = fine(ys), fine(zs)
    for a, b in zip(ys, ys[1:]):
        c = (a + b)/2; k = max(i for i, (y, _) in enumerate(line[:-1]) if y <= c); L = line[k], line[k + 1]
        for p, q in zip(zs, zs[1:]):
            if any(h[0] < c < h[1] and h[2] < (p + q)/2 < h[3] for h in holes): continue
            w = clipped([(a, p), (b, p), (b, q), (a, q)], *L)
            if len(w) > 2: v = [(o, y, z) for y, z in w]; face(m, v[::-1] if flip else v, mat, tint)
    g = -1 if flip else 1; d = o - g*depth; r = reveal or (mat, tint)
    for a, b, p, q in holes:
        for v in ([(o, a, p), (o, b, p), (d, b, p), (d, a, p)], [(o, b, q), (o, a, q), (d, a, q), (d, b, q)], [(o, a, q), (o, a, p), (d, a, p), (d, a, q)], [(o, b, p), (o, b, q), (d, b, q), (d, b, p)]): face(m, v[::g], *r)
def window(m, o, y0, y1, z0, z1, cols, lines, trim, r, w=.07, thin=.03, thick=0, deep=.07, open_=0., glass='glass'):
    """Steel or wooden window: frame, bars, one pane of glass per field, each set a hair out of true so that the reflections break as in real life. thick: every n-th upright is a post. open_: share of the fields hinged open at the top."""
    st = 'steel'; f = lambda a, b, p, q, d=deep: bx(m, o - d/2, o + d/2, a, b, p, q, st, trim)
    f(y0, y1, z0, z0 + w); f(y0, y1, z1 - w, z1); f(y0, y0 + w, z0 + w, z1 - w); f(y1 - w, y1, z0 + w, z1 - w); Y, Z = np.linspace(y0 + w/2, y1 - w/2, cols + 1), [z0 + w/2 + (z1 - z0 - w)*t for t in lines] if np.ndim(lines) else np.linspace(z0 + w/2, z1 - w/2, lines + 1)
    for i, y in enumerate(Y[1:-1], 1): t = w if thick and i % thick == 0 else thin; f(y - t/2, y + t/2, z0 + w, z1 - w, deep if t == w else deep*.6)
    for z in Z[1:-1]: f(y0 + w, y1 - w, z - thin/2, z + thin/2, deep*.55)
    for a, b in zip(Y, Y[1:]):
        for p, q in zip(Z, Z[1:]):
            if r.random() < open_: g = (q - p)*.42; h = q - .02; v = [(o + g, a + .03, p + .1), (o + g, b - .03, p + .1), (o + .03, b - .03, h), (o + .03, a + .03, h)]; face(m, v, glass, both=True); [bar(m, v[i], v[j], .035, .035, st, trim) for i, j in ((0, 1), (1, 2), (3, 0))]; bar(m, (o, a + .05, p + .5*(q - p)), (o + g*.7, a + .05, p + .1 + .3*(q - p)), .015, .015, st, trim); continue
            e = [r.uniform(-.004, .004) for _ in range(3)]; face(m, [(o + e[0], a, p), (o + e[1], b, p), (o + e[1] + e[2], b, q), (o + e[0] + e[2], a, q)], glass)
def stain(m, k, o, y0, y1, z0, z1, mirror=False, back=False):
    """Mark number k of tex/stain on a wall that looks to the water (or, back, to the city)."""
    j, i = divmod(k, 4); u0, u1 = (i + .02)/4, (i + .98)/4; v0, v1 = 1 - (j + .995)/2, 1 - (j + .005)/2
    if mirror: u0, u1 = u1, u0
    v = [(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)]; uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; face(m, v[::-1] if back else v, 'stain', uv=uv[::-1] if back else uv)
def mark(m, k, P):
    """The same on any four points: lower left, lower right, upper right, upper left."""
    j, i = divmod(k, 4); u0, u1 = (i + .02)/4, (i + .98)/4; v0, v1 = 1 - (j + .995)/2, 1 - (j + .005)/2; face(m, P, 'stain', uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
def cloth_sheet(m, P, tint, edge=0., mat='cloth'):
    """Hanging cloth from a table of points; seen from both sides (the material does that)."""
    grid(m, P, mat, tint, [[(sum(np.hypot(*np.subtract(P[i][q + 1][:2], P[i][q][:2])) for q in range(j))/1.2, i*.7) for j in range(len(P[0]))] for i in range(len(P))], True)
# ---------- materials
MATS = dict(brick={}, paint=dict(nrm=.7), tile={}, rubble={}, plank={}, paving={}, concrete={}, steel={}, rust={}, gel=dict(nrm=.6), cloth=dict(both=True), stain=dict(cut='BLEND'), room=dict(emit=.26), leaf=dict(cut='CLIP', both=True))
PLAIN = dict(glass=dict(c=(.035, .05, .052), rough=.04, tint=False, alpha=.42, ior=2.3), matte=dict(rough=.7, tint=True), globe=dict(c=(.80, .77, .68), rough=.35, tint=False, emit=.10), glow=dict(c=(1, .62, .28), rough=.4, tint=False, emit=2.2), lit=dict(c=(1, .76, .52), rough=.85, tint=True, emit=.055), sheetglass=dict(rough=.5, tint=True, alpha=.8, both=True))
def materials():
    M = {}
    def new(name, c=(1, 1, 1), rough=.6, tint=True, alpha=1., ior=1.5, both=False, emit=0.):
        m = bpy.data.materials.new('docas_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha; b.inputs['IOR'].default_value = ior; m.use_backface_culling = not both; m['tint'] = tint; M[name] = m
        if alpha < 1: m.surface_render_method = 'BLENDED'
        if emit: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
        return m, nt, b
    for name, k in MATS.items():
        m, nt, b = new(name, both=k.get('both', False), rough=.85); L = nt.links
        def pic(s): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(TEX/f'{name}_{s}.webp'), check_existing=True); t.image.colorspace_settings.name = 'sRGB' if s == 'c' else 'Non-Color'; return t
        c = pic('c'); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(c.outputs[0], x.inputs[6]); L.new(v.outputs[0], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color'])
        if k.get('emit'): L.new(c.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k['emit']          # lit rooms
        if (TEX/f'{name}_n.webp').exists(): n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = k.get('nrm', 1); L.new(pic('n').outputs[0], n.inputs['Color']); L.new(n.outputs[0], b.inputs['Normal'])
        if (TEX/f'{name}_r.webp').exists(): s = nt.nodes.new('ShaderNodeSeparateColor'); L.new(pic('r').outputs[0], s.inputs[0]); L.new(s.outputs[1], b.inputs['Roughness'])
        if k.get('cut') == 'BLEND': L.new(c.outputs[1], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
        if k.get('cut') == 'CLIP': g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; L.new(c.outputs[1], g.inputs[0]); L.new(g.outputs[0], b.inputs['Alpha'])
    for name, k in PLAIN.items():
        m, nt, b = new(name, **k)
        if k['tint']: v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; nt.links.new(v.outputs[0], b.inputs['Base Color'])
    return M
def autouv(mat):
    s = SIZE.get(mat, 1.)
    def f(c, n): a = np.abs(n).argmax(1)[:, None]; return np.where(a == 0, c[:, [1, 2]], np.where(a == 1, c[:, [0, 2]], c[:, [1, 0]]))/s
    return f
def triangles(m): return sum(len(f) - 2 for f in m.f)
def selfcheck():
    """Closed shapes must look outwards: the volume their faces enclose is positive."""
    def vol(m): return sum(np.dot(m.v[f[0]], np.cross(m.v[f[i]], m.v[f[i + 1]]))/6 for f in m.f for i in range(1, len(f) - 1))
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.3, -.5, .6)): m = Mesh(); bar(m, (0, 0, 0), d, .1, .2); assert vol(m) > 0, ('bar inside out', d)
    m = Mesh(); bx(m, 0, 1, 0, 1, 0, 1, 'steel'); assert vol(m) > .9, 'box inside out'
    m = Mesh(); flat(m, 0, 1, 0, 1, 0, 'steel'); a, b, c = (np.array(m.v[i]) for i in m.f[0][:3]); assert np.cross(b - a, c - a)[2] > 0, 'floor looks down'
def standing(o, y, z, turn=0., lean=0.):
    """A thing at (o, y, z) of the row frame that looks along the angle turn (0 = to the water, 90 degrees = east), as (x, y, z, turn, lean) in project metres. Things are drawn looking along their own +Y."""
    import build as B
    p = B.O + B.U*y - B.V*o; return (float(p[0]), float(p[1]), float(z), turn + B.TURN - math.pi, lean)
