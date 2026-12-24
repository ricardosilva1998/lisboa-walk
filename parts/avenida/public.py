# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""<name>_public.glb of every file in place.json, the ones visitors get (publish/build.py takes them): no brand_ objects, numbers rounded and packed. Last step after every build; only what changed is packed again.
python3 parts/avenida/public.py      uses parts/restauradores/pack.mjs as it is, on plain-float copies in cache/pub (it cannot read our whole-number positions)"""
import array, concurrent.futures, json, math, pathlib, shutil, struct, subprocess
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; PUB = HERE / 'cache/pub'; PUB.mkdir(parents=True, exist_ok=True); PACK = ROOT / 'parts/restauradores/pack.mjs'
names = [f.split('/')[1] for f in json.loads((HERE / 'place.json').read_text())['files'] if f.startswith('avenida/')]; age = lambda f: f.stat().st_mtime_ns if f.exists() else 0
old = [n for n in names if age(HERE / f'{n}_public.glb') < max(age(HERE / f'{n}.glb'), age(PACK))]
def plain(n): subprocess.run([str(ROOT / 'node_modules/.bin/gltf-transform'), 'dequantize', str(HERE / f'{n}.glb'), str(PUB / f'{n}.glb'), '--vertex-layout', 'separate'], check=True, capture_output=True)
def read(f): b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[20 + n:]
def keep_uv(n):
    """The floor's materials have no picture of their own (near.js gives them those of stuff.glb), so pack.mjs would drop its picture coordinates: a note that holds the word it looks for.
    pack.mjs has room for coordinates up to 1024: every connected piece moves by whole pictures to near 0 (the pictures repeat, nothing changes to the eye)."""
    f = PUB / f'{n}.glb'; J, rest = read(f); rest = bytearray(rest)
    def numbers(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2}[a['type']]; t = {5126: 'f', 5125: 'I', 5123: 'H'}[a['componentType']]; assert 'byteStride' not in v or v['byteStride'] == w * array.array(t).itemsize; o = 8 + v.get('byteOffset', 0) + a.get('byteOffset', 0); return o, array.array(t, rest[o:o + a['count'] * w * array.array(t).itemsize])
    for p in (p for m in J['meshes'] for p in m['primitives']):
        o, uv = numbers(p['attributes']['TEXCOORD_0']); near = list(range(len(uv) // 2)); tris = numbers(p['indices'])[1]
        def top(i):
            while near[i] != i: near[i] = near[near[i]]; i = near[i]
            return i
        for i in range(0, len(tris), 3): a, b, c = map(top, tris[i:i + 3]); near[b] = a; near[top(c)] = a
        low = {}
        for i in range(len(near)): t = top(i); x = low.get(t, (math.inf, math.inf)); low[t] = (min(x[0], uv[2 * i]), min(x[1], uv[2 * i + 1]))
        for i in range(len(near)): x = low[top(i)]; uv[2 * i] -= math.floor(x[0]); uv[2 * i + 1] -= math.floor(x[1])
        rest[o:o + len(uv) * 4] = uv.tobytes()
    [m.setdefault('extras', {}).update(Texture=1) for m in J['materials']]; j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(b'glTF' + struct.pack('<III', 2, 20 + len(j) + len(rest), len(j)) + b'JSON' + j + rest)
with concurrent.futures.ThreadPoolExecutor(4) as pool: list(pool.map(plain, old))
for n in old: n.startswith('ground_') and keep_uv(n)
if old: subprocess.run(['node', str(PACK), *(f'../avenida/cache/pub/{n}' for n in old)], check=True)
for n in old: shutil.move(PUB / f'{n}_public.glb', HERE / f'{n}_public.glb')
if 'tivoli' in old: subprocess.run(['uv', 'run', '-q', '--offline', '--with', 'pillow', 'python', str(HERE / 'blank.py'), str(HERE / 'tivoli_public.glb'), 'tivoli_print_c', '760,0,1024,692'], check=True)      # the theatre's and the restaurant's name: only brand_ objects show them
for n in names:      # nothing the page needs may be lost on the way
    if n.startswith('ground_'): a, b = ([('TEXCOORD_0' in p['attributes']) for m in read(HERE / f)[0]['meshes'] for p in m['primitives']] for f in (f'{n}.glb', f'{n}_public.glb')); assert a == b and any(a), f'{n}: picture coordinates lost'
total = 0
for n in names:
    b = (HERE / f'{n}_public.glb').read_bytes(); j = b[20:20 + struct.unpack('<I', b[12:16])[0]]; assert b'brand_' not in j, n; total += len(b)
print(len(old), 'packed;', len(names), 'files', round(total / 1e6, 1), 'MB')
