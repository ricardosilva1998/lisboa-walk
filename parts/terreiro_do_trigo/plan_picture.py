# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan of the place over the laser heights -> shots/01-plan.png.   uv run -q --with numpy --with pillow python parts/terreiro_do_trigo/plan_picture.py [x0 x1 y0 y1 px_per_m out]"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from study import *
a = sys.argv[1:]; x0, x1, y0, y1 = map(float, a[:4]) if len(a) > 3 else (520, 1300, -940, -460); S = float(a[4]) if len(a) > 4 else 2.5; out = a[5] if len(a) > 5 else str(HERE / 'shots/01-plan.png')
W, H = int((x1-x0)*S), int((y1-y0)*S); X, Y = np.meshgrid(x0 + (np.arange(W)+.5)/S, y1 - (np.arange(H)+.5)/S); g, t = at(scan('ground'), X, Y), at(scan('top'), X, Y); h = t - g
gy, gx = np.gradient(t); shade = np.clip(.75 + (gx*.6 + gy*.6)*S*.12, .35, 1.15); low = np.clip(g/80, 0, 1); base = np.stack([.45+.5*low, .6+.2*low, .55-.2*low], -1); base[h > 2.5] = (.85, .72, .62); im = Image.fromarray((np.clip(base*shade[..., None], 0, 1)*255).astype('u1')); d = ImageDraw.Draw(im); f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 12); P = lambda p: ((p[0]-x0)*S, (y1-p[1])*S)
D = json.loads((HERE / 'data/osm.json').read_text()); done = set()
for w in D['ways'] + [dict(r, p=q) for r in D['areas'] for q in r['p']]:
    k = w['tags']; c = (90, 20, 10) if 'building' in k else (200, 0, 160) if k.get('railway') == 'tram' else (20, 60, 200) if 'highway' in k and k['highway'] != 'steps' else (230, 90, 0) if k.get('highway') == 'steps' else (0, 120, 0) if 'barrier' in k else None
    if c: d.line([P(p) for p in w['p']], fill=c, width=2 if 'highway' in k else 1)
    q = np.mean(w['p'], 0)
    if 'building' in k and x0 < q[0] < x1 and y0 < q[1] < y1: d.text(P(q), str(w['id'])[-4:], fill=(90, 20, 10), font=f, anchor='mm')
    if 'highway' in k and k.get('name') and k['name'] not in done: done.add(k['name']); d.text(P(w['p'][len(w['p'])//2]), k['name'], fill=(0, 0, 120), font=f)
for x in np.arange(np.ceil(x0/20)*20, x1, 20): d.line([P((x, y0)), P((x, y1))], fill=(0, 0, 0) if x % 100 == 0 else (120, 120, 120)); d.text(P((x, y1)), str(int(x)), fill=(0, 0, 0), font=f)
for y in np.arange(np.ceil(y0/20)*20, y1, 20): d.line([P((x0, y)), P((x1, y))], fill=(0, 0, 0) if y % 100 == 0 else (120, 120, 120)); d.text(P((x0, y)), str(int(y)), fill=(0, 0, 0), font=f)
im.save(out); print(out, im.size)
