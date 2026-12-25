# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua dos Douradores: the slim iron post and the cafe table and chair of photo parts/douradores/cache/photos/baixa-grid-503.jpg -> parts/props/douradores.glb
  uv run -q --with numpy --with pillow python parts/props/douradores.py [--draw out.png]
Nodes post_grey, post_green (1.0 m), cafe_table, cafe_chair (sitter looks to -Y). Origin on the ground in the middle of the foot; the street places copies."""
import importlib.util, pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('station_hall', HERE / 'station_hall.py'); H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)

def post(c):
    return dict(paint=[H.cyl(0, 0, -.03, .05, .06, c, 10), H.cyl(0, 0, .05, .97, .042, c, 10), H.cyl(0, 0, .97, .99, .05, c, 10), H.cyl(0, 0, .99, 1.01, .05, c, 10, .02)])

def table():
    top, leg = (.028, .026, .025), (.42, .43, .44)
    paint = [H.box(-.3, .3, -.3, .3, .715, .74, top), H.box(-.06, -.01, -.05, .02, .74, .83, (.55, .55, .52))]      # the napkin holder
    metal = [H.box(-.31, .31, -.31, .31, .70, .715, leg)] + [H.tube([(x * .28, y * .28, 0), (x * .24, y * .24, .70)], .016, leg) for x in (-1, 1) for y in (-1, 1)]
    return dict(paint=paint, metal=metal)

def chair():
    red, alu = (.17, .012, .016), (.5, .51, .52); paint, metal = [], []
    for x in (-.23, .23):
        metal += [H.tube([(x * 1.05, -.26, 0), (x, -.21, .45), (x * 1.08, -.215, .63), (x * 1.1, -.12, .67), (x * 1.08, .17, .655), (x * .98, .237, .65)], .016, alu),      # front leg up into the armrest
                  H.tube([(x * 1.05, .29, 0), (x, .21, .45), (x * .98, .235, .64), (x * .92, .28, .83)], .016, alu), H.tube([(x, -.21, .43), (x, .21, .43)], .013, alu)]
    metal += [H.tube([(-.21, -.215, .43), (.21, -.215, .43)], .013, alu), H.tube([(-.212, .28, .83), (-.1, .295, .85), (.1, .295, .85), (.212, .28, .83)], .016, alu)]
    paint.append(H.box(-.215, .215, -.215, .19, .435, .465, red))
    xs = (-.2, -.07, .07, .2); ys = (.255, .278, .278, .255)
    for i in range(3):      # the woven back, a little hollow
        a, b = (xs[i], ys[i]), (xs[i + 1], ys[i + 1])
        ring = lambda z, dy: [(a[0], a[1] + dy - .012, z), (b[0], b[1] + dy - .012, z), (b[0], b[1] + dy + .004, z), (a[0], a[1] + dy + .004, z)]
        paint.append(H.flat(H.hull(ring(.57, -.028), ring(.815, .012)), red))
    return dict(paint=paint, metal=metal)

if __name__ == '__main__':
    g = H.G.Glb(); J = g.J; mats = dict(paint=g.material('kit_paint', .55), metal=g.material('kit_metal', .35, metal=.6)); tris = {}
    H.PIECES.update(post_grey=post((.035, .038, .042)), post_green=post((.014, .06, .036)), cafe_table=table(), cafe_chair=chair())
    for name, by in H.PIECES.items():
        first = len(J['meshes']); tris[name] = sum(g.mesh(name, np.concatenate([s[0] for s in v]), np.concatenate([s[1] for s in v]), mats[k]) for k, v in by.items())
        prims = [p for m in J['meshes'][first:] for p in m['primitives']]; del J['meshes'][first:]; del J['nodes'][first:]; del J['scenes'][0]['nodes'][first:]
        J['meshes'].append(dict(name=name, primitives=prims)); J['nodes'].append(dict(name=name, mesh=first)); J['scenes'][0]['nodes'].append(first)
    assert 45 * tris['post_grey'] + 4 * tris['cafe_table'] + 12 * tris['cafe_chair'] < 20000, tris      # a sixth of the street's share for street objects
    g.save(HERE / 'douradores.glb'); print(tris)
    if '--draw' in sys.argv: H.draw(sys.argv[sys.argv.index('--draw') + 1], Image.new('RGB', (8, 8)), dict(post_grey=1.5, post_green=2.3, cafe_table=3.5, cafe_chair=4.8))
