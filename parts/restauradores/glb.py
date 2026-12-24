# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Writes a GLB straight from arrays, without Blender: for the floor and the small things of the street.
save(path, items, looks): items = [dict(name, mat, P=(n,3,3) triangles in city axes (x east, y north, z up), N=(n,3,3), uv=(n,3,2) with v up, light=(n,3,2) or None, tint=(n,3,3) or None)], looks = {mat: dict(c=, n=, r= picture files, rough=, col=, metal=, emit=)}"""
import io, json, pathlib, struct, subprocess
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
CAP = dict(maze_n=1024, ribbon_n=1024, ship_n=1024, soil_n=1024)      # relief at 7 mm a pixel is enough under sharp colour
def fit(b, most=2048):
    """A picture's bytes, at most 2048 pixels wide: the walk never shows more."""
    from PIL import Image; im = Image.open(io.BytesIO(b))
    if max(im.size) <= most: return b
    k = most / max(im.size); o = io.BytesIO(); im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(o, 'webp', quality=88, method=6); return o.getvalue()
def save(path, items, looks, apart=False):
    """apart: every thing gets its own material entry (same pictures). The walk joins all meshes that share a material into one, so things that are placed one by one must not share any."""
    J = dict(asset=dict(version='2.0', generator='parts/restauradores/glb.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp']); B = bytearray(); pics, mats = {}, {}
    def view(b, target=None): B.extend(b'\0' * (-len(B) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **({'target': target} if target else {}))); B.extend(b); return len(J['bufferViews']) - 1
    def acc(a, comp, kind, target, **k): J['accessors'].append(dict(bufferView=view(a.tobytes(), target), componentType=comp, count=len(a), type=kind, **k)); return len(J['accessors']) - 1
    def pic(f):
        if f not in pics: raw = isinstance(f, bytes); J['images'].append(dict(bufferView=view(fit(f, 1024 if len(f) > 4e5 else 2048) if raw else fit(pathlib.Path(f).read_bytes(), CAP.get(pathlib.Path(f).stem, 2048))), mimeType='image/webp', name='p' if raw else pathlib.Path(f).stem)); J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); pics[f] = len(J['textures']) - 1
        return dict(index=pics[f])
    def mat(n, thing=''):
        q = looks[n]; n += thing
        if n in mats: return mats[n]
        if 'raw' in q:                                       # a material taken over from another GLB: its own settings, pictures as bytes
            m = json.loads(json.dumps(q['raw'])); m['name'] = n
            for o, k in ((m.get('pbrMetallicRoughness', {}), 'baseColorTexture'), (m.get('pbrMetallicRoughness', {}), 'metallicRoughnessTexture'), (m, 'normalTexture'), (m, 'emissiveTexture'), (m, 'occlusionTexture')):
                if k in o: o[k]['index'] = pic(q['pics'][k])['index']
            [J['extensionsUsed'].append(e) for e in m.get('extensions', {}) if e not in J['extensionsUsed']]; J['materials'].append(m); mats[n] = len(J['materials']) - 1; return mats[n]
        b = dict(roughnessFactor=1. if 'r' in q else q.get('rough', .8), metallicFactor=q.get('metal', 0.)); m = dict(name=n, pbrMetallicRoughness=b)
        if 'c' in q: b['baseColorTexture'] = pic(q['c'])
        if 'col' in q: b['baseColorFactor'] = [*q['col'], 1.]
        if 'r' in q: b['metallicRoughnessTexture'] = pic(q['r'])
        if 'n' in q: m['normalTexture'] = pic(q['n'])
        if 'emit' in q: m['emissiveFactor'] = list(q['emit'])
        J['materials'].append(m); mats[n] = len(J['materials']) - 1; return mats[n]
    turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)
    for it in items:
        n = len(it['P']) * 3
        if not n: continue
        cols = [turn(np.asarray(it['P'], 'f4')).reshape(n, 3), turn(np.asarray(it['N'], 'f4')).reshape(n, 3), (np.asarray(it['uv'], 'f4') * [1, -1] + [0, 1]).reshape(n, 2).astype('f4')]
        if it.get('light') is not None: cols.append((np.asarray(it['light'], 'f4') * [1, -1] + [0, 1]).reshape(n, 2).astype('f4'))
        if it.get('tint') is not None: cols.append(np.asarray(it['tint'], 'f4').reshape(n, 3))
        A = np.round(np.concatenate(cols, 1), 5).astype('f4'); u, first, inv = np.unique(A, axis=0, return_index=True, return_inverse=True); o = np.argsort(first); back = np.empty(len(o), int); back[o] = np.arange(len(o)); A = A[first[o]]; I = back[inv.reshape(-1)].astype('u4')      # equal corners once, in the order of use
        at, i = {}, 0
        for k, w in [('POSITION', 3), ('NORMAL', 3), ('TEXCOORD_0', 2)] + ([('TEXCOORD_1', 2)] if it.get('light') is not None else []) + ([('COLOR_0', 3)] if it.get('tint') is not None else []): a = np.ascontiguousarray(A[:, i:i + w]); i += w; at[k] = acc(a, 5126, f'VEC{w}', 34962, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if k == 'POSITION' else {}))
        J['meshes'].append(dict(name=it['name'], primitives=[dict(attributes=at, indices=acc(I if len(A) > 65535 else I.astype('u2'), 5125 if len(A) > 65535 else 5123, 'SCALAR', 34963), material=mat(it['mat'], '__' + it['name'].split('__')[0] if apart else ''))])); J['nodes'].append(dict(name=it['name'], mesh=len(J['meshes']) - 1)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    B.extend(b'\0' * (-len(B) % 4)); J['buffers'][0]['byteLength'] = len(B); j = json.dumps({k: v for k, v in J.items() if v}, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    pathlib.Path(path).write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(B), len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + B); print(pathlib.Path(path).name, round(pathlib.Path(path).stat().st_size / 1e6, 2), 'MB', sum(len(i['P']) for i in items), 'triangles', len(J['meshes']), 'draws')
    if pathlib.Path(path).resolve().parent == HERE: subprocess.run(['node', str(HERE / 'pack.mjs'), pathlib.Path(path).stem], check=True)      # the packed file for visitors
def borrow(path, want):
    """Pieces of another part's GLB: want = {new name: ([node names], origin (x, y, z) in city axes that becomes 0)} -> items, looks for save()."""
    b = pathlib.Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}; W = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); looks, items = {}, []
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); w = W[a['type']]; r = np.ndarray((a['count'], w), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or t.itemsize * w, t.itemsize)).astype('f8'); return r / np.iinfo(t).max if a.get('normalized') else r
    def img(t): t = J['textures'][t['index']]; v = J['bufferViews'][J['images'][t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source'))]['bufferView']]; o = v.get('byteOffset', 0); return B[o:o + v['byteLength']]
    back = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1); nodes = {x['name']: x for x in J['nodes']}
    for new, (names, at) in want.items():
        by = {}
        for name in names:
            x = nodes[name]; assert 'scale' not in x, name; a_, b_, c_, w_ = x.get('rotation', [0, 0, 0, 1]); R = np.array([[1 - 2 * (b_ * b_ + c_ * c_), 2 * (a_ * b_ - c_ * w_), 2 * (a_ * c_ + b_ * w_)], [2 * (a_ * b_ + c_ * w_), 1 - 2 * (a_ * a_ + c_ * c_), 2 * (b_ * c_ - a_ * w_)], [2 * (a_ * c_ - b_ * w_), 2 * (b_ * c_ + a_ * w_), 1 - 2 * (a_ * a_ + b_ * b_)]])
            for p in J['meshes'][x['mesh']]['primitives']: a = p['attributes']; I = acc(p['indices']).astype(int).reshape(-1, 3); by.setdefault(p['material'], []).append((back(acc(a['POSITION']) @ R.T + x.get('translation', [0, 0, 0]))[I] - at, back(acc(a['NORMAL']) @ R.T)[I], (acc(a['TEXCOORD_0']) * [1, -1] + [0, 1])[I] if 'TEXCOORD_0' in a else np.zeros((len(I), 3, 2)), acc(a['COLOR_0'])[:, :3][I] if 'COLOR_0' in a else np.ones((len(I), 3, 3))))
        for m, v in by.items():
            q = J['materials'][m]; k = f"{pathlib.Path(path).parent.name}_{q['name']}"; pbr = q.get('pbrMetallicRoughness', {}); looks[k] = dict(raw=q, pics={t: img(o[t]) for o, t in ((pbr, 'baseColorTexture'), (pbr, 'metallicRoughnessTexture'), (q, 'normalTexture'), (q, 'emissiveTexture'), (q, 'occlusionTexture')) if t in o})
            P, N, uv, C = (np.concatenate(z) for z in zip(*v)); items.append(dict(name=f'{new}__{k}', mat=k, P=P, N=N, uv=uv, tint=None if np.allclose(C, 1) else C))
    return items, looks
