# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheets of the photos -> cache/sheet-<k>.jpg, 9 each.   uv run -q --with pillow python parts/sao_bento/sheet.py"""
import pathlib
from PIL import Image, ImageDraw
H = pathlib.Path(__file__).resolve().parent / 'cache'; F = sorted((H / 'm').glob('*.jpg'), key=lambda f: int(f.stem.split('-')[-1]))
for k in range(0, len(F), 9):
    s = Image.new('RGB', (1890, 1440))
    for i, f in enumerate(F[k:k + 9]):
        im = Image.open(f).convert('RGB'); im.thumbnail((626, 476)); p = i % 3 * 630, i // 3 * 480; s.paste(im, p); ImageDraw.Draw(s).text((p[0] + 6, p[1] + 4), f.stem.split('-')[-1], fill='yellow', stroke_fill='black', stroke_width=3, font_size=30)
    s.save(H / f'sheet-{k // 9}.jpg', quality=82)
