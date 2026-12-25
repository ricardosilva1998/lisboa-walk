# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan picture of map and laser -> parts/<place>/cache/plan.png, and the mapped things near the bowl.  uv run -q --with numpy --with pillow python parts/stadium_kit/look.py <place>"""
import json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
P = pathlib.Path(__file__).resolve().parents[1]/sys.argv[1]; O = json.loads((P/'data/osm.json').read_text()); L = np.load(P/'data/laser.npz'); x, y, g, t = (L[k] for k in ('x', 'y', 'ground', 'top')); K = 3; W = int((x[-1] - x[0])*K/2)
def pic(z, lo, hi): return Image.fromarray((np.clip((z[::-1] - lo)/(hi - lo), 0, 1)*255).astype('u1')).resize((W, W), 0).convert('RGB')
q = lambda p: ((p[0] - x[0])*K/2, W - (p[1] - y[0])*K/2); m = np.nanpercentile(g, 5); a, b = pic(t, m - 5, m + 60), pic(g, m - 5, np.nanpercentile(g, 98))
for im in (a, b):
    d = ImageDraw.Draw(im)
    for w in O['ways']:
        c = dict(building=(255, 90, 60), leisure=(60, 220, 60), highway=(90, 150, 255), railway=(255, 0, 255), barrier=(255, 220, 0)); k = next((k for k in c if k in w['tags']), None)
        if 'building:part' in w['tags']: k = 'building'
        if k and len(w['pts']) > 1: d.line([q(p) for p in w['pts']], fill=c[k], width=1)
im = Image.new('RGB', (2*W, W)); im.paste(a, (0, 0)); im.paste(b, (W, 0)); im.save(P/'cache/plan.png'); print(sys.argv[1], im.size)
for w in O['ways']:
    p = np.array(w['pts']); c = (p.min(0) + p.max(0))/2
    if np.hypot(*(c - (x.mean(), y.mean()))) < 170 and ({'building', 'building:part', 'leisure', 'barrier'} & set(w['tags'])): print(w['id'], w['tags'], 'n', len(p), 'size', np.round(np.ptp(p, 0)), 'mid', np.round(c))
