# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The paving close up: every colour of art.py and chart.py as its own flat shape, cut out of the ones below it, so all lines stay sharp underfoot. No Blender.
uv run -q --with numpy --with scipy --with shapely --with matplotlib python parts/padrao/floor.py      -> cache/floor.npz (corners, UV, tint, material), used by build.py; the self-check compares the areas."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import json, pathlib, sys
import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(1, str(HERE.parent / 'king_jose'))
import art, chart
from art import ARROWS, C, MAP, R, STAR, turn
from ground import HOLE, OUTLINE, level
from paint import noise, ss
from shape import CENTRE, TURN, place
from stand import refine
TILE = dict(beige=2.4, red=2.4, dark=2.4, slate=2.4, marble=1.74, land=1.74, leaf=1.74, asphalt=2.4, plain=2.4, wave=(art.PERIOD, 4 * art.BAND), flat=1.)
MAT = dict(quay='rough', pale='plain', wave='wave', asphalt='asphalt', beige='beige', red='red', dark='dark', marble='marble', land='land', leaf='leaf', shade='leaf', slab='beige', joint='asphalt', white='marble', pink='red')
def own(p): d = np.asarray(p, float) - CENTRE; c, s = np.cos(TURN), np.sin(TURN); return np.column_stack([d[:, 0] * c + d[:, 1] * s, -d[:, 0] * s + d[:, 1] * c])
def poly(p): g = shapely.make_valid(Polygon(p)); return g if g.geom_type in ('Polygon', 'MultiPolygon') else unary_union([q for q in g.geoms if q.area > 0])
def wedge(k, n=16): a = STAR + (k + np.array([-.5, .5])) * 2 * np.pi / n; return Polygon([C, *(C + 60 * np.column_stack([np.sin(a), np.cos(a)]))])
def footprint():
    """Under the monument nobody sees the paving: cut out a little inside its walls."""
    return unary_union([box(-8.8, .2, 8.8, 18.2), Polygon([(-8.6, 1), (8.6, 1), (6.2, -13.0), (0, -15.6), (-6.2, -13.0)])]).union(unary_union([box(x - 2.4, 1.6, x + 2.4, 6.4) for x in (24.3, -24.3)]))

def pieces():
    """[(material, shape, turn of the pattern, colour or None)] that do not overlap, from the top layer down."""
    square = Polygon(own(OUTLINE)).difference(Polygon(own(HOLE))).difference(footprint()); d = json.loads((HERE / 'measure/rose_lines.json').read_text()); layers = []
    for kind, polys in art.layers():
        if kind == 'wave': layers += [('plain', square, 0, None, 'pale'), ('wave', square.intersection(box(-90, -60, 170, 97.6)), 0, None, 'wave')]; continue
        if kind == 'pale': continue
        g = unary_union([poly(p) for p in polys if len(p) > 2]); m = MAT[kind]
        if kind == 'dark' and abs(g.area - np.pi * (.588 * R) ** 2) < 1: m = 'slate'      # under the leaves
        layers.append((m, g, STAR if m in ('marble', 'land') else 0, None, kind))
    to = lambda g: shapely.transform(g, lambda p: turn(p, MAP)); layers += [('flat', to(g), 0, c, 'ink') for c, g in chart.drawings()]
    taken = Polygon(); out = []
    for m, g, a, c, kind in reversed(layers):
        g = shapely.make_valid(g.intersection(square)).buffer(0); left = g.difference(taken) if not taken.is_empty else g
        if left.area > 1e-5: out.append((m, left, a, c, kind))
        taken = shapely.union(taken, g)
        if kind != 'ink': taken = taken.buffer(0)
    return out, square
def triangles(g):
    t = [np.asarray(q.exterior.coords)[:3] for p in shapely.get_parts(g) if p.geom_type == 'Polygon' and p.area > 1e-7 for q in shapely.get_parts(shapely.constrained_delaunay_triangles(p))]
    if not t: return np.zeros((0, 3, 2))
    t = np.array(t); s = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1]); t[s < 0] = t[s < 0][:, ::-1]; return t[np.abs(s) > 1e-9]
def main():
    parts, square = pieces(); D = {}; area = 0; names = {}
    for m, g, a, col, kind in parts:
        area += g.area; work = [(g, a)]
        if kind == 'beige': work = [(g.intersection(wedge(k)), STAR + k * np.pi / 8) for k in range(16)]      # the slabs turn with the rays
        elif kind in ('red', 'dark') and m in ('red', 'dark') and g.area > 20: work = [(g.intersection(wedge(k, 32)), STAR + k * np.pi / 16) for k in range(32)]
        for h, b in work:
            t = triangles(h)
            if not len(t): continue
            t = refine(np.concatenate([t, np.zeros((len(t), 3, 1))], 2), dict(flat=9., wave=6., plain=6., asphalt=6.).get(m, 3.5))[..., :2]; p = t.reshape(-1, 2)
            if m == 'wave': uv = np.column_stack([(p[:, 0] - art.CREST) / TILE['wave'][0], (p[:, 1] - art.FIRST + art.BAND) / TILE['wave'][1]])
            else: q = p - C; c, s = np.cos(b), np.sin(b); uv = np.column_stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c]) / TILE.get(m, 2.4)
            q3 = np.column_stack([p, np.zeros(len(p))]); w = place(q3); z = level(w[:, 0], w[:, 1]); tint = np.ones((len(p), 3)) * (.90 + .05 * np.clip(noise(q3, 6., 3, 2), -1.5, 1.5) + .025 * np.clip(noise(q3, 1.3, 3, 4), -2, 2))[:, None] if col is None else np.tile(np.array(col), (len(p), 1)); tint = tint * dict(leaf=(.95, .95, .90), shade=(.47, .51, .46), slab=(.93, .93, .95), pink=(1., .95, .95)).get(kind, (1, 1, 1))
            D.setdefault(m, []).append((np.column_stack([w[:, :2], z]), uv, np.clip(tint, 0, 1))); names[kind] = names.get(kind, 0) + len(p) // 3
    assert abs(area - square.area) < .5, (area, square.area); z = {}
    for m, x in D.items(): z[m + ':p'], z[m + ':uv'], z[m + ':c'] = (np.concatenate(k).astype('f8' if i == 0 else 'f4') for i, k in enumerate(zip(*x)))
    print({m: len(z[m + ':p']) // 3 for m in D}, 'sum', sum(len(z[m + ':p']) for m in D) // 3, 'area', round(area)); print(names); (HERE / 'cache').mkdir(exist_ok=True); np.savez_compressed(HERE / 'cache/floor.npz', **z)
if __name__ == '__main__': main()
