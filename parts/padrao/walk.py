# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the page needs to walk here, for near.js: heights of the ground, steps, walls, posts, places of the lamps, benches, bollards and chains -> walk.json; and place.json.
uv run -q --with numpy --with scipy --with shapely --with matplotlib --with fast-simplification python parts/padrao/walk.py"""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import json, pathlib, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import stand
from ground import HOLE, OUTLINE, PICTURE, STREET, level
from shape import BLOCKS, PLATFORM, SILL, TERRACE, TURN, WALL, place
r2 = lambda a, n=2: np.round(np.asarray(a, float), n).tolist(); at = lambda u, v: place(np.array([u, v, 0.]))[:2]
def chain(points, z0, z1, close=True): p = [at(*q) for q in points]; return [dict(ax=r2(a[0]), ay=r2(a[1]), bx=r2(b[0]), by=r2(b[1]), z0=z0, z1=z1) for a, b in zip(p, p[1:] + p[:1] * close)]
def main():
    U, v1 = PLATFORM['u'] + .02, PLATFORM['v'][1] + .02; a, b = BLOCKS; m = lambda p: [(-u, v) for u, v in p[::-1]]; f = v1 + .1
    outer = [(-U, v1), (-b, v1), (-b, f), (-a, f)]; inner = [(-a, f), (-a, 16.85), (-b, 16.85), (-b, 17.8), (-U + .57, 17.8), (-U + .57, 7.), (-6., 7.), (-6.3, 13.35), (-a, 13.35), (-a, 9.1)]; prow = [(-6.5, -13.3), (-U, 0.), (-U, v1)]
    walls = chain(outer + inner[1:4], -7.5, WALL, False) + chain(inner[3:], -7.5, WALL + 1.5, False) + chain([(-a, 9.1), (a, 9.1)], -7.5, 0., False) + chain(m(inner)[:-3], -7.5, WALL + 1.5, False) + chain(m(inner)[-4:] + m(outer)[1:], -7.5, WALL, False) + chain([(U, v1), (U, 0), (6.5, -13.3), (0, -16.2)] + prow, -7.5, WALL, False)
    copies = dict(bench=[], lamp=[], bollard=[], chain=[]); posts = []
    for u, v in stand.LAMPS:
        x, y = at(u, v); z = float(level(np.array([x]), np.array([y]))[0]) + .87; copies['bench'].append(r2([x, y, z, TURN], 3)); copies['lamp'].append(r2([x, y, z, TURN], 3)); S = 2.54; walls += chain([(u - S, v + S), (u + S, v + S), (u + S, v - S), (u - S, v - S)], -7.5, r2(z))
    for u, v, turn, chained in stand.posts():
        x, y = at(u, v); z = float(level(np.array([x]), np.array([y]))[0]); copies['bollard'].append(r2([x, y, z, 0, 1], 3)); posts.append(dict(x=r2(x), y=r2(y), r=.13, z0=r2(z - .5), z1=r2(z + 1)))
        if chained: copies['chain'].append(r2([x, y, z, turn + TURN, chained], 3))
    o = np.asarray(OUTLINE); i = [k for k in range(len(o)) if not (o[k][1] > -252 and o[k][0] > -6041 or tuple(o[k]) in STREET or tuple(o[k]) == (-6203.7, -234.0))]      # the water side; towards the street and the restaurant the way is open
    walls += [dict(ax=r2(o[k][0]), ay=r2(o[k][1]), bx=r2(o[(k + 1) % len(o)][0]), by=r2(o[(k + 1) % len(o)][1]), z0=-13, z1=-5.4) for k in i]
    x0, y0, w, h = PICTURE; n = 2.; xs, ys = np.arange(x0, x0 + w + n, n), np.arange(y0, y0 + h + n, n); X, Y = np.meshgrid(xs, ys); z = level(X.ravel(), Y.ravel()); assert np.isfinite(z).all()
    out = dict(grid=dict(x0=x0, y0=y0, step=n, nx=len(xs), ny=len(ys), cm=(z * 100).round().astype(int).tolist()), hole=r2(HOLE), steps=[r2(s, 3) for s in stand.steps()], half=a, terrace=TERRACE, sill=SILL, walls=walls, posts=posts, copies=copies); (HERE / 'walk.json').write_text(json.dumps(out, separators=(',', ':')))
    (HERE / 'place.json').write_text(json.dumps(dict(name='Padrão dos Descobrimentos', add='addPadrao', outline=r2(OUTLINE), hide=[], noCars=[r2([at(*p) for p in ((-34, -12), (39, -14), (39, 9), (31, 92), (-22, 97), (-28, 57), (-34, 21))])]), ensure_ascii=False)); print(len(walls), 'walls', len(posts), 'posts', (HERE / 'walk.json').stat().st_size // 1000, 'kB')
if __name__ == '__main__': main()
