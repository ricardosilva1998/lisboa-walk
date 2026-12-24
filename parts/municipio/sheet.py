# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of the small reference photos: python3 parts/municipio/sheet.py out.jpg <n>..."""
import sys, pathlib   # /usr/bin/python3 has PIL
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parents[2] / 'reference/refs'; ims = []
for n in sys.argv[2:]:
    f = R / f'mun-{n}-s.jpg'
    if f.exists(): i = Image.open(f).convert('RGB'); i.thumbnail((500, 420)); ImageDraw.Draw(i).text((6, 6), n, fill='red', font=None); ims.append(i)
c = 4; s = Image.new('RGB', (500 * c, 425 * -(-len(ims) // c)))
for k, i in enumerate(ims): s.paste(i, (k % c * 500, k // c * 425))
s.save(sys.argv[1]); print(len(ims))
