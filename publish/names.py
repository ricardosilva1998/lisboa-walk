# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Covers real company names that are painted into pictures, in a finished package only: names.py <site folder>
The brand_ filter in build.py takes objects out; it cannot see letters inside a picture ("yellow bus" was online at the lift until 23 December 2026).
Look for new ones with tools/main/lettering.py. Safe to run twice. Needs pillow: uv run --with pillow python -I publish/names.py ..."""
import collections, hashlib, io, json, pathlib, struct, sys
from PIL import Image, ImageStat
PLAQUE = '90a24a8d1046f6e789c643ae5a468439'      # sum of the lift's brass plaque that writes the bus company's name (r19d); a repainted one has another sum and stays
STOPS = [(.255, .748, .334, .771), (.585, .746, .660, .771), (.905, .746, .980, .771)]      # the bus company, three times on the picture of the bus stops
AREAS = {      # folder of the part, name of the picture or of a material that shows it (packed files call every picture "p"): areas left, top, right, bottom as shares of the picture; None: a map of the old plaque, made all plain
    ('lift', 'plaque_c'): None, ('lift', 'plaque_n'): None, ('lift', 'plaque_r'): None,      # colour, and the two maps that would still show the letters in the light
    ('signs', 'posters'): STOPS, ('figueira', 'posters'): STOPS, ('restauradores', 'signs_signs_print__shelter'): STOPS,
    ('street', 'things_atlas'): [(.378, .008, .464, .118)],      # metro sign
    ('vehicles', 'megane_plate_c'): [(.105, .06, .945, .385), (0, .465, .256, .582), (0, .61, .235, .705)]}      # number plate, badges
def cover(im, areas):
    changed = False
    for a in areas:
        box = tuple(round(v * s) for v, s in zip(a, im.size * 2)); piece = im.crop(box); raw = piece.tobytes(); k = len(piece.getbands()); px = [tuple(raw[i:i + k]) for i in range(0, len(raw), k)]
        most = collections.Counter(tuple(v // 16 for v in c) for c in px).most_common(1)[0][0]; same = [c for c in px if tuple(v // 16 for v in c) == most]; plain = tuple(sum(v) // len(same) for v in zip(*same))      # the ground colour
        if sum(max(abs(p - q) for p, q in zip(c, plain)) > 40 for c in px) < len(px) * .004: continue      # nothing written here (any more)
        im.paste(plain, box); changed = True
    return changed
def webp(im): out = io.BytesIO(); im.save(out, 'WEBP', quality=88); return out.getvalue()
def model(f, wanted):
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); data = bytearray(b[28 + n:]); hit = 0; called = [{im.get('name')} for im in j.get('images', [])]
    for m in j.get('materials', []):
        if t := m.get('pbrMetallicRoughness', {}).get('baseColorTexture'): t = j['textures'][t['index']]; called[t.get('extensions', {}).get('EXT_texture_webp', t)['source']].add(m.get('name'))
    old = any(hashlib.md5(data[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]).hexdigest() == PLAQUE for v in (j['bufferViews'][im['bufferView']] for im in j.get('images', []) if 'bufferView' in im))
    for im, names in zip(j.get('images', []), called):
        name = next((n for n in wanted if n in names), None)
        if not name or 'bufferView' not in im: continue
        v = j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); pic = Image.open(io.BytesIO(data[o:o + v['byteLength']])); pic = pic.convert('RGBA' if 'A' in pic.getbands() else 'RGB')
        if wanted[name] is None:
            if not old: continue
            pic = Image.new(pic.mode, pic.size, tuple(ImageStat.Stat(pic).median))
        elif not cover(pic, wanted[name]): continue
        assert im['mimeType'] == 'image/webp' and v['buffer'] == 0, f'{f}: {name} is stored in a way this script does not know'
        new = webp(pic); data[o:o + v['byteLength']] = bytes(v['byteLength']); data += b'\0' * (-len(data) % 4); v['byteOffset'], v['byteLength'] = len(data), len(new); data += new; hit += 1
    if hit:
        data += b'\0' * (-len(data) % 4); j['buffers'][0]['byteLength'] = len(data); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
        f.write_bytes(b'glTF' + struct.pack('<II', 2, 28 + len(t) + len(data)) + struct.pack('<I', len(t)) + b'JSON' + t + struct.pack('<I', len(data)) + b'BIN\0' + data)
    return hit
if __name__ == '__main__':
    site = pathlib.Path(sys.argv[1]); count = 0
    for part in {p for p, _ in AREAS}:
        for f in (site / 'parts' / part).rglob('*.glb'): count += model(f, {n: a for (p, n), a in AREAS.items() if p == part})
    sheet = site / 'city/shared/signs.webp'; index = json.loads(sheet.with_name('signs.json').read_text()); im = Image.open(sheet).convert('RGBA'); shown = False
    for u0, v0, u1, v1 in (d['uv'] for d in index.values() if d.get('brand')):
        box = (round(u0 * im.width), round((1 - v1) * im.height), round(u1 * im.width), round((1 - v0) * im.height)); shown |= im.crop(box).getextrema()[3][1] > 0; im.paste((0, 0, 0, 0), box)
    if shown: im.save(sheet, quality=95); count += 1
    print('names covered in', count, 'pictures')
