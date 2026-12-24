# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Eye-level pictures of our finished model files, without Blender and browser: real sun with shade, sky light, pictures of the materials.
$U parts/cebolas/look.py <out folder> <files,comma> <view> ...    view = name in cams.json or x,y,z,x,y,z,lens(px at 1280 wide). A cam with "photo" gets the photo beside it."""
import io, json, pathlib, struct, sys, time
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; R = HERE.parents[1]
def load(f):
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; G = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = G['accessors'][i]; v = G['bufferViews'][a['bufferView']]; t = np.dtype({5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1', 5120: 'i1', 5122: 'i2'}[a['componentType']]); k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', t.itemsize*k)
        x = np.lib.stride_tricks.as_strided(np.frombuffer(B, t, offset=o, count=(st*(a['count'] - 1))//t.itemsize + k), (a['count'], k), (st, t.itemsize)).astype(float); return x/{1: 255., 2: 65535.}[t.itemsize] if a.get('normalized') and t.kind == 'u' else x
    def image(t):
        t = G['textures'][t]; i = G['images'][t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source'))]; v = G['bufferViews'][i['bufferView']]; o = v.get('byteOffset', 0); q = np.asarray(Image.open(io.BytesIO(B[o:o + v['byteLength']])).convert('RGBA'), 'f4')/255; q = q.copy(); q[..., :3] = np.where(q[..., :3] <= .04045, q[..., :3]/12.92, ((q[..., :3] + .055)/1.055)**2.4); return q
    pics, out = {}, []
    def walk(i, M):
        o = G['nodes'][i]
        if 'matrix' in o: M = M @ np.array(o['matrix']).reshape(4, 4).T
        else:
            x, y, z, w = o.get('rotation', (0, 0, 0, 1)); Q = np.eye(4); Q[:3, :3] = np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])*np.array(o.get('scale', (1, 1, 1))); Q[:3, 3] = o.get('translation', (0, 0, 0)); M = M @ Q
        I = [np.eye(4)]; e = o.get('extensions', {}).get('EXT_mesh_gpu_instancing')
        if e:
            A = e['attributes']; k = G['accessors'][next(iter(A.values()))]['count']; Tr = acc(A['TRANSLATION']) if 'TRANSLATION' in A else np.zeros((k, 3)); Ro = acc(A['ROTATION']) if 'ROTATION' in A else np.tile([0, 0, 0, 1.], (k, 1)); Sc = acc(A['SCALE']) if 'SCALE' in A else np.ones((k, 3)); I = []
            for t, (x, y, z, w), s in zip(Tr, Ro, Sc): Q = np.eye(4); Q[:3, :3] = np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])*s; Q[:3, 3] = t; I.append(Q)
        if 'mesh' in o:
            for p in G['meshes'][o['mesh']]['primitives']:
                A = p['attributes']; x = acc(A['POSITION']); c = acc(A['COLOR_0'])[:, :3] if 'COLOR_0' in A else np.ones((len(x), 3)); m = G['materials'][p['material']]; q = m['pbrMetallicRoughness']; c = c*np.array(q.get('baseColorFactor', [1]*4))[:3]; f = acc(p['indices']).astype(int).reshape(-1, 3) if 'indices' in p else np.arange(len(x)).reshape(-1, 3); k = q.get('baseColorTexture', {}).get('index')
                if k is not None and k not in pics: pics[k] = image(k)
                for J in I: Q = M @ J; w = x @ Q[:3, :3].T + Q[:3, 3]; out.append((np.c_[w[:, 0], -w[:, 2], w[:, 1]], f, c, acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else np.zeros((len(x), 2)), pics.get(k), m.get('alphaMode') in ('MASK', 'BLEND'), m.get('doubleSided', False), m['name']))
        for c in o.get('children', []): walk(c, M)
    for i in G['scenes'][0]['nodes']: walk(i, np.eye(4))
    return out
def loose(p): a = np.fromfile(p, 'f4').reshape(-1, 6); return [(a[:, :3], np.arange(len(a)).reshape(-1, 3), a[:, 3:], np.zeros((len(a), 2)), None, False, True, 'terraces')]      # terraces.mjs
def gather(parts, trees=None):
    P, F, C, U, M, D, A, n, pics, names = [], [], [], [], [], [], [], 0, [], []
    for v, f, c, u, im, cut, two, name in parts:
        k = len(pics); pics.append(im); names.append(name); P.append(v); F.append(f + n); C.append(c); U.append(u); M.append(np.full(len(f), k)); D.append(np.full(len(f), two or cut)); A.append(np.full(len(f), cut)); n += len(v)
    return *(np.concatenate(q) for q in (P, F, C, U, M, D, A)), pics, names
def raster(q, D, w, h, ok, F, cut=None, U=None, M=None, pics=None):
    """Nearest triangle per picture point; cut triangles (leaves) test their picture."""
    Z, T = np.zeros((h, w), 'f4'), np.full((h, w), -1); t = q[F]; lo, hi = t.min(1), t.max(1); ok = ok & (hi[:, 0] > 0) & (lo[:, 0] < w) & (hi[:, 1] > 0) & (lo[:, 1] < h) & ((np.ceil(hi - .5) - np.ceil(lo - .5)).min(1) > 0); iv = D[F]
    for j in np.nonzero(ok)[0]:
        a, b, c = t[j]; x0, x1 = max(int(lo[j, 0]), 0), min(int(hi[j, 0]) + 2, w); y0, y1 = max(int(lo[j, 1]), 0), min(int(hi[j, 1]) + 2, h); A = (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])
        if abs(A) < 1e-9 or x1 <= x0 or y1 <= y0: continue
        X, Y = np.arange(x0, x1) + .5, (np.arange(y0, y1) + .5)[:, None]; u = ((X - a[0])*(c[1] - a[1]) - (Y - a[1])*(c[0] - a[0]))/A; v = ((b[0] - a[0])*(Y - a[1]) - (b[1] - a[1])*(X - a[0]))/A; z = iv[j, 0] + u*(iv[j, 1] - iv[j, 0]) + v*(iv[j, 2] - iv[j, 0]); W = Z[y0:y1, x0:x1]; g = (u >= 0) & (v >= 0) & (u + v <= 1) & (z > W)
        if cut is not None and cut[j] and g.any() and pics[M[j]] is not None: e = U[F[j]]; im = pics[M[j]]; s = e[0] + u[..., None]*(e[1] - e[0]) + v[..., None]*(e[2] - e[0]); g &= im[np.floor(s[..., 1]*im.shape[0]).astype(int) % im.shape[0], np.floor(s[..., 0]*im.shape[1]).astype(int) % im.shape[1], 3] > .4
        W[g] = z[g]; T[y0:y1, x0:x1][g] = j
    return Z, T
def near_clip(P, F, C, U, M, D, A, cam, fw, near=.3):
    """Triangles that reach behind the camera are cut at the near plane, so the ground at one's feet stays."""
    d = (P - cam) @ fw - near; s = d[F] > 0; k = s.sum(1); keep = [F[k == 3]]; idx = [np.nonzero(k == 3)[0]]; np_, nc, nu, nf, ni = [], [], [], [], []; n = len(P)
    for j in np.nonzero((k == 1) | (k == 2))[0]:
        f = F[j]; poly = []
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]
            if d[a] > 0: poly.append((P[a], C[a], U[a]))
            if (d[a] > 0) != (d[b] > 0): t = d[a]/(d[a] - d[b]); poly.append(tuple(q[a] + (q[b] - q[a])*t for q in (P, C, U)))
        b = n + len(np_); [(np_.append(p), nc.append(c), nu.append(u)) for p, c, u in poly]
        for i in range(1, len(poly) - 1): nf.append((b, b + i, b + i + 1)); ni.append(j)
    if nf: P, C, U = (np.concatenate([q, np.array(e)]) for q, e in ((P, np_), (C, nc), (U, nu))); keep.append(np.array(nf)); idx.append(np.array(ni))
    i = np.concatenate(idx); return P, np.concatenate(keep), C, U, M[i], D[i], A[i]
