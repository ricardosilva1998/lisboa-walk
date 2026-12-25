# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two bronze figures for the monument out of finished parts: the duke of Cais do Sodré and one winged woman of the Restauradores obelisk -> figures.glb (nodes duke and woman, feet at the origin, y up, in the files' own materials).
uv run -q --with numpy python parts/saldanha/figures.py"""
import json, pathlib, struct
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; bin_ = bytearray(); J = dict(asset=dict(version='2.0'), extensionsUsed=['EXT_texture_webp'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[{}], accessors=[], bufferViews=[], buffers=[])
def view(b):
    while len(bin_) % 4: bin_.append(0)
    J['bufferViews'].append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(b))); bin_.extend(b); return len(J['bufferViews']) - 1
def acc(a, kind, **k): J['accessors'].append(dict(bufferView=view(a.tobytes()), componentType={'f': 5126, 'u': 5125}[a.dtype.kind], count=len(a), type=kind, **k)); return len(J['accessors']) - 1
def raised(p, n, f):      # Saldanha points ahead with his right arm (photos 22, 36, 37), the duke of Cais do Sodré holds it down: the arm swings forward and up, bending over the first 40 cm from the shoulder
    S = np.array([-.33, 2.52, 0.]); arm = (p[:, 0] < -.20 - .22 * np.clip(2.35 - p[:, 1], 0, .5)) & (p[:, 1] > 1.32) & (p[:, 1] < 2.6); up = arm & (p[:, 1] > 2.4); S[2] = p[up][:, 2].mean()
    k = np.clip((2.58 - p[:, 1]) / .40, 0, 1); w = np.where(arm, k * k * (3 - 2 * k), 0) * np.radians(-150); rod = arm & (p[:, 1] < 1.54)      # of the rod only a finger's length stays
    c, s = np.cos(w), np.sin(w); y, z = p[:, 1] - S[1], p[:, 2] - S[2]; p = np.stack([p[:, 0], S[1] + y * c - z * s, S[2] + y * s + z * c], 1).astype('f4'); n = np.stack([n[:, 0], n[:, 1] * c - n[:, 2] * s, n[:, 1] * s + n[:, 2] * c], 1).astype('f4')
    long = np.max([np.linalg.norm(p[f[:, i]] - p[f[:, j]], axis=1) for i, j in ((0, 1), (1, 2), (2, 0))], axis=0); high = p[f][:, :, 1].min(1) > .3; torn = high & (long >= .22) | rod[f].any(1); f = f[~torn]; key = np.unique(np.round(p, 4), axis=0, return_inverse=True)[1].ravel(); lab = np.arange(key.max() + 1)
    for _ in range(400):      # what the swing tore off (the rod's other end) goes
        m = lab[key[f]].min(1); new = lab.copy(); np.minimum.at(new, key[f].ravel(), np.repeat(m, 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    size = np.bincount(lab[key[f[:, 0]]]); keep = size[lab[key[f[:, 0]]]] > 400; print('dropped', int(torn.sum()), 'torn and', int((~keep).sum()), 'loose'); return p, n, f[keep]
def take(file, node, name):
    b = (PARTS / file).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; g = json.loads(b[20:20 + n]); o = 28 + n; x = next(q for q in g['nodes'] if q['name'] == node); prims = []
    def arr(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5125: 'u4', 5123: 'u2'}[a['componentType']]; w = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; assert not v.get('byteStride') or v['byteStride'] == 4 * w; return np.frombuffer(b, '<' + t, a['count'] * w, o + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    P = [(arr(p['attributes']['POSITION']).copy(), arr(p['attributes']['NORMAL']).copy(), arr(p['attributes']['TEXCOORD_0']).copy(), arr(p['indices']).reshape(-1, 3).astype('u4'), p['material']) for p in g['meshes'][x['mesh']]['primitives']]
    all_ = np.concatenate([p[0][np.unique(p[3])] for p in P]); lo, hi = all_.min(0), all_.max(0); at = np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2])
    for p, nn, uv, f, m in P:
        i, f = np.unique(f, return_inverse=True); p = (p[i] - at).astype('f4'); nn = nn[i].astype('f4');
        if name == 'duke': p, nn, f = raised(p, nn, f.reshape(-1, 3))
        mat = json.loads(json.dumps(g['materials'][m])); mat.pop('occlusionTexture', None); mat.pop('extensions', None); mat['name'] = 'saldanha_bronze_' + name
        for h, k in ((mat['pbrMetallicRoughness'], 'baseColorTexture'), (mat['pbrMetallicRoughness'], 'metallicRoughnessTexture'), (mat, 'normalTexture')):
            if k not in h: continue
            t = g['textures'][h[k]['index']]; im = g['images'][t['extensions']['EXT_texture_webp']['source']]; v = g['bufferViews'][im['bufferView']]; J['images'].append(dict(mimeType='image/webp', bufferView=view(b[o + v.get('byteOffset', 0):o + v.get('byteOffset', 0) + v['byteLength']]))); J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); h[k] = dict(index=len(J['textures']) - 1); print(name, k, v['byteLength'] // 1000, 'KB')
        J['materials'].append(mat); prims.append(dict(attributes=dict(POSITION=acc(p, 'VEC3', min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=acc(nn, 'VEC3'), TEXCOORD_0=acc(uv[i].astype('f4'), 'VEC2')), indices=acc(f.astype('u4').ravel(), 'SCALAR'), material=len(J['materials']) - 1)); print(name, len(f.reshape(-1, 3)), 'triangles', p.min(0).round(2), p.max(0).round(2))
    J['meshes'].append(dict(primitives=prims)); J['nodes'].append(dict(mesh=len(J['meshes']) - 1, name=name)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
def shape(name, v, n, f, col):      # from the statue store: z up, looks along x -> y up, looks along z, bronze by its light and dark
    i, f = np.unique(f, return_inverse=True); v, n = (np.stack([q[i][:, 1], q[i][:, 2], q[i][:, 0]], 1).astype('f4') for q in (v, n)); v[:, 1] -= v[:, 1].min(); g = col[i].mean(1); c = (np.array([[.052, .060, .048]]) * (g / np.median(g))[:, None] ** 1.3).clip(.008, .2).astype('f4')
    if not J['materials'] or J['materials'][-1]['name'] != 'saldanha_bronze_plain': J['materials'].append(dict(name='saldanha_bronze_plain', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=.35, roughnessFactor=.5)))
    J['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=acc(v, 'VEC3', min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=acc(n, 'VEC3'), COLOR_0=acc(c, 'VEC3')), indices=acc(f.astype('u4').ravel(), 'SCALAR'), material=len(J['materials']) - 1)])); J['nodes'].append(dict(mesh=len(J['meshes']) - 1, name=name)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1); print(name, len(f.reshape(-1, 3)), 'triangles', v.min(0).round(2), v.max(0).round(2))
store = lambda n: (lambda d: [d[k].astype(float) if k != 'f' else d[k] for k in 'vnf'] + [d['col'].astype(float)])(np.load(PARTS / f'statues/cache/{n}.npz'))
take('cais_do_sodre/part.glb', 'cds_duke', 'duke')
v, n, f, c = store('standing_raised_f'); w, m, g, e = store('angel_house'); high, tall = np.ptp(v[:, 2]), np.ptp(w[:, 2]); mid = w[g].mean(1); u = (mid[:, 2] - w[:, 2].min()) / tall; wing = (u > .42) & (np.abs(mid[:, 1] - np.median(w[:, 1])) > .115 * tall) & (mid[:, 0] < np.median(w[:, 0]) + .0 * tall); print('wings', int(wing.sum()), 'triangles')
k = high / (.80 * tall); W = (w - [np.median(w[:, 0]), np.median(w[:, 1]), w[:, 2].min() + .12 * tall]) * k + [np.median(v[:, 0]), np.median(v[:, 1]), v[:, 2].min()]
W[:, 1] -= np.sign(W[:, 1] - np.median(v[:, 1])) * .10; W[:, 0] += .09      # the shoulders are narrower than the angel's
shape('woman', np.r_[v, W], np.r_[n, m], np.r_[f, g[wing] + len(v)], np.r_[c, e]); v, n, f, c = store('standing_raised_f_far'); shape('woman_far', v, n, f, c)
while len(bin_) % 4: bin_.append(0)
J['buffers'] = [dict(byteLength=len(bin_))]; h = json.dumps(J, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); (HERE / 'figures.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(h) + len(bin_)) + struct.pack('<I4s', len(h), b'JSON') + h + struct.pack('<I4s', len(bin_), b'BIN\0') + bin_); print((HERE / 'figures.glb').stat().st_size // 1000, 'KB')
