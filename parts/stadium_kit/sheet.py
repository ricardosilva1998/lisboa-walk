# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of fetched photos -> parts/<place>/cache/sheet-<name>.jpg.   uv run -q --with pillow python parts/stadium_kit/sheet.py <place> <name> <n> ..."""
import pathlib, sys
from PIL import Image, ImageDraw
P = pathlib.Path(__file__).resolve().parents[1]/sys.argv[1]/'cache'; N = sys.argv[3:]; im = Image.new('RGB', (4*640, (len(N) + 3)//4*440)); d = ImageDraw.Draw(im)
for i, n in enumerate(N):
    a = Image.open(P/f'photos/{n}.jpg').convert('RGB'); a.thumbnail((636, 436)); q = i % 4*640, i//4*440; im.paste(a, q); d.rectangle((*q, q[0] + 60, q[1] + 22), fill=(0, 0, 0)); d.text((q[0] + 4, q[1] + 4), n, fill=(255, 255, 0), font_size=16)
im.save(P/f'sheet-{sys.argv[2]}.jpg', quality=88)
