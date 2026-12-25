# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One sheet of the page pictures.   uv run -q --with pillow python parts/stadium_kit/pages.py luz [view ...]      -> parts/<place>/cache/sheet_page.jpg"""
import pathlib, sys
from PIL import Image
P = pathlib.Path(__file__).resolve().parent.parent/sys.argv[1]/'cache'; F = [P/f'page/{n}.jpg' for n in sys.argv[2:]] or sorted((P/'page').glob('*.jpg')); w, h = 800, 450
im = Image.new('RGB', (2*w, (len(F) + 1)//2*h)); [im.paste(Image.open(f).resize((w, h)), (i % 2*w, i//2*h)) for i, f in enumerate(F)]; im.save(P/'sheet_page.jpg', quality=88); print([f.stem for f in F])
