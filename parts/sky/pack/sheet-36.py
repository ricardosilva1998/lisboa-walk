# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import glob, os
from PIL import Image, ImageDraw
os.chdir('parts/sky/cache/r36/look'); os.makedirs('../sheets', exist_ok=True)
def sheet(k, out, cols, W=800):
    n = [f for f in sorted(glob.glob('*.jpg')) if f.startswith(k)]; H = W * 853 // 1280
    if not n: return
    im = Image.new('RGB', (W * cols, (H + 22) * ((len(n) + cols - 1) // cols)))
    for i, f in enumerate(n): x, y = i % cols * W, i // cols * (H + 22); im.paste(Image.open(f).resize((W, H)), (x, y + 22)); ImageDraw.Draw(im).text((x + 6, y + 4), f, fill='white')
    im.save('../sheets/' + out, quality=85); print(out, len(n))
sheet(('bento', 'vicente', 'alfama-hole'), 'e.jpg', 2)
