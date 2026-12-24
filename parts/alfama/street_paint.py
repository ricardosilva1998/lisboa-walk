# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One picture for everything street.py puts on the house fronts at eye level, painted by rule, no photo pixels -> tex/street_{c,n,m}.webp, data/street_cells.json.   $U parts/alfama/street_paint.py
Colour 2048 with holes, relief 1024, roughness 512. Cells that repeat carry 16 px of their own other side round them, so that no neighbour shines in from afar."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from paint import HERE, TEX, P, noise, step, rgb
from scipy import ndimage as nd
N = 2048; C = np.full((N, N, 3), .5, np.float32); A = np.ones((N, N), np.float32); Z = np.zeros((N, N, 2), np.float32); R = np.full((N, N), .9, np.float32); CELL = {}
def put(name, x, y, c, z=None, a=None, rough=.9, gut=0):
    """c (h, w, 3), first row = top. z: height in pixels of the picture."""
    h, w = c.shape[:2]; pad = lambda q: np.pad(q, ((gut, gut), (gut, gut)) + ((0, 0),)*(q.ndim - 2), 'wrap'); s = np.s_[y:y + h + 2*gut, x:x + w + 2*gut]; C[s] = pad(c); R[s] = pad(np.broadcast_to(np.asarray(rough, np.float32), (h, w)))
    if a is not None: A[s] = a
    if z is not None: q = np.pad(z, max(gut, 1), 'wrap' if gut else 'edge'); g = np.stack([(np.roll(q, -1, 1) - np.roll(q, 1, 1))/2, (np.roll(q, 1, 0) - np.roll(q, -1, 0))/2], -1); Z[s] = g if gut else g[1:-1, 1:-1]
    e = 0 if gut else 2; CELL[name] = [round(v/N, 6) for v in (x + gut + e, N - (y + gut + h - e), x + gut + w - e, N - (y + gut + e))]      # u0, v0, u1, v1
def draw(w, h, bg, f, S=4):
    im = Image.new('RGB', (w*S, h*S), bg); f(ImageDraw.Draw(im), S); return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32)/255
# ---- tiles of 14 cm, 8 x 8 in a cell of 1.12 m; own drawings after common Lisbon kinds
def tiles(name, x, y, seed, paint, bg):
    r = np.random.default_rng(seed); q = 60; t = draw(q, q, bg, paint); out = np.tile(t, (8, 8, 1)); k = np.repeat(np.repeat(r.normal(1, .035, (8, 8, 1)), q, 0), q, 1)*np.repeat(np.repeat(r.normal(1, .010, (8, 8, 3)), q, 0), q, 1); out = out*k
    yy, xx = np.mgrid[0:480, 0:480]; e = np.minimum.reduce([xx % q, yy % q, q - 1 - xx % q, q - 1 - yy % q]) + noise(480, 480, 9, r, 2)*.35; joint = step(e, 1.6, .4)[..., None]; out = out*(1 - joint) + rgb('8a8172')*joint; rough = .20 + .6*joint[..., 0]; z = -1.2*joint[..., 0] + np.repeat(np.repeat(r.normal(0, .5, (8, 8)), q, 0), q, 1)*(xx % q - q/2)/q
    chip = step(noise(480, 480, 26, r, 3) + .9*step(e, 7, 0), 1.75, 1.95)[..., None]; out = out*(1 - chip) + rgb('b79c7c')*(.9 + .1*noise(480, 480, 5, r, 2)[..., None])*chip; rough = np.maximum(rough, .9*chip[..., 0]); z = z - 1.6*chip[..., 0]
    dirt = step(noise(480, 480, 160, r, 4), .1, 1.8)[..., None]; put(name, x, y, out*(1 - .22*dirt*np.array([.8, 1, 1.25])), z, rough=rough, gut=16)
