# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Model files without Blender (its queue was 40 jobs long). Glb = writer (after parts/madalena/glb.py), Shape = triangles with colour and uv per material, in project metres or in the frame of a front (along, out, up)."""
import io, json, math, pathlib, struct
import numpy as np, shapely
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; R = HERE.parents[1]; AT, SQ, CH = R / 'parts/alfama/tex', R / 'parts/calcada_square/tex', R / 'parts/chiado/tex'
# material: (picture, relief, roughness, metres a picture covers)
MAT = dict(asphalt=(CH / 'asphalt_color.webp', CH / 'asphalt_normal.webp', .93, 3.), sett=(HERE / 'tex/road_c.webp', R / 'parts/comercio/tex/sett_n.webp', .75, 3.2), cubes=(R / 'parts/calcada_square/kit/white_c.webp', R / 'parts/calcada_square/kit/white_n.webp', .8, 3.), slab=(AT / 'slabs_c.webp', AT / 'slabs_n.webp', .85, 4.8), square=(HERE / 'tex/square_c.webp', HERE / 'tex/square_n.webp', .85, 3.6),
    kerb=(SQ / 'kerb_color.webp', SQ / 'kerb_normal.webp', .8, 2.4), stone=(SQ / 'lioz_color.webp', SQ / 'lioz_normal.webp', .75, 2.4), step=(SQ / 'lioz_color.webp', SQ / 'lioz_normal.webp', .8, 2.4), wallstone=(AT / 'blocks_c.webp', AT / 'blocks_n.webp', .85, 3.2), yard=(R / 'parts/castle/tex/gravel.webp', R / 'parts/castle/tex/gravel_n.webp', .95, 3.), soil=(HERE / 'tex/lawn_c.webp', HERE / 'tex/lawn_n.webp', .95, 3.),
    carve=(HERE / 'tex/carve_c.webp', HERE / 'tex/carve_n.webp', .85, 1.6), ashlar=(HERE / 'tex/church_c.webp', HERE / 'tex/church_n.webp', .9, 4.2), granite=(HERE / 'tex/pale_c.webp', R / 'parts/comercio/tex/sett_n.webp', .8, 3.2),
    plaster=(AT / 'church_plaster_c.webp', AT / 'church_plaster_n.webp', .92, 3.), bicos=(HERE / 'tex/bicos_c.webp', HERE / 'tex/bicos_n.webp', .85, 2.4), tile=(HERE / 'tex/tile_c.webp', HERE / 'tex/tile_n.webp', .85, 2.), plain=(None, None, .85, 1.), glass=(None, None, .12, 1.), iron=(None, None, .5, 1.), wood=(None, None, .6, 1.), dark=(None, None, .95, 1.))
