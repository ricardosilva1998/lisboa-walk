# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The king's bronze, painted with numpy from the baked masks (cache/king_masks.npz). Nothing comes from a photo; colours are linear albedo.
  uv run --with numpy --with pillow python parts/monument/king_tex.py [half]      (seconds; `half` paints at half size for tuning)
What the photos show (242, 265 overcast; 215, 288, 201 in sun): red-brown, near black in hollows and inside the cloak, paler worn pink-brown in ragged patches on thighs, boots,
sleeves and wherever a form stands out, a little grey-green where water runs, and pale droppings: blots on what faces up (wreath, shoulders, epaulette, forearms, hands) and runs
down the chest, the arms and the cloak below them."""
import pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import king_form as K
CACHE, TEX = HERE / 'cache', HERE / 'tex'
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lerp = lambda a, b, t: a + (b - a) * t
C = lambda *c: np.array(c, 'f4')
LOOK = dict(patina=C(.082, .044, .038), umber=C(.034, .022, .020), veil=C(.115, .120, .110), dark=C(.010, .008, .008), rust=C(.215, .122, .114), green=C(.150, .215, .195), drop=C(.520, .540, .480), ball=C(.100, .048, .040))
# measured again on 23 December beside the white stone of the same photo (sunlit stone taken as albedo .6; linear luminance): 201 stone .78, thighs worn .18 to .31, ball .106, dark skin .03;
# 215 (exposed for him) thighs median .16 (135,103,102), worn .27 (170,131,131), ball .12 (120,90,90); 288 thighs median .06, worn .12 (108,96,95), ball (82,57,53).
# Decision: a red-brown skin of albedo about .05 (red : green : blue = 1 : .54 : .47), bare worn places about .14 and pinker with hard edges on a third of thighs, chest, sleeves and boots,
# hollows near black. That gives 215 when exposed for him and the dark brown of 288 and 236 when exposed for the white stone.
# measured by the coordinator inside the figure (median sRGB): photo 242 overcast (46,41,43), 288 in sun (72,58,56), 212 (68,53,45), lights (108,96,95) and (132,125,125): a dark brown-black skin, nearly neutral,
# dull, a faint sheen only on ridges; worn patches only a slightly warmer, slightly lighter brown, never orange (coordinator, seen in the browser); our first paint (one rust-brown, matt) gave (70,48,43) and lights (102,70,61).

def blur(a, r, used=None):
    """Box blur twice, r pixels each way; with `used`, only over the figure's own texels."""
    if used is not None: return blur(a * used, r) / np.maximum(blur(used, r), .05)
    for _ in range(2):
        for ax in (0, 1): c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'), ax, dtype='f8'); n = a.shape[ax]; a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * r + 1)).astype('f4')
    return a

