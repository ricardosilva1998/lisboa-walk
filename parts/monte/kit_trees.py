# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our trees and shrubs with the builder of parts/trees_lamps (zone_trees.py), but with leaves of our own: pine needles and small leaves instead of its plane leaves. data/trees.json -> trees.glb here, nodes <kind> and <kind>_far. Called by build.sh.
As a tool for the next viewpoint: python kit_trees.py <place>"""
import importlib.util, json, math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
D = pathlib.Path(__file__).resolve().parents[1] / (sys.argv[1] if len(sys.argv) > 1 else 'monte'); L = D.parent / 'trees_lamps'; sys.path[:0] = [str(L)]; sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location('zone_trees', L / 'zone_trees.py'); Z = importlib.util.module_from_spec(s); s.loader.exec_module(Z); import noshine
R_ = Z.R_; X, Y, W, H = R_.ATLAS['kit_leaves_plane']; h = W // 2; old = R_.atlas
def cell(needles, seed):      # one card, twig from the left edge; neutral colours, the tint comes from the kind
    r = np.random.default_rng(seed); k = 3; im = Image.new('RGBA', (h * k, h * k), (122, 122, 108, 0)); d = ImageDraw.Draw(im); n = h * k; twigs = [((0, n * .5), (n * .86, n * (.5 + r.uniform(-.06, .06))))]
    for t in np.linspace(.08, .92, 22): a, b = twigs[0]; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; e = 1 if len(twigs) % 2 else -1; q = r.uniform(.6, 1.3); l = n * r.uniform(.24, .5) * (1.05 - .5 * abs(t - .4) * 2); twigs.append(((x, y), (x + l * math.cos(q), y + e * l * math.sin(q))))
    for a, b in twigs: d.line([a, b], fill=(96, 84, 70, 255), width=5)
    spots = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.atan2(b[1] - a[1], b[0] - a[0])) for i, (a, b) in enumerate(twigs) for t in np.linspace(.25 if i else .1, 1, (7 if needles else 11) if i else 12)]; r.shuffle(spots)
    for x, y, w in spots:
        tone = r.uniform(.62, 1.25)
        for _ in range(20 if needles else 9):
            q = w + r.normal(0, .62 if needles else 1.); l = n * (r.uniform(.05, .085) if needles else r.uniform(.034, .058)); g = tone * r.uniform(.88, 1.12); c = tuple(int(min(255, v * g)) for v in (150, 152, 138)) + (255,); ex, ey = x + l * math.cos(q), y + l * math.sin(q)
            if needles: d.line([(x, y), (ex, ey)], fill=c, width=5)
            else: u, v = -math.sin(q) * l * .24, math.cos(q) * l * .24; mx, my = (x + ex) / 2, (y + ey) / 2; d.polygon([(x, y), (mx + u, my + v), (ex, ey), (mx - u, my - v)], fill=c)
    m = 4 * k; frame = Image.new('L', (n, n), 0); ImageDraw.Draw(frame).rectangle([0, m, n - m, n - m], fill=255); im.putalpha(Image.composite(im.split()[3], Image.new('L', (n, n), 0), frame)); return im.resize((h, h), Image.LANCZOS)
def atlas():      # rows of the leaf square: needles above, small leaves below
    old(); im = Image.open(L / 'cache/river_atlas.webp').convert('RGBA')
    for i in range(4): im.paste(cell(i < 2, 40 + i), (X + i % 2 * h, Y + i // 2 * h))
    (D / 'cache').mkdir(exist_ok=True); im.save(D / 'cache/river_atlas.webp', quality=82, exact=True)
R_.atlas = atlas; Z.HERE = D
Z.KINDS.update(pine=(*Z.KINDS['pine'][:5], (.19, .265, .10)), zbush=(150, (1.5, 2.3), 4.6, -.6, .5, (.17, .225, .085)))      # pine: ours stand alone against the sky and came out black; zbush: shrub 3 to 4 m, foot 0.7 m in the ground
grown = Z.grown
def ours(kind, far):
    t = grown(kind, far); leaf = t.m['kit_leaves_plane']; low = 0. if kind in ('pine', 'cypress') else .5
    t.m['kit_leaves_plane'] = [(T, row(UV, low), C * ((2.6, 2.3, 2.3) if kind == 'cypress' else 1), N) for T, UV, C, N in leaf]
    if kind == 'pine': t.m['kit_bark_palm'] = [(T, UV, C * (1.35, 1.35, 1.35), N) for T, UV, C, N in t.m.pop('kit_bark_plane')]      # cracked bark, not the plane's patches
    if kind == 'celtis': t.m['kit_bark_palm'] = [(T, UV, C * (1.1, 1.12, 1.15), N) for T, UV, C, N in t.m.pop('kit_bark_plane')]      # nettle tree: smooth grey, no patches
    return t
def row(UV, low): UV = np.array(UV, float); v = UV[..., 1]; shift = np.floor(v.reshape(len(v), -1).mean(1) * 2) / 2; UV[..., 1] = v - shift.reshape(-1, *[1] * (v.ndim - 1)) + low; return UV      # each card keeps its place inside the row, the row says which leaf
Z.grown = ours
Z.KINDS.update(olive=(*Z.KINDS['olive'][:5], (.31, .36, .23)))
Z.listed = lambda zone: [(x, y, z, h, k) for k, rows in json.loads((D / 'data/trees.json').read_text()).items() for x, y, z, _, _, h in rows]
Glb = Z.H.G.Glb; save = Glb.save
def keep(self, path): self.J['materials'][0]['extras']['leaf_light'] = [.72, .55, .64, .34]; save(self, D / 'trees.glb')
Glb.save = keep      # into our folder, never into theirs
Z.build(D.name, {}); print(noshine.patch(D / 'trees.glb'))
