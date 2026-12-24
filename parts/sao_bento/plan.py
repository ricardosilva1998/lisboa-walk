# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan picture shots/01-plan.jpg: outline, houses, streets, borders with heights.   uv run -q --python 3.13 --with shapely --with numpy --with matplotlib python parts/sao_bento/plan.py"""
import sys; sys.path.insert(0, 'tools'); import guard
import json, pathlib, numpy as np, scan
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = pathlib.Path(__file__).resolve().parent; L = lambda f: json.loads((HERE / f).read_text()); M, O, W, H = L('data/map.json'), L('place.json')['outline'], L('data/borders.json'), L('data/footprints.json')
z = np.load(HERE / 'cache/scan.npz'); f, a = plt.subplots(figsize=(18, 19)); t = z['top'] - z['ground']
a.imshow(z['ground'], origin='lower', extent=(scan.X0 - .5, scan.X1 + .5, scan.Y0 - .5, scan.Y1 + .5), cmap='terrain', vmin=-5, vmax=75, alpha=.55)
c = a.contour(np.arange(scan.X0, scan.X1 + 1.), np.arange(scan.Y0, scan.Y1 + 1.), z['ground'], np.arange(4, 56, 2), colors='#7a5a30', linewidths=.5); a.clabel(c, fontsize=7)
for k, v in M['areas'].items():
    T, r = v['tags'], v['rings']
    if r and 'building' in T and 'building:part' not in T:
        mine = k[1:] in H or k == 'r6456903'; a.fill(*zip(*r[0][0]), fc='#d9534f' if k == 'r6456903' else '#f0b46a' if mine else '#cfcfcf', ec='#333', lw=.6)
        if k[1:] in H: p = np.mean(H[k[1:]]['xy'], 0); a.text(*p, f"{H[k[1:]]['roof']:.0f}", fontsize=8, ha='center', va='center')
for v in M['lines'].values():
    T, q = v['tags'], np.array(v['xy']).T
    if T.get('railway') == 'tram': a.plot(*q, c='#1450d0', lw=1.4)
    elif T.get('highway') == 'steps': a.plot(*q, c='#a000a0', lw=4, alpha=.6)
    elif T.get('barrier') == 'kerb': a.plot(*q, c='#444', lw=.6)
    elif T.get('barrier') in ('wall', 'retaining_wall'): a.plot(*q, c='#000', lw=1.4)
for q in M['city-trees']: a.plot(*q[1][0], 'o', c='#2a8a2a', ms=7, mfc='#2a8a2a88')
a.plot(*zip(*O, O[0]), c='#e00000', lw=2.6)
for i, (n, w) in enumerate(W.items(), 1):
    x, y = (np.array(w['from']) + w['to']) / 2; a.plot(*zip(w['from'], w['to']), c='#ffe000', lw=6, solid_capstyle='butt'); a.annotate(f"{i}", (x, y), fontsize=13, weight='bold', ha='center', va='center', bbox=dict(boxstyle='circle', fc='#ffe000', ec='k'))
a.text(.005, .995, '\n'.join(f"{i} {n}: z {min(w['z']):.1f} to {max(w['z']):.1f}, other side: {w['other side']}" for i, (n, w) in enumerate(W.items(), 1)) + '\nred: our outline   blue: tram 28 rails   thin brown: ground, every 2 m (z = height above sea - 10.3)   numbers on houses: roof z', transform=a.transAxes, fontsize=9.5, va='top', bbox=dict(fc='#fffffff0', ec='k'))
for x, y, s in ((-1238, 285, 'Palácio de São Bento\nfoot 18.1, eaves 38 to 40, pediment 48.5'), (-1212, 232, 'big stair'), (-1184, 262, 'forecourt and lawns'), (-1330, 178, 'Jardim das Francesinhas'), (-1196, 368, 'Praça da Constituição de 1976\n(Praça de São Bento)'), (-1207, 412, 'new building 1999'), (-1330, 335, 'palace garden and prime minister\'s house:\nnot walkable, stays simple city')): a.text(x, y, s, fontsize=10, ha='center', weight='bold', bbox=dict(fc='#ffffffb0', ec='none', pad=1.5))
a.set_xlim(-1435, -1100); a.set_ylim(82, 455); a.set_aspect('equal'); a.set_title('Palácio de São Bento, plan (metres, x east, y north in the project\'s axes)'); f.tight_layout(); f.savefig(HERE / 'shots/01-plan.jpg', dpi=75, pil_kwargs={'quality': 85})
