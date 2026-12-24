# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can every way out of the square be walked? Flood fill over walk.json with a walker 0.3 m wide, from under the arch. uv run -q --with numpy --with scipy --with pillow --with shapely python parts/comercio/reach.py"""
import json, pathlib, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely import points, contains
from shapely.geometry import Polygon, LineString
HERE = pathlib.Path(__file__).resolve().parent; W = json.loads((HERE / 'walk.json').read_text()); S = .15; O = np.array(W['outline']); x0, y0 = O.min(0) - 1; nx, ny = (np.ceil((O.max(0) + 1 - (x0, y0)) / S)).astype(int)
px = lambda x, y: ((x - x0) / S, (y - y0) / S); im = Image.new('L', (int(nx), int(ny)), 0); d = ImageDraw.Draw(im); d.polygon([px(*p) for p in O], fill=255)
for w in W['walls']: a, b, c, e = w[:4]; d.line([px(a, b), px(c, e)], fill=0, width=1)
for p in W['posts']: x, y, r = p[:3]; (a, b), (c, e) = px(x - r, y - r), px(x + r, y + r); d.ellipse([a, b, c, e], fill=0)
A = np.array(im) > 0; free = ndimage.distance_transform_edt(A) * S > .3; lab, n = ndimage.label(free); at = lambda x, y: lab[int((y - y0) / S), int((x - x0) / S)]
home = at(26.4, -640); bad = []; near = lambda x, y: (lab[int((y - y0) / S) - 9:int((y - y0) / S) + 10, int((x - x0) / S) - 9:int((x - x0) / S) + 10] == home).any()
WAYS = dict(rua_augusta=(26.4, -627.6), rua_do_ouro=(-45, -608.5), rua_da_prata=(99, -609.5), rua_do_arsenal=(-97.5, -645), rua_da_alfandega=(129, -646), river_road_west=(-90, -800), river_road_east=(136.5, -803),
    steps=(21, -848), west_arcade=(-74.6, -700), east_arcade=(124.5, -700), north_arcade=(-20, -640), beach=(-40, -840), king=(24, -765), arch_arcade_west=(12.4, -634.25), arch_arcade_east=(40.4, -634.75))
for k, (x, y) in WAYS.items(): ok = near(x, y); bad += [] if ok else [k]; print('ok ' if ok else 'NO ', k)
STOP = dict(gate_west=(-73.4, -784.5), gate_east=(120.7, -787.5), niche_west=(-73, -636.9), niche_east=(125.5, -639.7), river_west=(3, -850), river_east=(40, -850), river_foot=(21, -868), back_wall_north=(-20, -631.6), back_wall_west=(-77.6, -700), back_wall_east=(127.9, -700))
for k, (x, y) in STOP.items(): ok = at(x, y) != home; bad += [] if ok else ['open ' + k]; print('shut' if ok else 'OPEN', k)
Image.fromarray(np.where(lab[::-1] == home, 255, np.where(A[::-1], 120, 0)).astype(np.uint8)).resize((int(nx) // 2, int(ny) // 2)).save(HERE / 'cache/reach.png')
for a, b in (((-20, -633.7), (26.4, -634.5)), ((26.4, -634.5), (75, -635.35))): t = np.linspace(0, 1, 900); q = [free[int((a[1] + (b[1] - a[1]) * k - y0) / S), int((a[0] + (b[0] - a[0]) * k - x0) / S)] for k in t]; print('straight through the arcade beside the arch', all(q)); bad += [] if all(q) else [('blocked at x', round(a[0] + (b[0] - a[0]) * t[q.index(False)], 1))]
assert home and not bad, bad