def star(d, S, blue=(38, 66, 134), pale=(138, 160, 200)):
    q = 60*S; c = q/2; d.polygon([(c, 0), (c*1.22, c*.78), (q, c), (c*1.22, c*1.22), (c, q), (c*.78, c*1.22), (0, c), (c*.78, c*.78)], fill=pale); d.ellipse([c*.62, c*.62, c*1.38, c*1.38], fill=blue); d.ellipse([c*.82, c*.82, c*1.18, c*1.18], fill=(236, 232, 214))
    for i in (0, 1):
        for j in (0, 1): d.pieslice([i*q - .42*c, j*q - .42*c, i*q + .42*c, j*q + .42*c], 0, 360, fill=blue); d.ellipse([i*q - .2*c, j*q - .2*c, i*q + .2*c, j*q + .2*c], fill=(226, 228, 220))
def green(d, S):
    q = 60*S; c = q/2; d.polygon([(0, 0), (c, 0), (0, c)], fill=(58, 104, 84)); d.polygon([(q, q), (c, q), (q, c)], fill=(58, 104, 84)); d.polygon([(c, 0), (q, 0), (q, c), (c, q), (0, q), (0, c)], outline=(110, 146, 122), width=2*S); d.line([(0, q), (q, 0)], fill=(126, 160, 136), width=5*S); d.ellipse([c - 7*S, c - 7*S, c + 7*S, c + 7*S], fill=(206, 176, 92))
def ochre(d, S):
    q = 60*S; c = q/2; o, b = (204, 152, 62), (52, 78, 134); d.arc([-c, -c, c, c], 0, 90, fill=o, width=7*S); d.arc([c, c, q + c, q + c], 180, 270, fill=o, width=7*S); d.polygon([(c, c*.45), (c*1.55, c), (c, c*1.55), (c*.45, c)], fill=b); d.ellipse([c*.8, c*.8, c*1.2, c*1.2], fill=o)
    for i, j in ((0, 1), (1, 0)): d.polygon([(i*q, j*q), (i*q + (1 - 2*i)*.5*c, j*q), (i*q, j*q + (1 - 2*j)*.5*c)], fill=b)
def lines(d, S):
    q = 60*S; b = (92, 122, 168)
    for k in (.18, .5, .82): d.line([(k*q, 0), (k*q, q)], fill=b, width=(3 if k != .5 else 9)*S)
    d.ellipse([.34*q, .34*q, .66*q, .66*q], fill=(228, 228, 218), outline=b, width=3*S); d.ellipse([.45*q, .45*q, .55*q, .55*q], fill=(60, 86, 140))
for i, (n, f, bg) in enumerate((('tile_blue', star, (224, 226, 218)), ('tile_green', green, (222, 222, 204)), ('tile_ochre', ochre, (230, 224, 204)), ('tile_lines', lines, (222, 224, 218)))): tiles(n, 512*i, 0, 60 + i, f, bg)
# ---- stone of the base: big worn limestone slabs, beige brown (photo 35), 1.5 m a cell, one course of 0.75 above another
def stone(x, y):
    k = 320; r = np.random.default_rng(71); i, d, _, n = P.courses(1.5, 1.5, r, (.74, .76), (.62, .95), (.0025, .0015), 0, k=k, corner=.012); c, z = P.stones(i, d, n, r, .006, '94897a', ['c6bba6', 'cfc5b1', 'bcb09a', 'c9bda8'], k=k, relief=.004, var=.09, face=.0025, calm=.9); h, w = d.shape
    c = c*(1 - .13*step(noise(h, w, 120, r, 4), .2, 1.6)[..., None]*np.array([.8, 1, 1.2])); vein = np.exp(-(noise(h, w, (50, 240), r, 4)/.05)**2)[..., None]; c = c*(1 - .08*vein); put('stone', x, y, np.clip(c, 0, 1)[::-1], (z*k)[::-1]*.8, rough=.8, gut=16)
stone(0, 512)
# ---- fallen plaster. deep: down to rubble and brick; shallow: only the lime paint has gone. Shape from soft noise that dies away to the rim; loose crumbs round it
def rubble(h, w, seed):
    k = 320; r = np.random.default_rng(seed); i, d, _, n = P.courses(w/k, h/k, r, (.08, .20), (.10, .34), (.05, .018), .25, k=k, corner=.035); return P.stones(i, d, n, r, .016, 'a08e74', ['9b8a70', 'b3a287', '8c7a64', 'a46b4e', '96573f', 'b9ac96'], k=k, relief=.016, var=.12, face=.004, calm=.9)
