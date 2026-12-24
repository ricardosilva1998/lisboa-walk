# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything that hangs and stands on the platforms: gate line, roof over the cross passage, signs, boards, machines, benches, tags. Photos (parts/cais_do_sodre/cache/platforms): 13 gates, signs, machine; 232, 454 machines, tags; 465 mast numbers, 5|4 boxes; 470 passage roof, boards, ticket machines."""
from frame import *
from pf_track import bar
G0 = -10.; GATE = (-24.4, -5.8)                                                                           # the gate line (OSM); s, t from, to
LANES = 19; STEP = (GATE[1] - GATE[0]) / LANES
IRON, GREEN, RED = (.30, .31, .32), (.045, .19, .10), (.40, .022, .035)
CLOSED, SHUT, OUT = {0, 1, 2, 3}, {0, 1, 2, 3, 13, 14, 18}, {4, 5, 6, 7, 13, 14, 18}                     # lanes shut for good; red cross towards the halls; green arrow towards the platforms
def passage_roof(m):
    """Slabs between the canopies over the cross passage, with a steel beam at their free edge (470)."""
    lid = lambda f: f(0)
    for a, b in ((E2(0) - .05, E1(0) + .05), (E4(0) - .05, E3(0) + .05), (E6(0) - .05, E5(0) + .05)):
        ts = np.linspace(a, b, L(max(2, round((b - a) / 2.6)), 1) + 1); r = np.random.default_rng(int(b) + 50)
        for t0, t1 in zip(ts, ts[1:]):
            k = 1 + r.normal(0, .05); V = [(s, t, ROOF) for s in (-9.98, -6, -1.3) for t in (t0 + .012, t1 - .012)]; m.add(V, [[0, 1, 3, 2], [2, 3, 5, 4]], 'concrete', tint=[tuple(c * k * (1 + .1 * noise(s, t, 1.9)) for c in SOFFIT) for s, t, _ in V])
            FAR or bx(m, -9.98, -1.3, t1 - .012, t1 + .012, ROOF + .02, ROOF + .03, 'pf_dark', (.02, .019, .017))
        quad(m, [(-9.98, a, TOP), (-9.98, b, TOP), (-1.2, b, TOP), (-1.2, a, TOP)][::1], 'gravel', (.62, .60, .57)); ibeam(m, a, b, -3.62, -3.05, .16, 'pf_steel', (.50, .515, .525), 't', -1.2)
    if FAR: return
    a, b = SOUTH(0), NORTH(0); tube(m, [(-8.9, a, ROOF - .2), (-8.9, b, ROOF - .2)], .085, 'paint', 12, True, (.62, .61, .58))
    for t in np.arange(a + .4, b - 1.4, 1.62): bx(m, -9.55, -9.35, t, t + 1.5, ROOF - .10, ROOF - .02, 'paint', (.60, .60, .57)); quad(m, [(-9.53, t + .03, ROOF - .102), (-9.53, t + 1.47, ROOF - .102), (-9.37, t + 1.47, ROOF - .102), (-9.37, t + .03, ROOF - .102)][::-1], 'pf_lamp')
def gate(m):
    """One reader post, 1.35 m long, 1 m high: steel body, green end towards the platforms and the halls, reader on a slope; two glass leaves to its +t side."""
    if FAR: bx(m, -.67, .67, -.12, .12, 0, 1.02, 'pf_steel', IRON); return
    bx(m, -.62, .62, -.11, .11, .06, .98, 'pf_steel', (.36, .37, .375), .02); bx(m, -.60, .60, -.09, .09, 0, .06, 'pf_dark', (.03, .03, .03))
    for d in (-1, 1): bx(m, d * .62, d * .70, -.12, .12, .02, 1.28, 'paint', GREEN, .02); bx(m, d * .70, d * .706, -.075, .075, .92, 1.10, 'gloss', (.02, .02, .022)); bx(m, d * .706, d * .71, -.03, .03, .96, 1.03, 'pf_steel', (.62, .62, .60)); bx(m, d * .30, d * .60, -.085, .085, .98, 1.01, 'gloss', (.03, .03, .034), .006)
    bx(m, -.10, .10, -.105, .105, .98, 1.02, 'pf_steel', (.25, .25, .255), .006)
