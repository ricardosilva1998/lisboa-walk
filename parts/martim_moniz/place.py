# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where things stand, in metres of layout.json. The square has its own axes: s along it to the north-east, v to its left (north-west), origin in the middle of the half-round
pool's straight side. Levels are read from the laser along s (study.py, cache/prof2.py), good to 2 cm. Outlines: OpenStreetMap."""
import math
import numpy as np
A = math.radians(50.2); U = np.array([math.cos(A), math.sin(A)]); V = np.array([-U[1], U[0]]); O = np.array([285., 94.95])
def world(s, v): return O + np.multiply.outer(np.asarray(s, float), U) + np.multiply.outer(np.asarray(v, float), V)
def local(p): d = np.asarray(p, float) - O; return np.stack([d @ U, d @ V], -1)
STEPS1, STEPS2 = (28.2, 29.5), (122.0, 125.0)      # s of the two flights, three risers each
def floor(s, v=0.):
    """Level of the paved floor along the square."""
    return np.interp(s, [-32, -14, 0, 1.5, 14, 28.2, 29.5, 121.8, 125.0, 170], [3.05, 3.20, 3.50, 3.54, 3.81, 3.96, 4.38, 6.37, 6.84, 6.84])
# metres one picture of tex/ covers
SIZE = dict(oldwall=9., patina=1.5, bronzegold=1.5, bronzesheet=1.5, sheetgrey=1.5, sheetochre=1.5, plate=2.4, slab=6.8, slabf=4.6, asphalt=6., sett=3.2, split=3.0, concrete=4., grating=.5, calcada=7.2, lioz=2.4, grass=3., tile=2.0, louvre=1.0)
# trees of the simple city that this place draws itself, x, y, foot, height, crown radius: the flat stone pines on the hill top of photo 183, and the big tree beside the hotel
PINES = [[729.9, 364.2, 90.6, 10.2, 4.6], [733.0, 370.3, 90.6, 11.8, 5.9], [721.0, 374.0, 88.7, 14.6, 6.5], [728.2, 374.9, 91.5, 12.3, 4.4], [727.0, 378.7, 91.7, 13.4, 3.3], [725.4, 382.0, 91.7, 13.4, 4.1], [733.5, 382.1, 91.0, 9.6, 5.4], [724.3, 386.4, 91.8, 12.7, 3.9], [717.9, 387.4, 88.7, 15.7, 6.0], [724.3, 391.1, 91.7, 12.6, 4.0], [740.1, 393.8, 91.1, 10.1, 3.5], [720.8, 394.8, 91.4, 13.1, 4.5], [728.5, 395.6, 91.7, 12.2, 4.7], [732.9, 397.8, 91.5, 11.9, 4.6], [737.9, 399.9, 91.1, 10.8, 5.9]]
STREET_TREE = (162., 47., 1.2, 13.7, 6.3)
