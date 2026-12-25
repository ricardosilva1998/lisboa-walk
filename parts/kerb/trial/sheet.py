# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import sys; from PIL import Image      # uv run -q --with pillow python parts/kerb/trial/sheet.py out.png a.jpg b.jpg ...
f = sys.argv[2:]; o = Image.new('RGB', (1600, 500 * ((len(f) + 1) // 2)))
for i, n in enumerate(f): o.paste(Image.open(n).resize((800, 500)), (800 * (i % 2), 500 * (i // 2)))
o.save(sys.argv[1])
