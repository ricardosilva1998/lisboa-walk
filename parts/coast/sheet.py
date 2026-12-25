# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of a folder on one sheet.   ./run.sh sheet.py <folder> <out.jpg> [name ...]"""
import pathlib, sys
from PIL import Image
f = [p for p in sorted(pathlib.Path(sys.argv[1]).glob('*.[jp][pn]g')) if len(sys.argv) < 4 or p.stem in sys.argv[3:]]; W = Image.new('RGB', (1800, 600 * ((len(f) + 1) // 2)))
for i, p in enumerate(f): W.paste(Image.open(p).convert('RGB').resize((900, 600)), (900 * (i % 2), 600 * (i // 2)))
W.save(sys.argv[2], quality=88); print([p.stem for p in f])
