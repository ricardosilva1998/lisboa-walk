# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The one marble picture sheet of the north group: uv run -q --offline --with pillow python parts/writers/sheet.py -> tex/marble_{c,n,r}.webp, 2048 x 2048. After paint.py and pedestal.py."""
import pathlib, sys
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE)); import model as M; T = HERE / 'tex'
for k, q in (('c', 82), ('n', 76), ('r', 72)):
    I = Image.new('RGB', (2048, 2048), (128, 128, 255) if k == 'n' else (255, 216, 0) if k == 'r' else (170, 160, 140))
    for name, (x, y, w, h) in {**{n: (i * M.CELL, j * M.CELL, M.CELL, M.CELL) for n, (i, j) in M.GRID.items()}, **M.EXTRA}.items():
        f = T / f'{name}_{k}.webp'
        if f.exists(): I.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
        else: print('MISSING', f.name)
    f = T / f'marble_{k}.webp'; I.save(f, quality=q, method=6); print(f.name, f.stat().st_size // 1000, 'kB')
