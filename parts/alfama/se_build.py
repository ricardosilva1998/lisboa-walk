# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Sé, Lisbon's cathedral: shapes from se.py, pictures from se_paint.py.
python3 tools/slot.py blender -b --factory-startup -P parts/alfama/se_build.py               near version: se.blend, se.new.glb (se_pack.py turns it into se.glb, when no picture run is loading that)
python3 tools/slot.py blender -b --factory-startup -P parts/alfama/se_build.py -- --far       far version: se_far.blend, se_far.glb (same calls, coarse)"""
import math, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import se, se_paint, place
from se import FAR, L, Part
import mesh as K, mats
NAME = 'se_far' if FAR else 'se'; TEX = HERE / 'tex'; R = np.random.default_rng(1755)
PLACE = Matrix.Translation((*place.SE, 0)) @ Matrix.Rotation(place.SE_TURN, 4, 'Z')
SIZE = dict(dressed=2.4, cap=2.4, floor=2.4, wall=12.8, white=6., lime=6., stucco=6., tile=3.44, door=2., reddoor=2.)
lin = lambda h: np.array([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))])
SHEET_TONE, DRESSED_TONE = lin('e6dfd0'), lin('e6dfd2')                                                       # mean colour of the pictures the tints multiply
BASE = {k: lin(v) for k, v in dict(S='caae74', Stop='bfa267', N='cbab6f', Nmid='bd9360', Ntop='b89a67', SN='a08564', P='c1a975', arch='b39a6b', vault='857662', foot='caac74', K='c4baaa', A='b5a486', C='a2937c', Z='c9b593', X='bba581', top='aa9f88', step='c6b698', north='aa9d87', crust='7d796c', side='b7a688', damp='70745f', grey='968a76', pale='dfd0b2').items()}      # what most stones of a place look like (hues measured in photos 974 and 1522)
ODD = np.array([lin(v) for v in ('dccba6', 'c9a468', 'b48450', 'ab997a', 'd9c49c', '927956')])                 # single stones: near white, yellow, orange, grey, pale, brown
DRESS = dict(dressed='c3b189', cap='9d9481', floor='a89c86', white='e8e6e0', lime='cfcabd', joint='6b6050', wall='ffffff')
PLAIN = dict(glass='1d191e', net='16171a', dark='0d0c0b', door='2f2620', reddoor='4a1d18', bronze='46584c', verdigris='7fa394', yoke='6a3436', iron='1c1b1b', clock='c6b594', pane='2a3036', stucco='b0a793', white='e4e2dc', lime='bdb8ab', cap='9d9481', floor='948a78', dressed='c9b48d', tile='8a5a44')
_T = np.random.default_rng(8).uniform(-1, 1, 4096)
def noise(p, f, seed=0):
    """Smooth 3D noise, about -1..1."""
    q = np.asarray(p, float) * f + 100 + seed * 17.3; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _T[((i[..., 0] + a) * 73 + (i[..., 1] + b) * 911 + (i[..., 2] + c) * 2711 + seed * 131) % 4096] * np.where(a, t[..., 0], 1 - t[..., 0]) * np.where(b, t[..., 1], 1 - t[..., 1]) * np.where(c, t[..., 2], 1 - t[..., 2])
    return r * 1.5
def soft(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ground(p): return np.where(p[:, 1] > 14, np.interp(p[:, 0], [0, 6, 14, 30, 54, 78, 90, 102, 122], [15.6, 16.5, 17.4, 19.1, 21.6, 23.5, 23.6, 22.5, 18.]), np.where(p[:, 0] < 9, np.interp(p[:, 1], [-12, -9.5, -8.5], [13.8, 14.9, 15.12]), 13.4))
def dirt(p, n):
    """Slow changes of tone for a point p with normal n: clouds, damp foot, water marks under ledges, dark north."""
    a, b, c = noise(p, .13), noise(p, .42, 1), noise(p * (1, 1, .22), 1.7, 2); k = 1 + .09 * a + .07 * b + .05 * c; h = p[:, 2] - ground(p); k *= 1 - .22 * np.exp(-np.clip(h, 0, 9) / .45) * (1 + .5 * b)
    north = np.clip(n[:, 1], 0, 1) * (p[:, 1] > 8); k *= 1 - north * .20 * soft(-.4, 1., a + .6 * c); front = (p[:, 0] < 3) & (n[:, 0] < -.3)
    for z0, ln in ((49.1, 1.6), (36.4, 1.0), (26.1, 1.3), (33.1, .8)): d = z0 - p[:, 2]; k *= 1 - .26 * (d > 0) * np.exp(-np.clip(d, 0, 9) / ln) * soft(-.5, 1.1, c + .6 * b)
    high = soft(35, 38, p[:, 2]) * (p[:, 0] < 12); k *= 1 - high * .20 * soft(-.3, .9, .7 * a + .8 * b + .5 * c); top = soft(46.5, 49.2, p[:, 2]); k *= 1 - .10 * top * soft(-.2, 1, c); k *= np.where((p[:, 0] > 1.5) & (p[:, 0] < 9.6) & (np.abs(p[:, 1] - se.CV) < 3.9) & (p[:, 2] < 25.5) & (p[:, 2] > 15.3), 1 - .42 * soft(1.5, 7, p[:, 0]) * soft(15.5, 23, p[:, 2]) - .10, 1)
    return np.clip(k, .25, 1.15), a, b, c
INNER = np.array([(2.72, 14.94), (6.97, 14.94), (9.85, 16.44), (8.47, 16.44), (15.34, 21.3), (14.72, 21.3), (18.13, 21.3), (19.72, 21.1), (22.97, 21.1), (24.09, 21.66), (25.97, 21.54), (30.59, 21.6), (31.84, 21.66), (35.34, 21.66), (36.21, 21.66), (39.85, 21.66), (40.59, 22.03), (43.72, 21.65), (50.09, 21.65), (51.97, 21.53), (57.84, 22.1), (62.46, 23.34)])      # corners on the street where the wall stays wet
def fields(c, p, n, zone, own=0, pc=None):
    """Weather that takes no notice of the joints, for a point p of a stone of colour c: pale washed and grey fields of 1.5 to 5 m with ragged edges, grey runs below ledges, damp growth at the foot of the north side. own: a number of each stone, it lets the edges follow a joint here and there."""
    f = noise(p, .30, 21) + .60 * noise(p, .8, 22) + .45 * noise(p, 2.1, 23) + .22 * own; g = noise(p, .27, 26) + .60 * noise(p, .75, 27) + .45 * noise(p, 2.3, 28) - .22 * own; run = noise(p * (1, 1, .14), 1.4, 24) + .6 * noise(p * (1, 1, .3), 3.3, 25)
    u, v, z = p.T; lum = c @ (.2126, .7152, .0722); hue = lambda k: BASE[k] / (BASE[k] @ (.2126, .7152, .0722)); mix = lambda c, b, w: c + w[:, None] * (b - c); under = lambda z0, l: (z < z0 + .05) * np.exp(-np.clip(z0 - z, 0, 99) / l); at = lambda a, b, w=.5: soft(a - w, a + w, z) * (1 - soft(b - w, b + w, z))
    N, S = zone == 'N', np.isin(zone, ['S', 'SN']); T = N | S | (zone == 'foot') | (zone == 'P'); north = (n[:, 1] > .4) & (v > 8); street = np.isin(zone, ['N', 'A', 'K', 'C', 'foot', 'X']) & (v > 14.3) & (u > .4)
    pale = np.where(T, .06, -.1) + .75 * N * ~north * at(36.4, 38.4, .15) + .40 * S * np.exp(-((v + 6.36) ** 2 + (z - 37.) ** 2) / 9) + .25 * T * at(14, 21, 1.5) - .30 * (N & (z < 36.4) & (z > 24)) + .35 * N * under(28.3, 1.2) * (np.abs(v - 10.5) < 2) + .3 * (zone == 'K')
    grey = np.where(T, -.17, .02) + .40 * N * (z > 38.4) + .30 * S * soft(40, 45, z) + .55 * N * under(49.1, 1.0) + .35 * S * under(49.1, .8) + .35 * N * soft(1.7, 2.6, np.abs(v - 10.6)) * at(36.4, 44) + np.clip(run + .55, 0, 2) * (.95 * N * under(36.35, 1.6) + .55 * N * under(38.4, .5) + .75 * S * under(35.4, 1.5) * (np.abs(v + 6.36) < 1.5) + .5 * S * under(39.2, .6) + .7 * S * under(33.1, 1.2) * (v < -9) + .45 * T * under(18.1, .7)) + .25 * T * under(16.0, .6)
    wp = .62 * soft(.22, .80, f + pale); wg = .74 * soft(.34, .86, g + grey) * (1 - .6 * (wp > .3)); c = mix(c, hue('pale') * (lum * 1.20)[:, None], wp); c = mix(c, hue('grey') * (lum * np.where(T, .63, .74))[:, None], wg)
    h = z - ground(p); wet = np.exp(-np.hypot(u[:, None] - INNER[:, 0], v[:, None] - INNER[:, 1]).min(1) / .6); top = .75 + .9 * noise(p * (1, 1, 0), .45, 31) + .5 * noise(p * (1, 1, .2), 1.7, 32) + .9 * wet; w = .86 * street * soft(.28, -.30, h - np.clip(top, .4, 1.6) + .15) * np.where(north, 1, .8) * np.where(zone == 'K', .65, 1)
    c = mix(c, hue('damp') * (lum * .30)[:, None], w)
    # black crust of the shaded side, one field over all stones, never darker than about 60 % of the clean stone, only on the street side of the north tower down to a third in its core (photo 1522): between the piers of the north tower nearly closed, a lighter patch at the twin window, streaks from the ledges elsewhere
    q = .75 * noise(p * (1, 1, .45), .42, 33) + .40 * noise(p * (1, 1, .6), 1.1, 34) + .28 * run + .05 * own; low = north & (N | (zone == 'foot')) & (z < 36.4); win = np.hypot((u - 5.1) / 1.6, (z - 29.) / 2.2)
    def face(q, u, z, win): return np.where(low & (np.abs(v - 14.94) < .3) & (u > 2.5), soft(-.75, .25, q - 1.0 * soft(1.4, .7, win) + .35 * soft(28, 24, z) + .35 * soft(32.5, 35.5, z) + .32), np.where(low & (u > .9) & (u < 3), soft(-.1, .7, q + .8 * (u - 1.65) + .55 * soft(31, 23, z) - .5 * soft(32, 35, z)), np.where(low & (u > 6.9), soft(-.1, .85, q - .30 + .95 * soft(31.5, 34.5, z)), 0)))
    k = face(q, u, z, win)
    if pc is not None:      # the same field read at the middle of each stone: the crust ends at joints and follows the courses (photo 1522), a few renewed stones stay clean; a fifth of the soft field stays so that no stone is flat
        uc, _, zc = pc.T; qc = .75 * noise(pc * (1, 1, .45), .42, 33) + .40 * noise(pc * (1, 1, .6), 1.1, 34) + .28 * (noise(pc * (1, 1, .14), 1.4, 24) + .6 * noise(pc * (1, 1, .3), 3.3, 25)) + .13 * own
        k = .2 * k + .8 * soft(.22, .72, face(qc, uc, zc, np.hypot((uc - 5.1) / 1.6, (zc - 29.) / 2.2))) * np.where(own > 1.9, .12, 1)
    k = np.maximum(k, .75 * soft(-.5, .5, q) * np.where(n[:, 0] > 0, 1, .5) * (N & (np.abs(n[:, 0]) > .5) & (v > 14.9) & (v < 16.5) & (u > 2.5) & (u < 9) & (z < 36.4))); k = np.maximum(k, .50 * soft(.25, 1.1, q) * north * np.isin(zone, ['A', 'C', 'X']))
    hid = (n[:, 0] > .5) & (v > 14.8) & (u > 2.5) & (u < 3) & (z < 36.4) & (N | (zone == 'foot')); k = np.where(hid, 1, k)      # east side of the pier, seen from nowhere on the street but through its broken corner, as a bright line
    drip = soft(.0, 1.3, run + .25) * street * np.select([zone == 'A', zone == 'K', zone == 'C', N], [np.maximum(under(33.3, 1.7) * (v > 21.5), under(25.4, .8)), np.maximum(under(29.4, 1.3), under(21., .7)), under(28.4, 1.9), np.maximum(under(49.1, .9), .8 * under(36.3, 1.8))], 0); k = np.maximum(k, .8 * np.clip(drip * 1.3, 0, 1))
    tower = low & (v > 14.8) | hid; core = tower * soft(.45, .95, k); thin = np.where(tower, np.clip(1 + .34 * own + .55 * noise(p * (1, 1, .4), .55, 35) + .35 * noise(p * (1, 1, .12), 1.6, 36), .55, 2.6), 1)      # on photo 1522 the crust is thick on one stone and thin on the next, with paler runs down through it: one tone read as black paint
    return mix(c, hue('crust') * (lum * (.31 - .21 * core) * thin)[:, None], (.96 - .22 * np.clip(thin - 1.2, 0, 1)) * k * np.where(tower, 1, 1 - .6 * w))
def stone_tones(stones):
    """One colour for each stone: that of its place, a little lighter, darker or warmer, now and then a quite different one."""
    p = np.array([q[:3] for q in stones], float); n = np.array([q[3:6] for q in stones], float); zone = np.array([q[6] for q in stones]); k = len(p); z = p[:, 2]; c = np.array([BASE.get(q, BASE['A']) for q in zone]); g, e, big = noise(p, .23, 5), noise(p, .6, 6), noise(p * (1, 1, .55), .16, 7); mix = lambda c, b, w: c + np.clip(w, 0, 1)[:, None] * (BASE[b] - c)
    r = R.random((k, 4)); N, S = zone == 'N', zone == 'S'; edge = .7 * R.normal(0, 1, k)                       # borders between places run stone by stone
    c = mix(c, 'Nmid', N * np.where(n[:, 0] > .4, .35, 1.) * soft(23.5, 25.5, z + 2.2 * g + edge) * (z < 36.45) * (1 - .8 * (soft(.15, .4, g + .25 * e) * (z < 32)))); c = mix(c, 'Ntop', N * (z >= 36.45) * 1.); c = mix(c, 'Stop', S * soft(32, 35, z + edge)); c = mix(c, 'Nmid', (S & (z > 33)) * .45 * soft(.1, .5, g) + S * .30 * soft(.35, .6, g)); c = mix(c, 'top', np.isin(zone, ['N', 'S', 'SN']) * soft(47.3, 48.4, z + .5 * edge) * .55)
    c = mix(c, 'north', .75 * ((N | (zone == 'foot')) & (np.abs(n[:, 0]) > .4) & (p[:, 1] > 14.6) & (p[:, 0] > .5)))                      # sides of the piers on the street
    c = mix(c, 'side', (N | S | (zone == 'foot') | (zone == 'P')) * ((p[:, 0] < 3) | S & (n[:, 1] < 0)) * (np.abs(n[:, 1]) > .5) * (p[:, 1] < 13.5) * np.where(n[:, 1] > 0, .95, .55))      # sides of the piers of the front: only the sky lights them, yellow stone turns ochre there
    shade = np.where(n[:, 1] > .4, 1., 0) * np.isin(zone, ['N', 'A', 'K', 'X', 'C', 'foot']) * (p[:, 1] > 7); c = mix(c, 'north', shade * np.where(zone == 'K', .25, np.where(N, .9, .7)))
    odd = (r[:, 2] < np.select([zone == 'P', zone == 'vault', N | S, zone == 'step'], [.05, .20, .13, .06], .11)); pick = ODD[R.choice(6, k, p=(.18, .24, .18, .07, .25, .08))]; c = np.where(odd[:, None], c + ((.30 + .45 * r[:, 3]) * np.where(shade > 0, .45, .8))[:, None] * (pick * np.where(zone == 'vault', .5, 1.)[:, None] - c), c)
    return c * (1 + R.normal(0, 1, (k, 1)) * np.where(shade > 0, .04, np.where(z > 36, .092, .072))[:, None]) * (1 + R.normal(0, 1, (k, 1)) * np.array([[.015, 0, -.055]]))
def materials():
    M = {}; m = lambda n, **k: M.setdefault(n, mats._material('se_' + n, tex=TEX, **k))
    if FAR:
        r = m('wall', img='se_wall', rough=.92, tint=True); nt = r.node_tree; [nt.links.remove(l) for l in list(nt.nodes['Principled BSDF'].inputs['Normal'].links)]; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type == 'NORMAL_MAP' or n.type == 'TEX_IMAGE' and n.image.name.startswith('se_wall_n')]; [n.image.scale(512, 512) for n in nt.nodes if n.type == 'TEX_IMAGE']; m('plain', rough=.8, tint=True); return M
    for n, img, r in (('stone', 'blocks', .92), ('dressed', 'dressed', .88), ('cap', 'dressed', .95), ('floor', 'dressed', .8), ('wall', 'wall', .93), ('white', 'stucco', .9), ('lime', 'stucco', .93), ('stucco', 'stucco', .92), ('tile', 'tile', .85), ('door', 'door', .55), ('reddoor', 'door', .5)): m(n, img='se_' + img, rough=r, tint=True)
    m('joint', rough=1, tint=True); m('glass', img='se_glass', rough=.25); m('clock', img='se_clock', rough=.8); m('net', col=(.016, .017, .019), rough=.35); m('dark', col=(.006, .0055, .005), rough=1); m('pane', col=(.020, .024, .028), rough=.08); m('bronze', col=(.055, .092, .070), rough=.55, metal=.5); m('verdigris', col=(.20, .36, .28), rough=.7); m('yoke', col=(.16, .045, .048), rough=.6); m('iron', col=(.02, .019, .019), rough=.6)
    r = m('runs', img='se_runs', rough=.95); nt = r.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t.image.alpha_mode = 'CHANNEL_PACKED'; nt.links.new(t.outputs['Alpha'], nt.nodes['Principled BSDF'].inputs['Alpha']); r.surface_render_method = 'BLENDED'; return M
def autouv(mat):
    s = SIZE.get(mat, 2.)
    def f(c, n): h = np.hypot(n[:, 0], n[:, 1]); t = np.c_[-n[:, 1], n[:, 0]] / np.maximum(h, 1e-6)[:, None]; return np.where((np.abs(n[:, 2]) > .75)[:, None], c[:, :2], np.c_[(c[:, :2] * t).sum(1), c[:, 2]]) / s
    return f
def paint_carved(ob, tint):
    """Colours of everything that is not laid stone by stone."""
    me = ob.data; a = me.color_attributes.get('Col')
    if not a: return
    p = np.array([v.co[:] for v in me.vertices]); n = np.array([v.normal[:] for v in me.vertices]); c = np.array(tint, float); base = np.ones_like(c); image = np.ones_like(c); own = np.zeros(len(c), bool)
    dr = np.zeros(len(c), bool)
    for f in me.polygons:
        k = me.materials[f.material_index].name[3:].split('.')[0]; i = list(f.vertices)
        if FAR: continue
        if k == 'dressed': dr[i] = True
        if k in DRESS: base[i] = lin(DRESS[k])
        if k in ('dressed', 'cap', 'floor'): image[i] = DRESSED_TONE
        if k in ('white', 'lime'): image[i] = lin('b0a793')
        if k in ('tile', 'stucco', 'door', 'joint'): own[i] = True
        if k in ('dressed', 'cap'):                                                        # carved pieces of the north side are as grey as the walls they sit in
            q = p[i].mean(0)
            if q[1] > 16.45 and q[0] > 8.4: base[i] = lin('b3a998' if q[0] < 18.3 else '9c907b')
            elif q[1] < -9.4 and q[0] > 18: base[i] = lin('b8aa90')
            elif 1.5 < q[0] < 9.7 and abs(q[1] - se.CV) < 4 and q[2] < 26: base[i] = lin('b29f80')                       # the orders of the porch, in shade
            elif q[1] > 14.7 and .9 < q[0] < 7 and q[2] < 19: base[i] = lin('5a564c')                                 # the plinth under the black crust
            elif q[1] > 14.2: base[i] = lin('ab9c80')
        if k == 'joint': i = [j for j in i if p[j][1] > 14.5 and .9 < p[j][0] < 7.1]; base[i] = lin('2a2824')                                # behind the black crust: lighter joints shone through as thin lines
        if k == 'reddoor': base[i] = lin('6a2a22') / lin('4a4038')
    k, a_, b_, c_ = dirt(p, n); k = np.where(own, 1 + .10 * a_ + .06 * b_, k * (1 + .06 * noise(p, 2.3, 9))); tone = base / image * c; warm = np.clip(.5 + .5 * noise(p, .9, 4), 0, 1)[:, None]; tone = tone * (1 - warm * np.array([.0, .03, .09])); under = np.clip(-n[:, 2], 0, 1) * ~own; k = k * (1 - .28 * under); arch = ~own & (p[:, 2] > 38) & (p[:, 2] < 46.5); k = k * np.where(arch, .80 + .10 * noise(p, 1.1, 12), 1)
    col = tone * k[:, None]
    if dr.any():      # grime of the carved west front, no triangle more: black dust on what faces up, patchy dark crust where the rain never washes (bell arches, frame of the rose, orders of the portal: photo 974)
        u, v, z = p.T; g = noise(p, 1.6, 41) + .6 * noise(p, 4.2, 42); up = np.clip(n[:, 2], 0, 1) * (z > 18.5); mid = np.abs(v - se.CV) < 4.3
        w = .80 * up * soft(-.9, .3, g) + .85 * ((z > 38.4) & (z < 46.5)) * soft(-.5, .5, g + .5 * up + .7 * soft(42.5, 45, z) - .25) + mid * (u > 2.3) * (z > 27.4) * (z < 34.7) * np.where(np.hypot(v - se.CV, z - 31.) > 2.6, .62, .30) * soft(-.4, .6, g + .7 * soft(30, 34, z)) + .42 * mid * (u > 1.5) * (z > 16.5) * (z < 26) * soft(-.4, .6, g + .6 * soft(20.5, 22.5, z) - .2)
        w = (np.clip(w, 0, .82) * dr * (u < 9.9) * (v > -12.3) * (v < 16.6))[:, None]; col = col * (1 - w) + lin('4a463e') / DRESSED_TONE * (col @ (.2126, .7152, .0722) * 1.6 + .25)[:, None] * w
    me.color_attributes.remove(a); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(col, 0, 1), np.ones(len(c))].astype(np.float32).ravel()); me.color_attributes.active_color = a
def pack(charts):
    """Shelves: places every flat chart (w, h in metres) in a unit square; returns [(x, y, turned)], scale."""
    c = [(max(w, h), min(w, h), h > w) for w, h in charts]; g = .06; W = max(max(a[0] for a in c) + g, math.sqrt(sum((a + g) * (b + g) for a, b, _ in c) * 1.06)); res = [None] * len(c); x = y = row = 0
    for i in sorted(range(len(c)), key=lambda i: -c[i][1]):
        w, h, t = c[i]
        if x + w + g > W: x, y, row = 0, y + row, 0
        res[i] = (x + g / 2, y + g / 2, t); x += w + g; row = max(row, h + g)
    return res, 1 / max(W, y + row)
def stones(s, name, coll, M):
    n = [len(p) for p in s.P]; v = np.vstack(s.P); me = bpy.data.meshes.new(name); st = np.r_[0, np.cumsum(n)[:-1]]; me.from_pydata(v.tolist(), [], [list(range(a, a + k)) for a, k in zip(st, n)]); me.materials.append(M['stone']); face = np.repeat(np.arange(len(n)), n)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.vstack(s.UV).ravel()); where, k = pack(s.charts); lm = []
    for c, q in s.LM: x, y, t = where[c]; q = q[:, ::-1] if t else q; lm.append((q + (x, y)) * k)
    me.uv_layers.new(name='lightmap').data.foreach_set('uv', np.vstack(lm).ravel()); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
    col = stone_tones(s.stones); N = np.array([q[3:6] for q in s.stones], float); sid = np.array(s.S)[face]; zone = np.array([q[6] for q in s.stones])[sid]; k, *_ = dirt(v, N[sid]); k = k * (1 + R.normal(0, .025, len(v)))
    a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(fields(col[sid], v, N[sid], zone, R.normal(0, 1, len(col))[sid], np.array([q[:3] for q in s.stones], float)[sid]) / SHEET_TONE * k[:, None], 0, 1), np.ones(len(v))].astype(np.float32).ravel()); me.color_attributes.active_color = a; ob = bpy.data.objects.new(name, me); coll.objects.link(ob); me.validate(); return ob
def runs(stains):
    m = se.Mesh()
    for a, b, y, z, w, h in stains:
        f = h < 0; h = abs(h); z += h * f; t = se.Mesh(); k = R.integers(8); e = (k / 8, (k + 1) / 8)[::R.choice((-1, 1))]; o = .014; t.add([(o, y - w / 2, z - h), (o, y + w / 2, z - h), (o, y + w / 2, z), (o, y - w / 2, z)], [[0, 1, 2, 3]], 'runs', uv=[(e[0], 0 + f), (e[1], 0 + f), (e[1], 1 - f), (e[0], 1 - f)])      # h < 0: growth that rises from z
        se.stand(m, t, a, b)
    return m
def main():
    paint = []
    if '--paint' in sys.argv: i = sys.argv.index('--paint'); paint = sys.argv[i + 1].split(','); del sys.argv[i:i + 2]                 # paint these pictures again first
    if paint or not (TEX / 'se_runs_c.webp').exists(): se_paint.paint(paint)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    top = bpy.data.collections.new(NAME); bpy.context.scene.collection.children.link(top); M = materials(); tris = {}; obs = []; stains = []
    for name, fns in ({'far': sum(se.PIECES.values(), ())} if FAR else se.PIECES).items():
        s = Part(); [f(s) for f in fns]; t = list(s.m.t); stains += s.stains
        if FAR:
            c = np.array(t, float)
            for f, m in zip(s.m.f, s.m.m):
                if m in PLAIN: c[f] = lin(PLAIN[m]) * (c[f] if m not in ('glass', 'dark', 'net') else 1)
            sheet = np.array([lin(h) * w for h, w in se_paint.TONES]).sum(0) / sum(w for _, w in se_paint.TONES); P = np.array(s.m.v)
            for f, m in zip(s.m.f, s.m.m):                                                 # the mean colour of the wall picture becomes that of the near version at this place
                if m not in PLAIN: q = P[f].mean(0); c[f] *= np.minimum(lin('a99c84' if q[1] > 14.3 else 'c2a874' if q[0] < 10.6 else 'b5a486') / sheet, 1)
            t = s.m.t = [tuple(q) for q in c]; s.m.m = ['plain' if m in PLAIN else 'wall' for m in s.m.m]
        for b in dict.fromkeys(s.m.m):
            if b not in M: raise KeyError(b)
        ob = K.build(s.m, f'se_{name}' + ('' if FAR else '_carved'), top, M, autouv, lightmap=not FAR); ob.data.validate(); paint_carved(ob, t); obs.append(ob)
        if s.P: obs.append(stones(s, f'se_{name}_stone', top, M))
    if stains: obs.append(K.build(runs(stains), 'se_runs', top, M, autouv, lightmap=False))
    for o in obs: o.data.transform(PLACE); o.data.update(); o.data.calc_loop_triangles(); tris[o.name] = len(o.data.loop_triangles)
    print('TRIS', sum(tris.values()), tris)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'{NAME}.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(HERE / f'{NAME}.new.glb'), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=80, export_tangents=False)
    print('GLB', round((HERE / f'{NAME}.new.glb').stat().st_size / 1e6, 2), 'MB'); assert sum(tris.values()) <= (5000 if FAR else 350000), 'too many triangles'
if __name__ == '__main__':
    main()
    if '--then' in sys.argv: sys.argv.remove('--then'); f = HERE / 'se_preview.py'; exec(compile(f.read_text(), str(f), 'exec'), {'__file__': str(f), '__name__': 'preview'})      # look at it in the same Blender run: --then --quick --shots 974,1522 --dir <folder>