def leaves(m):
    """Glass leaves: shut in the closed lanes, drawn back into the posts in the others, so that one can walk through."""
    for i in range(LANES):
        c = GATE[0] + STEP * (i + .5); h = STEP / 2 - .11; o = .02 if i in CLOSED else h - .10
        for a, b in ((c - h, c - o), (c + o, c + h)): quad(m, [(G0, a, FLOOR + .20), (G0, b, FLOOR + .20), (G0, b, FLOOR + 1.55), (G0, a, FLOOR + 1.55)], 'clearglass'); quad(m, [(G0 - .012, a, FLOOR + .20), (G0 - .012, a, FLOOR + 1.55), (G0 - .012, b, FLOOR + 1.55), (G0 - .012, b, FLOOR + .20)], 'clearglass'); bx(m, G0 - .014, G0 + .002, a, b, FLOOR + 1.545, FLOOR + 1.56, 'pf_steel', (.4, .55, .5)); bx(m, G0 - .015, G0 + .004, a if a < c - .1 else b - .05, a + .05 if a < c - .1 else b, FLOOR + .3, FLOOR + .95, 'pf_steel', IRON)
def header(m):
    """Dark beam over the gates with a lamp box for each lane, posts beside, closed panels south and north of it."""
    a, b = GATE; bx(m, G0 - .16, G0 + .16, SOUTH(-2), 24.8, FLOOR + 2.55, ROOF - .02, 'pf_steel', (.17, .175, .18)); bx(m, G0 - .17, G0 + .17, SOUTH(-2), 24.8, FLOOR + 2.52, FLOOR + 2.58, 'pf_steel', STEEL)
    for i in range(LANES):
        c = a + STEP * (i + .5); bx(m, G0 - .09, G0 + .09, c - .14, c + .14, FLOOR + 2.24, FLOOR + 2.52, 'pf_dark', (.02, .02, .021)); lit = 'stop' if i in SHUT else 'go'; sign(m, lit, '-s', G0 - .092, c, FLOOR + 2.27, FLOOR + 2.49, mat='pf_glow'); sign(m, 'go' if i in OUT else 'stop', '+s', G0 + .092, c, FLOOR + 2.27, FLOOR + 2.49, mat='pf_glow')
    for t in (a - .16, b + .16): bx(m, G0 - .15, G0 + .15, t - .13, t + .13, FLOOR, FLOOR + 2.55, 'pf_steel', (.45, .46, .465), .012)
    P = (.62, .61, .58)                                                                                  # south: roller shutter and panel; north: tiled wall of the shops behind
    for t0, t1 in ((SOUTH(-2), a - .29), (b + .29, 4.4)): bx(m, G0 - .10, G0 + .10, t0, t1, FLOOR, FLOOR + 2.55, 'plaster', P); bx(m, G0 - .115, G0 + .115, t0, t1, FLOOR, FLOOR + .14, 'slabs', (.30, .30, .31))
    if FAR: return
    for z in np.arange(FLOOR + .2, FLOOR + 2.3, .085): bx(m, G0 + .10, G0 + .125, SOUTH(-2) + 1.2, a - 1.3, z, z + .07, 'pf_steel', (.33, .35, .345), back=False)
    bx(m, G0 + .10, G0 + .19, SOUTH(-2) + 1.05, a - 1.15, FLOOR + 2.3, FLOOR + 2.55, 'pf_steel', (.28, .29, .29))
    for name, t in (('poster1', -4.35), ('poster2', -1.2), ('poster3', 1.95)): poster(m, name, '+s', G0 + .10, t, FLOOR + .55, 1.2)
def poster(m, name, face, at, a, z, w):
    """Lit case with an invented advert on a wall that faces +s or -s."""
    d = 1 if face == '+s' else -1; h = w / SIGNS[name][4]; bx(m, at, at + d * .09, a - w / 2 - .07, a + w / 2 + .07, z - .07, z + h + .07, 'pf_steel', (.40, .41, .415), .012); sign(m, name, face, at + d * .092, a, z, z + h)