def paint(m, L=LOOK):
    """Colour, roughness, metal and occlusion (rows from the top) from the masks."""
    f4 = lambda a: a.astype('f4'); ao, mid, line = (f4(m['o'][..., i]) for i in range(3)); nrm = f4(m['g']) * 2 - 1; up = nrm[..., 2]; pos = f4(m['d']) * (K.HI - K.LO).astype('f4') + K.LO.astype('f4'); x, y, z = (pos[..., i] for i in range(3))
    px = ao.shape[0]; k = px / 2048; R = lambda r: max(int(round(r * k)), 1); used = (f4(m['d']).max(-1) > 1e-4).astype('f4'); ao = blur(ao, R(3), used); mid = blur(mid, R(1), used); pt = blur(f4(m['e'][..., 0]), R(2), used)
    N = lambda size, seed, st=(1, 1, 1): K.noise([x / st[0], y / st[1], z / st[2]], size, seed).astype('f4')
    n1, n2, n3, n4 = N(.45, 11), N(.14, 12), N(.045, 13), N(.016, 14); steep = ss(.75, .25, np.abs(up)); top = ss(.45, .8, up); zf = z - K.Z_SOLE; c = K.DOME['c']
    onball = ss(.014, .008, np.sqrt(x ** 2 + y ** 2 + (z - c[2]) ** 2) - K.DOME['r'])      # the cap of the ball under his boots
    ax = np.hypot(x - .07, y - .23); legs = ss(1.95, 1.75, zf) * ss(.52, .40, np.hypot(x - .03, (y - .05) * 1.3)); chest = ss(2.15, 2.3, zf) * ss(2.95, 2.8, zf) * ss(-.1, -.5, nrm[..., 1]) * ss(.45, .35, ax); arms = ss(.30, .40, ax) * ss(1.6, 1.8, zf) * ss(2.9, 2.7, zf)
    # the skin: dark brown-black, nearly neutral, mottled; darker still where rain does not reach
    col = L['patina'] * (1 + .25 * n1 + .18 * n2 + .10 * n3)[..., None]; col = lerp(col, L['umber'] * (1 + .15 * n3)[..., None], ss(-.1, .5, .7 * n2 - .6 * n1 + .3 * n3)[..., None])
    # warmer brown where the skin is worn through: sharp-edged ragged patches, mostly on thighs, boots and chest, and on edges that stand out
    open_ = ss(.62, .92, ao) * ss(.55, .95, mid); where = np.clip(.25 + .75 * np.maximum(legs, .8 * chest) + .3 * arms, 0, 1); edge = ss(.52, .58, pt)
    boots = ss(1.02, .9, zf) * ss(.30, .22, np.hypot(x - .03, y - .08)); where = np.maximum(where, .9 * boots); rust = ss(0, .035, .60 * N(.30, 31, (1, 1, 2.2)) + .40 * n2 + .26 * n3 + .13 * n4 - .56 + .58 * where + .15 * edge) * ss(.30, .50, ss(.35, .62, ao) * ss(.30, .60, mid)); col = lerp(col, L['rust'] * (1 + .22 * n2 + .15 * n3 + .10 * n4)[..., None], (.93 * rust)[..., None])
    # a thin grey-green veil drawn downwards by the rain, on breeches, sleeves, chest and cloak ridges, and thin brushed streaks in it (242: the breeches are more grey than brown)
    veil = np.clip(ss(-.15, .75, N(.09, 41, (1, 1, 5.)) + .5 * n1 + .5 * legs + .3 * arms - .2) * .60 + .55 * ss(.15, .6, N(.012, 42, (1, 1, 30.)) + .3 * n2), 0, 1) * ss(.45, .85, ao) * ss(.5, .9, mid) * (1 - onball) * (.35 + .65 * np.maximum(np.maximum(legs, arms), chest)); col = lerp(col, L['veil'] * (1 + .15 * n3 + .1 * n4)[..., None], (.40 * veil)[..., None])
    # near black in hollows, inside the cloak, and as a line under every edge
    deep = 1 - (1 - ss(.62, .22, ao)) * (1 - .85 * ss(.70, .30, mid)) * (1 - .6 * ss(.95, .6, line)); col = lerp(col, L['dark'] * (1 + .1 * n3)[..., None], (.9 * deep)[..., None])
    # the ball: evenly red-brown
    col = lerp(col, L['ball'] * (1 + .10 * n2 + .08 * n3)[..., None], onball[..., None])
    # droppings and what they leave: grey-green and white runs, thin and straight down, from wreath, shoulders, chest, forearms and knees; blots on what faces up
    sky = ss(.55, .9, ao); high = ss(1.6, 3.3, zf); knees = ss(.75, .95, zf) * ss(1.45, 1.2, zf) * ss(-.1, -.5, nrm[..., 1]) * legs
    src = np.clip(.12 + .45 * high + .32 * chest + .42 * arms + .35 * knees + .38 * legs + .10 * onball, 0, 1); vall = .35 + .9 * ss(.50, .43, pt) + .5 * ss(.9, .6, line); lenm = .5 + .5 * N(.22, 23); r1 = N(.012, 21, (1, 1, 28.)) * (.7 + .3 * vall) + .14 * vall + .2 * lenm; r2 = N(.032, 22, (1, 1, 9.)) * (.7 + .3 * vall) + .14 * vall + .2 * lenm
    blot = top * sky * ss(.30, .62, .6 * n3 + .5 * n4 + .35 * n2 + .85 * ss(2.55, 3.3, zf) + .35 * high - .3 * onball - .15)
    thin = steep * sky * ss(.44, .56, .8 * r1 + .06 * n3 + .12 * n2 + .70 * src - .32); wide = steep * sky * ss(.46, .64, .8 * r2 + .2 * n3 + .70 * src - .36)
    col = lerp(col, L['green'] * (1 + .12 * n3)[..., None], np.clip(.75 * wide + .45 * top * ss(0, .5, n2) * sky * (.3 + src), 0, 1)[..., None]); drop = np.clip(blot + .95 * thin + .5 * wide * ss(.1, .6, n3 + r1), 0, 1)
    col = lerp(col, L['drop'] * (1 + .10 * n4)[..., None], (.92 * drop)[..., None])
    rough = np.clip(.50 + .07 * n3 + .06 * n2 - .17 * rust - .08 * edge * open_ + .20 * deep + .42 * drop + .25 * wide * (1 - drop), .3, 1); metal = np.zeros_like(rough)      # a dull skin with a faint sheen on ridges; chalky droppings
    occ = np.clip(.25 + .75 * ss(.1, .85, ao), 0, 1)
    ink = letters(pos, nrm)[..., None]; col = lerp(col, L['dark'] * 1.5, .85 * ink); rough = np.maximum(rough, .8 * ink[..., 0]); occ = occ * (1 - .6 * ink[..., 0])      # the charter's cut letters, dark with dirt
    for a in (col, rough, metal, occ): a[used == 0] = a[used > 0].mean(0)
    return np.clip(col, 0, 1), rough, metal, occ

