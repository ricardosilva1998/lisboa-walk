# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything of this place in plain code, about 20 s:   uv run -q --with numpy --with shapely --with matplotlib --with pillow python parts/santo_antao/build.py
-> outside.glb (roofs, dome, church: near and far), inside.glb (hall, stair, courtyard, passage, yard, foyer), floor.glb (what one walks on), walk.json (walls, posts), views.json. Before: plan.py (place.json)."""
import json, time
import numpy as np
from base import HERE, Frame, Soup, write
import house, light, outside as O
LOOK = dict(sa_gloss=(.28, {}), sa_marble=(.3, {}), sa_vault=(.3, {}), sa_floor=(.42, {}), sa_figure=(.7, {}), sa_tiles=(.3, {}), sa_tiles_high=(.3, {}), sa_fields=(.3, {}), sa_wood=(.6, {}), sa_metal=(.5, {}), sa_dark=(.12, {}), sa_black=(.95, {}), sa_stained=(.3, dict(emissiveFactor=[.62, .62, .62])), sa_colour=(.3, {}), sa_glass=(.15, dict(alphaMode='BLEND', doubleSided=True, alpha=.35)), sa_roof=(.8, {}), sa_lead=(.55, {}), sa_lamp=(.5, dict(emissiveFactor=[1., .62, .28])), sa_pane=(.4, dict(emissiveFactor=[.42, .40, .36])), sa_pane_red=(.4, dict(emissiveFactor=[.34, .035, .02])), sa_pane_amber=(.4, dict(emissiveFactor=[.42, .20, .04])))
def main():
    t = time.time(); s, g = house.inside(); print('triangles before light', s.count(), {m: sum(len(a) for a, _ in l) for m, l in s.t.items()})
    print('inside: triangles, draws, bytes', write(HERE / 'inside.glb', dict(inside=(s, house.F)), light.court, .9, LOOK, ('sa_gloss', 'sa_marble', 'sa_figure')), f'{time.time() - t:.0f} s')
    above, _ = O.house_over(); print('passage, foyer', write(HERE / 'passage.glb', dict(passage=(O.tronco(), O.PA), foyer=(O.foyer(), O.CO)), dict(passage=light.vault, foyer=light.foyer), .9, LOOK, ('sa_vault',)))
    out = O.alentejo(); out.take(g); round_, dark = O.coliseu(), O.shut(); out.take(dark['alentejo']); round_.take(dark['coliseu']); above.take(O.patio())
    every = Soup(); [every.take(q, F.world) for q, F in ((out, house.F), (round_, O.CO), (O.church(), O.CH), (above, O.PA))]      # one mesh a material: fewer draws
    print('outside', write(HERE / 'outside.glb', dict(outside=(every, Frame((0, 0), (1, 0))), shutinside=(dark['shutinside'], house.F), shutpassage=(dark['shutpassage'], O.PA), shutfoyer=(dark['shutfoyer'], O.CO)), None, 9, LOOK, ('sa_lead',)))
    floors = {}; lines, posts = [], []
    def line(F, a, b, free, z0, z1):      # free side on the left from a to b
        if (b[0] - a[0]) * (free[1] - a[1]) - (b[1] - a[1]) * (free[0] - a[0]) < 0: a, b = b, a
        return [round(float(v), 3) for v in (*F.world([*a, 0])[:2], *F.world([*b, 0])[:2], z0, z1)]
    for n, F, (A, W, P) in (('house', house.F, house.walking()), ('tronco', O.PA, O.walking())):
        f = Soup(); [f.faces(f'sa_walk_{k}', [p], (.3, .25, .2), (0, 0, 1)) for k, p in A]; floors[n] = (f, F); lines += [line(F, *w) for w in W]; posts += [[round(float(v), 3) for v in (*F.world([x, y, 0])[:2], r, z0, z1)] for x, y, r, z0, z1 in P]
    f = Soup(); f.faces('sa_walk_asphalt', O.APRON, (.3, .25, .2), (0, 0, 1)); floors['apron'] = (f, Frame((0, 0), (1, 0)))
    print('floor', write(HERE / 'floor.glb', floors)); (HERE / 'walk.json').write_text(json.dumps(dict(walls=lines, posts=posts), separators=(',', ':')) + '\n')
    w = lambda u, v, z: [round(float(q), 2) for q in house.F.world([u, v, z])]; C, D = house.CU, house.CV; e = house.Z0 + 1.62; c = lambda u, v, z: [round(float(q), 2) for q in O.CO.world([u, v, z])]
    V = dict(door=[w(10.9, 1.2, 2.6), w(11.2, 6, 2.9), 20], stair_up=[w(12.3, 3.6, 2.6), w(11.4, 9.5, 5.2), 20], stair_down=[w(11.4, 9.2, 6.0), w(11.2, 2., 2.6), 22], enter=[w(11.45, 9.9, e), w(C + .3, D + 4, 6.3), 18], court=[w(C - 1.2, D - 3.4, e), w(C + 2.5, D + 4, 7.4), 17], up=[w(C - 1.2, D - 2.9, e), w(C + 2., D + 4, 13.2), 17], above=[w(C - 3.6, D - 3.6, 11.), w(C + 1.4, D + 1.6, 4.4), 18], walk=[w(C - 5.6, D + 5.9, e + .45), w(C + 3, D + 5.4, 6.0), 18], left=[w(C + 2.9, D + .6, e), w(C - 4.2, D - .6, 6.6), 18],
        street_door=[[2.6, 237.6, 1.95], [11.5, 241.2, 2.6], 20, 'outside'], street_alentejo=[[-1, 246, 2.0], [14, 232, 8], 18, 'outside'], street_coliseu=[c(20., -5.4, 3.6), c(25., 0, 6.), 18, 'outside'], street_passage=[[-43.5, 401.2, 4.3], [-55, 397.9, 4.9], 22, 'outside'],
        far_passage=[[-27, 338, 4.0], [-50, 399, 6], 50, 'outside'], far_alentejo=[[-12, 298, 3.6], [12, 240, 7], 40, 'outside'], far_coliseu=[[-2, 250, 2.6], [-13, 318, 8], 40, 'outside'],
        roofs=[[-60, 270, 75], [35, 290, 18], 28, 'outside'], alcantara=[[-330, 280, 58], [37, 318, 27], 110, 'outside'], hill=[[150, 345, 78], [38, 285, 18], 35, 'outside'], north=[[-20, 440, 60], [35, 320, 24], 32, 'outside'], church=[[1, 279, 3.4], [15, 266, 11], 18, 'outside'],
        tronco=[[-47.3, 400.1, 4.4], [-58, 397.1, 4.9], 20, 'passage', 'outside'], yard=[[-73, 414, 4.7], [-62, 397, 5.2], 20, 'passage', 'outside'], road=[[-77, 431, 5.1], [-70, 418, 3.6], 24, 'passage', 'outside'], yard2=[[-62.5, 393.5, 4.7], [-72.5, 416, 5.2], 20, 'passage', 'outside'], foyer=[c(25.45, -1.7, 3.7), c(25.0, 3., 4.1), 20, 'passage', 'outside'])
    (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/roofs.json').write_text(json.dumps([{**r, 'colour': 'c07a5e'} for r in O.ROOFS], separators=(',', ':')) + '\n')
    (HERE / 'views.json').write_text(json.dumps(V, separators=(',', ':')) + '\n')
if __name__ == '__main__': main()
