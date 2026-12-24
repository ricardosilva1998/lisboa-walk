# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The palace's own axes: origin main door, u along the front to the north-east, v into the building."""
import numpy as np
D, U, V = np.array([-1215.7, 235.9]), np.array([.7001, .7140]), np.array([-.7140, .7001]); VEST = (-14., 14., -.02, 7.5)      # the open hall behind the arches: u0, u1, v0, v1
world = lambda u, v: tuple(D + U * u + V * v); UV = lambda x, y: ((np.array([x, y]) - D) @ U, (np.array([x, y]) - D) @ V)
