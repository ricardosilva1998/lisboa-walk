# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the inside of the long tram: uv run --with numpy --with pillow python parts/vehicles/inside/tram15/pictures.py
One sheet for everything solid: bands that repeat along u (cloth, floor, ceiling with holes, paint, ribs, metal) and one band with signs. All drawn here, nothing copied; stop names real, all else invented"""
import pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1])); OUT = HERE / 'tex'
N = 2048; PAD = 8
BAND = dict(note=(0, 512, 0), cloth=(512, 512, 1180), floor=(1024, 384, 800), perf=(1408, 256, 800), plain=(1664, 256, 800), rib=(1920, 64, 800), metal=(1984, 64, 800))      # first row, rows, pixels in a metre
REG = dict(route=(8, 8, 1000, 120), led=(8, 140, 620, 56), tickets=(1020, 8, 150, 210), machine=(1180, 8, 190, 290), poster=(1380, 8, 320, 210), rules=(1710, 8, 300, 210), desk=(8, 208, 560, 190), dial=(580, 208, 190, 190), priority=(780, 140, 110, 110), hammer=(900, 140, 100, 110), nosmoke=(780, 262, 150, 76), button=(940, 262, 76, 76), doors=(1020, 230, 150, 76), number=(1020, 316, 150, 60), poster2=(1380, 230, 320, 210), screen=(1710, 230, 200, 130), exit=(1710, 370, 150, 76), grime=(8, 408, 420, 96), scuff=(440, 408, 420, 96), step=(870, 400, 500, 30))      # x, y, width, height
def place(name, u, v):
    """Corner of the sheet for a point of a sign, u to the right, v up, both 0 to 1"""
    x, y, w, h = REG[name]; return (x + u * w) / N, 1 - (y + (1 - v) * h) / N
def main():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    from tex import noise, sm, normal, lin
    C, R, M, G = np.zeros((N, N, 3)), np.full((N, N), .6), np.zeros((N, N)), np.zeros((N, N)); lay = lambda c, q, a: c + (np.array(q) - c) * np.clip(a, 0, 1)[..., None]; code = lambda im: ((np.asarray(im.convert('RGB'), 'f4') / 255 + .055) / 1.055) ** 2.4
    def put(name, c, rough, height=0., metal=0.):
        """A band; its first and last rows repeat what lies on the other side, for the smaller copies of the picture"""
        y, h, _ = BAND[name]; i = np.clip(np.arange(h), PAD, h - 1 - PAD); s = slice(y, y + h); C[s] = c[i]; R[s] = np.broadcast_to(rough, (h, N))[i]; G[s] = np.broadcast_to(height, (h, N))[i]; M[s] = metal
    # cloth, as on Commons photo 1 (only looked at): midnight blue, a faint net, thin coloured lines with stops, crossings and gaps. Drawn by hand, so no line is quite straight
    h = 512; r = np.random.default_rng(11); im = Image.new('RGB', (N * 2, h * 2), (13, 15, 43)); d = ImageDraw.Draw(im)
    def line(p, c, w):
        for _ in range(2): p = [p[0], *(q for a, b in zip(p, p[1:]) for q in (a * .9 + b * .1, a * .1 + b * .9)), p[-1]]      # corners rounded
        for o in (-2 * N, 0, 2 * N): d.line([(x + o, y) for x, y in p], fill=c, width=w, joint='curve')
    def ring(p, q, c, w):
        for o in (-2 * N, 0, 2 * N): d.ellipse((p[0] + o - q, p[1] - q, p[0] + o + q, p[1] + q), fill=(13, 15, 43), outline=c, width=w)
    def walk(p, a, k, step):
        P = [np.array(p, float)]
        for _ in range(k): w = a * np.pi / 4 + .35 + r.normal(0, .07); P.append(P[-1] + r.uniform(.45, 1.25) * step * np.array([np.cos(w), np.sin(w)])); a += r.choice([-1, 0, 1])
        return P
    at = lambda: (r.uniform(0, 2 * N), r.uniform(0, 2 * h))
    for c, n, w in (((20, 24, 64), 110, 11), ((25, 31, 80), 60, 9)):
        for _ in range(n): line(walk(at(), r.integers(8), 5, 120), c, w)
    for c, n in (((114, 26, 36), 26), ((44, 98, 42), 24), ((148, 58, 32), 30)):
        for _ in range(n):
            P = walk(at(), r.integers(8), r.integers(1, 5), 105); line(P, c, 13)
            if r.random() < .5: e = P[-1] - P[-2]; e /= np.hypot(*e); line([P[-1] + e * 22, P[-1] + e * r.uniform(55, 110)], c, 13)      # goes on after a gap
            if len(P) > 2: ring(P[1], 11, c, 7)
    for _ in range(11):
        c, p = (148, 58, 32), np.array(at()); a = r.integers(8); [line(walk(p, a + k, r.integers(2, 4), 110), c, 13) for k in (0, 2, 5, 7)[:r.integers(3, 5)]]; ring(p, r.uniform(28, 40), c, 12)
    c = code(im.resize((N, h), Image.LANCZOS)); weave = noise((h, N), 21, 3.2); fluff = noise((h, N), 23, 14); c = c * (1 + .16 * weave + .05 * fluff)[..., None]; c = lay(c, (.050, .050, .062), .06 + .05 * sm(1, 2.5, fluff)); put('cloth', c, .86, .00010 * weave)
    # floor: speckled grey sheet, fine and even: what is worn or dirty comes from the corner colours, or it would come back every half metre
    h = 384; f, s1, s2 = (noise((h, N), 31 + i, w) for i, w in enumerate((2.4, 3.4, 3.4))); drag = noise((N, h), 34, 3, 60).T; c = np.array([.222, .217, .196]) * (1 + .10 * f + .035 * drag)[..., None]; c = lay(c, (.52, .51, .47), .75 * sm(1.6, 2.1, s1)); c = lay(c, (.045, .045, .045), .75 * sm(1.6, 2.1, s2)); im = Image.new('L', (N, h)); d = ImageDraw.Draw(im)
    for _ in range(40): x, y, l, a = r.uniform(0, N), r.uniform(0, h), r.uniform(12, 70), r.normal(0, .5); d.line((x, y, x + l * np.cos(a), y + l * np.sin(a)), fill=int(r.uniform(40, 170)), width=int(r.integers(1, 4)))
    k = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), 'f4') / 255; c = lay(c, (.035, .033, .032), .30 * k); put('floor', c, .58 + .05 * f, .00003 * f)
    # ceiling and speaker plates: rows of holes, one every centimetre
    h = 256; y, x = np.mgrid[:h, :N]; hole = sm(2.6, 1.7, np.hypot(x % 8 - 3.5, (y - PAD) % 8 - 3.5)); c = np.array([.80, .79, .74]) * (1 + .02 * noise((h, N), 42, 40))[..., None]; c = lay(c, (.07, .07, .065), .80 * hole); put('perf', c, .5, -.0004 * hole)
    # paint: nearly white, the corner colour gives the tint. No stains and knocks: the band is 30 cm high and comes back up to the ceiling
    f = noise((h, N), 53, 4); c = np.ones((h, N, 3)) * (.93 + .012 * f)[..., None]; put('plain', c, .45 + .02 * f, .00004 * noise((h, N), 55, 7))
    h = 64; t = (np.arange(N) % 8) / 8; w = np.broadcast_to(sm(.0, .2, t) * sm(.75, .55, t), (h, N)); c = np.array([.42, .42, .40]) * (.16 + .84 * w)[..., None]; put('rib', c, .4, .003 * w)
    s = noise((N, h), 61, 2.2, 30).T; put('metal', np.ones((h, N, 3)) * (.80 + .02 * s)[..., None], .30 + .04 * s + .10 * sm(.5, 2, noise((h, N), 62, 60)), 0., 1.)
    # signs, drawn twice as large
    HEL = '/System/Library/Fonts/Helvetica.ttc'; im = Image.new('RGB', (2 * N, 1024), (198, 196, 184)); d = ImageDraw.Draw(im); INK, WH, BLUE, YEL, RED = (34, 36, 44), (240, 240, 236), (24, 58, 140), (240, 184, 20), (186, 30, 34)
    word = lambda x, y, t, s, c=INK, bold=1, a='mm': d.text((2 * x, 2 * y), t, font=ImageFont.truetype(HEL, int(2 * s), index=bold), fill=c, anchor=a)
    def card(n, c): x, y, w, h = REG[n]; d.rectangle((2 * x - 8, 2 * y - 8, 2 * (x + w) + 8, 2 * (y + h) + 8), fill=c); return x, y, w, h
    x, y, w, h = card('route', (232, 231, 222)); word(x + 44, y + 60, '15E', 38, RED); S = ('Pç. Figueira', 'Pç. Comércio', 'Cais do Sodré', 'Santos', 'Alcântara', 'Belém', 'Pedrouços', 'Algés'); d.line((2 * (x + 120), 2 * (y + 78), 2 * (x + 960), 2 * (y + 78)), fill=RED, width=12)
    for i, t in enumerate(S): q = x + 120 + i * 120; d.ellipse((2 * q - 18, 2 * (y + 78) - 18, 2 * q + 18, 2 * (y + 78) + 18), fill=WH, outline=RED, width=6); word(q, y + (44 if i % 2 else 108), t, 17, INK, 0)
    x, y, w, h = card('led', (26, 6, 8)); q = Image.new('L', (w // 4, h // 4)); ImageDraw.Draw(q).text((w // 8, h // 8), '15E   PRÓXIMA PARAGEM', font=ImageFont.truetype(HEL, 11, index=1), fill=255, anchor='mm'); q = np.asarray(q)      # one dot every four pixels
    for j, i in np.argwhere(np.ones_like(q)): on = q[j, i] > 110; d.ellipse((2 * (x + 4 * i) + 1, 2 * (y + 4 * j) + 1, 2 * (x + 4 * i) + 6, 2 * (y + 4 * j) + 6), fill=(255, 60, 30) if on else (48, 10, 12))
    x, y, w, h = card('tickets', YEL); d.rounded_rectangle((2 * x + 14, 2 * y + 14, 2 * (x + w) - 14, 2 * (y + h) - 14), 14, fill=(222, 221, 210)); word(x + 75, y + 40, 'BILHETES', 24, (84, 88, 100)); word(x + 75, y + 66, 'TICKETS', 20, (84, 88, 100), 0); d.polygon([(2 * (x + a), 2 * (y + b)) for a, b in ((55, 86), (95, 86), (95, 124), (116, 124), (75, 160), (34, 124), (55, 124))], fill=YEL); word(x + 75, y + 178, 'SÓ MOEDAS', 13, (84, 88, 100)); word(x + 75, y + 193, 'COINS ONLY', 11, (84, 88, 100), 0)
    x, y, w, h = card('machine', (212, 150, 14)); d.rounded_rectangle((2 * (x + 18), 2 * (y + 18), 2 * (x + 172), 2 * (y + 118)), 16, fill=(26, 32, 34)); d.rectangle((2 * (x + 30), 2 * (y + 30), 2 * (x + 160), 2 * (y + 106)), fill=(74, 104, 92)); word(x + 95, y + 52, 'Escolha o bilhete', 14, (18, 30, 26)); word(x + 95, y + 80, 'Select your ticket', 12, (18, 30, 26), 0)
    for i in range(6): a, b = x + 24 + 50 * (i % 3), y + 132 + 32 * (i // 3); d.rounded_rectangle((2 * a, 2 * b, 2 * (a + 42), 2 * (b + 24)), 8, fill=(220, 220, 212)); word(a + 21, b + 12, str(i + 1), 14)
    d.rounded_rectangle((2 * (x + 24), 2 * (y + 210), 2 * (x + 74), 2 * (y + 268)), 8, fill=(150, 150, 146)); d.rectangle((2 * (x + 46), 2 * (y + 220), 2 * (x + 51), 2 * (y + 246)), fill=(10, 10, 10)); d.rounded_rectangle((2 * (x + 96), 2 * (y + 204), 2 * (x + 170), 2 * (y + 274)), 12, fill=(18, 18, 20))
    x, y, w, h = card('poster', (238, 236, 226)); d.rectangle((2 * x, 2 * y, 2 * (x + w), 2 * (y + 132)), fill=(150, 190, 206)); d.ellipse((2 * (x + 230), 2 * (y + 18), 2 * (x + 278), 2 * (y + 66)), fill=(250, 226, 160)); d.rectangle((2 * x, 2 * (y + 100), 2 * (x + w), 2 * (y + 132)), fill=(54, 104, 132)); d.polygon([(2 * (x + a), 2 * (y + b)) for a, b in ((60, 100), (190, 100), (176, 116), (74, 116))], fill=(214, 90, 40)); d.polygon([(2 * (x + a), 2 * (y + b)) for a, b in ((122, 28), (122, 96), (76, 96))], fill=WH); d.polygon([(2 * (x + a), 2 * (y + b)) for a, b in ((128, 40), (128, 96), (168, 96))], fill=WH); word(x + 160, y + 156, 'O rio ao domingo', 27, (28, 62, 90)); word(x + 160, y + 188, 'passeios à beira-Tejo', 18, INK, 0)
    x, y, w, h = card('poster2', (196, 74, 46)); [d.rectangle((2 * (x + 24 + 34 * i), 2 * (y + 120 - k), 2 * (x + 52 + 34 * i), 2 * (y + 130)), fill=c) for i, (k, c) in enumerate(zip((52, 78, 60, 92, 48, 84, 66, 74), ((244, 214, 150), (238, 238, 230), (120, 168, 180), (244, 190, 110), (238, 238, 230), (216, 226, 200), (244, 214, 150), (120, 168, 180))))]; word(x + 160, y + 156, 'Feira de bairro', 28, WH); word(x + 160, y + 186, 'primeiro sábado do mês', 17, WH, 0)
    x, y, w, h = card('rules', (236, 236, 230)); d.rectangle((2 * x, 2 * y, 2 * (x + w), 2 * (y + 40)), fill=BLUE); word(x + 150, y + 21, 'INFORMAÇÃO', 22, WH)
    for i, t in enumerate(('Valide sempre o seu título.', 'Dê o seu lugar a quem precisa.', 'Deixe sair antes de entrar.', 'Segure-se durante a viagem.', 'Cuidado com os carteiristas.', 'Beware of pickpockets.')): word(x + 18, y + 62 + 25 * i, t, 17, INK, 0, 'lm')
    x, y, w, h = card('desk', (24, 26, 28))
    for i in range(24): a, b = x + 30 + 44 * (i % 12), y + 40 + 60 * (i // 12); d.ellipse((2 * a - 26, 2 * b - 26, 2 * a + 26, 2 * b + 26), fill=[(200, 40, 36), (40, 150, 70), (225, 225, 220), (230, 180, 40), (50, 90, 180), (70, 72, 76)][(i * 5 + i // 7) % 6], outline=(130, 130, 130), width=5); d.rectangle((2 * a - 30, 2 * b + 34, 2 * a + 30, 2 * b + 46), fill=(190, 190, 184))
    d.rounded_rectangle((2 * (x + 30), 2 * (y + 140), 2 * (x + 250), 2 * (y + 180)), 8, fill=(60, 84, 74)); word(x + 140, y + 160, '15E  07:42', 24, (14, 24, 20)); [d.rectangle((2 * (x + 290 + 40 * i), 2 * (y + 142), 2 * (x + 312 + 40 * i), 2 * (y + 178)), fill=(62, 64, 68)) for i in range(6)]
    x, y, w, h = card('dial', (30, 32, 34)); a, b = 2 * x + 190, 2 * y + 190; d.ellipse((a - 180, b - 180, a + 180, b + 180), fill=(18, 18, 20), outline=(150, 150, 150), width=8)
    for i in range(8): t = np.radians(225 - 270 * i / 7); d.line((a + 140 * np.cos(t), b - 140 * np.sin(t), a + 168 * np.cos(t), b - 168 * np.sin(t)), fill=WH, width=7); word(x + 95 + 54 * np.cos(t), y + 95 - 54 * np.sin(t), str(i * 10), 17, WH)
    t = np.radians(150); d.line((a, b, a + 130 * np.cos(t), b - 130 * np.sin(t)), fill=(230, 90, 40), width=9); d.ellipse((a - 18, b - 18, a + 18, b + 18), fill=(90, 90, 90)); word(x + 95, y + 136, 'km/h', 13, WH, 0)
    x, y, w, h = card('priority', BLUE); e = lambda a, b, q, c=WH: d.ellipse((2 * (x + a - q), 2 * (y + b - q), 2 * (x + a + q), 2 * (y + b + q)), fill=c); e(48, 22, 10); d.line([(2 * (x + a), 2 * (y + b)) for a, b in ((48, 38), (50, 64), (74, 66), (80, 92))], fill=WH, width=26, joint='curve'); d.line([(2 * (x + 32), 2 * (y + 46)), (2 * (x + 32), 2 * (y + 78)), (2 * (x + 62), 2 * (y + 80))], fill=WH, width=8)
    x, y, w, h = card('hammer', RED); word(x + 50, y + 90, 'EMERGÊNCIA', 14, WH); d.line((2 * (x + 28), 2 * (y + 66), 2 * (x + 66), 2 * (y + 30)), fill=WH, width=12); d.line((2 * (x + 54), 2 * (y + 16), 2 * (x + 80), 2 * (y + 44)), fill=WH, width=26)
    x, y, w, h = card('nosmoke', WH); d.ellipse((2 * (x + 8), 2 * (y + 8), 2 * (x + 68), 2 * (y + 68)), outline=RED, width=12); d.rectangle((2 * (x + 22), 2 * (y + 34), 2 * (x + 54), 2 * (y + 42)), fill=INK); d.line((2 * (x + 18), 2 * (y + 18), 2 * (x + 58), 2 * (y + 58)), fill=RED, width=12); word(x + 109, y + 28, 'NÃO', 18, RED); word(x + 109, y + 50, 'FUMAR', 18, RED)
    x, y, w, h = card('button', YEL); d.ellipse((2 * x + 18, 2 * y + 18, 2 * x + 134, 2 * y + 134), fill=RED); word(x + 38, y + 38, 'STOP', 16, WH)
    x, y, w, h = card('doors', YEL); word(x + 75, y + 24, 'NÃO SE ENCOSTE', 15); word(x + 75, y + 42, 'ÀS PORTAS', 15); word(x + 75, y + 61, 'Do not lean on doors', 11, INK, 0)
    x, y, w, h = card('number', (222, 221, 210)); word(x + 75, y + 30, '512', 40); x, y, w, h = card('exit', BLUE); word(x + 75, y + 28, 'SAÍDA', 30, WH); word(x + 75, y + 57, 'EXIT', 18, WH, 0); x, y, w, h = card('screen', (16, 20, 24)); d.rectangle((2 * x + 16, 2 * y + 16, 2 * (x + w) - 16, 2 * (y + h) - 16), fill=(44, 92, 110)); word(x + 100, y + 64, '07:42', 34, WH)
    x, y, w, h = card('step', YEL)
    for n, q in (('grime', (74, 68, 58)), ('scuff', (150, 146, 134))): card(n, q)
    c = code(im.resize((N, 512), Image.LANCZOS)); C[:512] = c * (1 + .02 * noise((512, N), 71, 30))[..., None]; x, y, w, h = REG['led']; R[:512] = .55
    img = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')); half = lambda a: np.asarray(a, 'f4').reshape(N // 2, 2, N // 2, 2, -1).mean((1, 3)); OUT.mkdir(exist_ok=True); n = half(normal(G, 1 / 800)); orm = half(np.dstack([np.full((N, N), .5), R, M]))
    for name, a, q in (('skin_c', lin(np.clip(C, 0, 1)), 78), ('skin_n', n, 80), ('skin_orm', orm, 80)): img(a).save(OUT / f'{name}.webp', quality=q, method=5); print(name, (OUT / f'{name}.webp').stat().st_size // 1000, 'KB')
    y, x = np.mgrid[:64, :256]; t = np.abs((y + .5) / 64 - .5) * 2; g = (.80 + .20 * np.exp(-(t / .5) ** 2)) * (1 - .25 * np.exp(-((x % 256 - 1) / 3.) ** 2)); img(lin(np.dstack([g, g * .99, g * .95]))).save(OUT / 'lamp_c.webp', quality=88)      # one cover of the lamp strip, dark joint at its end
if __name__ == '__main__': main()
