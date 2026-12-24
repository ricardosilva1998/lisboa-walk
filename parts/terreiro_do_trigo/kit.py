# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small shape kit and GLB writer. World metres: x east, y north, z up. No Blender: the models are arrays, written straight to GLB (Blender only makes the pictures, preview.py).
A front runs from a to b with the street on its right: out = (dy, -dx)."""
import functools, json, math, struct, sys
import numpy as np, shapely
from PIL import Image
from shapely.geometry import Polygon, box
from study import HERE, ROOT
P = ROOT / 'parts'
# name: linear colour, roughness, colour picture, relief, metres per picture, two-sided, cut-out
MATS = dict(
    asphalt=((1, 1, 1), .92, P / 'ccb/tex/asphalt_c.webp', P / 'ccb/tex/asphalt_n.webp', 4), cycle=((1, 1, 1), .92, P / 'ccb/tex/asphalt_c.webp', P / 'ccb/tex/asphalt_n.webp', 4),
    basalt=((1, 1, 1), .8, P / 'ground/tex/basalt_b.webp', P / 'ground/tex/basalt_n.webp', 3), calcada=((1, 1, 1), .75, P / 'alfama/tex/cubes_c.webp', P / 'alfama/tex/cubes_n.webp', 3), sett=((1, 1, 1), .65, P / 'alfama/tex/sett_c.webp', P / 'alfama/tex/sett_n.webp', 4),
    slab=((1, 1, 1), .85, P / 'alfama/tex/slabs_c.webp', P / 'alfama/tex/slabs_n.webp', 7), lawn=((1, 1, 1), .95, P / 'castle/tex/gravel.webp', P / 'castle/tex/gravel_n.webp', 3), kerb=((1, 1, 1), .75, P / 'calcada_square/tex/kerb_color.webp', P / 'calcada_square/tex/kerb_normal.webp', 2.4),
    stone=((1, 1, 1), .8, P / 'buildings/tex/stone_c.webp', P / 'buildings/tex/stone_n.webp', 1.7), blocks=((1, 1, 1), .85, P / 'alfama/tex/blocks_c.webp', P / 'alfama/tex/blocks_n.webp', 3.2), plaster=((1, 1, 1), .9, P / 'buildings/tex/plaster_c.webp', P / 'buildings/tex/plaster_n.webp', 2.6),
    lime=((1, 1, 1), .9, HERE / 'tex/lime_c.webp', P / 'buildings/tex/plaster_n.webp', 2.6), clay=((1, 1, 1), .85, P / 'buildings/tex/clay_c.webp', P / 'buildings/tex/clay_n.webp', .9), rubble=((1, 1, 1), .8, HERE / 'tex/rubble_c.webp', None, 2.4), tiles=((1, 1, 1), .25, HERE / 'tex/tiles_c.webp', None, 1.12),
    plain=((1, 1, 1), .8, None, None, 1), glass=((.02, .026, .03), .06, None, None, 1), water=((.028, .040, .026), .08, None, None, 1), iron=((.015, .03, .022), .5, None, None, 1), white=((.62, .63, .63), .45, None, None, 1),
    leaves=((1, 1, 1), .85, P / 'alfama/tex/leaves_c.webp', None, 1, 'both', .45))
MATS.update({'floor_' + k: ((1, 1, 1), .85, None, None, 1) for k in ('asphalt', 'calcada', 'loose', 'sett', 'grass', 'wall', 'water')})
MATS.update({'crest_' + k: ((1, 1, 1), .85, P / f'statues/tex/crest_{k}.webp', P / f'statues/tex/crest_{k}_n.webp', 1) for k in ('granary', 'well')})      # coats of arms from the statues team
MATS['shopglass'] = MATS['glass']      # glass walls, gates and slots: parts/windows leaves names with 'shop' alone, so no curtains there
MATS['yard'] = MATS['calcada']      # ground between the houses, never paved in earnest
@functools.cache
def flatcol(mat):      # what the material looks like from afar: its colour times the mean of its picture
    c, p = np.array(MATS[mat][0], float), MATS[mat][2]
    if not p: return c
    a = np.asarray(Image.open(p).convert('RGBA').resize((64, 64)), float)/255; w = a[..., 3:]; return c*(a[..., :3]**2.2*w).sum((0, 1))/w.sum()
class Model:
    def __init__(s, light=False): s.p, s.light = {}, light      # light: windows are flat panes a hand's breadth before the wall
    def tris(s, mat, T, col=(1, 1, 1), uv=None, nor=None):
        """T (n, 3, 3); col one, per triangle or per corner; uv from the position unless given; flat normals unless given."""
        T = np.asarray(T, float).reshape(-1, 3, 3)
        if not len(T): return
        if s.light and mat not in ('glass', 'shopglass', 'water') and not mat.startswith('floor_'): col, mat, uv = np.asarray(col, float)*flatcol(mat), 'plain', None      # one draw call for everything that only has a colour
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > 1e-8; T, n = T[ok], n[ok]/L[ok][:, None]; size = MATS[mat][4]; c = np.asarray(col, float); c = c[ok] if c.ndim > 1 else c; c = np.broadcast_to(c[:, None] if c.ndim == 2 else c, (len(T), 3, 3))
        if uv is None:      # walls: along the wall and up; floors: x, y
            flat = np.abs(n[:, 2]) > .7; h = np.c_[-n[:, 1], n[:, 0]]; h /= np.linalg.norm(h, axis=1)[:, None] + 1e-9; uv = np.where(flat[:, None, None], T[:, :, :2], np.stack([np.einsum('ijk,ik->ij', T[:, :, :2], h), T[:, :, 2]/np.maximum(np.sqrt(1 - n[:, 2]**2), .3)[:, None]], -1))/size
        else: uv = np.asarray(uv, float).reshape(-1, 3, 2)[ok]
        s.p.setdefault(mat, []).append((T, np.broadcast_to(n[:, None], T.shape) if nor is None else np.asarray(nor, float).reshape(-1, 3, 3)[ok], uv, c))
    def quad(s, mat, a, b, c, d, col=(1, 1, 1), uv=None): s.tris(mat, [[a, b, c], [a, c, d]], col, None if uv is None else [[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]])
    def flat(s, mat, poly, z, col=(1, 1, 1), up=True):
        """Level polygon (shapely, holes allowed); z a number or a function of x, y."""
        for t in tri(poly): q = np.c_[t, [z(*p) for p in t] if callable(z) else [z]*3]; s.tris(mat, [q if up else q[::-1]], col)
    def prism(s, mat, ring, z0, z1, col=(1, 1, 1), top=True, bottom=False, topmat=None, topcol=None):
        """Upright walls round a ring (any direction), with a lid."""
        r = np.array(shapely.geometry.polygon.orient(Polygon(ring)).exterior.coords)
        for a, b in zip(r, r[1:]): s.quad(mat, (*a, z0), (*b, z0), (*b, z1), (*a, z1), col)
        if top: s.flat(topmat or mat, Polygon(r), z1, topcol or col)
        if bottom: s.flat(mat, Polygon(r), z0, col, False)
    def count(s): return sum(len(t) for l in s.p.values() for t, *_ in l)
    def join(s, o):
        for k, v in o.p.items(): s.p.setdefault(k, []).extend(v)
def tri(poly):
    out = []
    for g in getattr(poly, 'geoms', [poly]):
        if g.geom_type != 'Polygon' or g.area < 1e-5: continue
        for t in shapely.constrained_delaunay_triangles(g).geoms: q = np.array(t.exterior.coords)[:3]; out.append(q if np.cross([*(q[1] - q[0]), 0], [*(q[2] - q[0]), 0])[2] > 0 else q[::-1])
    return out
def arch(y0, y1, z0, z1, rise, n=8):
    """Opening as a ring (along, up): straight up to z1 - rise, then an arch to z1."""
    if not rise: return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    a = (y1 - y0)/2; R = (a*a + rise*rise)/(2*rise); w = math.asin(min(1, a/R)); return [(y0, z0), (y1, z0)] + [((y0 + y1)/2 + R*math.sin(t), z1 - R + R*math.cos(t)) for t in np.linspace(w, -w, n + 1)]
class Front:
    """A flat front from a to b (street on the right), y along it, o out of it."""
    def __init__(s, m, a, b): s.m, s.a, s.b = m, np.array(a, float), np.array(b, float); s.L = float(np.hypot(*(s.b - s.a))); s.d = (s.b - s.a)/s.L; s.o = np.array([s.d[1], -s.d[0]])
    def at(s, y, z, o=0.): return (*(s.a + s.d*y + s.o*o), z)
    def face(s, mat, poly, o=0., col=(1, 1, 1), z=None):
        y0, z0, y1, z1 = poly.bounds; mat = 'shopglass' if mat == 'glass' and (y1 - y0 > 3.1 or not .5 < z1 - z0 < 4.2) else mat
        for t in tri(poly): s.m.tris(mat, [[s.at(y, h, o) for y, h in t]], col)
    def box(s, mat, y0, y1, z0, z1, o0, o1, col=(1, 1, 1), ends=True, under=True):
        q = lambda *k: s.m.quad(mat, *(s.at(*p) for p in k), col=col); q((y0, z0, o1), (y1, z0, o1), (y1, z1, o1), (y0, z1, o1)); q((y0, z1, o1), (y1, z1, o1), (y1, z1, o0), (y0, z1, o0))
        if under: q((y0, z0, o0), (y1, z0, o0), (y1, z0, o1), (y0, z0, o1))
        if ends: q((y0, z0, o0), (y0, z0, o1), (y0, z1, o1), (y0, z1, o0)); q((y1, z0, o1), (y1, z0, o0), (y1, z1, o0), (y1, z1, o1))
    def wall(s, mat, z0, z1, holes=(), col=(1, 1, 1), deep=.25, shape=None, reveal='plain', rcol=(.6, .57, .5), glass=(1, 1, 1), pane='glass'):
        """Wall with real openings (rings of (y, z)); each gets its sides and a dark pane."""
        if s.m.light:
            for h in holes: g = Polygon(h); s.face(pane, box(*g.bounds) if g.area < 9 else g, .14, glass)
            holes = ()
        w = (shape or box(0, z0, s.L, z1)).difference(shapely.union_all([Polygon(h) for h in holes])) if holes else shape or box(0, z0, s.L, z1); s.face(mat, w, 0, col)
        for h in holes:
            h = np.array(shapely.geometry.polygon.orient(Polygon(h)).exterior.coords); s.face(pane, Polygon(h), -deep, glass)
            for p, q in zip(h, h[1:]): s.m.quad(reveal, s.at(*p, 0), s.at(*q, 0), s.at(*q, -deep), s.at(*p, -deep), col=rcol)
    def surround(s, mat, h, w=.2, proud=.05, col=(.66, .62, .54), sill=True):
        """Raised stone frame round an opening."""
        g = Polygon(h)
        if s.m.light: s.face(mat, box(*g.bounds).buffer(w, join_style='mitre') if g.area < 9 else g.buffer(w, 2), .07, col); return
        r = g.buffer(w, join_style='mitre').difference(g) if sill else g.buffer(w, join_style='mitre').difference(g).intersection(box(-9, min(p[1] for p in h), 1e4, 1e4)); s.face(mat, r, proud, col); e = np.array(shapely.geometry.polygon.orient(g.buffer(w, join_style='mitre')).exterior.coords)
        for p, q in zip(e, e[1:]): s.m.quad(mat, s.at(*p, 0), s.at(*q, 0), s.at(*q, proud), s.at(*p, proud), col=col)
    def bars(s, mat, h, cols, rows, o=-.2, w=.05, col=(1, 1, 1), edge=.07):
        """Window frame and glazing bars as one flat sheet with holes."""
        g = Polygon(h); y0, z0, y1, z1 = g.bounds; k = [g.difference(g.buffer(-edge, join_style='mitre'))] + [box(y - w/2, z0, y + w/2, z1) for y in np.linspace(y0, y1, cols + 1)[1:-1]] + [box(y0, z - w/2, y1, z + w/2) for z in np.linspace(z0, z1, rows + 1)[1:-1]]; s.face(mat, shapely.union_all(k).intersection(g), o, col)
def crest(f, name, y, z, o, col):
    """A coat of arms from parts/statues on front f: its back lies o before the wall, y along, z up; rounded normals, as its relief picture expects."""
    a = np.load(P / f'statues/cache/crest_{name}.npz'); v, t = a['v'].astype(float), a['f']; n = np.zeros_like(v); np.add.at(n, t, np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])[:, None]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    turn = np.array([[*f.o, 0], [*f.d, 0], [0, 0, 1]]); f.m.tris('crest_' + name, (v@turn + f.at(y, z, o))[t], col, a['uv'], (n@turn)[t])
def lathe(m, mat, prof, c, n=8, col=(1, 1, 1)):
    k = np.array([[(c[0] + r*math.cos(w), c[1] + r*math.sin(w), c[2] + z) for w in np.arange(n + 1)*math.tau/n] for r, z in prof]); a, b, d, e = k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]; m.tris(mat, np.concatenate([np.stack([a, b, d], 2).reshape(-1, 3, 3), np.stack([a, d, e], 2).reshape(-1, 3, 3)]), col)
def beam(m, mat, a, b, r, col=(1, 1, 1), n=4):
    """Straight bar between two points."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); w = np.arange(n)*math.tau/n + math.pi/n; q = [r*(u*math.cos(t) + v*math.sin(t)) for t in w]
    for i in range(n): p0, p1 = q[i], q[(i + 1) % n]; m.quad(mat, a + p0, a + p1, b + p1, b + p0, col)
