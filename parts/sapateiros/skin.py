# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Dresses the shapes: every face gets its painted sheet, tile and tone after the units are built and before they become objects. build.py --clay leaves this out."""
from base import *
from types import SimpleNamespace as NS
import cinema, rows
H_ = S.HOUSES; A, D0 = cinema.A, cinema.D
# the sheets of paint.py: s from y0 to y1, z from z0 to z1 (same numbers as there)
SHEETS = dict(A0=NS(y0=-3.55, y1=4.45, z0=-.70, z1=5.95), A1=NS(y0=-3.55, y1=4.45, z0=5.9, z1=15.2), CINE=NS(y0=A - 5.12, y1=A + 5.04, z0=-.70, z1=5.05), W2L=NS(y0=H_['W2']['y'][1], y1=H_['W2']['y'][0], z0=-.70, z1=3.45), W2U=NS(y0=H_['W2']['y'][1], y1=H_['W2']['y'][0], z0=3.40, z1=17.1))
SIZE = dict(lime=1.7, stucco=2.6, rooftile=.9, blocks=2.4, vaultp=4., mesh=.30, shutter=2.2, kerb=2.4)
# what a name of the shapes becomes: material, tone (linear), and how much one piece differs from the next
OF = dict(stone=('lime', (0.338, 0.342, 0.353), .07), cream=('stucco', (0.6, 0.57, 0.54), .02), tired=('stucco', (0.465, 0.405, 0.345), .02), ragged=('stucco', (0.45, 0.465, 0.555), .02), tiles=('stucco', (0.352, 0.45, 0.66), .02), plaster=('stucco', (0.42, 0.405, 0.39), .02), clay=('rooftile', (.80, .74, .70), .05), marble=('lime', (.36, .40, .45), .03), kerb=('kerb', (0.504, 0.504, 0.51), .10), slat=('shutter', (.13, .135, .13), 0), awnw=('shutter', (.62, .55, .43), 0), awnr=('shutter', (.26, .035, .03), 0), awn=('shutter', (.013, .031, .023), .1), white=('white', None, 0), dark=('dark', None, 0), pane=('glass_rooms', None, 0), glass=('shoppane', None, 0),
          figure=('figures', None, 0), sett=('sett', (0.161, 0.156, 0.149), 0), pale=('sett', (0.608, 0.577, 0.515), 0), calcada=('calcada', (0.352, 0.308, 0.25), 0), vault=('vaultp', (0.65, 0.65, 0.65), 0), wood=('gloss', (.014, .046, .031), .15), brown=('gloss', (.085, .042, .022), .15), panel=('gloss', (.33, .32, .29), 0))
TONE = dict(E1=(0.675, 0.652, 0.645), E2=(0.645, 0.593, 0.532), E3=(0.503, 0.454, 0.409), E4=(0.600, 0.570, 0.555), W4=(0.675, 0.574, 0.450))      # E: the cream paint of 2018 to 2022 (1025, 1000), a little different per house, E3 oldest; W4 buttery cream
def materials():
    M = clay(); m = lambda n, *a, **k: M.__setitem__(n, kit.mats._material(n, *a, tex=tex.TEX, **k))
    for k in SHEETS: m('facade_' + k, img='facade_' + k, rough=.88, tint=True)
    m('carving', img='carving', rough=.30, tint=True); m('gloss', rough=.80, ior=1.3, tint=True); m('blocks', img='blocks', rough=.78, tint=True); m('vaultp', img='vaultp', rough=.93, tint=True); m('dado', img='dado', rough=.80); m('lime', img='lime', rough=.85, tint=True); m('stucco', img='stucco', rough=.92, tint=True); m('rooftile', img='rooftile', rough=.88, tint=True)
    m('kerb', img='kerb', rough=.72, tint=True); m('sett', img='sett', rough=.62, tint=True); m('polished', img='sett', rough=.40, tint=True); m('calcada', img='calcada', rough=.74, tint=True); m('mesh', img='mesh', rough=.6); m('shutter', img='shutter', rough=.95, ior=1.25, tint=True); m('figures', img='figures', rough=.14); m('words', img='words', rough=.5); m('lettering', img='lettering', rough=.6); m('goods', img='goods', rough=.7)
    m('glass_rooms', img='rooms', rough=.04, ior=1.6); m('matte', rough=.85, tint=True)
    for k, c, r in (('white', (.62, .615, .585), .42), ('green', (.013, .040, .031), .36), ('iron', (.022, .028, .026), .80), ('bars', (.012, .013, .014), .85), ('black', (.012, .012, .013), .55), ('grey', (.34, .335, .32), .55), ('yellow', (.62, .33, .012), .38), ('dark', (.018, .017, .016), .9), ('box', (.075, .076, .078), .5), ('red', (.24, .012, .014), .6), ('blue', (.018, .045, .16), .8), ('gilt', (.36, .235, .10), .42), ('cable', (.022, .022, .022), .6), ('terracotta', (.36, .085, .03), .6), ('lead', (.16, .165, .17), .7)): m(k, c, r)
    m('shoppane', (.02, .025, .025), .12, alpha=.12)      # no 'glass' in its name: the walk turns such a material into a full mirror at a flat angle, and shops became pale
    m('lampglass', (.62, .66, .64), .10, alpha=.30)
    for w in ('stains', 'grime'): s = bpy.data.materials.new(w); M[w] = s; s.use_nodes = True; n, l = s.node_tree.nodes, s.node_tree.links; t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(tex.TEX / (w + '_c.webp'))); p = n['Principled BSDF']; l.new(t.outputs[0], p.inputs['Base Color']); l.new(t.outputs[1], p.inputs['Alpha']); p.inputs['Roughness'].default_value = .9; s.surface_render_method = 'BLENDED'
    return M
