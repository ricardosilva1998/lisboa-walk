# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the tower stands. Own frame: u along the river front (east), v towards the land (north), z = project height (sea level above datum - 10.3).
Origin: middle of the tower. world(u, v) -> project x, y; local(x, y) back."""
import math
OX, OY, TURN = -7079.82, -264.03, math.radians(-27.6)
C, S = math.cos(TURN), math.sin(TURN)
def world(u, v): return OX + u*C - v*S, OY + u*S + v*C
def local(x, y): return (x - OX)*C + (y - OY)*S, -(x - OX)*S + (y - OY)*C
