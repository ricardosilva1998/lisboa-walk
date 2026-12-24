# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# The sheet of swap.mjs: old left, new right, with how much they differ. uv run --with pillow --with numpy python parts/windows/swap.py <folder>
import json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
D = pathlib.Path(sys.argv[1]); R = json.loads((D / 'pictures.json').read_text()); names = list(dict.fromkeys(r['name'] for r in R)); pic = lambda n, k: D / f"{n.replace(' ', '_')}-{k}.png"; arr = lambda f: np.asarray(Image.open(f).convert('L'), float)
def differ(a, b): return 100 * float((np.abs(arr(a) - arr(b)) > 12).mean())      # per cent of the pixels that differ by more than 12 of 255
for part, words in (('uses', ('aurea', 'fanq', 'cais')), ('not', ('rossio', 'chiado', 'garrett', 'augusta'))):
    rows = [n for n in names if n.startswith(words) and pic(n, '0old').exists() and pic(n, '1new').exists()]; s = Image.new('RGB', (1600, 474 * len(rows) or 1), 'white'); d = ImageDraw.Draw(s)
    for i, n in enumerate(rows):
        say = f"{n}: old | new differ {differ(pic(n, '0old'), pic(n, '1new')):.2f} %" + (f", old | old again {differ(pic(n, '0old'), pic(n, '2old')):.2f} %" if pic(n, '2old').exists() else ''); print(say); d.text((8, 474 * i + 5), say, fill='black')
        for j, k in enumerate(('0old', '1new')): s.paste(Image.open(pic(n, k)).convert('RGB').resize((798, 449)), (j * 802, 474 * i + 22))
    if rows: s.save(D / f'sheet_{part}.jpg', quality=88)
