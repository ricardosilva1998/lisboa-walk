# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of photos.   run.sh ../arte_antiga/sheet.py <folder> <out.jpg> [numbers]"""
import sys, pathlib; from PIL import Image, ImageDraw
F = pathlib.Path(sys.argv[1]); want = sys.argv[3:]; f = sorted((p for p in F.glob('*.jpg') if not want or p.stem.split('-')[-1] in want), key=lambda p: int(p.stem.split('-')[-1])); W = 480; H = 330; n = 4
S = Image.new('RGB', (W * n, H * -(-len(f) // n)))
for i, p in enumerate(f): q = Image.open(p).convert('RGB'); q.thumbnail((W - 4, H - 4)); x, y = i % n * W, i // n * H; S.paste(q, (x, y)); ImageDraw.Draw(S).text((x + 6, y + 4), p.stem.split('-')[-1], fill='yellow', stroke_fill='black', stroke_width=2, font_size=22)
S.save(sys.argv[2], quality=80); print(S.size)