def fallen(name, x, y, w, h, seed, deep, field):
    r = np.random.default_rng(seed); g = noise(h, w, 150, r, 5, False)*.34 + noise(h, w, 26, r, 3, False)*.10; f = field + g; edge = np.minimum(np.minimum(np.arange(w), np.arange(w)[::-1])[None], np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]); f = f - 1.6*np.exp(-edge/22.) if 'strip' not in name else f
    crumbs = step(noise(h, w, 11, r, 2, False) + 1.5*np.clip(f + .28, -1, .3) - .55*(1 - deep), 1.05, 1.15); a = np.maximum(f > 0, (crumbs > .5) & (f > -.30)).astype(np.float32); inner = nd.distance_transform_edt(a > .5); lab, _ = nd.label(a); big = np.bincount(lab.ravel()); a = a*(big[lab] > 22)
    fine, grain = noise(h, w, 30, r, 4)[..., None], noise(h, w, 4, r, 2)[..., None]; lime = rgb('cbb797')*(1 + .07*fine + .05*grain); mortar = rgb('a8957a')*(1 + .10*fine + .08*grain); c, z = lime, np.full((h, w), -2., np.float32) + .8*grain[..., 0]
    if deep: m = step(f, .10, .13)[..., None]; c = c*(1 - m) + mortar*m; z = z - 2*m[..., 0]; s, q = rubble(h, w, seed + 1); m = step(f, .22 if deep > .5 else .42, .27 if deep > .5 else .5)[..., None]; c = c*(1 - m) + s*m; z = z*(1 - m[..., 0]) + (q*320*.7 - 9)*m[..., 0]
    rim = np.exp(-inner/2.2); up = nd.shift(a, (5, 3), order=0) < .5; shadow = nd.gaussian_filter((up & (a > .5)).astype(np.float32), 1.3)[..., None]; c = c*(1 - .50*shadow)*(1 - .10*rim[..., None]); damp = step(np.linspace(-1, 1, h)[:, None] + .4*noise(h, w, 90, r, 3), .2, 1.3)[..., None]; put(name, x, y, np.clip(c*(1 - .16*damp), 0, 1), z, a)
