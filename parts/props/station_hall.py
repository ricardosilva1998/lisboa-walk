# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Furniture for the Santa Apolónia train hall -> parts/props/station_hall.glb, one node a piece. Plain Python, no Blender:
  uv run -q --with numpy --with pillow python parts/props/station_hall.py [--draw out.png]
Every piece: origin on the floor in the middle of its foot, front to -Y (x east, y north, z up). The clock's origin is on the floor at the wall.
Photos: reference/refs/santa_apolonia/santa-apolonia-635.jpg, parts/vehicles/cache/train2/photos/07.jpg. Words are plain Portuguese, no names of firms."""
import importlib.util, math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('kit_glb', HERE.parent / 'alcantara/glb.py'); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G); G.TEX = HERE / 'tex'
S = 1024

# ---- the one picture ----------------------------------------------------------------
RECT = dict(sign=(0, 0, 352, 688), sign_b=(352, 0, 352, 688), screen=(704, 0, 320, 184), screen_b=(704, 184, 320, 184), drinks=(704, 368, 320, 64),
            tickets=(704, 432, 320, 64), touch=(704, 496, 224, 168), clock=(0, 688, 320, 320), pad=(928, 496, 96, 168), white=(320, 688, 64, 64))
font = lambda px, bold=True: ImageFont.truetype(f'/System/Library/Fonts/Supplemental/Arial{" Bold" if bold else ""}.ttf', px)

def icon(d, k, x, y, ink):      # a 40 px pictogram
    if k == 'wc':
        for cx in (x + 11, x + 29): d.ellipse((cx - 4, y, cx + 4, y + 8), fill=ink); d.rectangle((cx - 5, y + 10, cx + 5, y + 24), fill=ink); d.rectangle((cx - 4, y + 24, cx - 1, y + 38), fill=ink); d.rectangle((cx + 1, y + 24, cx + 4, y + 38), fill=ink)
        d.polygon([(x + 29, y + 10), (x + 20, y + 28), (x + 38, y + 28)], fill=ink); d.line((x + 20, y, x + 20, y + 40), fill=ink, width=2)
    elif k in ('bus', 'taxi', 'metro'):
        top = y + (4 if k != 'taxi' else 14); d.rounded_rectangle((x + 4, top, x + 36, y + 32), 6, fill=ink); d.rectangle((x + 8, top + 4, x + 32, top + 12), fill=(246, 246, 243))
        for cx in (x + 11, x + 29): d.ellipse((cx - 4, y + 30, cx + 4, y + 38), fill=ink)
        if k == 'taxi': d.rectangle((x + 14, y + 8, x + 26, y + 14), fill=ink)
    elif k == 'ticket': d.rounded_rectangle((x + 2, y + 9, x + 38, y + 31), 3, fill=ink); [d.ellipse((x + cx - 4, y + 16, x + cx + 4, y + 24), fill=(246, 246, 243)) for cx in (2, 38)]; d.line((x + 27, y + 11, x + 27, y + 29), fill=(246, 246, 243), width=2)
    elif k == 'bag': d.rounded_rectangle((x + 5, y + 10, x + 35, y + 36), 4, fill=ink); d.rectangle((x + 14, y + 3, x + 26, y + 10), outline=ink, width=3)
    elif k == 'cup': d.polygon([(x + 7, y + 14), (x + 29, y + 14), (x + 25, y + 36), (x + 11, y + 36)], fill=ink); d.arc((x + 23, y + 17, x + 37, y + 29), -90, 90, fill=ink, width=3); d.line((x + 14, y + 3, x + 14, y + 10), fill=ink, width=2); d.line((x + 22, y + 3, x + 22, y + 10), fill=ink, width=2)
    elif k == 'exit': d.rectangle((x + 20, y + 3, x + 36, y + 37), outline=ink, width=3); d.line((x + 2, y + 20, x + 24, y + 20), fill=ink, width=4); d.polygon([(x + 22, y + 12), (x + 31, y + 20), (x + 22, y + 28)], fill=ink)

def arrow(d, x, y, way, ink):
    a = dict(l=(-1, 0), r=(1, 0), u=(0, -1), ur=(.71, -.71), ul=(-.71, -.71))[way]; p = (-a[1], a[0]); P = lambda s, t: (x + a[0] * s + p[0] * t, y + a[1] * s + p[1] * t)
    d.line((P(-13, 0), P(6, 0)), fill=ink, width=5); d.polygon([P(15, 0), P(1, 10), P(1, -10)], fill=ink)

def atlas():
    im = Image.new('RGB', (S, S), (246, 246, 243)); d = ImageDraw.Draw(im); ink = (28, 32, 40)
    for key, head, rows in (('sign', '1   2   3', [('Bilheteiras', 'ticket', 'l'), ('Metro', 'metro', 'l'), ('Táxis', 'taxi', 'l'), ('Autocarros', 'bus', 'l'), ('Sanitários', 'wc', 'l'), ('Cacifos', 'bag', 'ul'), ('Cafetaria', 'cup', 'ul'), ('Saída', 'exit', 'l')]),
                            ('sign_b', '5   6   7', [('Bilheteiras', 'ticket', 'r'), ('Metro', 'metro', 'r'), ('Bagagens', 'bag', 'ur'), ('Cafetaria', 'cup', 'r'), ('Sanitários', 'wc', 'ur'), ('Autocarros', 'bus', 'r'), ('Saída', 'exit', 'r')])):
        x, y, w, h = RECT[key]
        d.text((x + w / 2, y + 46), head, ink, font(52), 'mm'); arrow(d, x + 36, y + 46, 'u', ink); d.line((x + 20, y + 90, x + w - 20, y + 90), fill=ink, width=3)
        for i, (word, k, way) in enumerate(rows):
            top = y + 108 + i * 66; icon(d, k, x + 24, top, ink); d.text((x + 80, top + 20), word, ink, font(31), 'lm'); arrow(d, x + w - 32, top + 20, way, ink); d.line((x + 80, top + 52, x + w - 20, top + 52), fill=(190, 192, 194), width=1)
        d.rectangle((x, y + h - 36, x + w, y + h), fill=(30, 66, 122))
    for key, rows in (('screen', [('17:42', 'Azambuja', '3'), ('17:48', 'Porto Campanhã', '5'), ('17:56', 'Tomar', '2'), ('18:09', 'Santarém', '4'), ('18:16', 'Guarda', '6')]),
                      ('screen_b', [('17:44', 'Castanheira', '1'), ('18:00', 'Évora', '7'), ('18:02', 'Azambuja', '3'), ('18:09', 'Covilhã', '5'), ('18:30', 'Porto Campanhã', '2')])):
        x, y, w, h = RECT[key]; d.rectangle((x, y, x + w, y + h), fill=(8, 14, 34)); d.rectangle((x, y, x + w, y + 30), fill=(24, 46, 104)); d.text((x + 10, y + 15), 'PARTIDAS', (235, 240, 255), font(19), 'lm'); d.text((x + w - 10, y + 15), '17:40', (235, 240, 255), font(19), 'rm')
        for i, (t, to, line) in enumerate(rows):
            yy = y + 48 + i * 29; d.text((x + 10, yy), t, (255, 190, 60), font(18), 'lm'); d.text((x + 74, yy), to, (232, 236, 244), font(18), 'lm'); d.text((x + w - 16, yy), line, (255, 190, 60), font(18), 'rm')
    for key, word, back in (('drinks', 'BEBIDAS FRESCAS', (150, 24, 30)), ('tickets', 'BILHETES', (20, 84, 62))):
        x, y, w, h = RECT[key]; d.rectangle((x, y, x + w, y + h), fill=back); d.text((x + w / 2, y + h / 2), word, (250, 250, 248), font(30), 'mm')
    x, y, w, h = RECT['touch']; d.rectangle((x, y, x + w, y + h), fill=(226, 236, 244)); d.rectangle((x, y, x + w, y + 30), fill=(20, 84, 62)); d.text((x + w / 2, y + 15), 'Toque no ecrã', 'white', font(18), 'mm')
    for i, word in enumerate(('Bilhete simples', 'Ida e volta', 'Passe', 'English')): yy = y + 40 + i * 31; d.rounded_rectangle((x + 14, yy, x + w - 14, yy + 25), 5, fill=(52, 110, 160)); d.text((x + w / 2, yy + 13), word, 'white', font(16), 'mm')
    x, y, w, h = RECT['pad']; d.rectangle((x, y, x + w, y + h), fill=(36, 38, 42))
    for i, c in enumerate('123456789*0#'): cx, cy = x + 20 + i % 3 * 28, y + 24 + i // 3 * 38; d.rounded_rectangle((cx - 11, cy - 13, cx + 11, cy + 13), 3, fill=(170, 172, 176)); d.text((cx, cy), c, (20, 20, 22), font(15), 'mm')
    x, y, w, h = RECT['clock']; c = x + w / 2, y + h / 2; d.rectangle((x, y, x + w, y + h), fill=(238, 236, 226))
    for i in range(60):
        a = i / 60 * math.tau; s, k = math.sin(a), -math.cos(a); r0 = 122 if i % 5 == 0 else 138
        d.line((c[0] + s * r0, c[1] + k * r0, c[0] + s * 150, c[1] + k * 150), fill=ink, width=8 if i % 5 == 0 else 2)
    for i in range(1, 13): a = i / 12 * math.tau; d.text((c[0] + math.sin(a) * 100, c[1] - math.cos(a) * 100), str(i), ink, font(30), 'mm')
    (HERE / 'tex').mkdir(exist_ok=True); im.save(HERE / 'tex/station_hall_b.webp', quality=88); return im

# ---- shapes: each returns (triangles, colours, uv or None) --------------------------
def flat(T, c): T = np.asarray(T, float); return T, np.broadcast_to(np.asarray(c, float), (len(T), 3)), None
def fan(p): return [[p[0], p[i], p[i + 1]] for i in range(1, len(p) - 1)]
def quads(Q): return [t for q in Q for t in fan(q)]
def hull(a, b):
    """Closed solid between two equal convex rings, a below b in the same turn (counter clockwise seen from b's side)."""
    n = len(a); return quads([[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for i in range(n)]) + fan(b) + fan(a[::-1])
def box(x0, x1, y0, y1, z0, z1, c): r = lambda z: [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; return flat(hull(r(z0), r(z1)), c)
def cyl(cx, cy, z0, z1, r, c, n=12, r1=None):
    ring = lambda z, q: [(cx + q * math.cos(i / n * math.tau), cy + q * math.sin(i / n * math.tau), z) for i in range(n)]
    return flat(hull(ring(z0, r), ring(z1, r if r1 is None else r1)), c)
def tube(path, r, c, n=6):
    P = np.asarray(path, float); rings = []; u = None
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d)
        u = np.cross(d, (1, 0, 0) if abs(d[0]) < .9 else (0, 1, 0)) if u is None else u - d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u)      # u carried along: chosen anew at each point, the pipe folded flat in its bends
        rings.append([tuple(p + r * (u * math.cos(k / n * math.tau) + v * math.sin(k / n * math.tau))) for k in range(n)])
    T = [t for a, b in zip(rings, rings[1:]) for t in quads([[a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]] for k in range(n)])]
    return flat(T + fan(rings[-1]) + fan(rings[0][::-1]), c)
