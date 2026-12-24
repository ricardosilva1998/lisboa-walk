# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Painted sheets and materials of the east row. The wall sheets hold plaster only, one for two units, with dirt where the table of east_houses.py puts sills, ledges, balconies and air conditioners;
stone, render and tiles are repeating sheets that every stone reads from another place. Pictures go to tex/, made again only when this file or their arguments change (tex/keys.json)."""
import hashlib, inspect, json, math, pathlib, time, numpy as np
import tex, mats
from tex import fbm, grain, hexc, inside, normal, save, scan, smooth
from east_houses import *
HERE = pathlib.Path(__file__).resolve().parent
srgb = lambda c: np.where(np.asarray(c) < .0031308, np.asarray(c) * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)      # linear to picture values
WALL_Z = (DEEP, FRIEZE + .15)

def square(n, w, *a, **k): return fbm(max(n, w), max(n, w), *a, **k)[:n, :w]      # square noise, cropped: stretched noise shows as streaks (LESSONS.md)
def shade(c, k, col=(.44, .46, .50)): c *= 1 - np.clip(k, 0, 1.6)[..., None] * np.array(col, np.float32)
def runs(r, n, coarse):
    """Uneven strength along an edge: fine threads on broad patches, most of it nothing."""
    f = lambda step: np.interp(np.arange(n), np.arange(0, n + 2 * step, step)[:int(n / step) + 2], r.normal(0, 1, int(n / step) + 2)); b = f(coarse); return np.clip(.4 * f(2.7) + .45 * f(9) + .9 * b - .35, 0, 2.2), b

# ---------------------------------------------------------------- walls
def wall_sheet(name, units, w, h):
    """Plaster of neighbouring units as (name, table row), left to right."""
    r = np.random.default_rng(int(hashlib.md5(name.encode()).hexdigest()[:8], 16)); tex.R = r; d0, d1 = units[0][1]['span'][0], units[-1][1]['span'][1]; z0, z1 = WALL_Z; px, pz = w / (d1 - d0), h / (z1 - z0)
    D, Z = d0 + (np.arange(w) + .5) / px, z0 + (np.arange(h) + .5) / pz; big, mid, soft, fine = square(h, w, 1.9), square(h, w, 1.2, 8), square(h, w, 2.4), grain(scan('white_plaster_02_diff_1k'), h, w, 3 * px); lay = tex.aniso(h, w, 1.9, .35, 2)      # lay: long level swells of the trowel, seen because the sun comes from above
    c = np.empty((h, w, 3), np.float32); dirt = np.zeros((h, w), np.float32); rust = np.zeros((h, w), np.float32); wander = (fbm(h, 64, 2.2)[:, :1] * 1.5).astype(int)
    def drip(a, b, z, length, k, iron=0):
        i0, i1 = max(0, int((a - d0) * px)), min(w, int((b - d0) * px)); n = i1 - i0
        if n < 3 or k <= 0: return
        s, f = runs(r, n, max(4, .22 * px)); s[:3] += (.5, .4, .2); s[-3:] += (.2, .4, .5); L = length * (.35 + .7 * np.abs(f)); q = z - Z[:, None]; t = np.where(q > 0, s * np.exp(-np.maximum(q, 0) / np.maximum(L, .04)), 0)
        t = np.take_along_axis(t, (np.arange(n)[None] + wander) % n, 1) * np.minimum(1, np.minimum(np.arange(n) + 1, n - np.arange(n)) / (.07 * px)); dirt[:, i0:i1] += k * t; rust[:, i0:i1] += iron * t
    def soot(a, b, z, height, k, up=False, fade=0):      # fade 1 / -1: runs out towards the right / left end
        i0, i1 = max(0, int((a - d0) * px)), min(w, int((b - d0) * px)); q = (Z - z if up else z - Z)[:, None]; dirt[:, i0:i1] += np.where(q > 0, k * np.exp(-np.maximum(q, 0) / height), 0) * np.clip(1 + (.22 if up else .45) * mid[:, i0:i1] + (.28 if up else .4) * big[:, i0:i1], .1, 3) * (np.linspace(1, 0, i1 - i0)[::fade] ** 1.5 if fade else 1)
    for name, u in units:
        y0, y1 = u['span']; i0, i1 = max(0, int((y0 - d0) * px)), int(math.ceil((y1 - d0) * px)); worn = u['worn']; q = (slice(None), slice(i0, i1)); c[q] = srgb(u['plaster'])
        sun = u['front'] in 'NS'; k = 1 + worn if worn > .5 else 2.6 + worn if sun else 1.8      # restored: broad swells of 0.3 to 2 m, three times what the sheet had: in full sun the walk's tone curve leaves a third of any step (measured in the browser, REVIEW2.md row 49)
        c[q] *= (1 + k * (.007 * big[q] + .004 * mid[q] + .008 * soft[q] + .007 * lay[q]) + .008 * fine[q])[..., None]; c[..., i0:i1, 2] *= 1 - .007 * k * soft[q]
        if sun and worn <= .5: n = max(h, w); c[q] *= (1 + .018 * fbm(n, n, 2.0, n / px / .8, 64)[:h, i0:i1])[..., None]      # clouds of 10 to 40 cm: 2 to 4 m away the sunlit plaster was even between its marks (REVIEW3.md row 64)
        for _ in range(int((4 + 7 * worn) * (y1 - y0) / 9)):      # repairs: trowelled patches, paler or greyer than the wall, their rim just visible
            cy, cz = r.uniform(i0, i1), r.uniform(.12, .95) * h; ry, rz = r.uniform(.15, .8) * px, r.uniform(.12, .9) * pz; js, is_ = slice(max(0, int(cz - 1.6 * rz)), min(h, int(cz + 1.6 * rz))), slice(max(i0, int(cy - 1.6 * ry)), min(i1, int(cy + 1.6 * ry))); gz, gy = np.mgrid[js, is_]
            m = smooth(1.02, .93, np.maximum(np.abs(gy - cy) / ry, np.abs(gz - cz) / rz) + .13 * mid[js, is_] + .05 * big[js, is_]); c[js, is_] *= 1 + (m * r.uniform(.3, 1))[..., None] * (r.choice([-.11, .05]) * worn + r.choice([-.016, .012]) * (1 + 1.5 * (worn > 0) + 1.5 * (worn <= .5 and sun)) + r.uniform(-.012, .012, 3) * worn) - (.05 * m * (1 - m))[..., None]
        doors = [y for y, b in zip(u['bays'], u['balcony']) if b != '-']; f = .03 + .82 * worn ** .7 if worn > .5 else .38 + 1.8 * worn if sun else .15 + .6 * worn      # restored, in the sun: .38 (S, new in 2023) to .74 (N1-9), in the shaded side streets .15 to .27: faint grey under sills, ears and balconies, as far as 18 and 1274 show; it has to be this strong to be seen in the sun at all
        for row, (_, _, foot, top, _) in ROWS.items():
            for y, st in zip(u['bays'], u['windows'][row - 1]):
                if row == 1 and y in doors: continue
                e = SURROUND / 2
                for s in (-1, 1): drip(y + s * (e - .1) - .11, y + s * (e - .1) + .11, foot, r.uniform(.3, 1.5 if worn > .5 else .7), f * r.choice([.3, .8, 1.6 if worn > .5 else 1]))      # water leaves the surround at its two feet
                drip(y - e, y + e, foot, .5, .5 * f * r.uniform(.2, 1.3)); soot(y - e - .05, y + e + .05, foot, .10 + .12 * worn, .16 * f + .30 * f * worn)      # heaviest right under the sill (146)
        for y in doors:
            a = BALCONY[0] / 2; drip(y - a, y + a, SLAB[0], .55, 1.1 * f); soot(y - a, y + a, SLAB[0], .35, .35 * f + .05); drip(y - 1.05, y + 1.05, HOOD[0], .5, .6 * f)
        drip(y0, y1, STRING[0], .45, .7 * f * r.uniform(.6, 1.2)); drip(y0, y1, BAND[0], .5, .8 * f); soot(y0, y1, BAND[1], .10, .5 * f, True); soot(y0, y1, STRING[1], .09, .8 * f, True)
        soot(y0, y1, FRIEZE, .30, .35 * f); drip(y0, y1, FRIEZE, .7, .45 * f * worn)
        from east_unit import openings      # here, not at the top: east_unit imports this file
        e = [y0] + [v for y, w, *_ in sorted(openings(u)) for v in (y - w / 2 - .26, y + w / 2 + .26)] + [y1]
        for p, q in zip(e[::2], e[1::2]):      # dirt over the plinth, panel by panel: heaviest beside doors, some panels nearly clean (146); each its own height and strength
            a = r.choice([0, .25, .5, .8, 1.1, 1.5]) if worn > .5 else r.choice([.5, 1, 1.6]); t = r.uniform(.5, 1.7); soot(p, q, PLINTH, .12 * t, a * (.02 + .42 * worn ** .7) + .05 * (worn <= .5) * min(1.3, f / .3), True); soot(p, q, PLINTH, .7 * t, a * (.02 + .24 * worn ** .7), True)
            for a, b, s in ((p, min(q, p + .5), 1), (max(p, q - .5), q, -1)): soot(a, b, PLINTH, r.uniform(.25, .9), r.choice([0, .12, .3]) * (.05 + worn), True, s)
        for k, dy, z, _ in u.get('ac', ()): y = u['bays'][k] + dy; drip(y - .4, y + .4, z, 1.1, .9, .5); drip(y + .1, y + .2, z, 2.2, 1.3, .8); soot(y - .5, y + .5, z, .3, .3)
        if worn > .5:
            for at in (y0, y1): i = np.abs(D - at); dirt[:] += (.14 * smooth(1.0, .5, i))[None] * np.clip(.4 + .6 * big + .4 * soft, 0, 2)      # dirt creeps out from the stone strips
            bare = smooth(2.75, 2.9, mid + .55 * big + 1.1 * np.clip(dirt, 0, .5)) * (np.abs(D - (y0 + y1) / 2) < (y1 - y0) / 2)[None]; c += (bare * .85)[..., None] * (hexc('9b958a') * (1 + .05 * fine)[..., None] - c)      # flaked down to the mortar
            for _ in range(26): i, j, s = int(r.uniform(i0, i1 - 6)), int(r.uniform(.3, .97) * h), int(r.choice([1, 1, 2, 3])); c[j:j + s + 1, i:i + s] *= r.uniform(.25, .6)      # plug holes and hooks
            for _ in range(4):                                # hair cracks from the window corners
                y = r.choice(u['bays']) + r.choice([-1, 1]) * SURROUND / 2; row = ROWS[int(r.choice([1, 2, 3]))]; i, j = (y - d0) * px, ((row[2] if r.random() < .6 else row[3]) - z0) * pz; a = -math.pi / 2 + r.normal(0, .5) if j < (row[2] - z0) * pz + 2 else math.pi / 2 + r.normal(0, .4)
                for _ in range(int(r.uniform(60, 220))):
                    a += r.normal(0, .25); i += math.cos(a); j += math.sin(a)
                    if not (0 <= int(j) < h and i0 <= int(i) < i1): break
                    c[int(j), int(i)] *= .72
        if 'spill' in u:                                      # the cream neighbour's paint runs over the seam by a hand's breadth at most, with a crack along it (189)
            e = y0 + .022 + .012 * wander[:, 0] / 1.5 + .010 * np.interp(np.arange(h), np.arange(0, h + 9, 9), r.normal(0, 1, h // 9 + 2)[:len(np.arange(0, h + 9, 9))]); over = D[None] < e[:, None]; c[over] = (srgb(u['spill']) * (1 + .02 * mid[..., None]))[over]; c[np.abs(D[None] - e[:, None]) < .6 / px] *= .55
    dirt += .05 * np.clip(big + .5 * mid - .9, 0, 2) * max(u['worn'] for _, u in units); shade(c, dirt * (1 + .2 * mid)); shade(c, rust, (.03, .22, .42)); save(c, f'facade_{units[0][0]}_c', 84)

def sheets():
    """Every wall sheet: name -> its units, two each; the odd one of a long front stands alone at its left end."""
    out = {}
    for F in FRONTS:
        us = [(n, u) for n, u in UNITS.items() if u['front'] == F]; k = len(us) % 2; out.update({g[0][0]: g for g in [us[:k]] * k + [us[i:i + 2] for i in range(k, len(us), 2)]})
    return out

# ---------------------------------------------------------------- repeating sheets
STONE_M, TILE_M = 3.2, (3.44, 3.2)      # metres one sheet covers; tiles: 16 across, 8 courses
def limestone(name, worn, seed):
    """Lioz of the frames, strips and bands after photo 18: nearly the plaster's tone, a little greyer, calm; what shows are pits and short brown veins of a few centimetres. worn: the same stone under an even dark grey film (146), paler where rain washes it."""
    r = np.random.default_rng(seed); tex.R = r; n = 2048; a, b, d, e, s = fbm(n, n, 1.7, 1), fbm(n, n, 1.1, 14), fbm(n, n, 1.8, 2), fbm(n, n, 1.5, 5), fbm(n, n, .45, 160); g = grain(scan('concrete_floor_worn_001_diff_1k'), n, n, n / 2)
    c = np.ones((n, n, 3), np.float32) * srgb((.535, .520, .470) if worn else (.70, .682, .632)).astype(np.float32); c *= (1 + .007 * a + .014 * b + .020 * s + .014 * g)[..., None]      # restored: as bright as the plaster beside it and a little cooler (18); each unit's tint brings it down
    vein = np.exp(-((a + .15 * b) / .035) ** 2) * smooth(.6, 1.8, e); shade(c, .22 * vein, (.35, .43, .54)); pit = smooth(2.2, 2.8, fbm(n, n, .55, 60) + .55 * e); shade(c, .75 * pit, (.42, .48, .55))
    if not worn:      # what sets the stone off from the plaster in 18: grey clouds of 5 to 30 cm, darker pitted patches, short runs downwards. Large steps on purpose: fine grain is lost in the sun and the shaded side had enough
        cl = fbm(n, n, 1.25, 9); c *= (1 + .028 * np.clip(cl, -2, 2))[..., None]; shade(c, .22 * smooth(.5, 2.3, cl + .5 * d), (.50, .47, .42)); shade(c, .16 * smooth(1.0, 2.6, fbm(n, n, 1.0, 24) + .5 * cl), (.5, .5, .5))
        shade(c, .5 * smooth(1.9, 2.6, fbm(n, n, .6, 40) + .8 * cl), (.42, .46, .52)); down = tex.aniso(n, n, 1.3, 7, 6); shade(c, .14 * smooth(1.1, 2.6, down + .5 * cl), (.5, .5, .5))
    if worn: shade(c, .55 + .05 * b + .04 * s + .07 * smooth(-1, 2, d + .6 * b), (.74, .70, .64)); c += (.10 * smooth(1.0, 2.4, e + .6 * b))[..., None] * (hexc('a9a498') - c); shade(c, .28 * smooth(1.5, 2.8, e + .6 * s - .4 * b), (.6, .6, .6))
    save(c, name + '_c', 84); save(normal(.5 * s + .5 * b - 7 * pit + .5 * g, .07), name + '_n', 80); save(np.stack([np.ones_like(a), .72 + .04 * b + .10 * pit + .08 * worn, 0 * a], 2)[::2, ::2], name + '_r', 74)
