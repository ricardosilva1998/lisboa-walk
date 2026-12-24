# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Largo's small pale limestone, for the paving pattern in near.js: Rua do Carmo's own picture (parts/carmo_streets/tex.py), smaller. 6.1 m a tile. Run again when that picture changes.
uv run -q --with pillow python parts/carmo/stones.py"""
import pathlib; from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; SRC = HERE.parent / 'carmo_streets/tex'
for src, name, n, q in (('light_color', 'stones_c', 2048, 55), ('light_normal', 'stones_n', 1024, 70)):
    f = HERE / f'data/{name}.webp'; Image.open(SRC / f'{src}.webp').convert('RGB').resize((n, n), Image.LANCZOS).save(f, quality=q); print(f.name, f.stat().st_size // 1000, 'kB')