def uv_of(key, fx, fy): x, y, w, h = RECT[key]; return ((x + 1 + fx * (w - 2)) / S, (y + 1 + fy * (h - 2)) / S)
def face(key, y, xa, xb, z0, z1):
    """A print on a plane facing -y (xa < xb) or +y (xa > xb), upright either way."""
    P = [(xa, y, z0), (xb, y, z0), (xb, y, z1), (xa, y, z1)]; U = [uv_of(key, *q) for q in ((0, 1), (1, 1), (1, 0), (0, 0))]
    return np.asarray(fan(P), float), np.ones((2, 3)), np.asarray(fan(U))

PIECES = {}
def piece(name, **by_material): PIECES[name] = by_material

GREY, DARK, STEEL, WHITE = (.23, .24, .25), (.018, .019, .022), (.45, .46, .47), (.78, .78, .75)

def sign(name, key):
    def ring(z, w=.65, dep=.175, r=.11):
        return [(cx + r * math.cos(a), cy + r * math.sin(a), z) for cx, cy, a0 in ((w - r, dep - r, 0), (-w + r, dep - r, 90), (-w + r, -dep + r, 180), (w - r, -dep + r, 270)) for a in [math.radians(a0 + k * 22.5) for k in range(5)]]
    piece(name, paint=[flat(hull(ring(.1), ring(2.47)), WHITE), flat(hull(ring(2.47), ring(2.5, .63, .155, .09)), WHITE), flat(hull(ring(0, .6, .14, .08), ring(.1, .6, .14, .08)), DARK)],
          print=[face(key, -.1765, -.53, .53, .26, 2.33), face(key, .1765, .53, -.53, .26, 2.33)])

