# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Mesh kit. Local frame: o = metres out from the facade plane (+X), y = world Y (to the right seen from the square), z = up."""
import math, bpy, numpy as np

class Mesh:
    def __init__(s): s.v, s.f, s.m, s.s, s.uv, s.t = [], [], [], [], {}, []
    def add(s, verts, faces, mat, smooth=False, tint=(1, 1, 1), uv=None):
        """uv: per-vertex list, overrides the material's automatic mapping. tint: one colour or one per vertex."""
        n, k = len(s.v), len(s.f); s.v += [tuple(p) for p in verts]
        s.t += [tuple(t) for t in tint] if np.ndim(tint) == 2 else [tuple(tint)] * len(verts)
        for i, f in enumerate(faces):
            s.f.append([n + a for a in f]); s.m.append(mat); s.s.append(smooth)
            if uv is not None: s.uv[k + i] = [uv[a] for a in f]
        return s
    def join(s, o, d=(0, 0, 0), mirror=False):
        """Append another Mesh, moved by d; mirror flips y about its own origin."""
        n, k = len(s.v), len(s.f); g = -1 if mirror else 1
        s.v += [(a + d[0], g * b + d[1], c + d[2]) for a, b, c in o.v]; s.t += o.t; s.m += o.m; s.s += o.s
        s.f += [[n + a for a in (f[::-1] if mirror else f)] for f in o.f]
        for i, u in o.uv.items(): s.uv[k + i] = u[::-1] if mirror else u
    def split(s, key):
        """Sort the faces into separate meshes: key(material, centre) -> name."""
        out, idx = {}, {}
        for i, (f, mat, sm) in enumerate(zip(s.f, s.m, s.s)):
            k = key(mat, np.mean([s.v[a] for a in f], 0)); m, ix = out.setdefault(k, Mesh()), idx.setdefault(k, {}); g = []
            for a in f:
                if a not in ix: ix[a] = len(m.v); m.v.append(s.v[a]); m.t.append(s.t[a])
                g.append(ix[a])
            if i in s.uv: m.uv[len(m.f)] = s.uv[i]
            m.f.append(g); m.m.append(mat); m.s.append(sm)
        return out

def box(m, o0, o1, y0, y1, z0, z1, mat, b=0.0, back=False, tint=(1, 1, 1)):
    """Box standing on the wall; b chamfers the front edges. The back face is left out unless asked."""
    b = min(b, (y1 - y0) / 3, (z1 - z0) / 3, (o1 - o0) / 2)
    v = [(o0, y0, z0), (o0, y1, z0), (o0, y1, z1), (o0, y0, z1)]
    if b: v += [(o1 - b, y0, z0), (o1 - b, y1, z0), (o1 - b, y1, z1), (o1 - b, y0, z1)]
    v += [(o1, y0 + b, z0 + b), (o1, y1 - b, z0 + b), (o1, y1 - b, z1 - b), (o1, y0 + b, z1 - b)]
    f = [[k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i] for k in range(0, len(v) - 4, 4) for i in range(4)]
    f.append([len(v) - 4 + i for i in range(4)])
    if back: f.append([3, 2, 1, 0])
    if mat != 'wood': return m.add(v, f, mat, tint=tint)
    k = int(np.argmax((o1 - o0, y1 - y0, z1 - z0))); h = math.sin(o1 * 37.7 + y0 * 12.9 + z0 * 78.2) * 43758.5 % 1      # a board: the grain (v of the wood map) runs along its longest side, every board cut from another place
    return m.add(v, f, mat, tint=tint, uv=[((sum(p) - p[k]) / 1.1 + h, p[k] / 1.1 + h * 7.3) for p in v])

def inset(p, d):
    """Move a CCW polygon's edges inwards by d (mitred)."""
    p = np.asarray(p, float); a = np.roll(p, 1, 0); c = np.roll(p, -1, 0)
    n1 = p - a; n2 = c - p; n1 /= np.linalg.norm(n1, axis=1)[:, None] + 1e-9; n2 /= np.linalg.norm(n2, axis=1)[:, None] + 1e-9
    q1 = np.stack([-n1[:, 1], n1[:, 0]], 1); q2 = np.stack([-n2[:, 1], n2[:, 0]], 1); h = q1 + q2
    return p + h * (d / np.maximum((h * q1).sum(1), .35))[:, None]

def prism(m, poly, o0, o1, mat, b=0.0, tint=(1, 1, 1), smooth_sides=False, front=True):
    """Extrude a CCW (y, z) polygon out of the wall."""
    n = len(poly); rings = [(o0, poly)] + ([(o1 - b, poly), (o1, inset(poly, b))] if b else [(o1, poly)])
    v = [(o, y, z) for o, p in rings for y, z in p]
    m.add(v, [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(len(rings) - 1) for i in range(n)], mat, smooth_sides, tint)
    if front: m.add(v[-n:], [list(range(n))], mat, False, tint)
    return m