def blob(w, h, ax=.62, ay=.5): v, u = np.mgrid[-1:1:h*1j, -1:1:w*1j]; return .42 - .75*((np.abs(u)/ax)**2.4 + (np.abs(v)/ay)**2.4)**(1/2.4)*.62
for i, (deep, ax, ay) in enumerate(((1, .75, .7), (1, .8, .5), (.4, .7, .8), (0, .8, .8), (0, .7, .55))): fallen(f'fallen{i}', 512*((i + 1) % 4), 512*(1 + (i + 1)//4), 512, 512, 80 + 3*i, deep, blob(512, 512, ax, ay))
fallen('lost', 512, 1024, 512, 512, 111, 0, blob(512, 512, .55, .9))
for i in range(2): v = np.linspace(1, 0, 256)[:, None]*np.ones((1, 1024)); r = np.random.default_rng(120 + i); fallen(f'strip{i}', 1024, 1024 + 256*i, 1024, 256, 130 + i, .5*(1 - i), .30 - 1.0*v + .22*noise(256, 1024, (400, 200), r, 2))
# ---- joinery, iron, glass
r = np.random.default_rng(140); h, w = 512, 256; u = np.arange(w)[None]*np.ones((h, 1)); joint = np.exp(-((u % 64 - 32)/1.6)**2); g = noise(h, w, (160, 5), r, 4); bare = step(noise(h, w, (90, 14), r, 4) + 1.1*step(np.linspace(0, 1, h)[:, None], .45, 1), 1.35, 1.6); c = (.80*(1 + .05*g))[..., None]*np.ones(3); c = c*(1 - bare[..., None]) + rgb('a08d74')*(1 + .10*g[..., None])*bare[..., None]; put('wood', 0, 1536, c*(1 - .6*joint[..., None]), -3*joint - .8*bare + .3*g, rough=.55 + .35*bare)
q = noise(128, 128, 40, r, 4); rust = step(noise(128, 128, 14, r, 3), 1.2, 1.5)[..., None]; put('plain', 256, 1536, (.82*(1 + .04*q))[..., None]*(1 - rust*.35) + 0*rust + rust*np.array([.02, -.06, -.12]), .4*q, rough=.6)
v = np.arange(128)[:, None]*np.ones((1, 128)); s = np.sin(v*2*np.pi/16); put('vent', 384, 1536, (.55 + .28*s)[..., None]*np.array([1, .98, .94]), 2.5*s, rough=.6)
for i in range(2):      # a dark pane with a net curtain behind it
    r = np.random.default_rng(150 + i); h, w = 192, 128; u = np.arange(w)[None]*np.ones((h, 1)); fold = .5 + .5*np.sin(u*(.42 + .1*i) + 1.5*noise(h, w, (200, 60), r, 2)); net = (.20 + .12*fold)[..., None]*np.array([1, .97, .90]); cover = step(np.arange(h)[:, None]*np.ones((1, w)) - (0 if i else 60) - 6*np.abs(np.sin(u*.1)), -2, 2)[..., None]; dark = np.array([.085, .09, .10])*(1 + .3*noise(h, w, 70, r, 3)[..., None]); put(f'glass{i}', 256 + 128*i, 1664, dark*(1 - cover*.75) + net*cover*.75, rough=.08)
for i in range(2):      # weeds at the foot of the wall
    r = np.random.default_rng(160 + i); im = Image.new('L', (512, 768)); m = Image.new('RGB', (512, 768), (74, 88, 44)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(m)
    for _ in range(95):
        x0 = 256 + r.normal(0, 60); a = r.normal(0, .55); L = r.uniform(180, 640)*(1 - .45*abs(a)); pts = [(x0 + np.sin(a)*L*t + 60*a*t*t, 768 - np.cos(a)*L*t*(1 - .25*t*abs(a))) for t in np.linspace(0, 1, 9)]; col = tuple(int(v*r.uniform(.7, 1.25)) for v in ((92, 108, 52) if r.random() < .75 else (138, 126, 78)))
        for t in (d, e): t.line(pts, fill=255 if t is d else col, width=7)
        for p in pts[3:]:
            if r.random() < .75: s, b = r.uniform(12, 26), r.uniform(8, 14); [t.ellipse([p[0] - s, p[1] - b, p[0] + s, p[1] + b], fill=255 if t is d else col) for t in (d, e)]
    f = lambda q: np.asarray(q.resize((128, 192), Image.LANCZOS), np.float32)/255; put(f'weed{i}', 256 + 128*i, 1856, f(m), None, f(im), .9)
# ---- meters, numbers, small tile pictures, corrugated sheet
font = lambda s, b=True: ImageFont.truetype('/System/Library/Fonts/Supplemental/' + ('Arial Bold.ttf' if b else 'Georgia Bold.ttf'), s)
def meter(k):
    def f(d, S):
        w, h = 128*S, 192*S; e = 7*S; d.rectangle([e, e, w - e, h - e], outline=(120, 120, 114), width=2*S); d.ellipse([w - 24*S, h/2 - 6*S, w - 12*S, h/2 + 6*S], fill=(70, 70, 68))
        if k == 0: [d.rectangle([24*S, (24 + 9*i)*S, 104*S, (28 + 9*i)*S], fill=(110, 112, 108)) for i in range(5)]; d.polygon([(64*S, 92*S), (46*S, 124*S), (82*S, 124*S)], fill=(222, 186, 40), outline=(20, 20, 20)); d.line([(66*S, 100*S), (61*S, 111*S), (67*S, 111*S), (62*S, 121*S)], fill=(20, 20, 20), width=2*S)
        if k == 1: d.text((64*S, 60*S), 'GÁS', font=font(30*S), fill=(196, 160, 40), anchor='mm')
        if k == 2: d.ellipse([34*S, 40*S, 94*S, 100*S], fill=(60, 66, 70), outline=(110, 112, 110), width=5*S); d.text((64*S, 140*S), 'ÁGUA', font=font(20*S), fill=(56, 84, 120), anchor='mm')
        if k == 3: d.rectangle([22*S, 26*S, 106*S, 70*S], fill=(236, 232, 214)); [d.line([(28*S, (36 + 8*i)*S), (100*S, (36 + 8*i)*S)], fill=(90, 90, 96), width=2*S) for i in range(4)]
    return f
for i, bg in enumerate(((186, 188, 182), (206, 202, 190), (150, 158, 158), (178, 172, 156))): r = np.random.default_rng(170 + i); c = draw(128, 192, bg, meter(i)); q = noise(192, 128, 60, r, 4)[..., None]; rust = step(noise(192, 128, 16, r, 3) + .9*step(np.arange(192), 150, 192)[:, None], 1.5, 1.8)[..., None]; put(f'meter{i}', 512 + 128*i, 1536, c*(1 + .05*q)*(1 - rust) + rgb('7a4a2c')*rust, rough=.5)
NUM = [4, 9, 12, 17, 22, 25, 31, 38, 43, 46, 54, 57, 60, 71, 78, 85]
for i, n in enumerate(NUM): blue = i % 3; put(f'no{i}', 512 + 64*(i % 8), 1728 + 48*(i//8), draw(64, 48, ((30, 48, 104), (232, 230, 220), (28, 28, 30))[blue], lambda d, S: (d.rectangle([2*S, 2*S, 62*S, 46*S], outline=((226, 226, 216), (38, 60, 120), (200, 196, 180))[blue], width=2*S), d.text((32*S, 25*S), str(n), font=font(30*S, False), fill=((236, 236, 226), (30, 50, 112), (222, 218, 200))[blue], anchor='mm'))), rough=.25)
def picture(k):      # 4 x 5 tiles: a border of leaves; a ship with two ravens, the city's old sign, or a cross with rays. Own drawing
    b, p, w = (40, 66, 132), (128, 150, 196), (226, 226, 214)
    def f(d, S):
        W, H = 180*S, 224*S
        for x, y in [(x, y) for x in range(9, 180, 18) for y in (9, 215)] + [(x, y) for y in range(27, 210, 18) for x in (9, 171)]: d.ellipse([(x - 7)*S, (y - 7)*S, (x + 7)*S, (y + 7)*S], fill=p if (x + y)//18 % 2 else (204, 162, 74)); d.ellipse([(x - 3)*S, (y - 3)*S, (x + 3)*S, (y + 3)*S], fill=b)
        d.rectangle([19*S, 19*S, 161*S, 205*S], outline=b, width=3*S)
        if k: [d.line([(90*S, 104*S), ((90 + 62*np.cos(t))*S, (104 + 78*np.sin(t))*S)], fill=p, width=2*S) for t in np.arange(0, 6.28, .26)]; d.rectangle([84*S, 46*S, 96*S, 170*S], fill=b); d.rectangle([56*S, 80*S, 124*S, 92*S], fill=b); d.ellipse([52*S, 164*S, 128*S, 200*S], fill=p)
        else: d.polygon([(38*S, 134*S), (146*S, 134*S), (124*S, 164*S), (56*S, 164*S)], fill=b); d.rectangle([88*S, 50*S, 92*S, 134*S], fill=b); d.polygon([(60*S, 62*S), (120*S, 62*S), (128*S, 116*S), (52*S, 116*S)], fill=p, outline=b); [d.arc([(20 + 14*i)*S, (166 + 9*j)*S, (36 + 14*i)*S, (178 + 9*j)*S], 180, 360, fill=b, width=2*S) for i in range(9) for j in range(3)]; [d.polygon([(x*S, 126*S), ((x + 14*s)*S, 116*S), ((x + 8*s)*S, 132*S)], fill=(30, 40, 80)) for x, s in ((46, 1), (134, -1))]
        for x in range(0, 181, 45): d.line([(x*S, 0), (x*S, H)], fill=(150, 146, 134), width=S)
        for y in range(0, 225, 45): d.line([(0, y*S), (W, y*S)], fill=(150, 146, 134), width=S)
    return draw(180, 224, w, f)
for i in range(2): r = np.random.default_rng(180 + i); put(f'picture{i}', 512 + 184*i, 1824, picture(i)*(1 + .05*noise(224, 180, 60, r, 3)[..., None]), rough=.22)
h = w = 480; r = np.random.default_rng(190); s = np.sin(np.arange(w)*2*np.pi/40)[None]*np.ones((h, 1)); streak = step(noise(h, w, (300, 14), r, 4), .3, 1.6)[..., None]; c = (.70*(1 + .10*s))[..., None]*np.array([1, .99, .95])*(1 - .28*streak*np.array([.7, 1, 1.3])); lap = np.exp(-((np.arange(h) % 240 - 120)/2.)**2)[:, None, None]; put('sheet', 1024, 1536, c*(1 - .45*lap), 5*s, rough=.7, gut=16)
def flowers(d, S):      # a row of geraniums, leaves below, blooms above; the picture's holes come from the same strokes
    r = np.random.default_rng(210)
    for k in range(420): x, y = r.uniform(4, 136), 100 - abs(r.normal(0, 26)); s = r.uniform(3, 7); d.ellipse([(x - s)*S, (y - s*.7)*S, (x + s)*S, (y + s*.7)*S], fill=tuple(int(v*r.uniform(.6, 1.25)) for v in (64, 92, 40)))
    for k in range(34):
        x, y = r.uniform(10, 130), r.uniform(16, 66); c = ((186, 30, 38), (204, 62, 92), (196, 44, 30))[r.integers(3)]
        for _ in range(9): a, b = x + r.normal(0, 3.4), y + r.normal(0, 2.8); d.ellipse([(a - 2.6)*S, (b - 2.4)*S, (a + 2.6)*S, (b + 2.4)*S], fill=tuple(int(v*r.uniform(.7, 1.15)) for v in c))
c = draw(140, 100, (255, 0, 255), flowers, 1); gone = (c[..., 0] > .98) & (c[..., 1] < .02) & (c[..., 2] > .98); put('flowers', 882, 1826, np.where(gone[..., None], np.array([.25, .33, .16]), c), None, (~gone).astype(np.float32), .85)
u, v = np.meshgrid(np.arange(140), np.linspace(0, 1, 116)); r = np.random.default_rng(211); fold = np.sin(u*.21 + 1.3*np.sin(v*2.2)) + .5*np.sin(u*.47 + v*1.5); put('cloth', 882, 1930, (.80 + .055*fold*(.35 + .65*v) + .02*noise(116, 140, 30, r, 3))[..., None]*np.array([1, .995, .98]), 1.6*fold, rough=.95)
fallen('repair', 1536, 1536, 512, 512, 200, 0, blob(512, 512, .9, .9) + .05)
n = np.concatenate([-Z*.55, np.ones((N, N, 1), np.float32)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); n = (n*.5 + .5).reshape(N//2, 2, N//2, 2, 3).mean((1, 3)); m = R.reshape(512, 4, 512, 4).mean((1, 3)); u8 = lambda a: (np.clip(a, 0, 1)*255 + .5).astype('u1')
Image.fromarray(u8(np.dstack([C, A]))).save(TEX / 'street_c.webp', quality=84, method=4, exact=True); Image.fromarray(u8(n)).save(TEX / 'street_n.webp', quality=82); Image.fromarray(u8(np.dstack([np.ones_like(m), m, 0*m]))).save(TEX / 'street_m.webp', quality=82)
(HERE / 'data/street_cells.json').write_text(json.dumps(CELL)); print(len(CELL), 'cells', [(TEX / f'street_{k}.webp').stat().st_size//1000 for k in 'cnm'], 'kB')