def screen_post():
    paint = [cyl(0, 0, 0, .04, .2, GREY, 16), cyl(0, 0, .04, 3.42, .085, GREY, 16), cyl(0, 0, 3.42, 3.45, .095, GREY, 16), box(0, 1.25, -.04, .04, 3.24, 3.32, GREY), tube([(0, 0, 2.95), (.34, 0, 3.24)], .022, GREY),
             box(.42, .45, -.015, .015, 3.08, 3.25, DARK), box(1.05, 1.08, -.015, .015, 3.08, 3.25, DARK), box(.27, 1.23, -.065, .065, 2.52, 3.09, DARK)]
    piece('st_screen_post', paint=paint, glow=[face('screen', -.0665, .30, 1.20, 2.55, 3.06), face('screen_b', .0665, 1.20, .30, 2.55, 3.06)])

def drinks():
    body = (.022, .024, .028)
    paint = [box(-.5, .5, -.2, .45, .05, 1.85, body), box(-.46, .46, -.42, .42, 0, .05, DARK), box(-.5, -.43, -.45, -.2, .05, 1.85, body), box(.19, .5, -.45, -.2, .05, 1.85, body),
             box(-.43, .19, -.45, -.2, 1.64, 1.85, body), box(-.43, .19, -.45, -.2, .05, .5, body), box(-.36, .12, -.462, -.45, .17, .36, DARK), box(-.36, .12, -.466, -.45, .345, .37, STEEL),
             box(.24, .45, -.458, -.45, .55, 1.55, (.06, .065, .075)), box(.32, .37, -.463, -.458, .82, .9, STEEL), box(.28, .41, -.463, -.458, .68, .72, DARK), box(-.425, .185, -.205, -.2, .5, 1.64, (.55, .57, .6))]
    for shelf, z in enumerate((.52, .745, .97, 1.195, 1.42)):
        paint.append(box(-.43, .19, -.42, -.2, z, z + .012, STEEL))
        tint = [(.42, .02, .02), (.75, .42, .02), (.04, .25, .08), (.05, .13, .42), (.55, .55, .5), (.09, .035, .02)][(1, 3, 0, 4, 2)[shelf]]
        for i in range(6):
            x = -.375 + i * .1025
            paint += [cyl(x, -.33, z + .012, z + .14, .033, tint, 8), cyl(x, -.33, z + .14, z + .175, .033, tint, 8, .012), cyl(x, -.33, z + .175, z + .192, .013, WHITE, 6)]
    piece('st_drinks', paint=paint, print=[face('drinks', -.4515, -.42, .18, 1.685, 1.805), face('pad', -.4595, .29, .40, 1.05, 1.24)],
          glass=[flat(quads([[(-.43, -.438, .5), (.19, -.438, .5), (.19, -.438, 1.64), (-.43, -.438, 1.64)]]), (.55, .7, .75))])