def strip(m, a, b, mat, smooth=False, tint=(1, 1, 1)):
    """Quads between two equally long 3D polylines."""
    n = len(a); return m.add(list(a) + list(b), [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], mat, smooth, tint)

def run(m, prof, y0, y1, mat, tint=(1, 1, 1), step=1.5):
    """Moulding: profile [(o, z)...] from bottom to top, run along y, closed with end caps."""
    n = max(1, round((y1 - y0) / step)); ys = np.linspace(y0, y1, n + 1); k = len(prof)
    v = [(o, y, z) for y in ys for o, z in prof]
    m.add(v, [[j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1] for j in range(n) for i in range(k - 1)], mat, False, tint)
    m.add([(o, y0, z) for o, z in prof], [list(range(k))], mat, False, tint); m.add([(o, y1, z) for o, z in prof], [list(range(k))[::-1]], mat, False, tint)

def tube(m, pts, r, mat, n=6, caps=False, tint=(1, 1, 1), flat=1.0, up=None):
    """Tube along 3D points; r may be a list. up: a direction the line never takes, for curves that turn right round in one plane."""
    p = np.asarray(pts, float); r = np.broadcast_to(np.asarray(r, float), (len(p),)); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    up = np.array(up, float) if up is not None else np.array([0, 0, 1.]) if abs(t[:, 2]).mean() < .8 else np.array([1., 0, 0]); v = []
    for q, d, rr in zip(p, t, r):
        a = np.cross(up, d); a /= np.linalg.norm(a) + 1e-9; c = np.cross(d, a)
        v += [tuple(q + rr * (math.cos(w) * a + flat * math.sin(w) * c)) for w in np.arange(n) * math.tau / n]
    f = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(len(p) - 1) for i in range(n)]
    if caps: f += [list(range(n))[::-1], [(len(p) - 1) * n + i for i in range(n)]]
    return m.add(v, f, mat, True, tint)

def lathe(m, prof, c, mat, n=8, tint=(1, 1, 1)):
    """Turned shape: profile [(radius, z)...] bottom to top around the vertical through c = (o, y, z)."""
    k = len(prof); v = [(c[0] + r * math.cos(w), c[1] + r * math.sin(w), c[2] + z) for r, z in prof for w in np.arange(n) * math.tau / n]
    return m.add(v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)], mat, True, tint)

def ball(m, c, r, mat, seg=10, ring=7, tint=(1, 1, 1)):
    r = np.broadcast_to(r, 3); v = [(c[0] + r[0] * math.sin(a) * math.cos(w), c[1] + r[1] * math.sin(a) * math.sin(w), c[2] - r[2] * math.cos(a))
        for a in np.linspace(.02, math.pi - .02, ring) for w in np.arange(seg) * math.tau / seg]
    return m.add(v, [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(ring - 1) for i in range(seg)]
        + [list(range(seg))[::-1], [(ring - 1) * seg + i for i in range(seg)]], mat, True, tint)

def arc(y0, y1, z, rise, n=8):
    """Segmental arch from (y0, z) to (y1, z), left to right."""
    if rise <= 0: return [(y0, z), (y1, z)]
    a = (y1 - y0) / 2; R = (a * a + rise * rise) / (2 * rise); w = math.asin(min(1, a / R))
    return [((y0 + y1) / 2 + R * math.sin(t), z + rise - R + R * math.cos(t)) for t in np.linspace(-w, w, n + 1)]

_fonts = {}
SUP = '/System/Library/Fonts/Supplemental/'
def text(m, s, y, z, size, o, mat, font='Arial Bold.ttf', depth=0, res=2, align='CENTER', space=1.0, tint=(1, 1, 1)):
    """Lettering on the wall as real mesh, baseline at z."""
    if font not in _fonts: _fonts[font] = bpy.data.fonts.load(SUP + font)
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = _fonts[font]; c.size = size; c.resolution_u = res; c.align_x = align; c.extrude = depth / 2; c.space_character = space
    ob = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    m.add([(o + v.co.z + depth / 2, y + v.co.x, z + v.co.y) for v in me.vertices], [list(p.vertices) for p in me.polygons], mat, False, tint)
    bpy.data.objects.remove(ob); bpy.data.curves.remove(c)