SUN = np.array([-.766, -.025, .643])      # layout.json, to the sun
def picture(S, cam, target, lens, wh=(1280, 800), focus=60, res=12):
    P, F, C, U, M, D, A, pics, names = S; cam, target = np.array(cam, float), np.array(target, float); W, H = wh; s = SUN; keep = (np.abs(P[F].mean(1)[:, :2] - cam[:2]).max(1) < 420); fw = target - cam; fw /= np.linalg.norm(fw)
    e1 = np.cross(s, (0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, s); mid = cam + fw*focus*.6; sp = np.stack([P @ e1, -(P @ e2)], 1); o = np.array([mid @ e1, -(mid @ e2)]) - focus; sq = (sp - o)*res; n = int(2*focus*res); SZ, _ = raster(sq, P @ s + 2000, n, n, keep & ~((P[F] @ s).max(1) < (P @ s).min()), F, A, U, M, pics)
    N0 = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); ok = keep & (D | (((P[F[:, 0]] - cam)*N0).sum(1) < 0)); P, F, C, U, M, D, A = near_clip(P, F[ok], C, U, M[ok], D[ok], A[ok], cam, fw)
    N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; right = np.cross(fw, (0, 0, 1)); right /= np.linalg.norm(right); upv = np.cross(right, fw); d = np.maximum((P - cam) @ fw, .05); q = np.stack([W/2 + lens*((P - cam) @ right)/d, H/2 - lens*((P - cam) @ upv)/d], 1); Z, T = raster(q, 1/d, W, H, np.ones(len(F), bool), F, A, U, M, pics)
    X, Y = np.meshgrid((np.arange(W) + .5 - W/2)/lens, (np.arange(H) + .5 - H/2)/lens); ray = fw + X[..., None]*right - Y[..., None]*upv; up = np.clip(ray[..., 2]/np.linalg.norm(ray, axis=2), 0, 1)[..., None]; I = np.array([.42, .60, .86])*(1 - up) + np.array([.12, .27, .62])*up; g = T >= 0; j = T[g]; dist = 1/Z[g]; pt = cam + ray[g]*dist[:, None]
    a, b, c = (P[F[j, k]] for k in range(3)); u_, v_, w_ = b - a, c - a, pt - a; d00, d01, d11, d20, d21 = ((p*r).sum(1) for p, r in ((u_, u_), (u_, v_), (v_, v_), (w_, u_), (w_, v_))); den = d00*d11 - d01*d01 + 1e-15; v = (d11*d20 - d01*d21)/den; w = (d00*d21 - d01*d20)/den; B = np.stack([1 - v - w, v, w], 1); col = (C[F[j]]*B[..., None]).sum(1); uv = (U[F[j]]*B[..., None]).sum(1)
    for k in np.unique(M[j]):
        if pics[k] is None: continue
        im = pics[k]; e = M[j] == k; ed = U[F[j[e]]]; dens = np.sqrt(np.abs((lambda a, b: a[:, 0]*b[:, 1] - a[:, 1]*b[:, 0])(ed[:, 1] - ed[:, 0], ed[:, 2] - ed[:, 0]))*im.shape[0]*im.shape[1]/np.maximum(np.linalg.norm(np.cross(P[F[j[e], 1]] - P[F[j[e], 0]], P[F[j[e], 2]] - P[F[j[e], 0]]), axis=1), 1e-9)); px = dist[e]/lens*dens/np.maximum(np.abs((ray[g][e]*N[j[e]]).sum(1)), .15)**.5; lv = np.clip(np.floor(np.log2(np.maximum(px, 1))), 0, 6).astype(int); mips = [im]
        while len(mips) < 7 and min(mips[-1].shape[:2]) > 1: q_ = mips[-1]; mips.append((q_[:q_.shape[0]//2*2:2, ::2][:, :q_.shape[1]//2] + q_[1::2, ::2][:, :q_.shape[1]//2] + q_[:q_.shape[0]//2*2:2, 1::2] + q_[1::2, 1::2])/4)
        got = np.zeros((e.sum(), 3))
        for l in np.unique(lv): t = mips[min(l, len(mips) - 1)]; h = lv == l; got[h] = t[np.floor(uv[e][h][:, 1]*t.shape[0]).astype(int) % t.shape[0], np.floor(uv[e][h][:, 0]*t.shape[1]).astype(int) % t.shape[1], :3]
        col[e] *= got
    nn = N[j]; nn = np.where(((ray[g]*nn).sum(1) > 0)[:, None], -nn, nn); S_ = (np.stack([(pt + nn*.12) @ e1, -((pt + nn*.12) @ e2)], 1) - o)*res; ix, iy = np.clip(S_.astype(int), 0, n - 1).T; inside = ((S_ > 0) & (S_ < n)).all(1); lit = 0
    for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)): lit = lit + (SZ[np.clip(iy + dy, 0, n - 1), np.clip(ix + dx, 0, n - 1)] < (pt @ s) + 2000 + .30)/5
    leaf = np.array(['leaf' in q or 'trees' in q for q in names])[M[j]]; sun = np.where(inside, lit, 1)*np.where(leaf, .55 + .3*np.clip(nn @ s, 0, 1), np.clip(nn @ s, 0, 1)); glass = np.array(['glass' in q for q in names])[M[j]]
    L = 2.7*sun[:, None]*(1, .89, .72) + (.62 + .22*nn[:, 2:])*np.array([.74, .87, 1.05]); out = col*L; out[glass] = out[glass]*.6 + .10*np.array([.45, .6, .8]); fog = np.clip(dist/1600, 0, .5)[:, None]; I[g] = out*(1 - fog) + fog*np.array([.42, .60, .86]); I = I*.92; I = np.where(I <= .0031308, I*12.92, 1.055*np.clip(I, 1e-6, None)**(1/2.4) - .055); return Image.fromarray((np.clip(I, 0, 1)*255).astype('u1'))
def trees_of(level='mid'):
    T = json.loads((HERE / 'data/trees_placed.json').read_text()); f = HERE / f'trees_{level}.glb'
    if not f.exists(): return []
    b = f.read_bytes(); G = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); own = {}
    for k, part in zip([q['name'] for q in G['nodes'] if 'mesh' in q], load(f)): own.setdefault(k.split('_')[0], []).append(part)
    out = []
    for t in T:
        c, s = np.cos(t['turn']), np.sin(t['turn'])
        for v, *rest in own.get(t['kind'], []): out.append((np.c_[(v[:, 0]*c - v[:, 1]*s)*t['wide'] + t['x'], (v[:, 0]*s + v[:, 1]*c)*t['wide'] + t['y'], v[:, 2]*t['high'] + t['z']], *rest))
    return out
