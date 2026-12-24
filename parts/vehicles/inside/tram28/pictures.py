# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for the inside of the old tram, all drawn here, no photo pixels: uv run --with numpy --with pillow python parts/vehicles/inside/tram28/pictures.py [wood vinyl floor plain metal note lamp glass]
Every surface repeats (metres per picture in SIZE), so it stays sharp from 40 cm; shade comes from the corner colours that build.py bakes. REG: places of the notices in note_c (left, top, width, height)"""
import pathlib, sys
OUT = pathlib.Path(__file__).resolve().parent / 'tex'
SIZE = dict(wood=(1.6, .8), vinyl=(.40, .40), floor=(2.56, .64), plain=(.60, .60), metal=(.30, .30))      # metres along u, along v
NOTE = 2048, 1024
REG = dict(poster=(8, 8, 480, 330), poster2=(500, 8, 480, 330), poster3=(992, 8, 480, 330), exit=(1484, 8, 256, 192), hand=(1752, 8, 256, 256), nosmoke=(1484, 212, 256, 126), dial=(8, 350, 256, 256), dial2=(276, 350, 256, 256), keys=(544, 350, 512, 256), grille=(1068, 350, 340, 170), rules=(1420, 350, 260, 360), valid=(1692, 350, 200, 300), plate=(1068, 532, 200, 140), number=(8, 618, 240, 90), paper=(260, 618, 260, 360), screen=(532, 618, 260, 200), stop=(804, 618, 120, 120), map=(1752, 664, 288, 315), notice=(8, 718, 240, 262), rub=(8, 990, 990, 26), rub2=(1040, 990, 990, 26), smudge=(960, 730, 520, 240), grime=(1500, 730, 240, 240))      # the last four: wear and dirt with ragged edges

def main():
    import numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
    sys.path.insert(0, str(OUT.parents[2])); import tex as T; T.T = OUT; OUT.mkdir(exist_ok=True); noise, sm = T.noise, T.sm
    def lay(c, col, a): a = np.clip(a, 0, 1)[..., None]; return c * (1 - a) + np.asarray(col) * a
    def out(n, c, h, rough, ao, metal=0., k=1., q=84):
        """colour (linear), height in metres, roughness, share of the skylight that reaches it"""
        T.save(n + '_c', T.lin(np.clip(c, 0, 1)), q); H, W = h.shape; a = np.pad(h, 1, mode='wrap'); px = W / SIZE[n][0]; half = lambda a: a.reshape(H // 2, 2, W // 2, 2, -1).mean((1, 3)); nn = T.normal(a * k, 1 / px)[1:-1, 1:-1]; T.save(n + '_orm', half(np.stack([np.full((H, W), ao), np.clip(rough, .03, 1), np.full((H, W), metal)], -1)), 78)
        if n != 'metal': T.save(n + '_n', half(nn) if n in ('plain', 'floor') else nn, 72 if n == 'vinyl' else 82)
    def wood():
        """Varnished ash and oak as in car 577: honey to orange, dark pores in the rings, boards of 20 cm sawn from different places of the trunk"""
        W, H = 2048, 1024; px = 1280; C, G, R = np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4'), np.zeros((H, W), 'f4'); r = np.random.default_rng(3); b = 256
        fine = noise((H, W), 5, 5, 1.); long = noise((W, H), 6, 7, 26).T; mid = noise((W, H), 7, 34, 14).T; spread = noise((W, H), 8, 1.9, 46).T; streak = noise((W, H), 9, 4.5, 60).T; y = np.arange(b)[:, None] / px
        for i in range(H // b):
            s = slice(i * b, i * b + b); wob = noise((8, W), 20 + i, 900)[:1] * .012 + noise((8, W), 30 + i, 260)[:1] * .0025; deep = .030 + [.055, .012, .10, .030][i] + noise((8, W), 40 + i, 1500)[:1] * .022; x = y - .1 + [.02, -.03, .16, .0][i] + wob + .0016 * mid[s]
            rad = np.hypot(x, deep) / .0062 + .10 * long[s]; t = rad % 1; ring = np.exp(-t * 3.6) * (.55 + .45 * np.sin(np.floor(rad) * 2.4) ** 2); pore = sm(.7, 2.3, spread[s] + .7 * ring); a = np.clip(.40 * ring + .26 * pore + .07 * streak[s], 0, 1)
            base = np.array([.430, .172, .054]) * [1.0, .90, 1.08, .95][i] * (1 + .05 * mid[s] + .035 * long[s])[..., None]; c = lay(base, (.148, .047, .014), a * .92); C[s] = c; G[s] = -.00005 * pore - .00003 * ring; R[s] = .20 + .10 * pore
            C[i * b:i * b + 2] *= .35; G[i * b:i * b + 2] -= .0004
        dull = sm(.8, 2.2, noise((H, W), 50, 210) + .4 * noise((H, W), 51, 40)); C = lay(C, C.mean((0, 1)) * (.72, .66, .60), .30 * dull); R += .16 * dull
        im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)      # scratches and knocks through the varnish
        for _ in range(260): x0, y0, l, w = r.uniform(0, W), r.uniform(0, H), r.exponential(38) + 6, r.normal(0, .35); d.line((x0, y0, x0 + l * np.cos(w), y0 + l * np.sin(w)), fill=int(r.uniform(40, 210)), width=int(r.integers(1, 3)))
        for _ in range(70): x0, y0, q = r.uniform(0, W), r.uniform(0, H), r.uniform(1.5, 5); d.ellipse((x0 - q * 1.5, y0 - q, x0 + q * 1.5, y0 + q), fill=int(r.uniform(90, 230)))
        s = np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), 'f4') / 255; C = lay(C, (.060, .034, .020), .55 * s); G -= .00012 * s; R += .25 * s; out('wood', C, G + .00010 * noise((H, W), 60, 160), R + .02 * fine, .5)
    def vinyl():
        """Dark brown seat covers: fine pebbles, rubbed shiny in broad patches, a few creases"""
        n = 1024; p = noise((n, n), 1, 7); q = noise((n, n), 2, 6); peb = np.minimum(np.abs(p), np.abs(q)); peb = sm(0, .35, peb); big, mid = noise((n, n), 3, 330), noise((n, n), 4, 60); rub = sm(-.8, 2.2, big + .12 * mid)
        cr = np.abs(noise((n, n), 5, 230, 2.4) + .15 * mid); crease = sm(.035, 0, cr) * sm(.2, 1.4, noise((n, n), 6, 260)); c = np.array([.040, .028, .023]) * (.80 + .28 * peb + .07 * mid)[..., None]; c = lay(c, (.078, .060, .050), .17 * rub * peb + .30 * crease); dust = sm(1.4, 3., noise((n, n), 7, 12)); c = lay(c, (.16, .13, .11), .18 * dust)
        out('vinyl', c, .00011 * peb - .00025 * crease + .0009 * noise((n, n), 8, 300) * .5, .50 - .22 * rub + .10 * (1 - peb) + .08 * dust, .5)
    def floor():
        """Ribbed boards, 16 to 64 cm: grey-brown worn wood, dirt black in the grooves, old red paint left beside the ribs, one staggered joint"""
        W, H = 2048, 1024; n = 16; v = np.arange(H)[:, None] / H * n; i = np.floor(v).astype(int)[:, 0]; f = v % 1; r = np.random.default_rng(8); joint = np.array([600 + 40 * (k // 5 % 2) + r.integers(-3, 4) for k in range(n)])[i][:, None]; far = np.array([1500 + 60 * (k // 7 % 2) for k in range(n)])[i][:, None]; X = np.arange(W)[None]
        rib = sm(.10, .24, f) * sm(.97, .83, f); g = noise((W, H), 11, 5, 24).T; g2 = noise((W, H), 12, 16, 12).T; big = noise((H, W), 13, 420); m = noise((H, W), 14, 60); tone = r.normal(0, .10, (n, 3))[i][:, None].mean(-1); j = np.maximum(sm(3.2, 1.2, np.abs(X - joint)), sm(3.2, 1.2, np.abs(X - far)))
        split = sm(1.7, 2.6, g); crown = np.exp(-((f - .54) / .20) ** 2); c = (np.array([.215, .160, .118]) + np.array([.150, .128, .104]) * crown[..., None]) * (1 + tone * .7 + .10 * g2 + .07 * big)[..., None]; c = lay(c, (.105, .072, .052), .45 * sm(.1, 1.9, g) + .4 * split); red = sm(.5, 1.7, big * .8 + .5 * noise((H, W), 15, 130) + .25 * m) * (.35 + .65 * sm(.75, .25, rib + .15 * g2)); c = lay(c, (.17, .040, .036), .55 * red)
        grime = 1 - rib; c = lay(c, (.022, .018, .015), .93 * grime); c = lay(c, (.02, .017, .015), .85 * j); c = lay(c, (.30, .265, .225), .16 * sm(.4, 2., m + .5 * big) * rib); spot = sm(2.6, 3.2, noise((H, W), 16, 11)); tread = sm(.9, 2.2, noise((H, W), 17, 70, 1.6) + .3 * m) * rib; c = lay(c, (.085, .070, .058), .38 * tread); c = lay(c, (.05, .04, .034), .55 * spot)
        out('floor', c, .0042 * rib - .0004 * split - .002 * j + .00015 * g2, .66 + .10 * grime - .10 * sm(.3, 1.6, big), .5)
    def plain():
        """Paint and plastic without a colour of their own (corner colour gives it): hand marks, dust, small knocks"""
        n = 1024; b, m, f = noise((n, n), 31, 330), noise((n, n), 32, 60), noise((n, n), 33, 4); a = .05 * sm(.5, 2.3, b + .35 * m) + .03 * sm(1., 2.6, m); c = np.ones((n, n, 3)) * (.93 + .012 * f + .02 * b)[..., None]; c = lay(c, (.42, .34, .25), a); k = sm(3.1, 3.6, noise((n, n), 34, 9) + .3 * m); c = lay(c, (.30, .26, .21), .35 * k); run = sm(1.4, 2.8, noise((n, n), 35, 14, 16)); c = lay(c, (.45, .38, .29), .05 * run)
        out('plain', c, .00012 * noise((n, n), 36, 120) + .00003 * noise((n, n), 37, 7) - .0002 * k, .74 + .5 * a + .16 * k + .06 * np.clip(m, -1, 2), .5)
    def metal():
        n = 512; s = noise((n, n), 41, 2.2, 30); b, m = noise((n, n), 42, 200), noise((n, n), 43, 26); smear = sm(.2, 2., b + .5 * m); pit = sm(2.7, 3.3, noise((n, n), 44, 5)); c = np.ones((n, n, 3)) * (.95 + .02 * s)[..., None]; c = lay(c, (.55, .48, .40), .16 * smear + .5 * pit); out('metal', c, .000006 * s, .36 + .18 * smear + .035 * s + .3 * pit, .5, 1.)
    def lamp():
        """Four milky panels, one below the other, two tubes behind each: brighter along the tubes, one tube tired, yellow and dusty towards the frame, dead flies at the bottom"""
        h, w = 128, 512; y, x = np.mgrid[:h, :w]; u, v = (x + .5) / w, (y + .5) / h; e = np.minimum(np.minimum(u, 1 - u) * 1.6, np.minimum(v, 1 - v)); out_ = []
        for k, (p, q) in enumerate(((1, .95), (.95, .62), (.85, .92), (1, .80))):
            end = sm(.02, .12, u) * sm(.98, .88, u); t = (p * np.exp(-((v - .30) / .10) ** 2) + q * np.exp(-((v - .70) / .10) ** 2)) * end; g = (.70 + .12 * np.exp(-((v - .5) / .4) ** 2) + .16 * t) * (.80 + .20 * sm(0, .16, e)); n, m = noise((h, w), 51 + k, 90), noise((h, w), 61 + k, 9); dust = sm(.32, .0, e + .02 * n) * .14; fly = sm(2.7, 3.3, noise((h, w), 71 + k, 5)) * sm(.80, .95, v)
            g = g * (1 + .010 * n + .006 * m) * (1 - dust) * (1 - .6 * fly); out_.append(np.dstack([g, g * (.99 - .14 * dust), g * (.95 - .55 * dust)]))
        T.save('lamp_c', T.lin(np.clip(np.concatenate(out_), 0, 1)), 88)
    def glass():
        h, w = 256, 512; s = sm(.7, 2.4, noise((h, w), 120, 30, 5) + .5 * noise((h, w), 121, 7, 8)); d = sm(.9, 2.6, noise((h, w), 122, 23) + .4 * noise((h, w), 123, 5)); y, x = np.mgrid[:h, :w]; edge = np.minimum(np.minimum(x, w - 1 - x) / w * 2, np.minimum(y, h - 1 - y) / h); a = .006 + (.10 * s + .08 * d) * sm(.22, .02, edge); assert a.mean() < .03, a.mean(); T.save('glass_c', Image.fromarray((np.dstack([T.lin(np.ones((h, w, 3)) * (.40, .40, .39)), a]) * 255 + .5).astype('u1'), 'RGBA'), 88)
    def note():
        FUT, HEL = '/System/Library/Fonts/Supplemental/Futura.ttc', '/System/Library/Fonts/Helvetica.ttc'; F = lambda f, s, i=0: ImageFont.truetype(f, int(s), index=i); W, H = NOTE; im = Image.new('RGBA', (W * 2, H * 2), (60, 34, 14, 0)); d = ImageDraw.Draw(im); INK, WH = (36, 14, 6, 255), (240, 241, 240, 255); BLUE, RED, YEL = (28, 78, 160, 255), (190, 34, 38, 255), (236, 208, 44, 255)
        def at(n): x, y, w, h = REG[n]; return 2 * x, 2 * y, 2 * w, 2 * h
        def word(x, y, t, k, c, i=1, a='mm', f=HEL): d.text((x, y), t, font=F(f, k, i), fill=c, anchor=a)
        def card(n, c, r=0): x, y, w, h = at(n); d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, fill=c); return x, y, w, h
        def roofs(x, y, n, a0, a1, seed):      # rows of small houses climbing a hill
            r = np.random.default_rng(seed)
            for q in np.sort(r.uniform(0, 1, n)): a = x + (a0 + (a1 - a0) * r.uniform()) ; b = y - 40 * r.uniform() + 120 * q; k = r.uniform(34, 56); d.rectangle((a, b, a + k, b + 62), fill=tuple(int(v) for v in r.choice([(246, 236, 220), (240, 206, 190), (232, 218, 170), (222, 226, 226)])) + (255,)); d.polygon([(a - 4, b), (a + k / 2, b - 20), (a + k + 4, b)], fill=(182, 84, 60, 255)); [d.rectangle((a + v, b + 20, a + v + 7, b + 34), fill=(96, 84, 92, 255)) for v in (8, k - 16)]
        x, y, w, h = card('poster', (236, 196, 190, 255)); d.ellipse((x + 640, y + 60, x + 800, y + 220), fill=(250, 224, 180, 255)); d.ellipse((x - 260, y + 300, x + 560, y + 1100), fill=(196, 138, 128, 255)); d.ellipse((x + 330, y + 250, x + 1330, y + 1200), fill=(170, 112, 112, 255)); roofs(x + 40, y + 400, 20, 0, 430, 3); roofs(x + 520, y + 370, 24, 0, 380, 4); d.rectangle((x, y + 575, x + w, y + h), fill=(122, 84, 96, 255)); word(x + 230, y + 100, 'Lisboa', 110, (112, 40, 52, 255)); word(x + 250, y + 185, 'a pé, sem pressa', 46, (112, 40, 52, 255), 0); word(x + w / 2, y + 616, 'passeios de bairro ao sábado', 40, (250, 236, 226, 255), 0)
        d.rectangle((x + w, y - 8, x + w + 16, y + h + 8), fill=(0, 0, 0, 0)); d.rectangle((x - 16, y + h, x + w + 16, y + h + 24), fill=(0, 0, 0, 0)); d.rectangle((x, y, x + w - 1, y + h - 1), outline=(236, 233, 226, 255), width=18)
        x, y, w, h = card('poster2', (232, 233, 230, 255)); d.rectangle((x, y, x + w, y + 120), fill=(36, 92, 158, 255)); word(x + w / 2, y + 62, 'INFORMAÇÃO', 70, WH)
        for i, t in enumerate(('Valide sempre o seu título de transporte.', 'Conserve-o até ao fim da viagem.', 'Ceda o lugar a quem mais precisa.', 'Não fale com o guarda-freio em andamento.', 'Segure-se bem durante a viagem.', 'Perdeu alguma coisa? Fale connosco.')): d.ellipse((x + 50, y + 172 + 58 * i, x + 66, y + 188 + 58 * i), fill=(36, 92, 158, 255)); word(x + 90, y + 180 + 58 * i, t, 36, (50, 54, 60, 255), 0, 'lm')
        d.rectangle((x + 40, y + 540, x + w - 40, y + 620), fill=YEL); word(x + w / 2, y + 580, 'Obrigado pela sua ajuda', 42, (40, 36, 20, 255))
        x, y, w, h = card('poster3', (238, 232, 214, 255)); d.rectangle((x, y, x + w, y + 420), fill=(74, 138, 168, 255)); d.polygon([(x, y + 420), (x, y + 300), (x + 260, y + 210), (x + 520, y + 310), (x + 760, y + 240), (x + w, y + 330), (x + w, y + 420)], fill=(204, 126, 72, 255)); r = np.random.default_rng(1)
        for i in range(34): a, b = x + r.uniform(0, w - 70), y + r.uniform(300, 400); d.rectangle((a, b, a + 54, y + 420), fill=(int(r.uniform(215, 245)), int(r.uniform(205, 232)), int(r.uniform(180, 215)), 255)); d.polygon([(a - 5, b), (a + 27, b - 22), (a + 59, b)], fill=(178, 78, 48, 255))
        word(x + w / 2, y + 500, 'Miradouros da cidade', 74, (52, 58, 66, 255)); word(x + w / 2, y + 585, 'um roteiro para o fim de semana', 40, (90, 92, 94, 255), 0)
        x, y, w, h = card('exit', BLUE, 16); word(x + w / 2, y + 130, 'SAÍDA', 124, WH); word(x + w / 2, y + 260, 'EXIT', 88, WH, 0)
        x, y, w, h = card('hand', BLUE, 20)      # a hand from the left holds a card to the reader: four fingers behind it, the thumb in front
        def line(P, k, c): P = [(x + a, y + b) for a, b in P]; d.line(P, fill=c, width=k, joint='curve'); [d.ellipse((a - k / 2, b - k / 2, a + k / 2, b + k / 2), fill=c) for a, b in P]
        for a, b, a2, b2 in ((150, 196, 262, 150), (160, 238, 292, 204), (160, 280, 296, 262), (150, 320, 270, 318)): line([(a, b), (a2, b2)], 50, BLUE); line([(a, b), (a2, b2)], 38, WH)
        line([(20, 300), (120, 262)], 120, WH); d.polygon([(x, y + 210), (x + 60, y + 214), (x + 60, y + 372), (x, y + 372)], fill=WH); d.line((x + 52, y + 206, x + 66, y + 372), fill=BLUE, width=9)
        Q = [(226, 96), (398, 52), (462, 300), (290, 344)]; line([*Q, Q[0]], 26, BLUE); d.polygon([(x + a, y + b) for a, b in Q], fill=WH); line([(252, 142), (404, 103)], 26, BLUE); line([(290, 232), (336, 220)], 20, BLUE)
        line([(110, 236), (190, 190), (292, 180)], 56, BLUE); line([(100, 240), (190, 190), (288, 180)], 40, WH); [d.arc((x + 440 - q, y + 180 - q, x + 440 + q, y + 180 + q), -48, 22, fill=WH, width=11) for q in (44,)]
        word(x + w / 2, y + 440, 'VALIDE AQUI', 60, WH)
        x, y, w, h = card('nosmoke', RED, 10); d.rectangle((x + 14, y + 14, x + 170, y + h - 14), fill=WH); d.ellipse((x + 32, y + 60, x + 152, y + 180), outline=RED, width=14); d.rectangle((x + 48, y + 112, x + 136, y + 128), fill=(40, 40, 40, 255)); d.line((x + 52, y + 80, x + 132, y + 160), fill=RED, width=14); [word(x + 340, y + 56 + 70 * i, t, 48, WH) for i, t in enumerate(('NÃO FUMAR', 'NO SMOKING', 'OBRIGADO'))]
        for n, top, step, unit_, now in (('dial', 60, 10, 'km/h', 0), ('dial2', 10, 2, 'bar', 6.4)):
            x, y, w, h = at(n); d.ellipse((x, y, x + w, y + h), fill=(16, 16, 17, 255)); d.ellipse((x + 20, y + 20, x + w - 20, y + h - 20), fill=(226, 223, 208, 255)); g = lambda v: np.radians(135 + 270 * v / top); P = lambda v, r: (x + 256 + r * np.cos(g(v)), y + 256 + r * np.sin(g(v)))
            for v in np.arange(0, top + .01, step / 5): d.line((*P(v, 218), *P(v, 186 if abs(v / step - round(v / step)) < .01 else 203)), fill=(20, 20, 20, 255), width=7)
            for v in range(0, top + 1, step): word(*P(v, 148), str(v), 46, (20, 20, 20, 255))
            word(x + 256, y + 380, unit_, 40, (20, 20, 20, 255), 0); d.line((x + 256, y + 256, *P(now, 180)), fill=(170, 24, 20, 255), width=11); d.ellipse((x + 236, y + 236, x + 276, y + 276), fill=(24, 24, 24, 255))
        x, y, w, h = card('keys', (30, 29, 28, 255)); cols = ((200, 40, 34), (222, 178, 40), (60, 150, 74), (226, 226, 220), (40, 40, 42), (40, 90, 170), (226, 226, 220), (200, 40, 34))
        for i in range(16): a, b = x + 70 + 126 * (i % 8), y + 130 + 240 * (i // 8); d.ellipse((a - 42, b - 42, a + 42, b + 42), fill=(150, 148, 142, 255)); d.ellipse((a - 31, b - 31, a + 31, b + 31), fill=(*cols[(i * 5 + i // 8) % 8], 255)); d.ellipse((a - 18, b - 22, a + 2, b - 8), fill=(255, 255, 255, 70)); d.rectangle((a - 46, b + 62, a + 46, b + 88), fill=(214, 212, 200, 255)); word(a, b + 75, ('LUZ', 'PORTA', 'AREIA', 'SINAL', 'AR', 'FAROL', 'TESTE', 'PARAR', 'ESQ.', 'DIR.', 'SALÃO', 'TRAVÃO', 'VENT.', 'LIMPA', 'BUZINA', 'AVISO')[i], 20, (30, 30, 30, 255))
        x, y, w, h = card('grille', (188, 186, 178, 255), 6); [d.rounded_rectangle((x + 34 + 78 * i, y + (36 if i not in (3, 4) else 36 + 90 * k), x + 78 + 78 * i, y + (h - 36 if i not in (3, 4) else 36 + 90 * k + 70)), 20, fill=(14, 12, 11, 255)) for i in range(8) for k in range(3 if i in (3, 4) else 1)]; [d.ellipse((a - 9, b - 9, a + 9, b + 9), fill=(120, 116, 108, 255)) for a in (x + 16, x + w - 16) for b in (y + 16, y + h - 16)]
        x, y, w, h = card('rules', (238, 238, 234, 255)); d.rectangle((x + 8, y + 8, x + w - 8, y + 440), outline=RED, width=14); d.rectangle((x, y + 470, x + w, y + h), fill=YEL)
        for i, (t, k, c) in enumerate((('Por favor!!', 50, (30, 30, 32)), ('Avance no', 82, (30, 30, 32)), ('corredor', 82, (30, 30, 32)), ('Please move', 50, (150, 30, 34)), ('along the car', 50, (150, 30, 34)))): word(x + w / 2, y + (62, 146, 232, 322, 384)[i], t, k, (*c, 255))
        for i, t in enumerate(('Saia do veículo', 'na paragem terminal.', 'Please get off', 'at the last stop.')): word(x + 30, y + 520 + 52 * i, t, 42, (30, 30, 26, 255), 1 if i < 2 else 0, 'lm')
        x, y, w, h = card('valid', (222, 158, 18, 255), 20); d.rounded_rectangle((x + 60, y + 60, x + w - 60, y + 250), 14, fill=(26, 34, 36, 255)); word(x + w / 2, y + 130, 'Aproxime', 48, (150, 220, 190, 255), 0); word(x + w / 2, y + 186, 'o cartão', 48, (150, 220, 190, 255), 0); d.ellipse((x + 90, y + 310, x + w - 90, y + 530), outline=(30, 28, 26, 255), width=14); [d.arc((x + 200 - q, y + 420 - q, x + 200 + q, y + 420 + q), -50, 50, fill=(30, 28, 26, 255), width=10) for q in (26, 52, 78)]
        x, y, w, h = card('plate', (196, 160, 74, 255), 8); d.rounded_rectangle((x + 12, y + 12, x + w - 12, y + h - 12), 6, outline=(60, 44, 14, 255), width=5); [word(x + w / 2, y + 74 + 66 * i, t, k, (60, 44, 14, 255), 1) for i, (t, k) in enumerate((('OFICINAS', 50), ('LISBOA', 50), ('1936', 60)))]
        x, y, w, h = at('number'); word(x + w / 2, y + h / 2, '589', 160, INK, 0, 'mm', FUT)
        x, y, w, h = card('paper', (222, 220, 208, 255)); [word(x + 30, y + 50 + 46 * i, t, 34, (70, 70, 74, 255), 0, 'lm') for i, t in enumerate(('28E  SERVIÇO 07', 'Prazeres   07:12', 'Estrela    07:21', 'Camões     07:34', 'Sé         07:46', 'Graça      07:58', 'M. Moniz   08:06', 'M. Moniz   08:14', 'Graça      08:23', 'Sé         08:35', 'Camões     08:47', 'Estrela    09:00', 'Prazeres   09:09'))]
        x, y, w, h = card('map', (240, 240, 234, 255)); d.rectangle((x, y, x + w, y + 76), fill=(222, 172, 36, 255)); word(x + 24, y + 38, 'Elétricos na cidade', 46, (40, 34, 20, 255), 1, 'lm')      # lines as a plain diagram, stop names real
        for c, P, t in (((214, 64, 40), [(50, 470), (130, 380), (250, 380), (330, 300), (420, 300), (520, 170)], '28'), ((44, 120, 84), [(250, 380), (250, 250), (400, 150), (520, 170)], '12'), ((36, 92, 168), [(40, 560), (200, 520), (330, 470), (330, 300)], '25')):
            q = [(x + a, y + b) for a, b in P]; d.line(q, fill=(*c, 255), width=12, joint='curve'); [d.ellipse((a - 11, b - 11, a + 11, b + 11), fill=WH, outline=(*c, 255), width=5) for a, b in q]; a, b = q[0] if t != '12' else q[1]; d.rounded_rectangle((a - 28, b - 48, a + 28, b - 16), 8, fill=(*c, 255)); word(a, b - 32, t, 28, WH)
        for a, b, t in ((74, 484, 'Prazeres'), (132, 408, 'Estrela'), (214, 414, 'Camões'), (346, 322, 'Baixa'), (436, 326, 'Sé'), (436, 128, 'Graça'), (344, 484, 'Cais do Sodré')): word(x + a, y + b, t, 25, (50, 52, 58, 255), 0, 'lm')
        word(x + 24, y + 604, 'Esquema sem escala', 22, (120, 120, 120, 255), 0, 'lm')
        x, y, w, h = card('notice', (236, 234, 224, 255)); d.rectangle((x, y, x + w, y + 84), fill=(36, 92, 158, 255)); word(x + w / 2, y + 42, 'AVISO', 60, WH)
        for i, (t, k) in enumerate((('Aos sábados de janeiro', 1), ('a carreira 28E termina', 0), ('na Graça às 21:30.', 0), ('Obras na linha.', 0), ('On Saturdays in January', 1), ('the last 28E to Graça', 0), ('leaves at 21:30.', 0))): word(x + 26, y + 134 + 50 * i, t, 35, (44, 46, 52, 255), k, 'lm')
        word(x + w - 24, y + 498, 'Serviço de tráfego', 24, (110, 110, 112, 255), 0, 'rm')
        x, y, w, h = card('screen', (12, 18, 22, 255)); word(x + 24, y + 50, '28E  PRAZERES', 50, (120, 200, 220, 255), 1, 'lm'); [word(x + 24, y + 140 + 60 * i, t, 40, (190, 200, 200, 255), 0, 'lm') for i, t in enumerate(('Próxima: Sé', 'Adiantado 1 min', 'Portas fechadas'))]
        x, y, w, h = at('stop'); d.ellipse((x + 4, y + 4, x + w - 4, y + h - 4), fill=(196, 30, 28, 255)); word(x + w / 2, y + h / 2, 'STOP', 66, WH)
        im = im.resize((W, H), Image.LANCZOS); a = np.asarray(im, 'f4') / 255; n = noise((H, W), 61, 170) + .4 * noise((H, W), 62, 26); a[..., :3] = np.clip(a[..., :3] * (.93 + .035 * n)[..., None] - (0, .01, .03), 0, 1); a = np.maximum(a, 0)
        def patch(n, col, al): x, y, w, h = REG[n]; a[y:y + h, x:x + w] = np.concatenate([np.broadcast_to(np.asarray(col, 'f4'), (h, w, 3)), np.clip(al, 0, 1)[..., None]], -1)
        for i, n in enumerate(('rub', 'rub2')): x, y, w, h = REG[n]; v = 1 - (np.arange(h)[:, None] + .5) / h; u = np.abs(np.linspace(-1, 1, w))[None]; patch(n, (.52, .38, .24), .34 * sm(.30, 1.0, v * .75 + .08 * noise((h, w), 70 + i, 150)) * sm(1, .75, u))
        x, y, w, h = REG['smudge']; v = (np.arange(h)[:, None] + .5) / h; u = np.abs(np.linspace(-1, 1, w))[None]; low = v ** 1.6; patch('smudge', (.72, .71, .67), (.05 * low * (.6 + .4 * noise((h, w), 75, 60)) + .10 * sm(.9, 2, noise((h, w), 76, 34, 1.8)) * low + .10 * sm(.86, 1, v)) * sm(0, .12, v) * (.75 + .25 * u))
        x, y, w, h = REG['grime']; q = np.hypot(*np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))); patch('grime', (.10, .085, .07), .72 * sm(1., .15, q + .16 * noise((h, w), 77, 40)) * sm(1, .85, q))
        T.save('note_c', Image.fromarray((a * 255 + .5).astype('u1'), 'RGBA'), 80, 84)
    jobs = dict(wood=wood, vinyl=vinyl, floor=floor, plain=plain, metal=metal, note=note, lamp=lamp, glass=glass)
    for k in sys.argv[1:] or jobs: jobs[k]()
if __name__ == '__main__': main()
