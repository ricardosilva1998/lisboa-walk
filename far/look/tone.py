# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# mean colour (linear light) of boxes in a picture: uv run --with pillow python far/look/tone.py <png> name=x0,y0,x1,y1 ...
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB'); lin = lambda v: (v / 255 / 12.92 if v < 11 else ((v / 255 + .055) / 1.055) ** 2.4)
for a in sys.argv[2:]:
    n, b = a.split('='); p = list(im.crop(tuple(map(int, b.split(',')))).get_flattened_data()); m = [sum(q[i] for q in p) / len(p) for i in range(3)]; l = [lin(v) for v in m]
    print(n, '#%02x%02x%02x' % tuple(round(v) for v in m), ' r/g %.3f b/g %.3f light %.4f' % (l[0] / l[1], l[2] / l[1], l[1]))