def fuse(m, voxel, faces, hollow=.5, smooth=2):
    """Voxel remesh and decimate a pile of shapes into one skin; vertex tint darkens its hollows and undersides."""
    me = bpy.data.meshes.new('f'); me.from_pydata(m.v, [], m.f); ob = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(ob)
    a = ob.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; a = ob.modifiers.new('s', 'SMOOTH'); a.iterations = smooth; a.factor = .4
    n = len(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) * 2; a = ob.modifiers.new('d', 'DECIMATE'); a.ratio = min(1, faces / n); r = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.array([p.co[:] for p in r.vertices]); nn = np.array([p.normal[:] for p in r.vertices]); e = np.array([d.vertices[:] for d in r.edges]); acc = np.zeros(len(v)); cnt = np.zeros(len(v))
    for i, j in ((0, 1), (1, 0)): d = v[e[:, j]] - v[e[:, i]]; np.add.at(acc, e[:, i], (d * nn[e[:, i]]).sum(1) / (np.linalg.norm(d, axis=1) + 1e-9)); np.add.at(cnt, e[:, i], 1)
    k = np.clip(.95 - hollow * np.clip(acc / np.maximum(cnt, 1) * 2.4 + .12, 0, 1.3) - .14 * np.clip(-nn[:, 2], 0, 1), .22, 1); out = Mesh(); out.add(v.tolist(), [list(p.vertices) for p in r.polygons], m.m[0], True, np.stack([k, k * .985, k * .95], 1).tolist())
    bpy.data.objects.remove(ob); return out

def wall(m, y0, y1, z0, z1, holes, mat, cell=1.4):
    """Flat wall at o = 0 with rectangular holes [(y0, y1, z0, z1)...], cut small enough to wobble."""
    def cuts(a, b, ks):
        k = sorted({a, b, *[round(x, 4) for x in ks if a < x < b]})
        return [x for p, q in zip(k, k[1:]) for x in np.linspace(p, q, max(1, math.ceil((q - p) / cell)) + 1)[:-1]] + [b]
    ys = cuts(y0, y1, [h[i] for h in holes for i in (0, 1)]); zs = cuts(z0, z1, [h[i] for h in holes for i in (2, 3)]); n = len(zs)
    f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(len(ys) - 1) for j in range(n - 1)
         if not any(h[0] < (ys[i] + ys[i + 1]) / 2 < h[1] and h[2] < (zs[j] + zs[j + 1]) / 2 < h[3] for h in holes)]
    m.add([(0, y, z) for y in ys for z in zs], f, mat, True)

def wobble(v):
    """Old walls are never plumb: a few millimetres of slow drift."""
    y, z = v[:, 1].copy(), v[:, 2].copy()
    v[:, 0] += .006 * np.sin(y * 1.3 + z * .7) + .005 * np.sin(y * .37 - z * 1.1 + 2) + .004 * np.sin(z * 2.3 + y * 2.1)
    v[:, 2] += .012 * np.sin(y * .33 + 1) + .005 * np.sin(y * 1.7 + z)
    return v

def build(mesh, name, coll, mats, autouv, origin=(0, 0, 0), lightmap=True, wob=False):
    """Turn a Mesh into an object. autouv(mat) gives a function (co, normal) -> uv."""
    v = np.array(mesh.v, float).reshape(-1, 3)
    if wob: v = wobble(v)
    v += origin; me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], mesh.f); names = list(dict.fromkeys(mesh.m))
    for n in names: me.materials.append(mats[n])
    me.polygons.foreach_set('material_index', [names.index(n) for n in mesh.m]); me.polygons.foreach_set('use_smooth', mesh.s); me.update()
    cnt = np.array([len(f) for f in mesh.f]); st = np.r_[0, np.cumsum(cnt)[:-1]]; nrm = np.zeros(len(cnt) * 3); me.polygons.foreach_get('normal', nrm); nrm = nrm.reshape(-1, 3)
    vi = np.concatenate([np.array(f) for f in mesh.f]); pol = np.repeat(np.arange(len(cnt)), cnt); mi = np.array([names.index(n) for n in mesh.m])[pol]; uv = np.zeros((len(vi), 2))
    for k, n in enumerate(names):
        q = mi == k; uv[q] = autouv(n)(v[vi[q]], nrm[pol[q]])
    for i, u in mesh.uv.items(): uv[st[i]:st[i] + cnt[i]] = u
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if any(mats[n].get('tint') for n in names):
        c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[np.array(mesh.t, float), np.ones(len(v))].ravel()); me.color_attributes.active_color = c
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    if lightmap and max(np.ptp(v, axis=0)) > 1: unwrap(ob)
    return ob

def unwrap(ob):
    me = ob.data; me.uv_layers.active = me.uv_layers.new(name='lightmap'); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0008, scale_to_bounds=False, correct_aspect=False)     # aspect of a 4:1 facade image would squash the sheet
    bpy.ops.object.mode_set(mode='OBJECT'); ob.select_set(False); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