def north_fence(m):
    """Cross passage towards the street north of the halls: high fence of steel bars (photo 454)."""
    D = (.030, .050, .040); bx(m, G0 - .05, G0 + .05, 4.4, 24.8, FLOOR - 1.2, FLOOR + .16, 'concrete', CONC); [bx(m, G0 - .02, G0 + .02, 4.4, 24.8, FLOOR + z, FLOOR + z + .04, 'paint', D) for z in (.28, 2.1)]; [bx(m, G0 - .03, G0 + .03, t - .03, t + .03, FLOOR, FLOOR + 2.55, 'paint', D) for t in np.linspace(4.5, 24.7, 9)]
    if not FAR: [bar(m, (G0, t, FLOOR + .16), (G0, t, FLOOR + 2.3), .009, D) for t in np.arange(4.6, 24.7, .125)]
def hang(m, s, t, w, h, drop=.0, tint=(.52, .53, .53), d=.05, along='t'):
    """A box under the roof on two rods; its top is drop below it."""
    z1 = ROOF - .16 - drop; bx(m, *((s - d, s + d, t - w / 2, t + w / 2) if along == 't' else (s - w / 2, s + w / 2, t - d, t + d)), z1 - h, z1, 'pf_steel', tint, .006)
    for q in (-.36, .36): bar(m, *(((s, t + q * w, z1), (s, t + q * w, ROOF)) if along == 't' else ((s + q * w, t, z1), (s + q * w, t, ROOF))), .012, (.2, .2, .2), 'pf_steel')
    return z1 - h, z1
LED = [('2', E2, -1.6), ('3', E3, 1.6), ('4', E4, -1.6), ('5', E5, 1.6), ('6', E6, -1.6), ('1', E1, 1.6)]
def signs(m):
    if FAR: return
    for (q, f, o), n in zip(LED, '234561'):
        inner = f(0) + o * 1.62; up = 'l' if o < 0 else 'r'; dn = 'r' if o < 0 else 'l'                       # Linha n with an arrow: white boxes before the first column. l and r: side of the arrow for the reader
        s = -5.2; z0, z1 = hang(m, s, inner, 1.02, .34, .05, (.60, .61, .60)); sign(m, f'linha{q}{"l" if o > 0 else "r"}', '-s', s - .056, inner, z0 + .005, z1 - .005, .98); sign(m, f'linha{q}{"r" if o > 0 else "l"}', '+s', s + .056, inner, z0 + .005, z1 - .005, .98)
        for s in (5.5, 72., 138.): t = f(s) + o * (1.1 if s > 9 or q in '16' else 1.); z0, z1 = hang(m, s, t, 1.75, .32, .02, (.035, .035, .037), .09); [sign(m, f'next{q}', a, s + d * .097, t, z0 + .012, z1 - .012, 1.68, mat='pf_glow') for a, d in (('-s', -1), ('+s', 1))]
        for s in (21., 54., 86., 118., 150., 183.): t = f(s) + o * .95; z0, z1 = hang(m, s, t, .36, .36, .04, (.05, .05, .055)); [sign(m, f'n{q}', a, s + d * .056, t, z0 + .01, z1 - .01) for a, d in (('-s', -1), ('+s', 1))]
    for name, f, g in PLATFORMS:
        t = MID[name]
        for s in COLUMNS[1:]:
            if (s, t) in SPOTS: bx(m, s - .17, s + .17, t - .55, t + .55, FLOOR + 2.12, FLOOR + 2.36, 'pf_steel', (.45, .45, .43)); [sign(m, 'name', a, s + d * .175, t, FLOOR + 2.145, FLOOR + 2.335) for a, d in (('-s', -1), ('+s', 1))]
        for i, s in enumerate(MASTS): [sign(m, f'mast{i}{"DACB"[list(MID).index(name)]}', a, s + d * .134, t + .21, z, z + .55, .2) for a, d in (('-s', -1), ('+s', 1)) for z in (-.9, FLOOR + 1.5)]
        if name != '1':
            for s in (28., 101.): z0, z1 = hang(m, s, t, 1.86, .345, .06, (.60, .61, .60)); [sign(m, 'saida', a, s + d * .056, t, z0 + .005, z1 - .005, 1.82) for a, d in (('+s', 1),)]
    for name, top, foot, t0, t1, esc in WELLS: d = 1 if foot > top else -1; s = top - d * .3; w = 1.1; z0, z1 = hang(m, s, (t0 + t1) / 2, w, .345, .06, (.60, .61, .60)); sign(m, 'metro', '-s' if d > 0 else '+s', s - d * .056, (t0 + t1) / 2, z0 + .005, z1 - .005, w - .02)
