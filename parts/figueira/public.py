# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run --with pillow --with numpy python parts/figueira/public.py      writes front_public.glb, ground_public.glb and things_public.glb: the same models without real names and logos. publish/build.py takes a _public file in place of the plain one.
Objects brand_* go with their meshes and everything only they used, so nobody can fetch them from the file, and the names in the pictures others share: the shops' lettering, the metro's M, TRAMS.
Run it after every build of front.py, ground.py or things.mjs; `check` only tells whether the files are newer than their models, free of brands and otherwise the same"""
import importlib.util, io, json, pathlib, struct, sys
P = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('south_public', P.parent / 'south/public.py'); south = importlib.util.module_from_spec(spec); spec.loader.exec_module(south)      # prune() only, on our own files
def read(f): b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def piece(j, rest, i): v = j['bufferViews'][i]; o = v.get('byteOffset', 0); return rest[o:o + v['byteLength']]
def signs(a):
    import numpy as np; H, W = a.shape[:2]; cells = json.loads((P / 'signs.json').read_text()); box = lambda c: (round(c[0] * W), round(c[2] * W), round((1 - c[3]) * H), round((1 - c[1]) * H))
    for name, c in cells.items():
        x0, x1, y0, y1 = box(c)
        if name.startswith('brand_'): part = a[y0:y1, x0:x1].reshape(-1, 3); tone, n = np.unique(part // 8, axis=0, return_counts=True); a[y0:y1, x0:x1] = np.median(part[(part // 8 == tone[n.argmax()]).all(1)], 0)      # the ground the letters stand on
        elif name in ('red', 'blue', 'night'):      # a perfume's name over its picture: every row from its left to its right edge
            y1 = y0 + (y1 - y0) * (46 if name == 'red' else 48) // (320 if name == 'red' else 280); m = 6; t = np.linspace(0, 1, x1 - x0 - 2 * m)[None, :, None]; a[y0:y1, x0 + m:x1 - m] = a[y0:y1, None, x0 + m] * (1 - t) + a[y0:y1, None, x1 - m] * t
def metro(a): x, y, w, h = json.loads((P.parent / 'street/tex/things_atlas.json').read_text())['metro']; a[y:y + h, x:x + w] = 196, 34, 38      # as parts/street/public.py does
def trams(a):      # the word on the three yellow signs, every row from its left to its right edge
    import numpy as np
    for x0, x1, y0, y1 in ((520, 684, 1532, 1577), (1194, 1352, 1526, 1578), (1850, 2008, 1526, 1578)): t = np.linspace(0, 1, x1 - x0)[None, :, None]; a[y0:y1, x0:x1] = a[y0:y1, None, x0] * (1 - t) + a[y0:y1, None, x1] * t
BLANK = dict(front=dict(signs_c=signs), ground={}, things=dict(things_atlas=metro, posters=trams))
def repaint(data, paint):
    import numpy as np; from PIL import Image
    a = np.array(Image.open(io.BytesIO(data)).convert('RGB')); paint(a); out = io.BytesIO(); Image.fromarray(a).save(out, 'WEBP', quality=90); return out.getvalue()
def posters(j):      # the pictures pasted over the last two shop windows close the house: they stay, without the names (signs()), when the object with the shops' names goes
    for n in [n for n in j['nodes'] if n.get('name', '').startswith('brand_') and 'mesh' in n]:
        P = j['meshes'][n['mesh']]['primitives']; stay = [p for p in P if j['materials'][p['material']]['name'] == 'figueira_poster']
        if stay: P[:] = [p for p in P if p not in stay]; j['meshes'].append(dict(name='figueira_front_posters', primitives=stay)); j['nodes'].append({**n, 'name': 'figueira_front_posters', 'mesh': len(j['meshes']) - 1}); i = j['nodes'].index(n); next(c for c in [s['nodes'] for s in j['scenes']] + [m.get('children', []) for m in j['nodes']] if i in c).append(len(j['nodes']) - 1)
    return j
def used(p): return [*p['attributes'].values(), *([p['indices']] if 'indices' in p else [])]
def shape(j, rest, p): return [(a, piece(j, rest, j['accessors'][a]['bufferView']), {k: v for k, v in j['accessors'][a].items() if k != 'bufferView'})[1:] for a in used(p)]
for name in ('front', 'ground', 'things'):
    src, out = P / f'{name}.glb', P / f'{name}_public.glb'
    if 'check' not in sys.argv:
        j, rest = read(src); posters(j); hit = [n for n in j['nodes'] if n.get('name', '').startswith('brand_')]; assert hit, f'{src.name} has no brand_ object: renamed?'
        for n in hit: n.pop('mesh', None); n['name'] = 'no_' + n['name'][6:]
        have = {i.get('name') for i in j['images']}; assert have >= set(BLANK[name]), f'{src.name} has no picture {set(BLANK[name]) - have}: renamed?'
        keep = sorted({n['mesh'] for n in j['nodes'] if 'mesh' in n}); j['meshes'] = [j['meshes'][i] for i in keep]
        for n in j['nodes']:
            if 'mesh' in n: n['mesh'] = keep.index(n['mesh'])
        prims = [p for m in j['meshes'] for p in m['primitives']]; assert not any('targets' in p for p in prims); acc = sorted({a for p in prims for a in used(p)}); new = {a: i for i, a in enumerate(acc)}; j['accessors'] = [j['accessors'][a] for a in acc]
        for p in prims:
            p['attributes'] = {k: new[a] for k, a in p['attributes'].items()}
            if 'indices' in p: p['indices'] = new[p['indices']]
        paint = {i['bufferView']: BLANK[name][i['name']] for i in j['images'] if i.get('name') in BLANK[name]}; body = b''      # rewritten from the start, so that the old picture is not left behind in the file
        for i, v in enumerate(j['bufferViews']):
            d = piece(j, rest, i)
            if i in paint: d = repaint(d, paint[i]); v['byteLength'] = len(d)
            body += b'\0' * (-len(body) % 4); v['byteOffset'] = len(body); body += d
        body += b'\0' * (-len(body) % 4); j['buffers'][0]['byteLength'] = len(body); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
        out.write_bytes(b'glTF' + struct.pack('<II', 2, 28 + len(t) + len(body)) + struct.pack('<I', len(t)) + b'JSON' + t + struct.pack('<I', len(body)) + b'BIN\0' + body); south.prune(out); print(out.name, 'without', len(hit), 'brand object')
    j, rest = read(out); k, full = read(src); posters(k); assert out.stat().st_mtime >= src.stat().st_mtime, f'{out.name} is older than {src.name}'; assert 'brand' not in json.dumps(j), f'{out.name}: a brand object is left'
    was = [n['mesh'] for n in k['nodes'] if 'mesh' in n and not n.get('name', '').startswith('brand_')]; now = [n['mesh'] for n in j['nodes'] if 'mesh' in n]; assert name != 'front' or 'figueira_front_posters' in [n.get('name') for n in j['nodes']], 'the last two shop windows of ND are open'; assert len(was) == len(now) and set(now) == set(range(len(j['meshes']))), f'{out.name}: {len(was)} objects before, {len(now)} now, {len(j["meshes"])} meshes'
    for a, b in zip(was, now):
        A, B = k['meshes'][a]['primitives'], j['meshes'][b]['primitives']; assert len(A) == len(B) and all(shape(k, full, p) == shape(j, rest, q) and k['materials'][p['material']].get('name') == j['materials'][q['material']].get('name') for p, q in zip(A, B)), f'{out.name}: {k["meshes"][a].get("name")} changed'
    seen = {piece(k, full, i['bufferView']) for i in k['images']}; other = [i.get('name') for i in j['images'] if piece(j, rest, i['bufferView']) not in seen]; assert sorted(other) == sorted(BLANK[name]), f'{out.name}: pictures changed: {other}'
print('OK')
