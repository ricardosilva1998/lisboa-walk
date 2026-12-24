# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the figures stand: frame of the pieces (x east, y north of the column's axis; z from the piece's own zero) to project metres. The avenue's frame is parts/avenida/map.py, the axis of the column marques.md."""
import importlib.util, math, pathlib
import numpy as np
_s = importlib.util.spec_from_file_location('avenue', pathlib.Path(__file__).resolve().parent.parent / 'avenida/map.py'); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
AT = tuple(float(q) for q in np.array(_m.O) - 1.68 * np.array(_m.R) + 1060.35 * np.array(_m.A)); TURN = math.degrees(math.atan2(_m.R[1], _m.R[0]))
ZERO = dict(top=73.34, groups=49.95); Z = ZERO['top']; GROUND = 45.2
MINERVA = (0, 6.9, 48.7)
def at(p): a = math.radians(TURN); return AT[0] + p[0] * math.cos(a) - p[1] * math.sin(a), AT[1] + p[0] * math.sin(a) + p[1] * math.cos(a), p[2]      # point of the monument's frame, z true, to project metres
