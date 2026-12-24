# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of cache/web: uv run -q --with pillow python sheet.py name name ..."""
import sys, pathlib
from PIL import Image
D = pathlib.Path(__file__).resolve().parent / 'cache/web'; n = sys.argv[1:]; W, H = 960, 640; im = Image.new('RGB', (W * 2, H * -(-len(n) // 2)))
for i, k in enumerate(n): im.paste(Image.open(D / f'{k}.jpg').resize((W, H)), (i % 2 * W, i // 2 * H))
im.save(D / 'sheet.jpg', quality=88)
