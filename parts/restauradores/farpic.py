# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The light version of a house gets a picture of its own fronts, so that the change at HOUSE_NEAR is not one from cardboard to stone (review 2, finding 1).
The near GLB is looked at straight on from each direction the house shows to the square (rays; colour x vertex colour x picture, darker in hollows) and the picture is laid on the faces of <name>_far.glb that face that way:
no new triangles, one more draw call, roof and outline as before. Signs (brand_) are neither painted into the picture nor touched.
Run after every --far build (and slim.py):  uv run -q --with numpy --with scipy --with pillow --with shapely --with trimesh --with embreex python parts/restauradores/farpic.py [names] [--png folder]"""
import io, json, math, pathlib, struct, sys
import numpy as np, shapely, trimesh
from PIL import Image
from scipy import ndimage as nd
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import slim
from place import FRONTS
from plan import plan
NAMES = 'eden avenida foz boulevard backs condes'.split()
W, H, SS = 1024, 512, 2                                          # one direction's picture; rays per pixel side
WHITE = 64
GLASS = (.045, .058, .070)                                       # panes show the sky, their own colour is nearly black
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

def accessor(J, B, i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype({5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}[a['componentType']]); w = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]
    r = np.ndarray((a['count'], w), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or t.itemsize * w, t.itemsize)).astype('f8'); return r / np.iinfo(t).max if a.get('normalized') else r
def pictures(J, B):
    out = {}
    def get(i):
        if i not in out:
            t = J['textures'][i]; s = t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); v = J['bufferViews'][J['images'][s]['bufferView']]; o = v.get('byteOffset', 0)
            out[i] = lin(np.asarray(Image.open(io.BytesIO(B[o:o + v['byteLength']])).convert('RGB'), 'f4') / 255)
        return out[i]
    return get
def near_model(name):
    """Triangles of the near house in city axes with what colours them."""
    J, B = slim.read(HERE / f'{name}.glb'); pic = pictures(J, B); P, C, U, T, mats = [], [], [], [], []
    for node in J['nodes']:
        if 'mesh' not in node or node.get('name', '').startswith('brand_'): continue
        assert not any(k in node for k in ('rotation', 'scale', 'matrix', 'translation')), node['name']
        for p in J['meshes'][node['mesh']]['primitives']:
            a = p['attributes']; I = accessor(J, B, p['indices']).astype(int).reshape(-1, 3); m = J['materials'][p['material']]; pbr = m.get('pbrMetallicRoughness', {})
            q = accessor(J, B, a['POSITION'])[I]; P.append(np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1))
            if m.get('alphaMode') == 'BLEND' and pbr.get('baseColorFactor', [1, 1, 1, 1])[3] < .5: P.pop(); continue      # clear panes: what stands behind them is seen
            f = np.array(GLASS) if m['name'] == 'rest_glass' else np.array(pbr.get('baseColorFactor', [1, 1, 1, 1])[:3])
            C.append((accessor(J, B, a['COLOR_0'])[:, :3][I] if 'COLOR_0' in a else np.ones((len(I), 3, 3))) * f)
            t = pbr.get('baseColorTexture'); T.append(np.full(len(I), len(mats))); mats.append(pic(t['index']) if t else None)
            U.append(accessor(J, B, a['TEXCOORD_0'])[I] if t else np.zeros((len(I), 3, 2)))
    return (*map(np.concatenate, (P, C, U, T)), mats)
def shoot(ray, P, C, U, T, mats, E, d):
    """What parallel rays from E along d see: linear colour and whether anything is there."""
    n = len(E); hit = ray.intersects_first(E, np.tile(d, (n, 1))); ok = hit >= 0; k = hit[ok]; col = np.zeros((n, 3), 'f4')
    A, e1, e2 = P[k, 0], P[k, 1] - P[k, 0], P[k, 2] - P[k, 0]; nn = unit(np.cross(e1, e2)); t = ((A - E[ok]) * nn).sum(1) / np.where(np.abs(dn := nn @ d) < 1e-9, 1e-9, dn); at = E[ok] + t[:, None] * d
    q = at - A; d11, d12, d22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); q1, q2 = (q * e1).sum(1), (q * e2).sum(1); det = np.maximum(d11 * d22 - d12 * d12, 1e-18); v, w = (d22 * q1 - d12 * q2) / det, (d11 * q2 - d12 * q1) / det; b = np.clip(np.stack([1 - v - w, v, w], 1), 0, 1)
    c = (C[k] * b[..., None]).sum(1); uv = (U[k] * b[..., None]).sum(1)
    for i, tex in enumerate(mats):
        if tex is None: continue
        s = T[k] == i; h, wd = tex.shape[:2]; c[s] *= tex[(np.floor(uv[s, 1] * h).astype(int)) % h, (np.floor(uv[s, 0] * wd).astype(int)) % wd]
    # hollows: short rays out and up, what they hit shades the point (under ledges, in window reveals)
    nn = np.where((dn > 0)[:, None], -nn, nn); r = np.random.default_rng(4); dirs = unit(r.normal(size=(6, 3)) * .8 + np.array([0, 0, .7]) - d); shade = np.zeros(len(k))
    for q in dirs:
        out = unit(q + nn * np.maximum(0, .2 - nn @ q)[:, None]); o = at + nn * .02; loc_hit = ray.intersects_first(o, out); s = loc_hit >= 0
        far_ = np.full(len(k), 9.); far_[s] = np.linalg.norm(P[loc_hit[s]].mean(1) - o[s], axis=1); shade += far_ < 1.2
    col[ok] = c * (1 - .45 * shade / len(dirs))[:, None]; return col, ok

def directions(F, N, area, region):
    """Up to three ways the walls of the light house face the square, biggest first."""
    wall = np.abs(N[:, 2]) < .35; az = np.arctan2(N[:, 1], N[:, 0]); found = []
    bins = np.bincount(((az[wall] + math.pi) / math.tau * 72).astype(int) % 72, area[wall], 72)
    for i in np.argsort(-bins):
        a = (i + .5) / 72 * math.tau - math.pi; near = wall & (np.cos(az - a) > math.cos(math.radians(12)))
        if any(math.cos(a - b) > math.cos(math.radians(55)) for b, _ in found) or area[near].sum() < 80: continue
        d = unit((N[near, :2] * area[near, None]).sum(0)); mid = F[near].mean(1)[:, :2]; seen = np.array([region.intersects(shapely.LineString([p + d * 1, p + d * 25])) for p in mid])
        if area[near][seen].sum() > 80: found.append((math.atan2(d[1], d[0]), area[near][seen].sum()))
    return [np.array((math.cos(a), math.sin(a), 0.)) for a, _ in sorted(found, key=lambda q: -q[1])[:3]]

COURT = dict(eden=(2.5, 15.5))      # houses with an open court: walls this many metres behind the front and this near its middle get a second picture, shot from inside the front (else its pillars and reliefs land on the court's glass)

def bake(name, region, png=None):
    path = HERE / f'{name}_far.glb'; J, B = slim.read(path); B = bytearray(B)
    assert not any(m['name'].startswith('rest_farfront') for m in J['materials']), f'{path.name} already has its picture: build it anew with --far first'
    prims = []                                                   # (mesh, primitive, indices, corners in city axes, face normals)
    for node in J['nodes']:
        if 'mesh' not in node or node.get('name', '').startswith('brand_'): continue
        assert not any(k in node for k in ('rotation', 'scale', 'matrix', 'translation')), node['name']
        for p in J['meshes'][node['mesh']]['primitives']:
            I = accessor(J, B, p['indices']).astype(int).reshape(-1, 3); q = accessor(J, B, p['attributes']['POSITION']); c = np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)[I]; prims.append((node['mesh'], p, I, c))
    F = np.concatenate([q[3] for q in prims]); X = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); area = np.linalg.norm(X, axis=1) / 2; N = unit(X); D = directions(F, N, area, region); assert D, name
    facing = np.stack([N @ d for d in D], 1); pick = np.where(facing.max(1) > .6, facing.argmax(1), -1)
    starts = [(F.reshape(-1, 3) @ d).max() + 5 for d in D]
    if name in COURT:
        a, b = np.array([(*q, 0.) for q in FRONTS[name]['line']]); deep, wide = COURT[name]; behind = a @ D[0] - deep; along = unit(b - a)
        inside = ((F @ D[0]).max(1) < behind) & (np.abs((F.mean(1) - (a + b) / 2) @ along) < wide) & (N @ D[0] > .2); pick[inside | (pick == 0) & ((F @ D[0]).max(1) < behind)] = len(D); D.append(D[0]); starts.append(behind)
    P, C, U, T, mats = near_model(name); ray = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(P.reshape(-1, 3), np.arange(len(P) * 3).reshape(-1, 3), process=False))
    for i, d in enumerate(D):                                    # a face that stands wholly behind something else (the side of a fin) would get that thing's picture: it keeps its plain colour
        k = np.flatnonzero(pick == i); at = np.stack([np.einsum('nij,i->nj', F[k], w) for w in np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)]) / np.array([[3], [6], [6], [6]])], 1)
        if name in COURT and i == len(D) - 1 or not len(k): continue
        pick[k[ray.intersects_any(at.reshape(-1, 3) + d, np.tile(d, (len(k) * 4, 1))).reshape(-1, 4).all(1)]] = -1
    atlas = np.zeros((H * len(D), W, 3), 'f4'); frames = []
    for i, d in enumerate(D):
        r = np.array((-d[1], d[0], 0.)); q = F[pick == i].reshape(-1, 3); u0, u1 = (q @ r).min(), (q @ r).max(); z0, z1 = q[:, 2].min(), q[:, 2].max(); frames.append((r, u0, u1, z0, z1))
        gu, gz = np.meshgrid(u0 + (np.arange(W * SS) + .5) / (W * SS) * (u1 - u0), z1 - (np.arange(H * SS) + .5) / (H * SS) * (z1 - z0))
        E = r * gu.reshape(-1, 1) + np.array((0, 0, 1.)) * gz.reshape(-1, 1) + d * starts[i]
        col, ok = shoot(ray, P, C, U, T, mats, E, -d); col = col.reshape(H, SS, W, SS, 3).sum((1, 3)); n = ok.reshape(H, SS, W, SS).sum((1, 3))
        col /= np.maximum(n, 1)[..., None]; near = nd.distance_transform_edt(n == 0, return_distances=False, return_indices=True); atlas[i * H:(i + 1) * H] = col[near[0], near[1]]      # where the near house has nothing: its neighbour's colour
    atlas = np.concatenate([atlas, np.ones((WHITE, W, 3), 'f4')])      # a white patch for the faces that keep their plain colour
    img = Image.fromarray((np.clip(srgb(atlas), 0, 1) * 255 + .5).astype('u1'))
    if png: img.save(pathlib.Path(png) / f'{name}.png')
    b = io.BytesIO(); img.save(b, 'webp', quality=82, method=6)
    def view(data, target=None): B.extend(b'\0' * (-len(B) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(data), **({'target': target} if target else {}))); B.extend(data); return len(J['bufferViews']) - 1
    def acc(a, comp, kind, target, **k): J['accessors'].append(dict(bufferView=view(a.tobytes(), target), componentType=comp, count=len(a), type=kind, **k)); return len(J['accessors']) - 1
    pos, nor, uvs, cols, ind, at, k = [], [], [], [], [], 0, 0; tall = H * len(D) + WHITE      # everything goes into one mesh: one draw call a house, as before
    for mesh, p, I, c in prims:
        mine = pick[k:k + len(I)]; k += len(I); a = p['attributes']; V = accessor(J, B, a['POSITION']); Nv = accessor(J, B, a['NORMAL'])
        base = np.array(J['materials'][p['material']].get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1, 1])[:3]); Cv = (accessor(J, B, a['COLOR_0'])[:, :3] if 'COLOR_0' in a else np.ones((len(V), 3))) * base
        for i in range(-1, len(frames)):
            s = I[mine == i]
            if not len(s): continue
            u, back = np.unique(s, return_inverse=True); v = V[u]
            if i < 0: uv = np.tile((.5, (tall - WHITE / 2) / tall), (len(u), 1)); col = Cv[u]
            else: r, u0, u1, z0, z1 = frames[i]; city = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); uv = np.stack([(city @ r - u0) / (u1 - u0), (i * H + np.clip((z1 - city[:, 2]) / (z1 - z0) * H, .5, H - .5)) / tall], 1); col = np.ones((len(u), 3))
            pos.append(v); nor.append(Nv[u]); uvs.append(uv); cols.append(col); ind.append(back.reshape(-1) + at); at += len(u)
    for node in J['nodes']:
        if not node.get('name', '').startswith('brand_'): node.pop('mesh', None)
    used = sorted({n['mesh'] for n in J['nodes'] if 'mesh' in n}); to = {a: b_ for b_, a in enumerate(used)}
    for node in J['nodes']:
        if 'mesh' in node: node['mesh'] = to[node['mesh']]
    J['meshes'] = [J['meshes'][i] for i in used]
    J.setdefault('images', []).append(dict(bufferView=view(b.getvalue()), mimeType='image/webp', name=f'farfront_{name}')); J.setdefault('samplers', []).append(dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071))
    J.setdefault('textures', []).append(dict(sampler=len(J['samplers']) - 1, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1))))
    for key in ('extensionsUsed', 'extensionsRequired'): J[key] = sorted({*J.get(key, []), 'EXT_texture_webp'})
    J['materials'].append(dict(name=f'rest_farfront_{name}', pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(J['textures']) - 1), roughnessFactor=.86, metallicFactor=0.)))
    P_, N_, T_, C_, I_ = (np.concatenate(q).astype('f4') for q in (pos, nor, uvs, cols, ind)); I_ = I_.astype('u4')
    a = dict(POSITION=acc(P_, 5126, 'VEC3', 34962, min=P_.min(0).tolist(), max=P_.max(0).tolist()), NORMAL=acc(N_, 5126, 'VEC3', 34962), TEXCOORD_0=acc(T_, 5126, 'VEC2', 34962), COLOR_0=acc(C_, 5126, 'VEC3', 34962))
    J['meshes'].append(dict(name=f'{name}_front', primitives=[dict(attributes=a, indices=acc(I_, 5125, 'SCALAR', 34963), material=len(J['materials']) - 1)])); J['nodes'].append(dict(name=f'{name}_front', mesh=len(J['meshes']) - 1)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    J['buffers'][0]['byteLength'] = len(B); size = path.stat().st_size; slim.write(path, J, bytes(B)); slim.release(path)
    print(f'{name}: {len(D)} directions', [round(math.degrees(math.atan2(d[1], d[0]))) for d in D], f'{(pick >= 0).sum()} of {len(F)} triangles carry the picture, {size // 1024} -> {path.stat().st_size // 1024} KB')

if __name__ == '__main__':
    png = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None; region = plan()['region']
    for name in [a for a in sys.argv[1:] if a in NAMES] or NAMES: bake(name, region, png)
