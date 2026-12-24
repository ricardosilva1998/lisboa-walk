# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Place and measured sizes of the Padrão dos Descobrimentos, shared by the far and the near version. Sources and errors in NOTES.md.
Own frame: u east, v north along the axis (the prow points to -v, to the river), z of the project (sea level + 10.3 m below). East and west halves mirror each other."""
import math
import numpy as np
CENTRE = (-6172.5, -340.5)                        # middle of the tower in project metres
TURN = math.radians(-4.2)                         # own frame to project frame, about z
GROUND, WALL, TERRACE, SILL = -6.35, -3.5, -4.3, -3.8      # pavement at the foot, top of the platform wall, its floor, door sill
TOWER = dict(u=1.15, v=(-9.54, 9.54), top=41.5, course=.782)
PLATFORM = dict(u=8.95, v=(0., 18.35))
BLOCKS = (1.12, 2.5)                              # the two inscription blocks beside the stairs, |u|
BOW = dict(top=(1.75, -23.0, 7.16), ridge=(0, -23.7, 5.86), foot=(6.4, -13.4, -6.6), keel=(0, -16.0, -7.4), heel=(8.8, 0., -3.08))     # corners of the prow; the ramp meets the platform at RAMP_END, 0.95 m inside it (edge read off photos 33 and 1 at 21 points, 22 December 23:35; before it ended 0.4 m too low and the feet of all figures seemed to float)
RAMP_END = .95
UPPER, LOWER = ((-4.37, .80), (28.71, 34.08)), ((-.16, 5.03), (26.96, 32.22))      # shields: v from, to; z from, to
# half width of each sail by height
_W = {1: ([-6.4, -3.4, .5, 3.5, 5.8, 9, 13.2, 17.5, 21, 24.46], [6.4, 5.93, 5.43, 5.07, 4.86, 4.64, 4.37, 4.09, 3.68, 3.50]),
      2: ([-3.5, 10, 15, 18.3, 22.5, 26.4], [4.0, 3.45, 3.25, 3.07, 2.85, 2.70]), 3: ([-3.5, 5, 15, 21, 23.5, 26, 28.24], [2.1, 1.95, 1.85, 1.80, 1.70, 1.60, 1.55])}
half = lambda sail, z: np.interp(z, *_W[sail])
# upper and southern edge of each sail, (v, z), from its cut northern end down to the prow; then the hollow on the north side of sail 1
EDGE = {1: [(9.54, 24.46), (6.65, 24.46), (3.7, 24.27), (2.17, 23.84), (.86, 22.95), (-.44, 22.1), (-1.75, 21.17), (-2.75, 20.37), (-3.85, 19.19), (-4.76, 17.34), (-5.27, 15.67), (-5.68, 13.71), (-5.94, 11.45), (-5.97, 9.09), (-5.97, -3.5)],
        2: [(3.3, 26.45), (1.35, 26.42), (-.27, 26.28), (-1.69, 25.99), (-2.93, 25.3), (-4.13, 24.67), (-5.44, 23.75), (-6.76, 22.54), (-7.67, 21.35), (-8.58, 19.78), (-9.3, 18.31), (-9.81, 16.73), (-10.13, 15.16), (-10.3, 13.19), (-10.3, 0)],
        3: [(-.81, 28.24), (-2.7, 28.2), (-4.3, 28.0), (-5.94, 27.59), (-7.36, 27.04), (-8.58, 26.5), (-9.59, 26.02), (-10.8, 25.08), (-11.92, 23.74), (-12.84, 22.32), (-13.57, 20.85), (-14.05, 19.09), (-14.33, 17.13), (-14.45, 15.35), (-14.5, 2)]}
HOLLOW = [(9.54, 20.96), (8.23, 20.8), (7.33, 20.31), (6.53, 19.62), (5.83, 18.74), (5.44, 17.48), (5.29, 16.11), (5.39, 14.54), (5.7, 13.17), (6.15, 11.6), (6.76, 10.22), (7.4, 9.03), (8.1, 7.55), (8.98, 5.77), (10.1, 3.48), (11.51, .48), (13.26, -3.41), (13.66, -4.3)]
def deck(v): return np.interp(v, [BOW['top'][1], RAMP_END], [BOW['top'][2], WALL])        # top of the ramp the figures climb
def place(p):
    p = np.asarray(p, float); c, s = math.cos(TURN), math.sin(TURN); return np.stack([CENTRE[0] + p[..., 0] * c - p[..., 1] * s, CENTRE[1] + p[..., 0] * s + p[..., 1] * c, p[..., 2]], -1)