def render(name, worn, seed):
    """White render of cornices, fire walls and dormers, nearly fresh white: tints bring it down. worn: grey-white under grey-black lichen in clouds and spots (146, 1091)."""
    r = np.random.default_rng(seed); tex.R = r; n = 1024; a, b, d = fbm(n, n, 1.7, 1), fbm(n, n, 1.05, 10), fbm(n, n, 1.5, 3); down = tex.aniso(n, n, 1.2, 3, 3); c = np.ones((n, n, 3), np.float32) * srgb((.60, .585, .54) if worn else (.87, .86, .83)).astype(np.float32) * (1 + .010 * a + .008 * b)[..., None]
    if worn: s = fbm(n, n, .8, 40); shade(c, .55 * smooth(-1, 2.6, .6 * d + .8 * down + .5 * b), (.50, .51, .53)); shade(c, .50 * smooth(.9, 2.8, .7 * d + .6 * down + .5 * b + .7 * s), (.70, .70, .70)); shade(c, .25 * smooth(1, 2.4, a), (.1, .25, .5))
    else: shade(c, .08 * smooth(.6, 2.4, down + .3 * a))
    save(c, name + '_c', 84); save(normal(.7 * b + .8 * d + .25 * fbm(n, n, .5, 90), .11), name + '_n', 80)
