# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""contact sheets of a picture folder: uv run -q --with pillow python parts/jose_c/sheet.py v1"""
import pathlib, sys
from PIL import Image, ImageDraw
D = pathlib.Path(__file__).parent / 'cache' / sys.argv[1]; P = sorted(p for p in D.glob('*.jpg') if not p.name.startswith('_'))
for k in range(0, len(P), 4):
    im = Image.new('RGB', (1840, 1230))
    for i, p in enumerate(P[k:k + 4]): q = Image.open(p).resize((918, 612)); ImageDraw.Draw(q).text((8, 8), p.stem, fill='#f0f', font_size=22); im.paste(q, (i % 2 * 920, i // 2 * 615))
    im.save(D / f'_{k // 4}.jpg', quality=88)
