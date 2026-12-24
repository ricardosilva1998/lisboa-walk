# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Seam with the detailed Rua da Prata (app/town.js: its box, y below -101.7, 32.3 m wide; heights: city/main.js, one even slope). The laser ground is 0.30 to 0.42 m
lower there, so ground and doors rise to the street's height over the last 14 m. Used by ground.py (floor) and houses.py (doors). python3 parts/figueira/seam.py checks itself."""
import json, pathlib
Y, X0, X1, WIDE = -101.7, 93.43, 125.73, 14.
SLOPE = json.loads((pathlib.Path(__file__).resolve().parents[2] / 'city/data/rua-augusta.json').read_text())['slope']
def street(y): return min(0., SLOPE * (y + 101.4))      # its pavement; the carriageway lies .12 lower
def meet(x, y, z, road=False):      # z: true height there -> the height we build
    d = (max(X0 - x, 0., x - X1) ** 2 + max(y - Y, 0.) ** 2) ** .5; t = max(0., 1 - d / WIDE); w = t * t * (3 - 2 * t); return z + (street(y) - .12 * road - z) * w
if __name__ == '__main__':
    for got, want in ((meet(108, Y, -.42, True), street(Y) - .12), (meet(97, -103, -.36), street(-103)), (meet(108, Y + 14, -.2), -.2), (meet(79, -103, -.4), -.4)): assert abs(got - want) < 1e-9, (got, want)
    q = [meet(108, Y + k * .5, -.42) for k in range(29)]; assert max(abs(a - b) for a, b in zip(q, q[1:])) < .025, 'steeper than 5 %'; print('seam OK')
