# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quay bollard and two-armed road lamp for the riverside, one instanced draw each -> parts/props/quay_<zone>.glb (nodes `bollards`, `lamps`).
  uv run -q --with numpy --with pillow python parts/props/quay.py
Places: parts/<zone>/data/order_spots.json (x, y, z, heading in radians), read at every run. Bollard profile: parts/santos/quay.py `bollard` (round), a little smaller."""
import importlib.util, json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('station_hall', HERE / 'station_hall.py'); H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)

def bollard():
    """Cast iron, rusty, 0.5 m, on its square plate."""
    rnd = np.random.default_rng(6); n = 10
    prof = [(.25, .009), (.18, .037), (.14, .088), (.133, .22), (.148, .265), (.23, .31), (.255, .368), (.237, .434), (.163, .482), (.004, .5)]
    G = np.array([[(q * math.cos(i / n * math.tau), q * math.sin(i / n * math.tau), z) for q, z in prof] for i in range(n + 1)])
    C = np.array([[np.array((.115, .052, .028)) * rnd.uniform(.6, 1.35) for _ in prof] for _ in range(n + 1)]); C[n] = C[0]
    T, K = [], []
    for i in range(n):
        for j in range(len(prof) - 1):
            a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
            for tri in ((a, b, c), (a, c, d)): T.append([G[q] for q in tri]); K.append([C[q] for q in tri])
    plate = H.box(-.3, .3, -.28, .28, -.05, .01, (.07, .04, .028))
    return np.concatenate([np.array(T), plate[0]]), np.concatenate([np.array(K), np.repeat(plate[1][:, None], 3, 1)])

def lamp():
    """Grey steel road lamp, about 10 m, one arm to each side of the road (local y)."""
    steel, head, lens = (.22, .235, .245), (.13, .14, .15), (.55, .55, .5)
    shapes = [H.cyl(0, 0, -.05, .5, .15, head, 10), H.cyl(0, 0, .5, 9.6, .11, steel, 10, .065), H.cyl(0, 0, 9.6, 9.75, .075, head, 8)]
    for e in (-1, 1):
        shapes += [H.tube([(0, 0, 9.45), (0, e * .35, 9.85), (0, e * .8, 10.02), (0, e * 1.25, 10.05)], .035, steel),
                   H.box(-.14, .14, min(e * 1.2, e * 1.75), max(e * 1.2, e * 1.75), 9.96, 10.09, head), H.box(-.1, .1, min(e * 1.35, e * 1.68), max(e * 1.35, e * 1.68), 9.945, 9.96, lens)]
    return np.concatenate([s[0] for s in shapes]), np.concatenate([s[1] for s in shapes])

if __name__ == '__main__':
    for zone in ('alcantara', 'rocha'):
        spots = json.loads((HERE.parent / zone / 'data/order_spots.json').read_text()); g = H.G.Glb()
        for name, key, shape, rough, metal in (('bollards', 'bollards', bollard(), .72, .25), ('lamps', 'street_lamps', lamp(), .45, .5)):
            T, C = shape; at = np.array(spots[key], float)
            g.mesh(name, T, C, g.material('kit_' + name, rough, metal=metal), smooth=name == 'bollards', at=at)
        assert g.drawn <= 60000, g.drawn      # a small part of the zone's 300 k for street objects
        g.save(HERE / f'quay_{zone}.glb'); print(zone, {k: len(v) for k, v in spots.items()}, 'bollard', len(bollard()[0]), 'lamp', len(lamp()[0]))