rgb = lambda h: np.array([(lambda c: c/12.92 if c <= .04045 else ((c + .055)/1.055)**2.4)(int(h[i:i + 2], 16)/255) for i in (0, 2, 4)])
class Shape:
    def __init__(s): s.T, s.U, s.C, s.M, s.S = [], [], [], [], []
    def tri(s, p, mat, col=(1, 1, 1), uv=None, smooth=False):
        """p (n, 3, 3); uv in metres, or None: laid on by the face's direction. Triangles face where a-b-c runs anticlockwise."""
        p = np.asarray(p, float).reshape(-1, 3, 3)
        if uv is None: n = np.abs(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])); k = n.argmax(1)[:, None, None]; uv = np.where(k == 0, p[:, :, [1, 2]], np.where(k == 1, p[:, :, [0, 2]], p[:, :, [0, 1]]))
        s.T.append(p); s.U.append(np.asarray(uv, float).reshape(-1, 3, 2)); s.C.append(np.broadcast_to(np.asarray(col, float) if np.ndim(col) != 2 else np.asarray(col, float)[:, None], p.shape).copy()); s.M += [mat]*len(p); s.S += [smooth]*len(p); return s
    def quad(s, p, mat, col=(1, 1, 1), uv=None, smooth=False):
        """p (..., 4, 3), corners anticlockwise seen from the front."""
        p = np.asarray(p, float).reshape(-1, 4, 3); i = [0, 1, 2, 0, 2, 3]; col = np.asarray(col, float); return s.tri(p[:, i], mat, col if col.ndim == 1 else np.repeat(col, 2, 0) if col.ndim == 2 else col[:, i], None if uv is None else np.asarray(uv, float).reshape(-1, 4, 2)[:, i], smooth)
    def box(s, a, b, mat, col=(1, 1, 1), skip=''):
        """Block between two corners; skip: faces left out, of x X y Y z Z (small = low side)."""
        (x, y, z), (X, Y, Z) = np.minimum(a, b), np.maximum(a, b); f = dict(x=[(x, Y, z), (x, y, z), (x, y, Z), (x, Y, Z)], X=[(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], y=[(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], Y=[(X, Y, z), (x, Y, z), (x, Y, Z), (X, Y, Z)], z=[(x, Y, z), (X, Y, z), (X, y, z), (x, y, z)], Z=[(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)])
        return s.quad([v for k, v in f.items() if k not in skip], mat, col)
    def flat(s, poly, z, mat, col=(1, 1, 1), to=None, up=True):
        """A shapely polygon as a face; to(x, y, z) -> point. up False: turned round."""
        for g in getattr(poly, 'geoms', [poly]):
            if g.geom_type != 'Polygon' or g.area < 1e-6: continue
            for t in shapely.constrained_delaunay_triangles(g).geoms: q = shapely.geometry.polygon.orient(t, 1. if up else -1.).exterior.coords[:3]; s.tri([[(x, y, z) if to is None else to(x, y, z) for x, y in q]], mat, col)
        return s
    def lathe(s, prof, c, mat, n=10, col=(1, 1, 1), a0=0., a1=2*math.pi):
        a = np.linspace(a0, a1, n + 1); P = np.array([[(c[0] + r*math.cos(w), c[1] + r*math.sin(w), c[2] + z) for w in a] for r, z in prof]); return s.quad(np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2), mat, col, smooth=True)
    def tube(s, pts, r, mat, n=6, col=(1, 1, 1)):
        p = np.asarray(pts, float); r = np.broadcast_to(np.asarray(r, float), (len(p),)); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; h = np.array([0, 0, 1.]) if np.abs(t[:, 2]).mean() < .8 else np.array([0, 1., 0]); a = np.cross(h, t); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; b = np.cross(t, a); w = np.linspace(0, 2*np.pi, n + 1); P = p[:, None] + r[:, None, None]*(np.cos(w)[None, :, None]*a[:, None] + np.sin(w)[None, :, None]*b[:, None]); return s.quad(np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2), mat, col, smooth=True)
    def put(s, o, f):
        """Another shape, moved by f(points (n, 3)) -> points."""
        for T, U, C in zip(o.T, o.U, o.C): s.T.append(np.asarray(f(T.reshape(-1, 3))).reshape(-1, 3, 3)); s.U.append(U); s.C.append(C)
        s.M += o.M; s.S += o.S; return s
    def all(s): return (*(np.concatenate(q) for q in (s.T, s.U, s.C)), np.array(s.M), np.array(s.S))
