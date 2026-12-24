# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Height of Chiado's ground at a point, from data/field.json (floor.py). Camões has its own, higher field."""
import json, pathlib
F = json.loads((pathlib.Path(__file__).resolve().parent / 'data/field.json').read_text()); P = F['top']
def on_top(x, y): return sum((a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2 == 1
def H(x, y):
    Z = F['high' if on_top(x, y) else 'z']; u, v = x - F['x0'], y - F['y0']; i, j = int(u), int(v); a, b = u - i, v - j; return (Z[j][i] * (1 - a) + Z[j][i + 1] * a) * (1 - b) + (Z[j + 1][i] * (1 - a) + Z[j + 1][i + 1] * a) * b
