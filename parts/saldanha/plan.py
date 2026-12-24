# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan of Saldanha from the city's CC0 layers (far/cache/city-*-north.json) and the laser scan (reference/dgt, 2 m).
uv run -q --with numpy --with rasterio --with pyproj --with pillow python parts/saldanha/plan.py
Writes data/city.json (houses with address and laser heights, trees, street levels, in project metres) and shots/01-plan.jpg."""
import json, math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
from height import height, LAT, LON, B
X0, X1, Y0, Y1 = -420, 620, 1420, 2860      # ends in the north where the city file on disk ends

def xy(lon, lat):
    e, n = (lon - LON) * 111320 * math.cos(math.radians(LAT)), (lat - LAT) * 111000
    return round(e * math.cos(B) - n * math.sin(B), 2), round(e * math.sin(B) + n * math.cos(B), 2)

SUFFIX = '-north'      # which of far's city files; parts/santa_apolonia/plan.py sets this, HERE and the box
def layer(name): return json.loads((ROOT / f'far/cache/city-{name}{SUFFIX}.json').read_text())
def within(p): return X0 < p[0] < X1 and Y0 < p[1] < Y1

def main():
    gx, gy = np.meshgrid(np.arange(X0, X1, 2.), np.arange(Y0, Y1, 2.))
    g, s = (a.reshape(gx.shape).astype(np.float32) for a in height(gx.ravel(), gy.ravel()))
    assert np.isfinite(g).mean() > .97, 'laser scan has holes here'
    houses = []
    for q in layer('houses'):
        ring = [xy(*p[:2]) for p in q['geometry']['rings'][0]]; c = np.mean(ring, 0)
        if not within(c): continue
        m = Image.new('1', gx.shape[::-1]); ImageDraw.Draw(m).polygon([((x - X0) / 2, (y - Y0) / 2) for x, y in ring], fill=1); m = np.array(m)
        if m.sum() < 4: continue
        a = q['attributes']
        houses.append(dict(id=a['COD_SIG'], address=a['MORADA'], ring=ring, m2=int(m.sum() * 4), ground=round(float(np.nanmedian(g[m])), 1), roof=round(float(np.nanmedian(s[m])), 1), top=round(float(np.nanpercentile(s[m], 95)), 1)))
    trees = [[*p, q['attributes']['ESPECIE_VA']] for q in layer('trees') if within(p := xy(q['geometry']['x'], q['geometry']['y']))]
    levels = [dict(name=q['attributes']['DESIGNACAO'], line=[[*xy(*p[:2]), round(p[2] - 10.3, 2)] for p in l]) for q in layer('levels') for l in q['geometry']['paths'] if within(xy(*l[0][:2]))]
    (HERE / 'data/city.json').write_text(json.dumps(dict(houses=houses, trees=trees, levels=levels), ensure_ascii=False))
    shade = np.clip((s - g) * 5 + 30, 30, 255); shade[~np.isfinite(shade)] = 0
    im = Image.fromarray(shade[::-1].astype(np.uint8)).resize((gx.shape[1] * 3, gx.shape[0] * 3)).convert('RGB'); d = ImageDraw.Draw(im); P = lambda p: ((p[0] - X0) * 1.5, (Y1 - p[1]) * 1.5)
    for h in houses: d.line([P(p) for p in h['ring']], fill=(255, 170, 60))
    for l in levels: d.line([P(p) for p in l['line']], fill=(80, 200, 255))
    for x, y, _ in trees: u, v = P((x, y)); d.ellipse((u - 2, v - 2, u + 2, v + 2), fill=(90, 230, 90))
    for y in range(Y0 + 80, Y1, 100): d.text((4, P((0, y))[1]), str(y), fill='white')
    for x in range(X0 + 20, X1, 100): d.text((P((x, 0))[0], 4), str(x), fill='white')
    im.save(HERE / 'shots/01-plan.jpg', quality=88); print(len(houses), 'houses', len(trees), 'trees', len(levels), 'street pieces', im.size)
if __name__ == '__main__': main()
