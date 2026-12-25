# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bench, bin and cycle stand for a riverside promenade or park -> parts/props/promenade.glb
  uv run -q --with numpy --with pillow python parts/props/promenade.py [--draw out.png]
Nodes bench (1.8 m, sitter looks to -Y), bin, cycle_stand (along X), lamp_two_arm (10 m, arms along Y), flood_mast (17 m). Origin on the ground; one material, so each is one draw when the place copies it instanced."""
import importlib.util, pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('station_hall', HERE / 'station_hall.py'); H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)
WOOD, STONE, DARK, STEEL = [(.2, .1, .04), (.17, .082, .032), (.225, .115, .048)], (.42, .41, .38), (.022, .025, .028), (.36, .37, .38)

def bench():
    """Timber slats on two cast concrete ends, as on the Belem river front."""
    paint = [H.box(-.9, .9, y - .045, y + .045, .42, .455, WOOD[i % 3]) for i, y in enumerate((-.19, -.085, .02, .125))]
    for i, z in enumerate((.56, .70, .84)):
        y = .2 + (z - .46) * .22
        paint.append(H.box(-.9, .9, y - .015, y + .018, z - .05, z + .05, WOOD[(i + 1) % 3]))
    for x in (-.72, .72):
        paint += [H.box(x - .05, x + .05, -.23, .17, 0, .42, STONE), H.flat(H.hull([(x - .04, .15, .1), (x + .04, .15, .1), (x + .04, .23, .1), (x - .04, .23, .1)], [(x - .04, .27, .9), (x + .04, .27, .9), (x + .04, .33, .9), (x - .04, .33, .9)]), STONE)]
    return paint

def litter_bin():
    n = 20; ring = lambda r, z: [(r * np.cos(a), r * np.sin(a), z) for a in np.arange(n) * 2 * np.pi / n]
    def band(r0, z0, r1, z1, c): a, b = ring(r0, z0), ring(r1, z1); return H.flat(H.quads([[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for i in range(n)]), c)
    return [band(.2, 0, .2, .06, DARK), band(.2, .06, .23, .06, DARK), band(.23, .06, .25, .80, DARK), band(.25, .80, .27, .81, STEEL), band(.27, .81, .27, .86, STEEL), band(.27, .86, .21, .86, STEEL), band(.21, .86, .21, .62, (.010, .010, .011)), H.flat(H.fan(ring(.21, .62)), (.006, .006, .006))]      # open mouth

def cycle_stand():
    bend = [(.23 + .12 * np.cos(a), 0, .68 + .12 * np.sin(a)) for a in np.linspace(0, np.pi / 2, 5)]
    return [H.tube([(-.35, 0, 0)] + [(-x, y, z) for x, y, z in bend] + bend[::-1] + [(.35, 0, 0)], .025, STEEL, 8)]

def quay_lamp():
    spec = importlib.util.spec_from_file_location('quay', HERE / 'quay.py'); Q = importlib.util.module_from_spec(spec); spec.loader.exec_module(Q); T, C = Q.lamp()
    return [(T, C, None)]

def flood_mast():
    """17 m steel mast with a crown of six floodlights."""
    steel, head, lens = (.3, .32, .33), (.1, .11, .12), (.6, .6, .55); paint = [H.cyl(0, 0, -.05, .6, .24, head, 10), H.cyl(0, 0, .6, 16.7, .17, steel, 10, .08), H.cyl(0, 0, 16.7, 16.85, .5, steel, 12)]
    for i in range(6):
        a = i * np.pi / 3; c, s = np.cos(a), np.sin(a); turn = lambda P: (lambda T: (T @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]), T[:, 0] * 0 + P[1][0], None))(P[0])
        paint += [turn(H.box(.4, .72, -.17, .17, 16.78, 17.02, head)), turn(H.box(.45, .68, -.13, .13, 16.765, 16.78, lens))]
    return paint

if __name__ == '__main__':
    g = H.G.Glb(); mat = g.material('kit_promenade', .65, metal=.15); tris = {}
    H.PIECES.update(bench=dict(paint=bench()), bin=dict(paint=litter_bin()), cycle_stand=dict(paint=cycle_stand()), lamp_two_arm=dict(paint=quay_lamp()), flood_mast=dict(paint=flood_mast()))
    for name, by in H.PIECES.items():
        tris[name] = g.mesh(name, np.concatenate([s[0] for s in by['paint']]), np.concatenate([s[1] for s in by['paint']]), mat, smooth=dict(bin=.75, cycle_stand=1.).get(name, 0))
    assert 20 * tris['bench'] + 15 * tris['bin'] + 10 * tris['cycle_stand'] < 13000, tris
    g.save(HERE / 'promenade.glb'); print(tris)
    if '--draw' in sys.argv: H.draw(sys.argv[sys.argv.index('--draw') + 1], Image.new('RGB', (8, 8)), dict(bench=2., bin=4., cycle_stand=5.2, lamp_two_arm=7., flood_mast=8.6))
