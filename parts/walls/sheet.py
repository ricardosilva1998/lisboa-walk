# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run -q --with pillow python parts/walls/sheet.py <folder under cache> <out.jpg>      one sheet: before, after, photo, one row per view; third argument: another folder for `before`"""
import pathlib, sys
from PIL import Image, ImageDraw
H = pathlib.Path(__file__).resolve().parent; C = H / 'cache'; P = H.parent / 'fanqueiros/cache/photos'; W, T = 760, 507
VIEWS = [('fan_soot', '28'), ('fan_street', '02'), ('fan_tiles', '24'), ('church', '13'), ('fan_ns', None), ('fan_streaks', '13'), ('fan_mid', None), ('fan_side', None)]
def fit(f):
    i = Image.open(f).convert('RGB'); k = max(W / i.width, T / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x, y = (i.width - W) // 2, (i.height - T) // 2; return i.crop((x, y, x + W, y + T))
rows = [(n, p) for n, p in VIEWS if (C / sys.argv[1] / f'{n}.png').exists()]; o = Image.new('RGB', (3 * W, 30 + T * len(rows)), 'white'); d = ImageDraw.Draw(o)
for c, t in enumerate(('before', 'after', 'photo')): d.text((c * W + 10, 9), t, fill='black')
for r, (n, p) in enumerate(rows):
    for c, f in enumerate((C / (sys.argv[3] if len(sys.argv) > 3 else 'before') / f'{n}.png', C / sys.argv[1] / f'{n}.png', p and P / f'{p}.jpg')):
        if f and f.exists(): o.paste(fit(f), (c * W, 30 + r * T))
    d.text((8, 34 + r * T), n, fill='white')
o.save(sys.argv[2], quality=85); print(sys.argv[2], len(rows), 'views')
