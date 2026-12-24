# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""parts/cais_do_sodre/base.py for this folder: same shapes, pictures and materials, plus the hall floor and the numbers of place_data.json."""
import importlib.util, pathlib, sys
_here = pathlib.Path(__file__).resolve().parent; _s = importlib.util.spec_from_file_location('cds_base', _here.parent / 'cais_do_sodre/base.py'); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith('__')}); HERE = _here
sys.path[:] = [str(HERE)] + [p for p in sys.path if p != str(HERE)]
import json                                                                                          # noqa: E402
D = json.loads((HERE / 'place_data.json').read_text()); G0 = -6.97; ZF = -6.95      # ground at the doors = height 0 of the study, hall floor
OX, OY = D['frame']['origin']; _w = math.radians(D['frame']['turn_deg']); W, DEEP = 25.05, 32.3
def at(u, v): return (OX + u * math.cos(_w) + v * math.sin(_w), OY + u * math.sin(_w) - v * math.cos(_w))      # u east along the north front, v to the river
def face(m, src, a, b):
    """A front drawn as (o out, y right, h above the ground), from a to b (left and right end seen from outside)."""
    src.v = [(o, y, h + G0) for o, y, h in src.v]; return stand(m, src, a, b)
WHITE, SHADE, GREY = (1.06, 1.05, 1.01), (.93, .925, .89), (.70, .71, .64); PINK = (1.02, .90, .82); BLUE = (.045, .055, .070)      # plaster, plaster in the hollows, streaks, marble plinth, ironwork
