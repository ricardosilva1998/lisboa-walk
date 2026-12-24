# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The coach museum's own directions and its 14 pillars."""
import numpy as np
def pavilion(u, v):
    """coach museum: u along the long side from the west end (0 to 126), v from the south side (0 to 48) -> x, y"""
    o, e, n = np.array([-5510.8, -232.6]), np.array([124.4, -19.3])/125.9, np.array([19.3, 124.4])/125.9; return tuple(o + u*e + v*n)
PILLARS = [pavilion(u, v) for v in (1, 47) for u in (21, 63, 105)] + [pavilion(u, v) for v in (18, 30) for u in (1, 42, 84, 125)]      # AFAconsult: front beams on three supports (21 + 42 + 42 + 21 m), inner beams 18 m further in on four (3 x 42 m); 1.80 m thick, 4.5 m high; the 1 m inset is ours
assert len(PILLARS) == 14
