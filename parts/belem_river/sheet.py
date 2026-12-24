# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Contact sheet of downloaded photos, for looking only.   ./run.sh sheet.py out.jpg cols file..."""
import sys; from PIL import Image, ImageDraw
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; W, H = 640, 480; s = Image.new('RGB', (W*cols, H*-(-len(files)//cols)))
for i, f in enumerate(files): im = Image.open(f).convert('RGB'); im.thumbnail((W, H)); s.paste(im, (i % cols*W, i//cols*H)); ImageDraw.Draw(s).text((i % cols*W + 6, i//cols*H + 4), f.split('/')[-1], fill=(255, 0, 0), font_size=26)
s.save(out, quality=82)
