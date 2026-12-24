# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the memorial stands: its frame (BRIEF.md) to project metres."""
import importlib.util, math, pathlib
import numpy as np
_s = importlib.util.spec_from_file_location('avenue', pathlib.Path(__file__).resolve().parent.parent / 'avenida/map.py'); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
AT = np.array(_m.O) + 297.1 * np.array(_m.A) - 17.2 * np.array(_m.R); TURN = math.atan2(_m.R[1], _m.R[0]); ZERO = 16.69      # top of the slab: laser, .15 above the grass in the north, .65 in the south
DOWN = 3.      # the pair of shields is baked this much too low, beside the body on the same sheet
def world(p): p = np.asarray(p, float); c, s = math.cos(TURN), math.sin(TURN); return np.column_stack([AT[0] + c * p[:, 0] - s * p[:, 1], AT[1] + s * p[:, 0] + c * p[:, 1], ZERO + p[:, 2]])