def tickets():
    body, trim = (.02, .115, .082), (.33, .34, .35)
    paint = [box(-.4, .4, -.3, .35, .08, 1.78, body), box(-.36, .36, -.26, .31, 0, .08, DARK), box(-.42, .42, -.34, .37, 1.78, 1.84, trim), box(-.33, .33, -.315, -.3, .98, 1.55, trim),
             box(-.27, .19, -.33, -.315, 1.485, 1.53, DARK), box(.22, .3, -.33, -.315, 1.2, 1.215, DARK), box(.215, .305, -.325, -.315, 1.07, 1.15, STEEL), box(-.33, .33, -.37, -.3, .9, .945, trim),
             box(-.2, .2, -.312, -.3, .5, .7, DARK), box(-.22, .22, -.34, -.3, .485, .505, trim), box(-.3, -.14, -.315, -.3, .76, .775, DARK), box(.08, .28, -.312, -.3, .74, .84, (.5, .36, .02))]
    piece('st_tickets', paint=paint, print=[face('tickets', -.3015, -.36, .36, 1.60, 1.744), face('pad', -.317, .205, .315, .94, 1.06)], glow=[face('touch', -.3165, -.28, .16, 1.10, 1.43)])

def bench():
    wood = [(.18, .085, .032), (.205, .1, .04), (.155, .072, .028), (.19, .092, .036)]; iron = (.014, .015, .016); paint, metal = [], []
    for i, y in enumerate((-.235, -.16, -.085, -.01, .065, .14)): paint.append(box(-.9, .9, y - .032, y + .032, .43 - (.012 if i == 0 else 0), .458 - (.012 if i == 0 else 0), wood[i % 4]))
    for i in range(4):
        z = .545 + i * .092; y = .21 + (z - .46) * .27
        paint.append(flat(hull([(-.9, y - .014, z - .034), (.9, y - .014, z - .034), (.9, y + .012, z - .041), (-.9, y + .012, z - .041)], [(-.9, y + .006, z + .034), (.9, y + .006, z + .034), (.9, y + .032, z + .027), (-.9, y + .032, z + .027)]), wood[(i + 1) % 4]))
    for x in (-.82, 0, .82):
        metal += [tube([(x, -.30, .01), (x, -.25, .12), (x, -.235, .28), (x, -.27, .41), (x, .02, .415), (x, .19, .42)], .022, iron), tube([(x, .33, .01), (x, .24, .16), (x, .205, .42), (x, .235, .58), (x, .29, .77), (x, .34, .90)], .024, iron), tube([(x, -.235, .28), (x, -.03, .34), (x, .24, .16)], .014, iron)]
        if x: metal += [tube([(x, -.235, .41), (x, -.29, .54), (x, -.27, .65), (x, -.20, .66), (x, -.02, .63), (x, .24, .65)], .022, iron), box(x - .025, x + .025, -.285, -.16, .655, .685, iron)]
        metal += [box(x - .035, x + .035, y - .04, y + .04, 0, .02, iron) for y in (-.3, .33)]
    piece('st_bench', paint=paint, metal=metal)