def vending(m):
    """Red machine for drinks, 1 m wide, 1.85 m high, glass towards -s."""
    if FAR: bx(m, -.42, .42, -.5, .5, 0, 1.85, 'paint', RED); return
    bx(m, -.42, .42, -.5, .5, .05, 1.85, 'paint', RED, .02); bx(m, -.38, .38, -.46, .46, 0, .06, 'pf_dark', (.02, .02, .02)); sign(m, 'drinks', '-s', -.424, 0, .08, 1.82, .95); sign(m, 'drinks_side', '+s', .424, 0, .08, 1.82, .95); sign(m, 'drinks_side', '+t', .504, 0, .30, 1.62, .72); sign(m, 'drinks_side', '-t', -.504, 0, .30, 1.62, .72)
def tickets(m):
    """Green ticket machine, screen towards -s."""
    if FAR: bx(m, -.35, .35, -.45, .45, 0, 1.75, 'paint', GREEN); return
    bx(m, -.36, .36, -.46, .46, .05, 1.78, 'paint', GREEN, .03); bx(m, -.33, .33, -.43, .43, 0, .06, 'pf_dark', (.02, .02, .02)); sign(m, 'tickets', '-s', -.364, 0, .10, 1.70, .86); bx(m, -.40, -.36, -.40, .40, 1.68, 1.72, 'pf_steel', (.5, .5, .5))
def bench(m):
    """Three seats of bent, punched steel on one beam; the line of seats along s, looking to +t."""
    C = (.27, .285, .29); bx(m, -.92, .92, -.03, .05, .34, .40, 'pf_steel', (.16, .165, .17)); [bx(m, s - .03, s + .03, -.24, .28, 0, .025, 'pf_steel', (.16, .165, .17)) or bx(m, s - .03, s + .03, -.02, .04, .02, .36, 'pf_steel', (.16, .165, .17)) for s in (-.62, .62)]
    P = [(.30, .405), (.27, .43), (.0, .415), (-.17, .425), (-.215, .46), (-.27, .66), (-.30, .82), (-.315, .83)] if not FAR else [(.30, .42), (-.19, .42), (-.31, .83)]
    for c in (-.61, 0, .61):
        a, b = c - .285, c + .285; n = len(P); V = [(s, t, z) for s in (a, b) for t, z in P]; F_ = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]; m.add(V, F_, 'pf_steel', True, C); m.add([(s, t, z - .012) for s, t, z in V], [f[::-1] for f in F_], 'pf_steel', True, tuple(.6 * q for q in C))
        if FAR: continue
        for z, t in [(.418, t) for t in np.linspace(-.10, .22, 5)] + [(z, -.235 - .172 * (z - .54)) for z in np.linspace(.54, .76, 4)]:                      # rows of slots
            for s in np.linspace(a + .06, b - .06, 6): e = .02 if z < .5 else 0; m.add([(s - .022, t - .007, z + .004 + (0 if e else -.007)), (s + .022, t - .007, z + .004 + (0 if e else -.007)), (s + .022, t + (.007 if e else -.002) + (0 if e else .006), z + .004 + (0 if e else .007)), (s - .022, t + (.007 if e else -.002) + (0 if e else .006), z + .004 + (0 if e else .007))], [[0, 1, 2, 3]], 'pf_dark', tint=(.02, .02, .02))
def bin_(m):
    a = np.arange(L(16, 6)) * math.tau / L(16, 6); R = [(.17, .06), (.19, .08), (.21, .78), (.215, .80), (.17, .84), (.12, .845)]; n = len(a); m.add([(r * math.cos(w), r * math.sin(w), z) for r, z in R for w in a], [[k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i] for k in range(len(R) - 1) for i in range(n)], 'pf_steel', True, (.20, .215, .21)); m.add([(.12 * math.cos(w), .12 * math.sin(w), .80) for w in a], [list(range(n))], 'pf_dark', tint=(.01, .01, .01)); bx(m, -.03, .03, -.03, .03, 0, .1, 'pf_steel', (.1, .1, .1))
