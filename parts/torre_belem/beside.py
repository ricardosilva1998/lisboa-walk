# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our picture beside the real photo, for the shared notes folder or a look of our own; never into shots/ (CONTRACT.md).
uv run -q --with pillow python parts/torre_belem/beside.py <our picture> <photo number> <out.jpg>      prints the credit"""
import json, pathlib, sys
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ours, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; d = json.load(open(HERE / 'photos.json')); k = list(d)[n]
a, b = Image.open(ours).convert('RGB'), Image.open(HERE.parent.parent / f'reference/refs/torre_belem-{n:03d}.jpg').convert('RGB'); H = 853; a, b = [i.resize((round(i.size[0] * H / i.size[1]), H), Image.LANCZOS) for i in (a, b)]
w = Image.new('RGB', (a.size[0] + b.size[0] + 8, H)); w.paste(a, (0, 0)); w.paste(b, (a.size[0] + 8, 0)); w.save(out, quality=88); print(f"left ours, right photo {n}: {k[5:]}, {d[k]['by']}, {d[k]['lic']}")
