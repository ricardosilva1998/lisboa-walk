# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The one bronze picture sheet of the south group: uv run -q --offline --with pillow python parts/writers_south/sheet.py [size] -> tex/bronze_{c,n,r}.webp. After paint.py."""
import pathlib, sys
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE)); import model as M; T = HERE / 'tex'; size = int((sys.argv[1:] or [2048])[0])
for k, q in (('c', 82), ('n', 76), ('r', 72)):
    I = Image.new('RGB', (2048, 2048), (128, 128, 255) if k == 'n' else (255, 120, 200) if k == 'r' else (40, 38, 34))
    for name, (x, y, w) in M.CELLS.items():
        f = T / f'{name}_{k}.webp'
        if f.exists(): I.paste(Image.open(f).convert('RGB').resize((w, w), Image.LANCZOS), (x, y))
        else: print('MISSING', f.name)
    f = T / f'bronze_{k}.webp'; I.resize((size, size), Image.LANCZOS).save(f, quality=q, method=6); print(f.name, f.stat().st_size // 1000, 'kB')
