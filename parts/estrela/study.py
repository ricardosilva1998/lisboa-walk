# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Measures the Basílica da Estrela, its square and the garden in the laser scan and the map.
uv run -q --python 3.13 --with rasterio --with pyproj --with shapely --with pillow --with numpy --with scipy python parts/estrela/study.py [x0 x1 y0 y1 step out.png]   -> relief picture with map lines, list of what the map knows"""
import sys; sys.path[:0] = ['tools', 'far', 'parts/sao_vicente']
import guard, pathlib, numpy as np
from height import height
from PIL import Image, ImageDraw
import osm
HERE = pathlib.Path(__file__).resolve().parent
def grid(x0, x1, y0, y1, s): X, Y = np.meshgrid(np.arange(x0, x1, s), np.arange(y1, y0, -s)); g, t = height(X.ravel(), Y.ravel()); return g.reshape(X.shape), t.reshape(X.shape)
if __name__ == '__main__':
    a = sys.argv[1:]; x0, x1, y0, y1, s = map(float, a[:5]) if len(a) >= 5 else (-1920, -1430, 400, 800, 1); g, t = grid(x0, x1, y0, y1, s)
    k = 1400 / g.shape[1]; h = np.clip((t - g) / 30, 0, 1); dy, dx = np.gradient(t, s); sh = np.clip(.8 + .35 * (dx * -.7 + dy * -.7) / np.sqrt(1 + dx ** 2 + dy ** 2), .25, 1.2)
    im = Image.fromarray((np.stack([np.interp(h, [0, .2, .6, 1], v) for v in ([70, 120, 235, 255], [90, 170, 200, 255], [90, 90, 90, 255])], -1) * sh[..., None]).clip(0, 255).astype(np.uint8)).resize((1400, int(g.shape[0] * k)), 0); d = ImageDraw.Draw(im); P = lambda x, y: ((x - x0) / s * k, (y1 - y) / s * k)
    nodes, Pn, _, T, L, A = osm.load('osm')
    for i, l in L.items():
        w = T.get(i, {}); q = np.array(l.coords); m = q.mean(0)
        if not (x0 < m[0] < x1 and y0 < m[1] < y1): continue
        c = (255, 255, 0) if 'highway' in w else (0, 0, 0) if 'building' in w else (255, 0, 255) if 'barrier' in w else (0, 230, 255) if {'natural', 'leisure', 'landuse'} & w.keys() else (255, 80, 0) if 'railway' in w else (230, 230, 230); d.line([P(*p) for p in q], fill=c, width=2)
        if {'name', 'amenity', 'historic', 'tourism', 'barrier', 'natural', 'leisure', 'man_made', 'building:part', 'height', 'building:levels', 'railway'} & w.keys() or w.get('highway') == 'steps': print(i, {a: b for a, b in w.items() if a in ('name', 'building', 'building:part', 'amenity', 'historic', 'highway', 'height', 'min_height', 'tourism', 'building:levels', 'barrier', 'natural', 'leisure', 'step_count', 'railway', 'roof:shape')}, 'mid', np.round(m, 1), len(q), f'{l.length:.0f} m')
    for i, (w, g_) in A.items():
        if i[0] == 'r' and x0 < g_.centroid.x < x1 and y0 < g_.centroid.y < y1: print(i, w, g_.wkt[:900])
    for i, n in nodes.items():
        if n.get('tags') and x0 < Pn[i][0] < x1 and y0 < Pn[i][1] < y1 and {'natural', 'barrier', 'entrance', 'highway', 'railway', 'historic', 'tourism', 'amenity', 'man_made'} & n['tags'].keys(): print('node', np.round(Pn[i], 1), {a: b for a, b in n['tags'].items() if not a.startswith(('addr', 'opening', 'phone', 'website', 'contact'))})
    q = 10 if x1 - x0 < 150 else 20
    for v in range(int(x0 // q + 1) * q, int(x1), q): d.line([P(v, y0), P(v, y1)], fill=(150, 150, 150)); d.text(P(v, y1), str(v), fill=(255, 255, 255))
    for v in range(int(y0 // q + 1) * q, int(y1), q): d.line([P(x0, v), P(x1, v)], fill=(150, 150, 150)); d.text(P(x0, v), str(v), fill=(255, 255, 255))
    im.save(a[5] if len(a) > 5 else HERE / 'cache/plan-all.png')