def letters(pos, nrm):
    """CARTA CONSTITUCIONAL 1826 on the front of the hanging sheet (215): 1 inside a letter. The sheet's frame comes from king_form.held (cache/king_sheet.json).
    The drawn letters are kept in cache/king_letters.npy (half a millimetre a pixel), because Blender's python has no pillow: delete that file to draw them again outside Blender."""
    import json
    S = json.loads((CACHE / 'king_sheet.json').read_text()); c, ax, dn, nn = (np.array(S[k], 'f4') for k in ('c', 'ax', 'dn', 'nn')); q = pos - c; qa, qd, qn = q @ ax, q @ dn, q @ nn; W, H, k = 660, 960, 2000.; store = CACHE / 'king_letters.npy'
    if not store.exists():
        from PIL import Image, ImageDraw, ImageFont
        im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
        def font(px):
            for f in ('/System/Library/Fonts/Supplemental/Bodoni 72.ttc', '/System/Library/Fonts/Supplemental/Times New Roman.ttf', '/System/Library/Fonts/Times.ttc'):
                try: return ImageFont.truetype(f, px)
                except OSError: pass
            raise SystemExit('no serif font for the charter')
        for text, cap, y in (('CARTA', 55, -.105), ('CONSTITUCIONAL', 27, .015), ('1826', 52, .125)):      # capital height in mm, middle below the sheet's middle in m
            f = font(int(cap * 2 / .68)); w = d.textlength(text, font=f); sp = min((W - 70 - w) / (len(text) - 1), cap * .5); x = (W - w - sp * (len(text) - 1)) / 2
            for ch in text: d.text((x, H / 2 + y * k), ch, font=f, fill=255, anchor='lm'); x += d.textlength(ch, font=f) + sp
        np.save(store, np.asarray(im))
    a = np.load(store).astype('f4') / 255; u = np.clip(((qa + .165) * k).astype(int), 0, W - 1); v = np.clip(((qd + .24) * k).astype(int), 0, H - 1)
    return a[v, u] * (np.abs(qa) < .16) * (np.abs(qd) < .235) * (np.abs(qn) < .05) * (nrm @ nn < -.3)

def save(name, a, color, q):
    srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); TEX.mkdir(exist_ok=True); p = TEX / f'{name}.webp'
    b = np.ascontiguousarray((np.clip(srgb(a) if color else a, 0, 1) * 255 + .5).astype(np.uint8))
    try:
        from PIL import Image; Image.fromarray(b).save(p, quality=q, method=6)
    except ImportError:
        import OpenImageIO as oiio
        spec = oiio.ImageSpec(b.shape[1], b.shape[0], b.shape[2], 'uint8'); spec.attribute('Compression', f'webp:{q}'); o = oiio.ImageOutput.create(str(p)); assert o and o.open(str(p), spec), oiio.geterror(); o.write_image(b); o.close()
    return p.stat().st_size

def run(log=print, half=False):
    m = dict(np.load(CACHE / 'king_masks.npz'))
    if half: m = {k: v[::2, ::2] for k, v in m.items()}
    col, rough, metal, occ = paint(m); orm = np.stack([occ, rough, metal], -1); h = orm.shape[0] // 2 * 2; orm = orm[:h, :h].reshape(h // 2, 2, h // 2, 2, 3).mean((1, 3))      # occlusion, roughness, metal at half size
    n = m['n'].astype('f4'); sz = [save('king', col, True, 90), save('king_n', n, False, 88), save('king_orm', orm, False, 84)]
    low = np.load(CACHE / 'king_low.npz'); np.savez_compressed(CACHE / 'king.npz', v=low['v'].astype('f4'), f=low['f'].astype('i4'), uv=low['uv'].astype('f4')); sz.append((CACHE / 'king.npz').stat().st_size)
    q = lambda a: np.round(np.percentile(a.reshape(-1, a.shape[-1]) if a.ndim == 3 else a.reshape(-1, 1), [5, 50, 95], 0), 3).tolist()
    log('painted: colour 5/50/95 %', q(col), 'rough', q(rough), 'metal', q(metal)); log('sizes MB: colour, normal, orm, mesh', [round(s / 1e6, 3) for s in sz], 'together', round(sum(sz) / 1e6, 3), '(limit 1.5); triangles', len(low['f']))
    assert sum(sz) < 1.5e6 and len(low['f']) <= 24000

if __name__ == '__main__':
    sys.path.insert(0, str(HERE.parent.parent / 'tools')); import guard      # ends the script over 2 GB outside the queue (never imported inside Blender)
    run(half='half' in sys.argv)