def clock():
    y, z, r = -.66, 3.2, .31; dark = (.02, .022, .024); n = 28
    ring = lambda x, q: [(x, y + q * math.cos(i / n * math.tau), z + q * math.sin(i / n * math.tau)) for i in range(n)]
    metal = [flat(hull(ring(-.075, r), ring(.075, r)), dark), box(-.06, .06, -.02, 0, 2.86, 3.42, dark), tube([(0, 0, z), (0, y + r - .02, z)], .028, dark), tube([(0, -.01, 2.9), (0, -.09, 3.03), (0, -.2, 3.15), (0, -.32, 3.19)], .016, dark)]
    print_, hands = [], []
    for side in (1, -1):
        x = side * .0765; P = [(x, y + side * (r - .035) * math.sin(i / n * math.tau), z + (r - .035) * math.cos(i / n * math.tau)) for i in range(n)]      # clockwise from 12 as that side's viewer sees it
        U = [uv_of('clock', .5 + .47 * math.sin(i / n * math.tau), .5 - .47 * math.cos(i / n * math.tau)) for i in range(n)]
        T = np.asarray([[(x, y, z), P[(i + 1) % n], P[i]] for i in range(n)], float); V = np.asarray([[uv_of('clock', .5, .5), U[(i + 1) % n], U[i]] for i in range(n)], float)
        print_.append((T, np.ones((n, 3)), V))
        for turns, long, wide, lift in ((170 / 360, .15, .016, .002), (240 / 360, .23, .01, .004)):      # twenty to six
            a = turns * math.tau; along = np.array([0, side * math.sin(a), math.cos(a)]); across = np.array([0, side * math.cos(a), -math.sin(a)]); o = np.array([x + side * lift, y, z])
            q = [o - along * .03 - across * wide, o - along * .03 + across * wide, o + along * long + across * wide * .5, o + along * long - across * wide * .5]
            if np.cross(q[1] - q[0], q[2] - q[0])[0] * side < 0: q = q[::-1]
            hands.append(flat(fan(q), DARK))
    piece('st_clock', metal=metal, print=print_, paint=hands)