def tiles(name, old, seed):
    """Canal tiles seen from above, 16 across and 8 courses up: round covers over hollow pans, each its own tone, a faint shadow under every course (208, 1274: the ribs are what one sees). old: brown to black with pale lichen (N16-21 in 1058 and 1091)."""
    r = np.random.default_rng(seed); tex.R = r; n = 1024; y, x = np.mgrid[0:n, 0:n] / n; a, b, d = fbm(n, n, 1.6, 2), fbm(n, n, .9, 20), fbm(n, n, 1.3, 6); u, v = x * 16, y * 8 + .02 * fbm(n, n, 2.2); k, q = u % 1 - .5, v % 1; cover = np.abs(k) < .33
    row, col = np.floor(v).astype(int) % 8, np.floor(u).astype(int) % 16; one = lambda s: r.normal(0, s, (8, 32))[row, (2 * col + np.where(cover, 0, np.where(k > 0, 1, -1))) % 32]
    tone = lambda s: (.38 if not old else .7) * one(s) + (.85 if not old else .6) * r.normal(0, s, (4, 4))[row // 2, (col + 2 * (row // 2)) % 16 // 4]      # new roofs: tiles differ in groups of about eight, hardly one by one (208); old ones stay mixed
    hgt = np.where(cover, np.sqrt(np.maximum(0, 1 - (k / .33) ** 2)) + .25 * (1 - q), -.45 * np.sqrt(np.maximum(0, 1 - ((np.abs(k) - .5) / .17) ** 2)) + .12 * (1 - q)); c = np.ones((n, n, 3), np.float32) * (hexc('8f6350') if old else hexc('b57156'))
    c *= (1 + tone(.13 if old else .105) + .03 * a + .025 * b)[..., None]; c[..., 1:] *= (1 + tone(.05 if old else .035))[..., None]
    if old: brown = np.clip(smooth(-.5, .9, tone(.75) + .9 * a), 0, 1); c += (.60 * brown)[..., None] * (hexc('5c463c') * (1 + .08 * b)[..., None] - c); c += (.45 * smooth(1.2, 2.2, d + .4 * a))[..., None] * (hexc('9a8f78') - c); shade(c, .55 * smooth(.9, 2.2, a - .3 * d), (.7, .7, .7))
    else: shade(c, .45 * smooth(.5, 2.4, a + .5 * d + .4 * b), (.45, .55, .6)); c += (.35 * smooth(1.7, 2.6, d + .7 * b))[..., None] * (hexc('b5a184') - c)      # soot, and lichen in small spots
    c *= 1 if old else 1.15      # photo 208 is 1.3 times brighter, Figueira's roofs beside ours 1.4 times
    shade(c, (.95 if old else .78) * np.where(cover, .70 * smooth(.14, .33, np.abs(k)), .72 + .40 * smooth(.48, .33, np.abs(k))) + .40 * smooth(.90, .97, q) * smooth(1.01, .985, q), (.62, .68, .72)); save(c, name + '_c', 84); save(normal(hgt, 6), name + '_n', 84)      # one unit of height is 75 mm, a pixel 3.4 mm: k would be 11; the steep rims are eased

def rooms():
    """What stands behind the upper panes, 8 x 4 pictures as east_unit.panes reads them. Seen from the street: a ceiling lit from the floor, the back wall below it.
    0 to 13 rooms, 14 to 19 net curtains (drawn, parted, one side), 20 to 22 curtains drawn aside, 23 and 24 panelled inner shutters, 25 to 27 paper taped to the panes (1274), 28 and 29 blinds part way down, 30 and 31 dark rooms with a paper or a card in a pane."""
    r = np.random.default_rng(1755); tex.R = r; h, w = 512, 256; y, x = np.meshgrid(np.arange(h, dtype=np.float32) / h, np.arange(w, dtype=np.float32) / w, indexing='ij'); S = np.zeros((4 * h, 8 * w, 3), np.float32); noise = lambda k: square(h, w, k)
    for i in range(32):
        wall = np.array([(.20, .20, .20), (.25, .235, .205), (.17, .185, .20), (.24, .215, .18)][i % 4]) * r.uniform(.55, 1.15); hz = r.uniform(.52, .80); vx = r.uniform(.2, .8); lean = r.uniform(-.10, .10) * (x - .5)
        c = wall * (.45 + .55 * y / hz)[..., None] * (1 + .05 * noise(1.9))[..., None]; up = y > hz + lean; c[up] = (np.array([.40, .39, .37]) * r.uniform(.5, 1.0) * (.62 + .9 * (y - hz) / (1 - hz))[..., None])[up]      # ceiling, lighter towards the window
        for s in (0, 1): side = (x < (.16 * r.random() * (1 + y))) if s else (x > 1 - .16 * r.random() * (1 + y)); c[side] *= .6
        def over(mask, col): nonlocal c; c = c + np.clip(mask, 0, 1)[..., None] * (col - c)
        for _ in range(3): a, b, t = r.uniform(0, .85), r.uniform(.08, .35), r.uniform(.12, .9 * hz); over(smooth(0, .03, x - a) * smooth(0, .03, a + b - x) * smooth(0, .03, t - y), wall * r.choice([.4, .55, .7, 1.35]) * (.75 + .5 * (x - a) / b)[..., None])      # wardrobe, door, picture, out of focus
        if i in (3, 8, 12): over(np.exp(-(((x - vx) / .05) ** 2 + ((y - hz - .06) / .02) ** 2)), np.array([1, .90, .70])); over(1. * ((np.abs(x - vx) < .006) & (y > hz + .07)), np.array([.05, .05, .05]))      # a lamp is on
        fold = lambda f, k: 1 + k * (np.sin(x * f * 6.28 + .9 * np.sin(y * 3 + i) + 2.6 * np.sin(x * 7 + i)) * .6 + np.sin(x * f * 9.7 + 2 * np.sin(x * 11 + y + i)) * .4); cloth = np.array([(.47, .47, .45), (.52, .50, .45), (.42, .43, .44)][i % 3]) * (1 - .22 * smooth(.75, 1, y))[..., None]
        if i in range(14, 20): over((.72, .85, .60, .80, .75, .9)[i - 14] * smooth(0, .02, (y, y, y - .3, np.abs(x - .5) - .06 - .10 * (1 - y), .55 - x, x - .38)[i - 14]), cloth * fold((9, 13, 11, 8, 10, 12)[i - 14], .16)[..., None])
        if i in range(20, 23): e = (.27, .20, .14)[i - 20] + .05 * np.sin(y * 3.4) + (.18 * (1 - y) if i == 21 else 0); over(.92 * smooth(.012, 0, np.minimum(x, 1 - x) - e), cloth * (1, .55, .8)[i - 20] * fold(12, .24)[..., None])
        if i in (23, 24):                                 # two leaves of three panels, one leaf of 24 folded back
            p = np.abs((x * 2) % 1 - .5) * 2; zc = np.abs((y * 3 + .06) % 1 - .5) * 2; line = np.maximum(smooth(.62, .66, p) * smooth(.72, .68, p), smooth(.80, .83, zc) * smooth(.89, .86, zc)) * (np.maximum(p / .70, zc / .87) < 1.02); col = np.array([.60, .60, .565]) * (1 - .22 * line - .75 * smooth(.985, 1, p) + .012 * noise(1.4))[..., None]; over(1.0 * (x < .5) if i == 24 else np.ones_like(x), col)
        if i in (25, 26, 27):                                  # sheets that overlap and hang a little off true, with tape
            for k in range(5): a = k * .22 - .04 + r.uniform(-.02, .02); t = 1.02 - r.choice([0, 0, .02, .16]); sl = r.normal(0, .02); m = (x > a + sl * y) & (x < a + .25 + sl * y) & (y < t + sl * x); tone = r.uniform(.88, 1.02); fold = 1 + .05 * (np.exp(-(((y * 5.3 + k) % 1 - .5) / .012) ** 2) - np.exp(-(((y * 5.3 + k) % 1 - .53) / .012) ** 2)) + .02 * np.sin(np.floor(y * 5.3 + k) * 9.1 + k); over(1. * m, np.array([.80, .83, .765]) * tone * (fold * (1 + .035 * noise(1.7)))[..., None]); over(.35 * (m & (x < a + .006 + sl * y)), np.array([.42, .43, .40])); over(.6 * (m & (np.abs(x - a - .03) < .012) & (y > t - .07) & (y < t - .01)), np.array([.66, .58, .40]))      # pale green-white, about as bright as the wall (1274); creased where it was folded, taped at the top
        if i in (28, 29): over(.96 * (y > (.47, .74)[i - 28]), np.array([(.56, .545, .50), (.50, .52, .53)][i - 28]) * (1 + .05 * np.sin(y * 200))[..., None])
        if i in (30, 31):
            for a, t in ((.16, .80), (.62, .86)) if i == 30 else ((.60, .12),): over(1. * ((x > a) & (x < a + .13) & (y > t) & (y < t + .055)), np.array([.72, .73, .70]))
        c *= (1 - .40 * smooth(.90, 1, y) - .25 * smooth(.06, 0, x) - .25 * smooth(.94, 1, x))[..., None]; S[i // 8 * h:(i // 8 + 1) * h, i % 8 * w:(i % 8 + 1) * w] = c
    save(S, 'interiors_c', 84)

def source(*names):
    """Text of these functions, so that a picture is painted again when its own code changes."""
    return ''.join(inspect.getsource(globals()[n]) for n in names)
def paint(only=None):
    f = tex.TEX / 'keys.json'; tex.TEX.mkdir(exist_ok=True); keys = json.loads(f.read_text()) if f.exists() else {}; base = source('square', 'shade', 'runs')
    jobs = {'facade_' + n: (source('wall_sheet') + repr(g), lambda n=n, g=g: wall_sheet(n, g, *((1024 * len(g), 2048) if g[0][1]['front'] in 'NS' else (512 * len(g), 1024)))) for n, g in sheets().items()}
    jobs.update(stone=(source('limestone'), lambda: limestone('stone', 0, 18)), crust=(source('limestone'), lambda: limestone('crust', 1, 146)), render=(source('render'), lambda: render('render', 0, 5)), lichen=(source('render'), lambda: render('lichen', 1, 6)), interiors=(source('rooms'), rooms), tile=(source('tiles'), lambda: tiles('tile', 0, 7)), oldtile=(source('tiles'), lambda: tiles('oldtile', 1, 8)))
    for n, (code, job) in jobs.items():
        k = hashlib.md5((base + code).encode()).hexdigest()
        if keys.get(n) != k and (not only or n in only): t = time.time(); job(); keys[n] = k; f.write_text(json.dumps(keys, indent=0)); print(f'painted {n} in {time.time() - t:.0f} s')

def materials():
    """The kit's materials with our sheets; green, glass and paint set after photos 18 and 1274. The exporter writes a pane's IOR only when its specular tint is not pure white; without it the browser's panes mirror 4 % instead of 11."""
    M = mats.materials(tex.TEX, {**{'facade_' + n: False for n in sheets()}, 'crust': True, 'render': True, 'lichen': True, 'tile': True, 'oldtile': True}); P = lambda k: M[k].node_tree.nodes['Principled BSDF'].inputs
    P('green')['Base Color'].default_value = (.005, .032, .020, 1); P('green')['Roughness'].default_value = .32; P('glass')['IOR'].default_value = 2.0; P('glass')['Specular Tint'].default_value = (.999, .999, .999, 1); [setattr(P(k)['Emission Strength'], 'default_value', 8) for k in ('cove', 'covewarm')]
    P('shopglass')['Metallic'].default_value = 0; P('shopglass')['IOR'].default_value = 2.4      # LESSONS.md: the viewer brings the pane's reflections to full strength
    for k in ('stone', 'crust'): t = M[k].node_tree; s = next(n for n in t.nodes if n.type == 'SEPARATE_COLOR'); t.links.new(s.outputs[2], t.nodes['Principled BSDF'].inputs['Metallic'])      # both channels read: the exporter keeps the file as WebP
    new = lambda name, *a, **k: M.__setitem__(name, mats._material(name, *a, tex=tex.TEX, **k))
    new('frame', (.004, .013, .010), .60)      # window frames: nearly black (18, 208); 'green' stays for the doors, which 1274 shows greener
    new('behind', img='interiors', rough=.9); P('behind')['Specular IOR Level'].default_value = 0      # the room behind a closed window: a matte picture, the clear pane before it does the mirroring
    new('room', img='interiors', rough=.9); n = M['room'].node_tree; n.links.new(next(k for k in n.nodes if k.type == 'TEX_IMAGE').outputs[0], P('room')['Emission Color']); P('room')['Emission Strength'].default_value = .8      # its own light: hardly any falls through one open casement
    new('lamppane', (.30, .305, .285), .30, alpha=.80)      # milky, dusty lamp panes; the viewer would make a material called glass clear
    return M
def uvs():
    """Mapping by material, in the front's own frame: wall sheets flat on their units, our stone at its size, the rest as in the kit."""
    W = {'facade_' + n: (g[0][1]['span'][0], g[-1][1]['span'][1]) for n, g in sheets().items()}; kit = mats.autouv({})
    def of(mat):
        if mat in W: (a, b), (z0, z1) = W[mat], WALL_Z; return lambda c, n: np.stack([(c[:, 1] - a) / (b - a), (c[:, 2] - z0) / (z1 - z0)], 1)
        return (lambda c, n: kit('stone')(c, n) * (mats.SIZE['stone'] / STONE_M)) if mat in ('stone', 'crust', 'render', 'lichen') else kit(mat)
    return of