def write(path, models, pictures=True, prefix='trigo_'):
    """models: {object name: Model}. One draw per object and material. pictures=False: only colours (the light version)."""
    J = dict(asset=dict(version='2.0', generator='parts/terreiro_do_trigo/kit.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[], textures=[], images=[], samplers=[{}]); B = []; size = 0; mats, imgs = {}, {}
    def view(b, target=None):
        nonlocal size; J['bufferViews'].append(dict(buffer=0, byteOffset=size, byteLength=len(b), **(dict(target=target) if target else {}))); pad = -len(b) % 4; B.extend([b, b'\0'*pad]); size += len(b) + pad; return len(J['bufferViews']) - 1
    def acc(a, kind, ct, **k): J['accessors'].append(dict(bufferView=view(a.tobytes(), 34963 if kind == 'SCALAR' else 34962), componentType=ct, count=len(a), type=kind, **k)); return len(J['accessors']) - 1
    def tex(f):
        if f not in imgs: J['images'].append(dict(bufferView=view(open(f, 'rb').read()), mimeType='image/webp')); J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); imgs[f] = len(J['textures']) - 1; J['extensionsUsed'] = J['extensionsRequired'] = ['EXT_texture_webp']
        return imgs[f]
    def material(name, mat):
        if name in mats: return mats[name]
        c, r, pic, nor, _, *more = MATS[mat]; p = dict(baseColorFactor=[*c, 1], metallicFactor=0, roughnessFactor=r); M = dict(name=name, pbrMetallicRoughness=p)
        if pictures and pic: p['baseColorTexture'] = dict(index=tex(pic))
        if pictures and nor: M['normalTexture'] = dict(index=tex(nor))
        if more: M.update(doubleSided=True, **(dict(alphaMode='MASK', alphaCutoff=more[1]) if pictures else {}))
        J['materials'].append(M); mats[name] = len(J['materials']) - 1; return mats[name]
    n = 0
    for name, m in models.items():
        prim = []
        for mat, l in m.p.items():
            T, N, U, C = (np.concatenate([np.asarray(q[i]).reshape(-1, 3 if i != 2 else 2) for q in l]) for i in range(4)); V = np.c_[T[:, 0], T[:, 2], -T[:, 1]]; N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]; tex_ = pictures and MATS[mat][2] is not None
            key = np.c_[np.round(V, 3), np.round(N, 2), np.round(C, 3), np.round(U, 4) if tex_ else np.zeros((len(V), 0))]; _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); V, N, C, U = V[ix].astype('<f4'), N[ix], C[ix], U[ix].astype('<f4'); inv = inv.ravel().astype('<u2' if len(ix) < 65536 else '<u4'); n += len(inv)//3
            a = dict(POSITION=acc(V, 'VEC3', 5126, min=V.min(0).tolist(), max=V.max(0).tolist()), NORMAL=acc(np.c_[np.round(N*127), np.zeros(len(N))].astype('i1'), 'VEC3', 5120, normalized=True), COLOR_0=acc(np.c_[np.clip(C, 0, 1), np.ones(len(C))].__mul__(65535 if pictures else 255).round().astype('<u2' if pictures else 'u1'), 'VEC4', 5123 if pictures else 5121, normalized=True))
            J['bufferViews'][J['accessors'][a['NORMAL']]['bufferView']]['byteStride'] = 4
            if tex_: a['TEXCOORD_0'] = acc(np.c_[U[:, 0], 1 - U[:, 1]].astype('<f4'), 'VEC2', 5126)
            prim.append(dict(attributes=a, indices=acc(inv, 'SCALAR', 5123 if inv.dtype == np.dtype('<u2') else 5125), material=material(prefix + mat, mat)))
        if prim: J['meshes'].append(dict(name=name, primitives=prim)); J['nodes'].append(dict(name=name, mesh=len(J['meshes']) - 1)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    if not J['images']: [J.pop(k) for k in ('images', 'textures', 'samplers')]
    J['extensionsUsed'] = sorted({*J.get('extensionsUsed', []), 'KHR_mesh_quantization'}); J['extensionsRequired'] = sorted({*J.get('extensionsRequired', []), 'KHR_mesh_quantization'})
    J['buffers'].append(dict(byteLength=size)); h = json.dumps(J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); out = struct.pack('<3I', 0x46546C67, 2, 28 + len(h) + size) + struct.pack('<2I', len(h), 0x4E4F534A) + h + struct.pack('<2I', size, 0x004E4942) + b''.join(B); (HERE / path).write_bytes(out)
    print(f"{path}: {n} triangles, {sum(len(m['primitives']) for m in J['meshes'])} draws, {len(out)/1e6:.2f} MB")
if __name__ == '__main__':      # self-check: outside faces look out, holes are real
    m = Model(); f = Front(m, (0, 0), (10, 0)); f.wall('plaster', 0, 5, [arch(2, 4, 1, 3, 1)]); T, N, *_ = m.p['plaster'][0]; assert np.allclose(np.concatenate([q[1] for q in m.p['plaster']]).reshape(-1, 3), (0, -1, 0)); area = sum(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum()/2 for t, *_ in m.p['plaster']); assert abs(area - (50 - 2 - math.pi/2)) < .06, area
    g = Model(); g.prism('stone', [(0, 0), (0, 1), (1, 1), (1, 0)], 0, 1, bottom=True); T, N, *_ = (np.concatenate([q[i] for q in g.p['stone']]) for i in range(2)); assert ((T.mean(1) - .5)*N[:, 0] > 0).any(1).all() and len(T) == 12; b = Model(); beam(b, 'iron', (0, 0, 0), (0, 0, 2), .1); T, N = (np.concatenate([q[i] for q in b.p['iron']]) for i in range(2)); assert (np.einsum('ij,ij->i', T.mean(1)[:, :2], N[:, 0, :2]) > 0).all(); f = Model(); lathe(f, 'stone', [(.1, 0), (.1, 1)], (0, 0, 0)); T, N = (np.concatenate([q[i] for q in f.p['stone']]) for i in range(2)); assert (np.einsum('ij,ij->i', T.mean(1)[:, :2], N[:, 0, :2]) > 0).all()
    all_ = lambda M: [np.concatenate([q[i] for l in M.p.values() for q in l]) for i in range(2)]; T, N = all_(type('q', (), dict(p={'x': m.p['plain']}))); c = np.array([3, .125, 2]); assert (np.einsum('ij,ij->i', c - T.mean(1), N[:, 0]) > 0).all(), 'reveals look into the opening'
    q = Model(); Front(q, (0, 0), (10, 0)).box('stone', 1, 2, 0, 1, 0, 1); T, N = all_(q); assert (np.einsum('ij,ij->i', T.mean(1) - (1.5, -.5, .5), N[:, 0]) > 0).all() and len(T) == 10
    q = Model(); Front(q, (0, 0), (10, 0)).surround('stone', arch(2, 4, 1, 3, 1), .2, .05); T, N = all_(q); assert (np.einsum('ij,ij->i', T.mean(1) - (3, .1, 2), N[:, 0]) > 0).all(); print('kit fine')