def normals(m):
    v = np.array(m.v, float).reshape(-1, 3); N, C, Z = [], [], []
    for f in m.f: p = v[f]; q = np.cross(p[1:-1] - p[0], p[2:] - p[0]).sum(0); L = np.linalg.norm(q); N.append(q / (L or 1)); C.append(p.mean(0)); Z.append(L / 2)
    return v, np.array(N), np.array(C), Z
def dress(U):
    """Renames the materials of all units in place, gives tones and the special picture coordinates."""
    kit.mats.SIZE.update(SIZE)
    for k, (u, _, _) in U.items():
        rnd = random.Random('dress' + k); done = set()
        for name, m in [*u.m.items(), *((n, q) for n, q, _ in u.inst)]:
            if id(m) in done or not m.f: continue
            done.add(id(m)); v, N, C, Z = normals(m); last = None; tint = [tuple(t) for t in m.t]
            for i, mat in enumerate(m.m):
                n, c = N[i], C[i]; new, tone, dif = OF.get(mat, (mat, None, 0)); f = m.f[i]
                if k == 'A' and name == 'wall' and mat in ('field', 'stone'): new, tone = ('blocks', (.55, .53, .50)) if abs(n[0]) < .3 and c[0] < .06 and c[2] < 5.3 and -1.9 < c[1] < 2.75 else ('facade_A0' if c[2] < 5.92 else 'facade_A1', None)
                elif k == 'A' and name == 'passage':
                    if mat == 'cream': new, tone = 'dado', None; m.uv[i] = [((v[a][0] + 9.6) / 9, (v[a][2] - .5) / .65) for a in f]
                    elif mat == 'stone' or abs(n[0]) > .9 and c[2] < 3.6: new, tone = 'blocks', (.50, .48, .455)
                    elif mat == 'vault': new, tone = 'vaultp', None; [tint.__setitem__(a, (lambda g: (g, g * .985, g * .96))(.65 - .20 * abs(math.sin(v[a][0] * .9)) * max(0, (4.2 - v[a][2]) / .8) - .12 * max(0, v[a][2] - 4.9))) for a in f]
                elif k == 'W2' and name == 'wall' and mat in ('ragged', 'stone', 'plaster') and not (abs(n[1]) > .8 and c[0] < -.4 and Z[i] > 3): new, tone = 'facade_W2L' if c[2] < 3.44 else 'facade_W2U', (.75, .75, .75)
                elif (k == 'C' and mat in ('white', 'stone') and name in ('wall', 'wood')) or (k == 'W1' and name == 'wall' and mat == 'tired' and c[2] < 5.05 and c[1] < A + 5.02 and Z[i] < 20): new, tone = 'facade_CINE', (.82, .82, .82)
                elif k == 'C' and mat == 'wood':
                    new, tone, dif = 'carving', (.90, .90, .90), .03
                    if not m.s[i]:      # boards; the carved rods bring their own place in the sheet, and kit boxes of 'wood' a grain of their own
                        q = lambda p, n: (lambda s, h: ((s - cinema.SHEET[0]) / 5.8, (h - cinema.SHEET[2]) / 6.3))(*(lambda s, h: ((s if abs(s) < .6 else -abs(s)) + (p[0] if abs(n[1]) > .8 else 0), h + (p[0] if abs(n[2]) > .8 else 0)))(p[1] - A, p[2] - D0)); m.uv[i] = [q(v[a], n) for a in f]
                elif k == 'C' and mat == 'gilt': [tint.__setitem__(a, (1, 1, 1)) for a in f]
                elif mat == 'cream' and k in TONE: tone = TONE[k]
                elif mat == 'slat' and c[2] > 4: tone = (.33, .29, .235)      # the blinds of the disused floors, faded
                if mat == 'figure': m.uv[i] = [(((v[a][1] - A - (-1.40 if c[1] < A else .965)) / .435 + (c[1] > A)) / 2, (v[a][2] - .80 - D0) / 2.7) for a in f]
                if k == 'G' and mat in ('sett', 'pale') and abs(n[2]) > .5: m.uv[i] = [(v[a][0] / 7.5, v[a][1] / 3.4) for a in f]; new = 'polished' if mat == 'pale' and c[1] > S.SEAM - .1 else new
                if k == 'G' and mat == 'calcada': m.uv[i] = [((v[a][0] + (5.2 if c[0] < 0 else -1.3)) / 3.6, v[a][1] / 7.2) for a in f]
                if mat == 'iron' and (k == 'A' and name == 'bars' or name == 'covers'): new = 'bars'
                if k == 'A' and mat == 'pane' and c[0] < -.7: new = 'dark'
                if mat == 'dark' and name == 'room' and k != 'C' and n[0] > .9 and c[0] < -1.5: new = 'goods'; j = rnd.randrange(4) if k != 'W2' else (0, 2, 1, 3)[int(c[1]) % 4]; lo, hi = v[f].min(0), v[f].max(0); m.uv[i] = [((j % 2 + (v[a][1] - lo[1]) / (hi[1] - lo[1])) / 2, (j // 2 + (v[a][2] - lo[2]) / (hi[2] - lo[2])) / 2) for a in f]
                if mat == 'pane' and i not in m.uv: m.uv[i] = window(getattr(u['glass'], 'win', []), [v[a] for a in f], c, k)
                if tone is not None:
                    if last != (tone, f[0]) and dif: g = 1 + rnd.uniform(-dif, dif); last = (tone, f[0])
                    elif not dif: g = 1.
                    if mat == 'stone' and new == 'lime' and c[2] < .6: g *= .72
                    [tint.__setitem__(a, tuple(min(1., t * g) for t in tone)) for a in f]
                m.m[i] = new
            m.t = tint
    # wheels and drains darken the setts: along the gutters and where cars turn into the bay
    g = U['G'][0]['sett']; g.t = [tuple(c * (.80 if min(abs(x - ground_edge(y, s)) for s in (0, 1)) < .05 else 1.) for c in t) for t, (x, y, _) in zip(g.t, g.v)]
def ground_edge(y, side): return float(np.interp(-y, [-a for a, _ in (S.KERB_W, S.KERB_E)[side]], [b for _, b in (S.KERB_W, S.KERB_E)[side]]))
CELLS = 16; _win = {}
CHOICE = dict(W2=(7, 1, 4, 5, 15, 2, 3, 0, 14, 12, 6, 8, 13, 2, 9, 1, 10, 4, 5, 12, 0, 3, 7, 6), A=(6, 9), W1=(2, 1, 3, 8, 7, 5, 6, 2, 1, 14, 0, 9))      # cells of tex/rooms, window by window; never a pattern
def window(wins, P, c, k):
    """Where a pane lies in the picture of its whole window."""
    for j, (s0, s1, z0, z1) in enumerate(wins):
        if s0 - .02 < c[1] < s1 + .02 and z0 - .02 < c[2] < z1 + .02:
            n = CHOICE[k][j % len(CHOICE[k])] if k in CHOICE else random.Random(f'{k}{j}').randrange(CELLS); return [((n % 4 + np.clip((p[1] - s0) / (s1 - s0), .01, .99)) / 4, (n // 4 + np.clip((p[2] - z0) / (z1 - z0), .01, .99)) / 4) for p in P]
    return [((.05 + .15 * (i in (1, 2))), .05 + .15 * (i > 1)) for i in range(len(P))]
