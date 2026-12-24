# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The stones under the four southern statues: exact rings instead of sculpted shapes, one picture sheet for all, with the names cut or painted.
zsh parts/arch_men/tools/py.sh parts/writers_south/footings.py -> tex/stone_{c,n,r}.webp (1024). solid(statue) -> vertices, triangles, uv per corner; far(statue) -> the same without mouldings."""
import importlib.util, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]; HERE = ROOT / 'parts/writers_south'; SIZE = 1024
LOW = -.32
# one stack: name, kind of stone, middle x, y, sides (4 or round), pixel share, rings from the ground up (half width x, half depth y, z); the top is closed
B = lambda x, y, z0, z1, e=.012, t=0.: [(x + t, y + t, z0), (x, y, z1 - e), (x - e, y - e, z1)]      # a block with a worn edge, t: how much wider at its foot
STACKS = dict(
    chagas=[('foot', 'old', 0, 0, 4, .55, B(1.07, 1.17, LOW, .327, .03)), ('step', 'old', 0, 0, 4, .7, B(1.035, 1.10, .327, .511, .02)), ('slab', 'cream', .015, .20, 4, .7, B(.825, .80, .511, .699)),      # measured from photos 274 and 230: cache/STATE_woman.md
            ('column', 'cream', .045, .277, 4, 1.6, [(w, w, z) for w, z in ((.325, .699), (.325, 1.03), (.29, 1.055), (.27, 1.10), (.30, 1.115), (.313, 1.155), (.30, 1.19), (.23, 1.20), (.23, 1.24), (.205, 1.25), (.213, 1.26), (.20, 1.285), (.215, 1.32), (.234, 1.39), (.181, 2.545), (.186, 2.585), (.186, 2.60), (.176, 2.61), (.176, 2.74), (.192, 2.765), (.237, 2.785), (.237, 2.845), (.225, 2.855), (.263, 2.863), (.263, 2.897), (.175, 2.90), (.175, 2.996))]),
            ('neck', 'cream', .045, .277, 14, 1., [(w, w, z) for w, z in ((.17, 2.996), (.125, 3.10), (.145, 3.12), (.15, 3.145), (.14, 3.17), (.117, 3.18), (.117, 3.20))])],
    bolivar=[('foot', 'white', -.05, -.37, 4, .7, B(1.2, 1.18, LOW, .40, .02)), ('block', 'white', 0, 0, 4, 1.5, B(.50, .475, .40, 2.0, .01, .03))],
    ohiggins=[('block', 'rose', 0, 0, 4, 1.6, B(.34, .33, LOW, 1.55, .006, .07))],
    chopin=[('block', 'shell', 0, 0, 4, 1.6, B(.32, .225, LOW, 1.28, .008, .07))])
# front of a stack: (text, middle x, foot z, height, font, dark paint 0..1)
TIMES, SANS, SERIF = '/System/Library/Fonts/Supplemental/Times New Roman.ttf', '/System/Library/Fonts/Supplemental/Futura.ttc', '/System/Library/Fonts/Supplemental/Georgia.ttf'
WORDS = dict(chagas=[('MANOEL PINHEIRO CHAGAS', 0, 2.40, .024, TIMES, .4), ('1842 - 1895', 0, 2.30, .024, TIMES, .4)],
             bolivar=[('A', 0, 1.735, .055, TIMES, .80), ('SIMÓN BOLIVAR', 0, 1.605, .068, TIMES, .80), ('1783 - 1830', 0, 1.50, .042, TIMES, .80), ('O', 0, 1.415, .045, TIMES, .80), ('"LIBERTADOR"', 0, 1.315, .05, TIMES, .80), ('HEROI', 0, .985, .045, TIMES, .80), ('DA', 0, .895, .045, TIMES, .80), ('INDEPENDENCIA', 0, .81, .045, TIMES, .80), ('SUL-AMERICANA', 0, .725, .045, TIMES, .80)],
             ohiggins=[('LIBERTADOR DO CHILE', 0, 1.265, .026, SERIF, .95), ("GENERAL BERNARDO O'HIGGINS", 0, 1.135, .034, SERIF, .95), ('1778 - 1842', 0, 1.015, .027, SERIF, .95)],
             chopin=[('FRYDERYK', 0, 1.035, .040, SANS, .97), ('CHOPIN', 0, .97, .040, SANS, .97), ('1810 - 1849', 0, .765, .031, SANS, .97)])
def faces(who):
    """Each flat strip of the stones: statue, stack, corners (rows from bottom to top, 2 columns), length along, share of pixels."""
    out = []
    for name, kind, cx, cy, n, share, R in STACKS[who]:
        R = np.array(R, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R[:, [0, 2]], axis=0), axis=1))]
        if n == 4:
            for i, (ax, ay, bx, by) in enumerate(((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))):      # front, right, back, left
                p = np.stack([np.column_stack([cx + a * R[:, 0], cy + b * R[:, 1], R[:, 2]]) for a, b in ((ax, ay), (bx, by))], 1); out.append(dict(who=who, stack=name, kind=kind, side=i, p=p, L=L, w=np.linalg.norm(p[0, 1] - p[0, 0]), share=share * (1 if i == 0 else .75 if i != 2 else .55)))
        else:
            a = np.linspace(-1.5 * np.pi, .5 * np.pi, n + 1); p = np.stack([np.column_stack([cx + R[:, 0] * np.cos(t), cy + R[:, 1] * np.sin(t), R[:, 2]]) for t in a], 1); out.append(dict(who=who, stack=name, kind=kind, side=0, p=p, L=L, w=2 * np.pi * R[:, 0].max(), share=share))
        x, y, z = R[-1]; q = np.array([[(cx - x, cy - y, z), (cx + x, cy - y, z)], [(cx - x, cy + y, z), (cx + x, cy + y, z)]]) if n == 4 else None
        if n == 4: out.append(dict(who=who, stack=name, kind=kind, side=4, p=q, L=np.array([0, 2 * y]), w=2 * x, share=share * (.3 if name in ('block', 'column') else .8)))
    return out
def packed():
    """All strips on one sheet, in shelves: x, y, w, h in pixels, y from the top."""
    F = [f for who in STACKS for f in faces(who)]
    for px in np.arange(260, 60, -2.):      # pixels per metre at share 1: the most that fits
        for f in F: f['size'] = max(4, round(f['w'] * px * f['share'])), max(4, round(f['L'][-1] * px * f['share']))
        top = np.zeros(SIZE, int); ok = True      # each strip goes where it ends up highest on the sheet
        for f in sorted(F, key=lambda f: -f['size'][1]):
            w, h = f['size']; w += 4; h += 4
            if w > SIZE: ok = False; break
            y = np.lib.stride_tricks.sliding_window_view(top, w).max(1); x = int(y.argmin()); y = int(y[x])
            if y + h > SIZE: ok = False; break
            f['at'] = (x + 2, y + 2); top[x:x + w] = y + h
        if ok: return F, px
def solid(who, F=None):
    V, T, U = [], [], []; n = 0
    for f in (F or packed()[0]):
        if f['who'] != who: continue
        r, c = f['p'].shape[:2]; (x, y), (w, h) = f['at'], f['size']; u = np.stack(np.meshgrid(np.linspace(x + .5, x + w - .5, c), y + h - .5 - f['L'] / f['L'][-1] * (h - 1)), -1).reshape(-1, 2) / SIZE; u[:, 1] = 1 - u[:, 1]
        q = np.array([t for i in range(r - 1) for j in range(c - 1) for a in [i * c + j] for t in ((a, a + 1, a + c + 1), (a, a + c + 1, a + c))]); V.append(f['p'].reshape(-1, 3)); T.append(q + n); U.append(u[q]); n += r * c
        if f['stack'] == 'neck': m = r * c - c; k = np.array([(m, m + j, m + j + 1) for j in range(1, c - 2)]); T.append(k + n - r * c); U.append(u[k])
    return np.concatenate(V), np.concatenate(T), np.concatenate(U)
def far(who):
    """Few flat-coloured blocks: vertices, triangles, linear colour per vertex."""
    tone = dict(old=(.30, .28, .22), cream=(.50, .46, .37), white=(.47, .46, .43), rose=(.50, .43, .36), shell=(.52, .51, .46)); V, T, C = [], [], []; n = 0
    for name, kind, cx, cy, k, _, R in STACKS[who]:
        R = [R[0], R[-2]] if name != 'column' else [R[0], R[5], R[14], R[18], R[23], R[-1]]
        if name == 'neck': R = [(.14, .14, 2.996), (.13, .13, 3.20)]
        for (x0, y0, z0), (x1, y1, z1) in zip(R, R[1:]):
            v = np.array([(cx + sx * x, cy + sy * y, z) for x, y, z in ((x0, y0, z0), (x1, y1, z1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); t = [q for i in range(4) for j in [(i + 1) % 4] for q in ((i, j, 4 + j), (i, 4 + j, 4 + i))] + [(4, 5, 6), (4, 6, 7)]; V.append(v); T.append(np.array(t) + n); C.append(np.tile(tone[kind], (8, 1))); n += 8
    return np.concatenate(V), np.concatenate(T), np.concatenate(C)
def words(f, px):
    """1 where a letter is, on the front strip of a stack."""
    from PIL import Image, ImageDraw, ImageFont
    w, h = f['size']; k = 4; I = Image.new('L', (w * k, h * k)); d = ImageDraw.Draw(I); m = px * f['share'] * k; z, L = f['p'][:, 0, 2], f['L']
    for t, x, foot, high, font, _ in WORDS[f['who']]:
        g = ImageFont.truetype(font, round(high * m / .70)); b = g.getbbox(t, anchor='ls'); d.text((w * k / 2 + x * m - (b[0] + b[2]) / 2, h * k - np.interp(foot, z, L) / L[-1] * h * k), t, 255, g, anchor='ls', stroke_width=round(.0012 * m))
    if f['who'] == 'bolivar':      # the small wreath with a star, only as an outline
        X, Y = w * k / 2, h * k - np.interp(1.165, z, L) / L[-1] * h * k; r = .058 * m; d.arc((X - r, Y - r, X + r, Y + r), -60, 240, 255, round(.016 * m)); r *= .35; d.ellipse((X - r, Y - r, X + r, Y + r), 255)
    return np.asarray(I.resize((w, h), Image.BOX), 'f4')[::-1] / 255
if __name__ == '__main__':
    _s = importlib.util.spec_from_file_location('king_paint', ROOT / 'parts/king_jose/paint.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P); P.TEX = HERE / 'tex'; F, px = packed(); S = [np.zeros((SIZE, SIZE, 3), 'f4') for _ in range(3)]; S[0][:] = (.42, .39, .32); S[1][:] = (.5, .5, 1); S[2][:] = (1, .8, 0)
    print('pixels per metre', px, 'triangles', {w: len(solid(w, F)[1]) for w in STACKS}); C, lerp, ss, noise = P.C, P.lerp, P.ss, P.noise
    for f in F:
        w, h = f['size']; x, y = f['at']; t = (np.arange(h) + .5) / h * f['L'][-1]; g = f['p'].shape[1]; e = np.stack([np.stack([np.interp(t, f['L'], f['p'][:, j, a]) for a in range(3)], -1) for j in range(g)], 1); s = (np.arange(w) + .5) / w * (g - 1); j = np.minimum(s.astype(int), g - 2); q = s - j
        p = (e[:, j] * (1 - q)[None, :, None] + e[:, j + 1] * q[None, :, None]); n = np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); p, n = p.reshape(-1, 3).astype('f4'), n.reshape(-1, 3).astype('f4'); o = np.ones(len(p), 'f4'); up = f['side'] == 4; z = p[:, 2]
        rise = z - f['p'][0, 0, 2] if not up else o; ao = np.clip(.55 + 4 * rise, 0, 1) if f['p'][0, 0, 2] > LOW else o
        if f['stack'] == 'column' and not up:      # shade under the mouldings
            for a in (2.74, 2.855, 1.03): ao = ao * (1 - .45 * ss(.09, 0, a + .02 - z) * (z < a + .02))
        c, r, m = P.lioz(p, n, ao, ao, .6 * o, dict(old=1., cream=.7, white=.35, rose=.12, shell=.12)[f['kind']], .10); wall = ss(.75, .35, np.abs(n[:, 2])); big, mid = noise(p, .5, 4, 21), noise(p, .12, 3, 22)
        grey = c.mean(1, keepdims=True)
        if f['kind'] == 'white': c = grey * C(1.03, 1.0, .95) * (1 + .04 * mid)[:, None]; c = lerp(c, C(.30, .29, .26), .45 * ss(.5, 1.8, noise(p, .10, 3, 23, 14.)) * wall)
        if f['kind'] == 'rose': c = grey * C(1.13, .98, .83) * (1.02 + .05 * big)[:, None]; v = np.abs(noise(p, .35, 4, 24)); c = lerp(c, C(.43, .36, .29), .30 * ss(.07, 0, v)); c = lerp(c, C(.62, .56, .48), .25 * ss(.4, 1.6, mid)); r = .42 * o; m = m * .15
        if f['kind'] == 'shell':
            c = grey * C(1.03, 1.02, .96) * (1.04 + .03 * big)[:, None]; v = noise(p, .17, 2, 25); ring = ss(.09, .02, np.abs(v - 1.05)) + .6 * ss(.07, .01, np.abs(v - 1.35)); c = lerp(c, C(.36, .33, .30), .38 * np.clip(ring, 0, 1)); r = .45 * o; m = m * .15
        if f['kind'] == 'old': low = ss(.42, .0, z + .10 * noise(p, .18, 3, 26)); c = lerp(c, C(.06, .06, .045), .88 * low * (1 if not up else .3)); c = lerp(c, C(.17, .19, .09), .5 * ss(.6, 1.8, noise(p, .22, 3, 27)) * low)
        if f['p'][0, 0, 2] <= LOW: c = lerp(c, C(.20, .18, .14), .55 * ss(.22, -.12, z + .05 * mid + .03 * big))      # soil splashes
        if up: c = lerp(c, C(.24, .23, .19), .22 * ss(-.2, 2.2, noise(p, .3, 3, 28)))
        if f['side'] == 0 and f['stack'] in ('block', 'column') : cut = words(f, px).ravel(); dark = WORDS[f['who']][0][5]; c = lerp(c, C(.045, .04, .04) if dark > .9 else c.mean(0) * .35, dark * cut); m = m - (.0004 if dark > .9 else .003) * cut
        mm = f['w'] / w, f['L'][-1] / h; H = np.broadcast_to(m, len(p)).reshape(h, w); d = np.stack([-np.gradient(H, axis=1) / mm[0], -np.gradient(H, axis=0) / mm[1], np.ones_like(H)], 2); d /= np.linalg.norm(d, axis=2, keepdims=True); r = np.broadcast_to(r, len(p))
        for sheet, a in zip(S, (P.srgb(c), d.reshape(-1, 3) * .5 + .5, np.stack([o * ao, r, 0 * o], 1))):
            a = np.pad(a.reshape(h, w, 3), ((2, 2), (2, 2), (0, 0)), 'edge'); Y = SIZE - (y + h); sheet[Y - 2:Y + h + 2, x - 2:x + w + 2] = a      # sheets are kept upside down: save() turns them over
    for k, a, q in zip('cnr', S, (84, 74, 74)): P.save('stone_' + k, a, q); print('stone_' + k, (HERE / f'tex/stone_{k}.webp').stat().st_size // 1000, 'kB')
