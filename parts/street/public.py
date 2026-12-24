# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""part_public.glb: part.glb without the brand_ objects and without the metro's letter in the print atlas, for the online version.
build.py runs it after every export; alone: uv run -q --with pillow python parts/street/public.py"""
import importlib.util, io, json, pathlib, struct, sys
from PIL import Image, ImageDraw
D = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('props_public', D.parent / 'props/public.py'); props = importlib.util.module_from_spec(spec); spec.loader.exec_module(props)
props.HERE = D; props.make()      # drops the brand_ nodes and what only they used
f = D / 'part_public.glb'; b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); data = b[28 + n:]
img = next(i for i in j['images'] if i.get('name') == 'things_atlas'); v = j['bufferViews'][img['bufferView']]
x, y, w, h = json.loads((D / 'tex/things_atlas.json').read_text())['metro']
atlas = Image.open(io.BytesIO(data[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).convert('RGB'); ImageDraw.Draw(atlas).rectangle((x, y, x + w - 1, y + h - 1), fill=(196, 34, 38))
new = io.BytesIO(); atlas.save(new, 'WEBP', quality=90); out = bytearray()
views = [new.getvalue() if i == img['bufferView'] else data[u.get('byteOffset', 0):u.get('byteOffset', 0) + u['byteLength']] for i, u in enumerate(j['bufferViews'])]
for u, raw in zip(j['bufferViews'], views): u['byteOffset'], u['byteLength'] = len(out), len(raw); out += raw; out += bytes(-len(out) % 4)
j['buffers'] = [{'byteLength': len(out)}]; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
f.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(out)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(out), 0x004E4942) + out)
assert not any(o.get('name', '').startswith('brand_') for o in j['nodes'])
print(f'{f.name}: {f.stat().st_size / 1e6:.2f} MB, {len(j["nodes"])} nodes')