def tags(m):
    """Four tags on the trench walls near the buffers (232)."""
    for i, (f, face, s, w) in enumerate(((E3, 1, 6.2, 2.6), (E4, -1, 9., 2.2), (E2, -1, 14., 2.4), (E5, 1, 11., 2.8), (E1, 1, 24., 2.2))):
        k = i % 4; t = f(s) - face * .006 * 1; h = w * .42; z = BED + .22; u0, u1 = k / 4, (k + 1) / 4; a, b = (s + w / 2, s - w / 2) if face > 0 else (s - w / 2, s + w / 2); p, uv = [(a, t, z), (b, t, z), (b, t, z + h), (a, t, z + h)], [(u0, .2), (u1, .2), (u1, .8), (u0, .8)]
        n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[1]; want = -1 if face > 0 else 1                       # the wall under the edge E3 looks to -t, E2's to +t
        if n * want < 0: p, uv = p[::-1], uv[::-1]
        quad(m, p, 'pf_tagdecal', (1, 1, 1), uv)
def _places():
    V = [spot(-1.55, t, FLOOR) for n, t in MID.items() if n in ('23', '45')] + [spot(16.6, t, FLOOR, 180) for n, t in MID.items() if n in ('23', '45')]; T = [spot(11.9, MID[n] + d, FLOOR) for n in ('23', '45') for d in (-.52, .52)]
    S = [(s, t) for n, t in MID.items() for s in (54., 57., 86., 118., 134., 150., 153., 183.) if not any(q == n and min(a, b) - 1.6 < s < max(a, b) + 1.6 for q, a, b, *_ in WELLS)]; B = [spot(s, t + d * .36, FLOOR, 0 if d > 0 else 180) for s, t in S for d in ((1, -1) if t in (MID['23'], MID['45']) else (1,) if t == MID['6'] else (-1,))]
    return V, T, S, B, [spot(s + 1.35, t, FLOOR) for s, t in S[::2]]
VEND, TICK, SEATS, BENCH, BINS = _places()
def _posts():
    r = [(s, MID[n], .62, FLOOR - .5, FLOOR + 1.9) for n in ('23', '45') for s in (-1.55, 16.6)] + [(11.9, MID[n] + d, .5, FLOOR - .5, FLOOR + 1.8) for n in ('23', '45') for d in (-.52, .52)] + [(s + x, t, .55, FLOOR - .5, FLOOR + .9) for s, t in SEATS for x in (-.6, 0, .6)] + [(s + 1.35, t, .22, FLOOR - .5, FLOOR + .9) for s, t in SEATS[::2]]
    return r + [(G0 + x, GATE[0] + STEP * i, .05, FLOOR - .5, FLOOR + 1.3) for i in range(LANES + 1) for x in (-.6, -.3, 0, .3, .6)]      # thinner than drawn: a lane leaves a body of .6 m only .2 m to spare
def _walls():
    r = []; both = lambda a, b, z1: r.extend([(a, b, FLOOR - 1, FLOOR + z1), (b, a, FLOOR - 1, FLOOR + z1)]); both((G0, SOUTH(-2) - .2), (G0, GATE[0]), 2.6); both((G0, GATE[1]), (G0, 24.9), 2.6); both((G0, 24.86), (0, 24.86), 1.9); both((G0, SOUTH(-2) - .05), (0, SOUTH(-2) - .05), 1.9); both((G0, GATE[0]), (G0, GATE[0] + STEP * len(CLOSED)), 1.5); return r
WALLS, POSTS = _walls(), _posts()
def pieces(b):
    kw = dict(cell=0, weather=False, lightmap=False); b.piece('pf_passage', lay(passage_roof), cell=0, weather=False); b.piece('pf_header', lay(header, north_fence), **kw); b.piece('pf_signs_all', lay(signs), **kw)
    if FAR: return
    b.copies('pf_gate', here(gate), [spot(G0, GATE[0] + STEP * i, FLOOR) for i in range(LANES + 1)], weather=False); b.copies('pf_vending', here(vending), VEND, weather=False); b.copies('pf_tickets', here(tickets), TICK, weather=False); b.copies('pf_bench', here(bench), BENCH, weather=False); b.copies('pf_bin', here(bin_), BINS, weather=False)
    b.piece('pf_leaves', lay(leaves), **kw); b.piece('pf_tags', lay(tags), **kw)
