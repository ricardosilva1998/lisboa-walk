# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sizes and places of the four men (parts/arch/FIGURES.md): the men are worked about 8.2 units high, here they get their real metres. Frame of the arch: u east, v north, z from the passage floor."""
import importlib, json, struct, types
SIZE = dict(ww=.531, w=.586, e=.586, ee=.531); PLACE = dict(ww=(-10.08, -5.75, 20.6), w=(-6.92, -8.15, 20.45), e=(6.92, -8.15, 20.45), ee=(10.08, -5.75, 20.6))
FILE = dict(ww='outer', w='vasco', e='marques', ee='outer')      # the file whose function of the same name makes him
AT, TURN, Z, GROUND, ZERO = (26.37, -633.75), -1.0, 0, 0, {}      # the arch in the city, as parts/arch/model.py: degrees, z 0 = floor of the passage; only for part.blend and preview.py, never in men.glb or far.glb
def real(k):
    def f(h):
        v, q = getattr(importlib.import_module(FILE[k]), k)(h / SIZE[k]).mesh(); return types.SimpleNamespace(mesh=lambda: (v * SIZE[k], q))
    return f
man_ww, man_w, man_e, man_ee = map(real, SIZE)
def own_origin(glb):
    """Stops unless every man in this file (bytes, before packing) lies within 5 m of his own origin: the page puts him on the arch (SEATS in parts/arch/far.js); with the city's place in the file as well he floats over the Tagus."""
    n, = struct.unpack('<I', glb[12:16]); J = json.loads(glb[20:20 + n]); men = [o for o in J['nodes'] if 'mesh' in o]
    if len(men) != len(PLACE): raise SystemExit(f'STOPPED: {len(men)} men in the file, not {len(PLACE)}')
    for o in men:
        a = J['accessors'][J['meshes'][o['mesh']]['primitives'][0]['attributes']['POSITION']]; t = o.get('translation', (0, 0, 0)); far = max(abs(v + d) for e in ('min', 'max') for v, d in zip(a[e], t))
        if 'matrix' in o or far > 5: raise SystemExit(f"STOPPED: {o['name']} reaches {far:.1f} m from his origin, at most 5")
