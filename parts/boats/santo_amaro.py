# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The berths of parts/docas (Doca de Santo Amaro) as a list for addBoats: data/santo_amaro.json. Only reads their build.py. The tour boats (cruiser, 17 m) stay theirs.
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/boats/santo_amaro.py"""
import json, math, pathlib, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'docas'))
from unittest.mock import MagicMock; sys.modules.update({m: MagicMock() for m in ('bpy', 'mathutils', 'mathutils.geometry')})      # the places need no Blender
import build as B
_, lines = B.pontoons(); line = B.quay_line()[0]; found, _ = B.berths(lines, B.offset(line, np.full(len(line), -1.2))); mid = [(a + b)/2 for a, b, _ in lines]; out = []
def jetty(p, d):      # is a pontoon at p, looking along d? its distance
    best = 9e9
    for a, b, w in lines: t = np.clip((p - a) @ (b - a)/((b - a) @ (b - a)), 0, 1); q = a + t*(b - a) - p; best = min(best, np.hypot(*q) - w/2)
    return best
for kind, q, turn, _ in found:
    if kind == 'cruiser': continue
    l, b = B.SIZE[kind]; bow = np.array((-math.sin(turn), math.cos(turn))); ends = [jetty(q + bow*l/2, bow), jetty(q - bow*l/2, -bow)]; end = 1 if ends[0] < ends[1] else -1; gap = min(ends); assert gap < 2.6, (kind, q, ends)
    more = max(0, gap - .35); q = q + bow*end*more/2; out.append([round(float(q[0]), 2), round(float(q[1]), 2), -10., round(turn, 3), round(l + more, 2), round(b + .1, 2), 'dock', end])      # up to 35 cm before the pontoon
(HERE/'data/santo_amaro.json').write_text(json.dumps(out)); print(len(out), 'berths of', len(found), 'boats; ends', {e: sum(o[7] == e for o in out) for e in (1, -1)}, 'middle', np.mean([o[:2] for o in out], 0).round())
