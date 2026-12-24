# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The frame of the station's front (parts/cais_do_sodre/station.py): o metres out of it, y along it."""
import math
A, B = (-660.9, -705.9), (-674.1, -678.5); HALF = math.dist(A, B) / 2; D = ((B[0] - A[0]) / HALF / 2, (B[1] - A[1]) / HALF / 2)
def world(o, y): y += HALF; return (A[0] + D[0] * y + D[1] * o, A[1] + D[1] * y - D[0] * o)