if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); parts = []; t0 = time.time()
    for f in sys.argv[2].split(','): parts += trees_of(f[6:] or 'mid') if f.startswith('trees') else loose(HERE / 'cache/terraces.f32') if f == 'terraces' else load(HERE / f)
    S = gather(parts); print(len(S[1]), 'triangles', round(time.time() - t0, 1), 's'); cams = json.loads((HERE / 'cams.json').read_text()) if (HERE / 'cams.json').exists() else {}
    for v in sys.argv[3:]:
        c = cams.get(v) or dict(zip(('at', 'to', 'lens'), (lambda q: (q[:3], q[3:6], q[6]))([float(q) for q in v.split(',')]))); im = picture(S, c['at'], c['to'], c['lens'], c.get('wh', (1280, 800)), c.get('focus', 60)); n = out / f"{v if v in cams else 'view' + str(sys.argv.index(v) - 3)}.png"
        if c.get('photo'): ph = Image.open(R / c['photo']).convert('RGB'); ph = ph.resize((round(ph.width*im.height/ph.height), im.height)); b = Image.new('RGB', (im.width + ph.width, im.height)); b.paste(im, (0, 0)); b.paste(ph, (im.width, 0)); im = b
        im.save(n); print(n, round(time.time() - t0, 1), 's')
