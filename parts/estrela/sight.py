# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where can the dome be seen from? One laser line from each lookout (eye 1.7 m over the ground there; the first 120 m are skipped: trees and houses beside the lookout, one steps past them) to the dome.
Prints distance, how many metres of the church below the lantern's top are free, and how high it looks on a 1080-line screen (45 degrees)."""
import json, math, sys
sys.path.insert(0, 'tools')
from height import height
TOP, X, Y = 116.9, -1777.0, 495.0
SPOTS = json.load(open('parts/estrela/cache/spots.json'))          # name -> [x, y, eye height or null]
lines = {}; pts = []
for name, (x, y, eye) in SPOTS.items():
    d = math.hypot(X - x, Y - y); n = int((d - 45) / 6)
    i = len(pts); pts += [(x, y)] + [(x + (X - x) * s / d, y + (Y - y) * s / d) for s in [12 + 6 * k for k in range(n - 2)]]
    lines[name] = (d, i, n - 2, eye)
ground, z = height(*zip(*pts))
assert len(z) == len(pts)
for name, (d, i, n, eye) in lines.items():
    eye = eye or ground[i] + 1.7
    low = max((eye + (z[i + 1 + k] - eye) * d / (12 + 6 * k), 12 + 6 * k) for k in range(18, n) if z[i + 1 + k] == z[i + 1 + k])
    print(f'{name:24} {d:5.0f} m  eye {eye:5.1f}  free above {low[0]:6.1f} (stopped at {low[1]} m) -> {max(0, TOP - low[0]):5.1f} m free = {max(0, TOP - low[0]) / d * 1080 / math.radians(45):4.0f} px; church 53 m = {53 / d * 1080 / math.radians(45):4.0f} px')
