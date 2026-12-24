# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Paints over parts of a picture inside a packed GLB, for real names that no public object shows; all other bytes of the file stay as they are: uv run --offline --with pillow python parts/avenida/blank.py <glb> <picture name> x0,y0,x1,y1 [more boxes]"""
import io, json, os, struct, sys
from PIL import Image, ImageChops, ImageDraw
f, name, boxes = sys.argv[1], sys.argv[2], [tuple(map(int, b.split(','))) for b in sys.argv[3:]]; b = bytearray(open(f, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n])
im, = [i for i in J['images'] if i.get('name') == name]; v = J['bufferViews'][im['bufferView']]; o = 28 + n + v.get('byteOffset', 0); size = v['byteLength']; old = Image.open(io.BytesIO(b[o:o + size])).convert('RGB'); new = old.copy()
for x in boxes: ImageDraw.Draw(new).rectangle((x[0], x[1], x[2] - 1, x[3] - 1), fill=(16, 17, 20))
for q in range(95, 60, -1):      # the best quality that fits into the old picture's place
    w = io.BytesIO(); new.save(w, 'WEBP', quality=q, method=6)
    if len(w.getvalue()) <= size: break
else: raise SystemExit(f'{f}: the new picture does not fit into {size} bytes')
b[o:o + size] = w.getvalue().ljust(size, b'\0'); back = Image.open(io.BytesIO(b[o:o + size])).convert('RGB')
for x in boxes: assert max(hi for _, hi in back.crop((x[0] + 8, x[1] + 8, x[2] - 8, x[3] - 8)).getextrema()) < 40, 'still something to read'
far = ImageChops.difference(old, back); [ImageDraw.Draw(far).rectangle((x[0] - 16, x[1] - 16, x[2] + 16, x[3] + 16), fill=0) for x in boxes]; h = far.convert('L').histogram(); print(name, 'quality', q, 'bytes', len(w.getvalue()), 'of', size, '; mean change elsewhere', round(sum(i * c for i, c in enumerate(h)) / sum(h), 2), 'of 255')
open(f + '.new', 'wb').write(b); os.replace(f + '.new', f)
