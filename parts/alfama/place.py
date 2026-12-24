# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where things stand, in layout.json metres (x east, y to the theatre, z = sea level - 10.3). Everything in this folder reads positions from here."""
import math
# Sé: church frame u = along the nave to the east, v = north. Origin = middle of nothing in particular, the west face of the towers is u -0.40, the porch wall u 0.98, middle of the front v 2.17
SE, SE_TURN = (365.6, -587.0), math.radians(-12.41)
def world(u, v, c=SE, a=SE_TURN): return c[0] + u*math.cos(a) - v*math.sin(a), c[1] + u*math.sin(a) + v*math.cos(a)
def local(x, y, c=SE, a=SE_TURN): x, y = x - c[0], y - c[1]; return x*math.cos(a) + y*math.sin(a), -x*math.sin(a) + y*math.cos(a)
GATE = (479.0, -346.0)                    # castle gate, border with parts/castle
