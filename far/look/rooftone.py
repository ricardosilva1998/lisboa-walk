# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# hue, saturation, brightness of the reddish pixels (roofs) in pictures: uv run --with pillow python far/look/rooftone.py <picture>[:x0,y0,x1,y1] ...
import sys, colorsys
from PIL import Image
for a in sys.argv[1:]:
    n, _, b = a.partition(':'); im = Image.open(n).convert('RGB'); im = im.crop(tuple(map(int, b.split(',')))) if b else im; im.thumbnail((900, 900))
    p = [colorsys.rgb_to_hsv(*(v / 255 for v in q)) for q in im.get_flattened_data()]; p = [((h + .5) % 1 - .5, s, v) for h, s, v in p]; r = [q for q in p if -.03 < q[0] < .11 and q[1] > .3 and q[2] > .2]
    m = lambda k, f: sorted(q[k] for q in r)[int(f * len(r))]
    print(a[-60:], len(r) * 100 // len(p), '%  hue', *('%.0f' % (360 * m(0, f)) for f in (.2, .5, .8)), ' sat', *('%.2f' % m(1, f) for f in (.2, .5, .8)), ' value', *('%.2f' % m(2, f) for f in (.2, .5, .8)))
