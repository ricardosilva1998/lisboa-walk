# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lays pictures of cache/ side by side -> cache/sheet.png.   ... python parts/restelo/sheet.py part_south part_avenue ..."""
import pathlib, sys
from PIL import Image
P = pathlib.Path(__file__).resolve().parent/'cache'; I = [Image.open(P/f'd_{n}.png') for n in sys.argv[1:]]; w, h = I[0].size; r = (len(I) + 1)//2; S = Image.new('RGB', (2*w, r*h))
for i, m in enumerate(I): S.paste(m, (i % 2*w, i//2*h))
S.save(P/'sheet.png')
