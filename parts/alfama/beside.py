# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures from the shared walk (city.sh) beside their photos: shots/v-<camera>.jpg, and all on one sheet, shots/04-walk-beside-photos.jpg.   python parts/alfama/beside.py"""
import json, pathlib
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; REFS = HERE.parents[1] / 'reference/refs/alfama'; H = 700; rows = []
for name, c in json.loads((HERE / 'cams.json').read_text()).items():
    f = HERE / f'cache/city/{name}.jpg'
    if not f.exists(): print('no picture of', name); continue
    I = [Image.open(f).convert('RGB')] + ([Image.open(REFS / f"alfama-castle-{c['photo']}.jpg").convert('RGB')] if 'photo' in c else []); I = [i.resize((round(i.width*H/i.height), H)) for i in I]
    s = Image.new('RGB', (sum(i.width for i in I) + 8*(len(I) - 1), H + 26), 'white'); x = 0; d = ImageDraw.Draw(s)
    for i, t in zip(I, (f'{name}: our walk', f"photo {c.get('photo')}")): s.paste(i, (x, 26)); d.text((x + 6, 6), t, 'black', font_size=15); x += i.width + 8
    s.save(HERE / f'shots/v-{name}.jpg', quality=84)
    if len(I) > 1: rows.append(s.resize((round(s.width*420/s.height), 420)))
W = max(r.width for r in rows); o = Image.new('RGB', (W, 420*len(rows)), 'white')
for i, r in enumerate(rows): o.paste(r, (0, 420*i))
o.save(HERE / 'shots/04-walk-beside-photos.jpg', quality=80); print(len(rows), 'pairs')