# ---- write --------------------------------------------------------------------------
def write():
    g = G.Glb(); J = g.J
    J['materials'] = []
    def mat(name, rough, metal=0., **more): J['materials'].append(dict(name='st_' + name, pbrMetallicRoughness=dict(roughnessFactor=rough, metallicFactor=metal), **more)); return len(J['materials']) - 1
    g.material('pic', .5, 'station_hall'); tex = J['materials'].pop()['pbrMetallicRoughness']['baseColorTexture']
    mats = dict(paint=mat('paint', .5), metal=mat('metal', .38, .55), print=mat('print', .45), glow=mat('glow', .25), glass=mat('glass', .06, alphaMode='BLEND'))
    for k in ('print', 'glow'): J['materials'][mats[k]]['pbrMetallicRoughness']['baseColorTexture'] = tex
    J['materials'][mats['glow']].update(emissiveTexture=tex, emissiveFactor=[.55, .55, .55]); J['materials'][mats['glass']]['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, .12]
    counts = {}
    for name, by in PIECES.items():
        first = len(J['meshes']); counts[name] = 0
        for key, shapes in by.items():
            T = np.concatenate([s[0] for s in shapes]); C = np.concatenate([s[1] for s in shapes]); U = None if shapes[0][2] is None else np.concatenate([s[2] for s in shapes])
            counts[name] += g.mesh(name, T, C, mats[key], U)
        prims = [p for m in J['meshes'][first:] for p in m['primitives']]; del J['meshes'][first:]; del J['nodes'][first:]; del J['scenes'][0]['nodes'][first:]
        J['meshes'].append(dict(name=name, primitives=prims)); J['nodes'].append(dict(name=name, mesh=first)); J['scenes'][0]['nodes'].append(first)
    out = HERE / 'station_hall.glb'; g.save(out)
    assert sum(counts.values()) <= 15000 and out.stat().st_size <= 1e6 and len(J['nodes']) == 7, counts
    for name, by in PIECES.items():
        P = np.concatenate([s[0].reshape(-1, 3) for l in by.values() for s in l]); lo, hi = P.min(0), P.max(0)
        assert name == 'st_clock' or abs(lo[2]) < .02, (name, lo)
        print(f'{name:16s} {counts[name]:5d} triangles, {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} m, top {hi[2]:.2f} m')

def draw(out, im, at=None, k=150, W=1600, H=640):
    """A plain look at the pieces side by side, without Blender or a browser: front, a little from the left and above."""
    tex = np.asarray(im, float); img = np.full((H, W, 3), 190.); depth = np.full((H, W), 1e9)
    yaw, pitch = math.radians(28), math.radians(12)
    right = np.array([math.cos(yaw), -math.sin(yaw), 0]); fwd = np.array([math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), -math.sin(pitch)]); up = np.cross(right, fwd)
    at = at or dict(st_sign=.9, st_sign_b=2.45, st_screen_post=3.6, st_drinks=5.6, st_tickets=6.95, st_bench=8.75, st_clock=10.2)
    for name, by in PIECES.items():
        for key, shapes in by.items():
            if key == 'glass': continue
            for T, C, U, *own in shapes:      # own: an RGBA picture of this shape, tinted by C and cut at its alpha
                for i, t in enumerate(T):
                    nrm = np.cross(t[1] - t[0], t[2] - t[0]); nrm /= np.linalg.norm(nrm) + 1e-12
                    if nrm @ fwd > 0: continue
                    p = np.c_[t @ right * k + at[name] * k, H - 70 - t @ up * k]; z = t @ fwd; x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)
                    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
                    M = np.array([p[1] - p[0], p[2] - p[0]]).T
                    if x1 < x0 or y1 < y0 or abs(np.linalg.det(M)) < 1e-9: continue
                    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); b = np.linalg.solve(M, np.stack([X.ravel() - p[0, 0], Y.ravel() - p[0, 1]])); a = 1 - b.sum(0)
                    zz = a * z[0] + b[0] * z[1] + b[1] * z[2]; ok = (a >= -1e-6) & (b[0] >= -1e-6) & (b[1] >= -1e-6) & (zz < depth[Y.ravel(), X.ravel()])
                    if not ok.any(): continue
                    light = .45 + .55 * max(0, nrm @ np.array([-.4, -.75, .53]))
                    if own:
                        uv = (a[ok, None] * U[i][0] + b[0][ok, None] * U[i][1] + b[1][ok, None] * U[i][2]) % 1; q = own[0][(uv[:, 1] * (len(own[0]) - 1)).astype(int), (uv[:, 0] * (len(own[0][0]) - 1)).astype(int)]
                        keep = q[:, 3] > 107; ok = np.flatnonzero(ok)[keep]; col = q[keep, :3] * np.power(np.clip(C[i], 0, 1), 1 / 2.2) * min(1.15, light + .25)
                    elif U is None: col = np.broadcast_to(255 * np.power(C[i], 1 / 2.2) * light, (ok.sum(), 3))
                    else:
                        uv = (a[ok, None] * U[i][0] + b[0][ok, None] * U[i][1] + b[1][ok, None] * U[i][2]) * S; col = tex[np.clip(uv[:, 1].astype(int), 0, S - 1), np.clip(uv[:, 0].astype(int), 0, S - 1)] * (1 if key == 'glow' else min(1, light + .1))
                    img[Y.ravel()[ok], X.ravel()[ok]] = col; depth[Y.ravel()[ok], X.ravel()[ok]] = zz[ok]
    Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(out)

if __name__ == '__main__':
    im = atlas(); sign('st_sign', 'sign'); sign('st_sign_b', 'sign_b'); screen_post(); drinks(); tickets(); bench(); clock(); write()
    if '--draw' in sys.argv: draw(sys.argv[sys.argv.index('--draw') + 1], im)