class Glb:
    def __init__(s): s.J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); s.bin = bytearray(); s.pic, s.mats, s.count = {}, {}, {}
    def view(s, b, **k): s.bin += b'\0'*(-len(s.bin) % 4); s.J['bufferViews'].append(dict(buffer=0, byteOffset=len(s.bin), byteLength=len(b), **k)); s.bin += b; return len(s.J['bufferViews']) - 1
    def acc(s, a, kind, comp, stride=None, **k): s.J['accessors'].append(dict(bufferView=s.view(a.tobytes(), **(dict(byteStride=stride) if stride else {})), componentType=comp, count=a.size if kind == 'SCALAR' else len(a), type=kind, **k)); return len(s.J['accessors']) - 1
    def picture(s, f):
        if f not in s.pic: J = s.J; J.setdefault('images', []).append(dict(bufferView=s.view(f.read_bytes()), mimeType='image/webp', name=f.stem)); J.setdefault('samplers', [dict(wrapS=10497, wrapT=10497, magFilter=9729, minFilter=9987)]); J.setdefault('textures', []).append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); J['extensionsUsed'] = J['extensionsRequired'] = ['EXT_texture_webp']; s.pic[f] = len(J['textures']) - 1
        return s.pic[f]
    def material(s, name, tex=None, nor=None, rough=.85, twice=False):
        if name not in s.mats: p = dict(roughnessFactor=rough, metallicFactor=0.); m = dict(name=name, pbrMetallicRoughness=p); tex and p.update(baseColorTexture=dict(index=s.picture(tex))); nor and m.update(normalTexture=dict(index=s.picture(nor))); twice and m.update(doubleSided=True); s.J['materials'].append(m); s.mats[name] = len(s.J['materials']) - 1
        return s.mats[name]
    def mesh(s, name, T, col, mat, uv=None, smooth=None):
        """T (n, 3, 3) project metres; col linear, a corner each; mat: number of material(); smooth (n,) bool."""
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-8; T, n, col = T[ok], n[ok], np.broadcast_to(col, T.shape)[ok]; n = np.repeat(n[:, None], 3, 1); sm = np.zeros(len(T), bool) if smooth is None else np.broadcast_to(smooth, ok.shape)[ok]
        if sm.any(): q, i = np.unique(np.round(T[sm].reshape(-1, 3), 3), axis=0, return_inverse=True); a = np.zeros((len(q), 3)); np.add.at(a, i.ravel(), n[sm].reshape(-1, 3)); n[sm] = a[i.ravel()].reshape(-1, 3, 3)
        n = n/np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-12); turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).reshape(-1, 3); rows = [turn(T).astype('f4'), np.round(turn(n)*127).astype('f4'), np.round(np.clip(col, 0, 1).reshape(-1, 3)*255).astype('f4')] + ([uv[ok].reshape(-1, 2).astype('f4')] if uv is not None else [])
        V, ix = np.unique(np.concatenate(rows, 1), axis=0, return_inverse=True); z = np.zeros((len(V), 1)); at = dict(POSITION=s.acc(V[:, :3], 'VEC3', 5126, min=V[:, :3].min(0).tolist(), max=V[:, :3].max(0).tolist()), NORMAL=s.acc(np.c_[V[:, 3:6], z].astype('i1'), 'VEC3', 5120, 4, normalized=True), COLOR_0=s.acc(np.c_[V[:, 6:9], z + 255].astype('u1'), 'VEC4', 5121, normalized=True))
        if uv is not None: at['TEXCOORD_0'] = s.acc(V[:, 9:11], 'VEC2', 5126)
        s.J['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=s.acc(ix.reshape(-1).astype('u4'), 'SCALAR', 5125), material=mat)])); s.J['nodes'].append(dict(name=name, mesh=len(s.J['meshes']) - 1)); s.J['scenes'][0]['nodes'].append(len(s.J['nodes']) - 1); s.count[name] = len(T)
    def shape(s, name, sh, pre='cebolas_'):
        """Every material of a Shape as one mesh."""
        T, U, C, M, S = sh.all()
        for k in sorted(set(M)): m = M == k; tex, nor, rough, size = MAT[k]; s.mesh(f'{name}_{k}', T[m], C[m], s.material(pre + k, tex, nor, rough), U[m]/size*(1, -1) if tex else None, S[m])
    def save(s, path): s.bin += b'\0'*(-len(s.bin) % 4); s.J['buffers'] = [dict(byteLength=len(s.bin))]; h = json.dumps(s.J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); path.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(h) + len(s.bin), len(h), 0x4E4F534A) + h + struct.pack('<II', len(s.bin), 0x004E4942) + s.bin); print(path.name, f'{path.stat().st_size/1e6:.2f} MB', sum(s.count.values()), 'triangles', s.count)
class Front:
    """A front between two ground points a, b (left and right seen from the street). Own frame: u metres along, y metres INTO the wall (negative = out to the street), z up; right-handed, so faces keep their side."""
    def __init__(s, a, b): s.a, s.b = np.array(a, float), np.array(b, float); s.L = float(np.hypot(*(s.b - s.a))); s.d = (s.b - s.a)/s.L; s.n = np.array([s.d[1], -s.d[0]])
    def world(s, p): p = np.asarray(p, float); return np.c_[s.a + p[:, :1]*s.d - p[:, 1:2]*s.n, p[:, 2]]
if __name__ == '__main__':
    f = Front((0, 0), (4, 0)); assert np.allclose(f.world([(1, -2, 3)]), [(1, -2, 3)]), 'negative y is out of the wall, to the right of a -> b'
    b = Shape().box((0, 0, 0), (1, 1, 1), 'plain').all()[0]; n = np.cross(b[:, 1] - b[:, 0], b[:, 2] - b[:, 0]); assert ((b.mean(1) - .5)*n).sum(1).min() > 0, 'faces look outwards'; print('ok')
