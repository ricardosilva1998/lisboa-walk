# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights by laser: roof as a function of direction and distance from the edge, ground outside, pitch frame.  uv run -q --with numpy python parts/stadium_kit/cuts.py <place>"""
import json, pathlib, sys
import numpy as np
P = pathlib.Path(__file__).resolve().parents[1]/sys.argv[1]; O = {w['id']: np.array(w['pts']) for w in json.loads((P/'data/osm.json').read_text())['ways']}; L = np.load(P/'data/laser.npz'); x, y = L['x'], L['y']
oval, pitch = O[dict(luz=71229178, alvalade=657418772)[P.name]], O[dict(luz=54756292, alvalade=54756293)[P.name]][:4]
at = lambda k, p: L[k][np.clip(np.round((p[..., 1] - y[0])/2).astype(int), 0, len(y) - 1), np.clip(np.round((p[..., 0] - x[0])/2).astype(int), 0, len(x) - 1)]
c = pitch.mean(0); e = np.diff(np.r_[pitch, pitch[:1]], axis=0); l = np.hypot(*e.T); i = l.argmax(); u = e[i]/l[i]; u = u if u[1] > 0 else -u; v = np.array([u[1], -u[0]]); F = float(np.median(L['ground'][(np.hypot(*(np.stack(np.meshgrid(x, y), -1) - c).transpose(2, 0, 1)) < 25)])); print('pitch middle', c.round(2), 'sides', l.round(1), 'long axis', u.round(4), 'grass', round(F, 2), 'oval middle', oval.mean(0).round(1))
q = (oval - c) @ np.array([u, v]).T; print('oval along', q[:, 0].min().round(1), q[:, 0].max().round(1), 'across', q[:, 1].min().round(1), q[:, 1].max().round(1))
D = np.arange(28, 146, 4); print('dir\\r ' + ' '.join(f'{d:3d}' for d in D))
for a in range(0, 360, 15):          # 0 = along the pitch (up in the plan), 90 = to the right
    w = u*np.cos(np.radians(a)) + v*np.sin(np.radians(a)); p = c + w*D[:, None]; print(f'{a:3d} t ' + ' '.join(f'{z - F:3.0f}' for z in at('top', p)))
    if a % 45 == 0: print('    g ' + ' '.join(f'{z - F:3.0f}' for z in at('ground', p)))
