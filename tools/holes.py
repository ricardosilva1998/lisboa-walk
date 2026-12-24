#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Holes, open houses, walls that begin in the air, loose pieces, bare walls: found from the walk's own files, no browser.     python3 tools/holes.py <place> [--with a,b | --alone] [--light] [--over folder] [--near x,y] [--pics 6] [--all]     (--test: the rules, seconds)
parts/holes/dump.mjs runs the places (near.js) and the simple city in Node; from every street, stair and open spot, at eye height, rays go round, down and up as far as 120 m.
  void       nothing at all where the land should be: a pit, a missing piece of ground
  gap        a strip or patch without any ground, found from straight above every half metre and then seen from a spot
  through    one looks right through a house that should stand there (its walls in the simple city, also when a place hides it)
  back       one looks at the back of a one-sided wall, which the browser does not draw: an open side
  under      one looks under a wall into the house: the wall begins above the ground
  foot       a wall that begins more than 30 cm above the ground, measured every half metre along every house, also where it shows as a sliver only
  open       no wall at all within 2.5 m of where a house has one
  loose      a piece that touches nothing
  bare       a wall of one material over 40 m2 without a picture and without anything on it: to look at, no fault
Sorted by how much of the picture it takes, over all spots it is seen from. --with: only these neighbours (default: those of app/places.json within 40 m, and Rossio; not Rua Augusta and Rua da Prata, city/), in their light version; +a: in full, as the two nearest places are. --light: what stands while the place is loading. --over: files in there go before the project's own. --near: only from spots within 45 m of there, seconds. --pics: small pictures of so many finds per 90 m, cast by rays, no browser and no queue.
HOLES_BARE=1: Rossio has not come yet. Exit code 0 no fault, 1 faults, 2 a place did not load. Report: tools/cache/holes/<place>.json (<place>-alone, -light). Notes: parts/holes/NOTES.md"""
import json, math, os, pathlib, re, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'tools/cache/holes'
GONE = {'c2400801044001'}      # houses of the simple city that are left out on purpose. São Domingos, 23 December: its stairs run there, no building in OpenStreetMap
if __name__ == '__main__' and 'HOLES_IN' not in os.environ:      # numpy, shapely and embree come with uv
    os.environ['HOLES_IN'] = '1'; os.execvp('uv', ['uv', 'run', '-q', '--with', 'numpy', '--with', 'shapely>=2.1', '--with', 'embreex', '--with', 'pillow', 'python', __file__, *sys.argv[1:]])
import numpy as np, shapely
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
sys.path.insert(0, str(ROOT / 'tools'))
import guard, seams      # guard: ends the script when it takes too much memory

EYE, SEE, STEP, STATION, ROUND = 1.65, 120., 4., 90., 50.      # eye height; how far a fault counts; metres between eyes; between two dumps; metres round the place that are loaded
AZ, EL = np.radians(np.arange(0, 360, 2)), np.radians([-50, -38, -29, -22, -16, -12, -9, -7, -5.3, -4, -2.8, -1.7, -.8, 0, 1, 2.2, 3.6, 5, 7, 9, 11.5, 14, 17, 20, 24, 28, 33, 39, 46, 53])
RAYS = np.stack([np.outer(np.cos(EL), np.cos(AZ)), np.outer(np.cos(EL), np.sin(AZ)), np.outer(np.sin(EL), np.ones_like(AZ))], -1).reshape(-1, 3)
SHARE = np.repeat(np.cos(EL) * np.gradient(EL), len(AZ)) * math.radians(2) / 1.6      # part of a picture (about 1.6 sr) that a ray stands for
LEAST = dict(void=.002, gap=.0002, through=.004, back=.004, under=.002)      # smaller than this in every view: not told

class Scene:
    """Triangles one can shoot at. side: 0 seen from its front only, 1 from its back only, 2 both; soft: glass and leaves, one looks through them."""
    def __init__(self, tri, side=None, soft=None):
        self.o = tri.reshape(-1, 3).mean(0) if len(tri) else np.zeros(3); self.t = (tri - self.o).astype(np.float32); n = np.cross(self.t[:, 1] - self.t[:, 0], self.t[:, 2] - self.t[:, 0]).astype(float)
        self.n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; self.side = np.zeros(len(tri), int) + (2 if side is None else side); self.soft = np.zeros(len(tri), bool) | (False if soft is None else soft)
        # a wall is often two opposite faces on one spot: the drawn one has to come first from either side, so such twins move 1 mm to where they are seen from (all others stay: it would open cracks in thin bars)
        way = self.n * np.array([1, -1, 0])[self.side][:, None]; up = np.sign(way @ [.531, .283, .799]); flat = way * up[:, None]; twin = np.zeros(len(tri), bool)
        for shift in (0, .5):      # two grids: noise at the edge of a cell parts no pair in both
            _, g = np.unique((np.floor(np.c_[flat * 50, (flat * self.t[:, 0]).sum(1) * 500] + shift).astype(np.int64) * [1, 107, 11449, 1225043]).sum(1), return_inverse=True); twin |= (np.bincount(g, up > 0) > 0)[g] & (np.bincount(g, up < 0) > 0)[g]
        self.t += (way * (.001 * twin)[:, None])[:, None].astype(np.float32)
        self.river = -1e9; self.s = rtcs.EmbreeScene(); self.mesh = TriangleMesh(self.s, self.t) if len(tri) else None
    def first(self, o, d):      # the first triangle on each ray, whatever it is: distance (inf) and number (-1)
        if not len(self.t) or not len(o): return np.full(len(o), np.inf), np.full(len(o), -1)
        r = self.s.run((o - self.o).astype(np.float32), d.astype(np.float32), output=1); p = r['primID'].astype(int); return np.where(p < 0, np.inf, r['tfar']), p
    def look(self, o, d, most=14):
        """What the eye sees: distance and triangle of the first thing that is drawn; the first wall met from its undrawn side before it; whether glass or leaves came before it."""
        n = len(o); t, p, bt, bp, soft = np.full(n, np.inf), np.full(n, -1), np.full(n, np.inf), np.full(n, -1), np.zeros(n, bool); at, on = np.zeros(n), np.arange(n)
        for _ in range(most):
            h, q = self.first(o[on] + d[on] * at[on, None], d[on]); hit = q >= 0; on, h, q = on[hit], h[hit] + at[on[hit]], q[hit]
            if not len(on): break
            back = (self.n[q] * d[on]).sum(1) > 0; undrawn = (self.side[q] == 0) & back | (self.side[q] == 1) & ~back; pane = self.soft[q] & ~undrawn; seen = ~undrawn & ~pane
            t[on[seen]], p[on[seen]] = h[seen], q[seen]; soft[on[pane]] = True; new = undrawn & ~self.soft[q] & (bp[on] < 0); bt[on[new]], bp[on[new]] = h[new], q[new]
            at[on] = h + 2e-4; on = on[~seen]
        else: t[on], p[on], soft[on] = at[on], q[~seen], True      # so many leaves are a tree, not the sky
        return t, p, bt, bp, soft
    def wall(self, o, d, deep=3.):      # a wall stands there: something drawn within deep metres, or further in a front that faces us (a recess, a room, a passage's other side)
        t, p, _, _, soft = self.look(o, d); return (t < deep) | (t < 15) & ((self.n[p] * d).sum(1) < -.3) | soft
    def roofed(self, o, up=.5): t = self.look(o, np.tile([0., 0., 1.], (len(o), 1)))[0]; return (t < 9) & (t + up > 2.2)      # a drawn ceiling above, high enough to walk under (up: metres of o above the ground): a passage or an arcade

def judge(world, want, land, eyes, clear=lambda q: np.ones(len(q), bool)):
    """All faults seen from these eyes, one row per ray: (kind, eye, ray, spot, triangle of the world or -1, house or -1). clear: which spots may be judged at all."""
    rows = []
    for i, e in enumerate(eyes):
        o = np.repeat(e[None], len(RAYS), 0); t, p, bt, bp, soft = world.look(o, RAYS); wt, wp = want.first(o, RAYS)
        far = np.where(np.isfinite(t), t, 1e4); say = lambda kind, m, at, tri, house: rows.extend((kind, i, k, o[k] + RAYS[k] * at[k], int(tri[k]), int(house[k])) for k in np.nonzero(m & clear(o + RAYS * np.where(np.isfinite(at), at, 0)[:, None]))[0]); none = np.full(len(RAYS), -1)
        lt, lp = land.first(o, RAYS); void = ~np.isfinite(t) & (lp >= 0) & (lt > 1) & (lt < SEE) & (np.abs(RAYS[:, 2]) > .05) & (bp < 0) & (wp < 0) & (o[:, 2] + RAYS[:, 2] * np.where(np.isfinite(lt), lt, 0) > world.river + .1); k = np.nonzero(~np.isfinite(t) & ~void & (lp < 0) & (bp < 0) & (wp < 0) & (RAYS[:, 2] < -.18))[0]
        if len(k):      # no land known either: a hole in the simple city itself, when land lies on both sides of it (a quay has it on one side only)
            g = -EYE / RAYS[k, 2]; at = o[k] + RAYS[k] * g[:, None] + [0, 0, 30]; on = lambda x, y: np.any([land.first(at + [x * s, y * s, 0], np.tile([0., 0., -1.], (len(k), 1)))[1] >= 0 for s in (4, 9, 16)], 0); k, g = (q[on(1, 0) & on(-1, 0) | on(0, 1) & on(0, -1)] for q in (k, g)); void[k], lt[k] = True, g
        say('void', void, lt, none, none)      # shortcut: the land of the simple city is the measure, a place that digs deeper on purpose has its own floor there
        # through: into the front of a house and out at its back, without anything drawn before that
        inn = np.nonzero((wp >= 0) & (wt < SEE) & ((want.n[wp] * RAYS).sum(1) < -.15) & (far > wt + 1))[0]; ot, op = want.first(o[inn] + RAYS[inn] * (wt[inn, None] + .02), RAYS[inn]); ot = ot + wt[inn] + .02
        ok = (op >= 0) & (want.house[op] == want.house[wp[inn]]) & (ot - wt[inn] > 3) & (o[inn, 2] + RAYS[inn, 2] * wt[inn] < want.top[want.house[wp[inn]]] - 2.5); thro = np.zeros(len(RAYS), bool); thro[inn[ok]] = far[inn[ok]] > ot[ok] + 1
        k = np.nonzero(thro)[0]
        if len(k):      # sky over a house that is only lower than the simple one is no hole: a roof lies below the ray
            down = np.tile([0., 0., -1.], (len(k), 1)); deep = np.where(np.isfinite(wt), wt, 0); deep[inn] = ot - wt[inn]
            for s in (.15, .5): m = o[k] + RAYS[k] * (wt[k] + deep[k] * s)[:, None]; a, b = (q.first(m, down)[0] for q in (world, land)); thro[k[np.isfinite(a) & (a < b - 2.5) | (s < .5) & world.roofed(m, b)]] = False
        say('through', thro, wt, bp, np.where(wp >= 0, want.house[wp], -1))
        # back: what is behind the undrawn wall lies clearly further away, so it is no thin thing whose other side is drawn
        back = (bp >= 0) & (bt < SEE) & (far > bt + 1) & ~thro & ~soft & (np.abs(world.n[bp][:, 2]) < .5); say('back', back, bt, bp, none)
        # under: a floor (or nothing) inside a house, seen without a wall or a pane before it, over the low rays
        inside = np.zeros(len(RAYS), bool); inside[inn[ok]] = (far[inn[ok]] > wt[inn[ok]] + 1) & (far[inn[ok]] < ot[ok] - .3); flat = (p >= 0) & (world.n[p][:, 2] > .7); low = inside & flat & ~soft & ~back & (RAYS[:, 2] < 0); k = np.nonzero(low)[0]
        if len(k):      # a floor with a drawn wall behind it is a room, seen through a door or a shop window
            level = RAYS[k] * [1, 1, 0]; level /= np.linalg.norm(level, axis=1)[:, None]; q = o[k] + RAYS[k] * t[k, None] + [0, 0, .5]; low[k] = ~(world.look(q, level)[0] < want.first(q, level)[0] + .5) & ~world.roofed(q)
        say('under', low, t, p, np.where(wp >= 0, want.house[wp], -1))
    return rows

HEIGHTS = np.array([.12, .3, .6, 1, 1.5, 2, 2.6, 3.3, 4.5])
def feet(world, want, land, eyes, mine):      # along the walls of the simple houses, half a metre before each: (kind, spot, eye, metres above the ground, house)
    v = want.t.astype(float) + want.o; up = np.abs(want.n[:, 2]) < .2; v, n, house = v[up], want.n[up], want.house[up]; a = v[np.arange(len(v)), v[..., 0].argmin(1)][:, :2]; b = v[np.arange(len(v)), v[..., 0].argmax(1)][:, :2]; steep = np.ptp(v[..., 0], axis=1) < np.ptp(v[..., 1], axis=1); a[steep], b[steep] = v[steep, v[steep][..., 1].argmin(1)][:, :2], v[steep, v[steep][..., 1].argmax(1)][:, :2]
    l = np.linalg.norm(b - a, axis=1); many = np.maximum((l / .5).astype(int), 1); i = np.repeat(np.arange(len(v)), many); f = (np.arange(len(i)) - np.repeat(np.cumsum(many) - many, many) + .5) / many[i]; q = a[i] + (b - a)[i] * f[:, None]; n, house = n[i] * [1, 1, 0], house[i]; o = q + n[:, :2] * .5
    keep = mine(o); keep[np.nonzero(keep)[0][~np.isin(np.arange(keep.sum()), np.unique(np.round(np.c_[o[keep], n[keep][:, :2]] / .4), axis=0, return_index=True)[1])]] = False; o, n, house = o[keep], n[keep], house[keep]
    if not len(o) or not len(eyes): return []
    down = np.tile([0., 0., -1.], (len(o), 1)); z = 300 - land.first(np.c_[o, np.full(len(o), 300.)], down)[0]; free = np.isfinite(z); z = np.where(free, z, 0); t, *_ = world.look(np.c_[o, z + 2.4], down); z = np.where(t < 5, z + 2.4 - t, z); at = np.c_[o, z + .05]; free &= want.first(at, -down)[1] < 0
    at, n, house, z = at[free], n[free], house[free], z[free]; H = len(HEIGHTS); r = np.repeat(np.c_[at[:, :2], z], H, 0) + np.c_[np.zeros((len(at) * H, 2)), np.tile(HEIGHTS, len(at))]; wall = world.wall(r, np.repeat(-n, H, 0)).reshape(-1, H); wall |= world.roofed(np.c_[at[:, :2], z + .5] - n * 1.5)[:, None]
    low = np.where(wall.any(1), wall.argmax(1), -1); bad = np.nonzero((low == -1) | (low > 1))[0]; out = []
    if not len(bad): return out
    c = np.c_[at[bad][:, :2], z[bad] + np.where(low[bad] < 0, 1.2, HEIGHTS[np.maximum(low[bad] - 1, 0)] * .7)]; near = np.argsort(np.linalg.norm(c[:, None] - eyes[None], axis=2), 1)[:, :8]; who = np.full(len(c), -1)
    for k in near.T[::-1]: d = np.linalg.norm(c - eyes[k], axis=1); t, *_ = world.look(eyes[k], (c - eyes[k]) / d[:, None]); who = np.where((t > d - .05) & (d < 60), k, who)
    return [('open' if low[b] < 0 else 'foot', c[i], int(who[i]), float(HEIGHTS[low[b]]) if low[b] >= 0 else 0., int(house[b])) for i, b in enumerate(bad) if who[i] >= 0]

def hang(world, tri, eyes, mine):      # large walls of the place itself (tri) that end in the air, nothing drawn below them for 3 m inwards and no ceiling: (kind, spot, eye, metres above the floor, triangle)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area = np.linalg.norm(n, axis=1) / 2; big = np.nonzero((area > 2) & (np.abs(n[:, 2]) < .2 * area) & (np.ptp(tri[..., 2], axis=1) > 1.5))[0]
    v = np.take_along_axis(tri[big], np.argsort(tri[big][..., 2], 1)[..., None], 1); flat = v[:, 1, 2] - v[:, 0, 2] < .1; big, v = big[flat], v[flat]; l = np.linalg.norm(v[:, 1] - v[:, 0], axis=1); many = np.maximum((l / .5).astype(int), 1); i = np.repeat(np.arange(len(v)), many); f = (np.arange(len(i)) - np.repeat(np.cumsum(many) - many, many) + .5) / np.maximum(many[i], 1)
    n = (n[big] / area[big, None] / 2)[i]; o = v[i, 0] + (v[i, 1] - v[i, 0]) * f[:, None]; keep = mine(o[:, :2]); o, n, i = o[keep], n[keep], big[i[keep]]
    if not len(o) or not len(eyes): return []
    down = np.tile([0., 0., -1.], (len(o), 1)); t = world.look(o + n * .25 + [0, 0, .1], down)[0] - .1; low = o - [0, 0, .15]; side = n[:, [1, 0, 2]] * [1, -1, 1]; inn = lambda q: np.any([world.wall(q, (k * side - n) / math.hypot(1, k), 3.25) for k in (-1, 0, 1)], 0)      # also at a slant: a foot set back ends before the corner
    bad = np.nonzero((t > .3) & (t < 12) & ~inn(low + n * .25) & ~inn(np.c_[o[:, :2], o[:, 2] - t * .5] + n * .25) & (world.look(low - n, -down)[0] > 3))[0]; c = np.c_[o[bad][:, :2], o[bad][:, 2] - np.minimum(t[bad] * .5, 1)]; out = []
    if not len(c): return out
    near = np.argsort(np.linalg.norm(c[:, None] - eyes[None], axis=2), 1)[:, :12]
    for b, q, ks in zip(bad, c, near):
        v = q - eyes[ks]; d = np.linalg.norm(v, axis=1); w = world.look(eyes[ks], v / d[:, None])[0]; k = np.nonzero((w > d - .05) & (d < 60) & ((v * n[b]).sum(1) < 0))[0]
        if len(k): out.append(('foot', q, int(ks[k[0]]), round(float(t[b]), 1), int(i[b])))
    return out

def along(found, eyes, name):      # spots of one wall side by side are one fault
    out, by = [], {}
    for f in found: by.setdefault((f[0], f[4]), []).append(f)
    for (kind, house), l in by.items():
        at = np.array([f[1] for f in l])
        for g in shapely.get_parts(shapely.union_all(shapely.buffer(shapely.points(at[:, :2]), .8))):
            m = np.nonzero(shapely.contains_xy(g, *at[:, :2].T))[0]; k = m[np.linalg.norm(at[m] - at[m].mean(0), axis=1).argmin()]; wide = float(np.hypot(*np.ptp(at[m][:, :2], axis=0))) + .5; high = max(l[q][3] for q in m) or 3.; d = np.linalg.norm(eyes[l[k][2]] - at[k])
            if wide < 1: continue
            share = min(1., wide * high / d ** 2 / 1.6); out.append(dict(kind=kind, what=name('through', -1, house) + (f', up to {high} m' if kind == 'foot' else ''), at=at[k].round(1).tolist(), low=round(float(at[m][:, 2].min()), 1), high=round(float(at[m][:, 2].max()), 1), wide=round(wide, 1), picture=round(share, 4), eyes=1, score=round(share, 4), pos=eyes[l[k][2]].round(2).tolist(), look=at[k].round(2).tolist()))
    return out

def bald(world, land, eyes, q):      # q: points on the map. Those where no floor lies within 3 m of the land's height, under the open sky, and that an eye sees: (spot, eye, share of its picture)
    down = np.array([0., 0., -1.]); z = 300 - land.first(np.c_[q, np.full(len(q), 300.)], np.tile(down, (len(q), 1)))[0]; q, z = q[np.isfinite(z)], z[np.isfinite(z)]; top = np.c_[q, z + 2.4]
    t, p, *_ = world.look(top, np.tile(down, (len(q), 1))); no = ~(t < 5.4); top, z = top[no], z[no]; roof = world.first(top, np.tile(-down, (len(top), 1)))[1] >= 0; at = np.c_[top[~roof][:, :2], z[~roof]]; out = []
    if not len(at) or not len(eyes): return out
    near = np.argsort(np.linalg.norm(at[:, None] - eyes[None], axis=2), 1)[:, :5]; best = np.zeros(len(at)); who = np.zeros(len(at), int)
    for k in near.T:
        v = at - eyes[k]; d = np.linalg.norm(v, axis=1); t, *_ = world.look(eyes[k], v / d[:, None]); share = np.where((t > d + .5) & (d < 60), .25 * np.abs(v[:, 2]) / d ** 3 / 1.6, 0); m = share > best; best[m], who[m] = share[m], k[m]      # .25: m2 of one cell
    return [(at[i], who[i], best[i]) for i in np.nonzero(best)[0]]

def loose(tri, own, world, mine, small=6., here=lambda q: np.ones(len(q), bool)):      # mine: the triangles whose pieces are asked for; here: the spots of them
    """Pieces (connected triangles of one mesh) that touch nothing else: none of their edges, made 4 cm longer at both ends, and no short ray from their corners meets anything of another piece."""
    at_ = np.nonzero(mine)[0]; T = tri[at_]
    if not len(T): return []
    key = np.round((T.reshape(-1, 3) - T.reshape(-1, 3).min(0)) / .004).astype(np.uint64); key = (key[:, 0] * np.uint64(73856093) ^ key[:, 1] * np.uint64(19349663) << np.uint64(7) ^ key[:, 2] * np.uint64(83492791) << np.uint64(13)) * np.uint64(0x9E3779B97F4A7C15) + np.repeat(own[at_], 3).astype(np.uint64); _, v = np.unique(key, return_inverse=True); v = v.reshape(-1, 3); label = np.arange(v.max() + 1)
    while True:      # smallest number spreads through each piece
        low = label[v].min(1); new = label.copy(); np.minimum.at(new, v.ravel(), np.repeat(low, 3)); new = new[new]
        if (new == label).all(): break
        label = new
    mark = label[v[:, 0]]; piece = np.full(len(tri), -1); piece[at_] = mark; order = np.argsort(mark, kind='stable'); cut = np.nonzero(np.diff(mark[order]))[0] + 1; lows, highs = T.min(1)[order], T.max(1)[order]; starts = np.r_[0, cut]; a, b = np.minimum.reduceat(lows, starts), np.maximum.reduceat(highs, starts); sizes = np.linalg.norm(b - a, axis=1); fits = (sizes > .15) & (sizes < small) & here((a + b) / 2); out = []; O, D, L, W = [], [], [], []; groups = []
    ends = np.r_[cut, len(order)]
    for k in np.nonzero(fits)[0]:
        g = at_[order[starts[k]:ends[k]]]; c = tri[g].reshape(-1, 3); lo, hi = c.min(0), c.max(0)
        c = np.unique(np.round(c, 3), axis=0); pick = c[np.linspace(0, len(c) - 1, min(len(c), 40)).astype(int)]; e = tri[g[np.linspace(0, len(g) - 1, min(len(g), 40)).astype(int)]]; a, b = e.reshape(-1, 3), e[:, [1, 2, 0]].reshape(-1, 3); l = np.linalg.norm(b - a, axis=1); ok = l > 1e-4; a, b, l = a[ok], b[ok], l[ok]; u = (b - a) / l[:, None]
        six = np.concatenate([np.eye(3), -np.eye(3)])
        # 20 cm to a wall or a ceiling nobody notices, 8 cm over the ground one does
        O += [a - u * .04, np.repeat(pick, 6, 0)]; D += [u, np.tile(six, (len(pick), 1))]; L += [l + .08, np.tile([.2, .2, .2, .2, .2, .08], len(pick))]; W.append(np.full(len(a) + 6 * len(pick), len(groups))); groups.append((g, lo, hi))
    if not groups: return []
    O, D, L, W = map(np.concatenate, (O, D, L, W)); touch = np.zeros(len(groups), bool); at, on = np.zeros(len(O)), np.arange(len(O))
    for _ in range(12):
        on = on[~touch[W[on]]]; h, q = world.first(O[on] + D[on] * at[on, None], D[on]); keep = (q >= 0) & (h + at[on] < L[on]); on, h, q = on[keep], h[keep], q[keep]
        if not len(on): break
        first = np.array([groups[w][0][0] for w in W[on]]); other = piece[q] != piece[first]; touch[W[on[other]]] = True; at[on] += h + 1e-4
    return [(g, lo, hi) for (g, lo, hi), t in zip(groups, touch) if not t]

def spots(place, ways):      # eyes: along every street that touches the place, then an open grid over its outline
    area = shapely.union_all([shapely.Polygon(r).buffer(0) for r in [place['outline'], *place.get('hide', [])]]); wide = area.buffer(45); out = []      # also from the streets round it: a hole may only be seen from there
    for _, kind, name, bridge, pts in ways:
        p = np.array([q[:2] for q in pts], float)
        if bridge or len(p) < 2 or not shapely.box(*p.min(0), *p.max(0)).intersects(wide): continue
        p = p[::int(STEP)]; out.append(p[shapely.contains_xy(wide, *p.T)])
    x0, y0, x1, y1 = area.bounds; g = np.stack(np.meshgrid(np.arange(x0, x1, 8.), np.arange(y0, y1, 8.)), -1).reshape(-1, 2); out.append(g[shapely.contains_xy(area, *g.T)]); p = np.concatenate(out); grid = np.arange(len(p)) >= len(p) - len(out[-1]); _, i = np.unique(np.round(p / 3), axis=0, return_index=True); i = np.sort(i); return p[i], grid[i], area      # grid: not on a street, so perhaps inside a house

def dump(names, places, tag, light=False, over=None):      # places: (spot, box) each; all in one run of Node, which loads everything once
    OUT.mkdir(parents=True, exist_ok=True); f = OUT / tag; [q.unlink(missing_ok=True) for w in OUT.glob('*.want.bin') if time.time() - w.stat().st_mtime > 7200 for q in (w, w.with_name(w.name[:-9] + '.bin'), w.with_name(w.name[:-9] + '.json'))]      # what a run that was stopped left behind: 3.5 GB on 23 December
    rossio = 'HOLES_BARE' not in os.environ and any(b[0] < 60 and b[2] > -60 and b[1] < 95 and b[3] > -103 for _, b in places); f.with_name(tag + '.in').write_text(json.dumps([dict(at=[*map(float, a)], box=[*map(float, b)]) for a, b in places]))
    r = subprocess.run(['node', '--max-old-space-size=6000', 'parts/holes/dump.mjs', '--places', ','.join(names), '--stations', f'{f}.in', '--out', str(f), *(['--light'] if light else []), *(['--rossio'] if rossio else []), *(['--over', str(pathlib.Path(over).resolve())] if over else [])], cwd=ROOT, capture_output=True, text=True); pathlib.Path(f'{f}.in').unlink()
    if r.returncode: raise RuntimeError(r.stderr[-1500:])

def load(f):
    j = json.loads(pathlib.Path(f'{f}.json').read_text()); b = np.fromfile(f'{f}.bin', np.uint8); n = j['triangles']; tri = b[:36 * n].view(np.float32).reshape(-1, 3, 3).astype(float); own = b[36 * n:].view(np.uint32).astype(int)
    w = np.fromfile(f'{f}.want.bin', np.uint8); k = j['wanted']; houses, which, land = w[:36 * k].view(np.float32).reshape(-1, 3, 3).astype(float), w[36 * k:40 * k].view(np.uint32).astype(int), w[40 * k:].view(np.float32).reshape(-1, 3, 3).astype(float)
    for e in ('.bin', '.want.bin', '.json'): pathlib.Path(f'{f}{e}').unlink()
    stay = np.array([str(h[0]) not in GONE for h in j['houses']] or [True])[which]; houses, which = houses[stay], which[stay]
    get = lambda q: np.array([m[q] for m in j['meshes']] or [0]); keep = ~get('unseen')[own].astype(bool) & np.isfinite(tri).all((1, 2)); tri, own = tri[keep], own[keep]
    world = Scene(tri, get('side')[own], (get('glass') | get('cut')).astype(bool)[own]); want = Scene(houses); world.river = j.get('river', -1e9); want.house = which; want.top = np.full(len(j['houses']) + 1, -99.); np.maximum.at(want.top, which, houses[..., 2].max(1)); return j, world, want, Scene(land), own, tri

def stations(p):      # the eyes in groups, each as many as fit into a square of STATION metres
    left, out = np.arange(len(p)), []
    while len(left): q = p[left]; m = max((((q >= c) & (q <= c + STATION)).all(1) for c in (q[0] - STATION * np.array(k) for k in np.ndindex(2, 2))), key=np.sum); m = m if m.any() else np.arange(len(q)) == 0; out.append(left[m]); left = left[~m]
    big = [g for g in out if len(g) > 5] or out[:1]; mid = np.array([p[g].mean(0) for g in big])      # a few lone spots join the nearest group
    for g in out:
        if not any(g is b for b in big): k = np.linalg.norm(mid - p[g].mean(0), axis=1).argmin(); big[k] = np.r_[big[k], g]
    return big

def gather(rows, eyes, name):      # rays of the same fault together: same kind, same thing, spots within 4 m of each other
    out = {}
    for kind, i, k, at, tri, house in rows: out.setdefault((kind, name(kind, tri, house)), []).append((i, k, at))
    faults = []
    for (kind, what), l in out.items():
        at = np.array([a for *_, a in l]); cell = np.unique(np.floor(at / 4), axis=0); blob = shapely.union_all(shapely.box(*(cell[:, :2] * 4 - .1).T, *(cell[:, :2] * 4 + 4.1).T))
        for g in shapely.get_parts(blob):
            m = np.nonzero(shapely.contains_xy(g, *at[:, :2].T))[0]; see = {}
            for q in m: see[l[q][0]] = see.get(l[q][0], 0) + SHARE[l[q][1]]
            best = max(see, key=see.get)
            if see[best] < LEAST[kind]: continue
            a = at[m]; mid = np.median(a[[l[q][0] == best for q in m]], 0); faults.append(dict(kind=kind, what=what, at=mid.round(1).tolist(), low=round(a[:, 2].min(), 1), high=round(a[:, 2].max(), 1), wide=round(float(np.hypot(*np.ptp(a[:, :2], axis=0))), 1), picture=round(see[best], 3), eyes=len(see), score=round(sum(see.values()), 2), pos=eyes[best].round(2).tolist(), look=mid.round(2).tolist()))
    return faults

def bare(world, eyes, own, mine, least=40.):      # walls of one material on which nothing sits: (eye, m2 seen, middle, size, triangle), each wall once from the spot that sees most of it
    walls = {}; sr = SHARE * 1.6
    for i, e in enumerate(eyes):
        t, p, *_ = world.look(np.repeat(e[None], len(RAYS), 0), RAYS); k = np.nonzero((p >= 0) & (t < 60))[0]; q = p[k]; n = world.n[q]; n = np.where(((n * RAYS[k]).sum(1) > 0)[:, None], -n, n); cos = -(n * RAYS[k]).sum(1); up = np.abs(n[:, 2]) < .2; k, q, n, cos = k[up], q[up], n[up], cos[up]
        at = e + RAYS[k] * t[k, None]; m2 = sr[k] * t[k] ** 2 / np.maximum(cos, .2); turn = np.round(np.degrees(np.arctan2(n[:, 1], n[:, 0])) / 6) % 60; ang = np.radians(turn * 6); off = at[:, 0] * np.cos(ang) + at[:, 1] * np.sin(ang); along = -at[:, 0] * np.sin(ang) + at[:, 1] * np.cos(ang)
        for key in np.unique(np.c_[turn, np.floor(off / .8), own[q]][mine[q]], axis=0):
            w = (turn == key[0]) & (np.abs(off - (key[1] + .5) * .8) < .9); a = w & (own[q] == key[2])
            if m2[a].sum() < least: continue
            l0, l1 = np.percentile(along[a], [5, 95]); z0, z1 = np.percentile(at[a][:, 2], [5, 95]); room = w & (along > l0) & (along < l1) & (at[:, 2] > z0) & (at[:, 2] < z1); clean = m2[room & a].sum() / max(m2[room].sum(), 1e-9)
            if clean < .97 or (l1 - l0) * (z1 - z0) < least * .8 or min(l1 - l0, z1 - z0) < 3: continue
            mid = at[a].mean(0); name = (int(key[2]), *np.round(mid / 8).astype(int)); size = float(m2[a].sum())
            if size > walls.get(name, (0, 0))[1]: walls[name] = (i, size, mid, (float(l1 - l0), float(z1 - z0)), int(q[a][0]), float(sr[k[a]].sum() / 1.6))
    return list(walls.values())

def patches(found, eyes):      # bald cells side by side are one gap
    if not found: return []
    at = np.array([f[0] for f in found]); who = np.array([f[1] for f in found]); share = np.array([f[2] for f in found]); out = []
    for g in shapely.get_parts(shapely.union_all(shapely.box(*(at[:, :2] - .3).T, *(at[:, :2] + .3).T))):
        m = shapely.contains_xy(g, *at[:, :2].T); total = {k: share[m & (who == k)].sum() for k in np.unique(who[m])}; best = max(total, key=total.get)
        if total[best] < LEAST['gap'] or m.sum() < 2: continue
        mid = at[m][np.linalg.norm(at[m] - at[m].mean(0), axis=1).argmin()]; out.append(dict(kind='gap', what=f'ground, {m.sum() / 4:.1f} m2', at=mid.round(1).tolist(), low=round(at[m][:, 2].min(), 1), high=round(at[m][:, 2].max(), 1), wide=round(float(np.hypot(*np.ptp(at[m][:, :2], axis=0))), 1), picture=round(float(total[best]), 4), eyes=len(total), score=round(float(share[m].sum()), 4), pos=eyes[best].round(2).tolist(), look=mid.round(2).tolist()))
    return out

def picture(world, own, M, f, path, w=420, h=300):      # a plain picture of a find, cast ray by ray: magenta nothing there, red the undrawn back of a wall, a white ring round the spot
    from PIL import Image, ImageDraw
    e, to = np.array(f['pos']), np.array(f['look']); a = to - e; a /= np.linalg.norm(a) + 1e-9; r = np.cross(a, [0, 0, 1.]); r /= np.linalg.norm(r) + 1e-9; u = np.cross(r, a); x, y = np.meshgrid((np.arange(w) - w / 2) / w * 1.5, (h / 2 - np.arange(h)) / w * 1.5); d = (a + x.reshape(-1, 1) * r + y.reshape(-1, 1) * u); d /= np.linalg.norm(d, axis=1)[:, None]
    t, p, bt, bp, _ = world.look(np.repeat(e[None], len(d), 0), d); c = np.array([m['colour'] for m in M])[own[p]] ** .45 * (.45 + .55 * np.abs(world.n[p] @ np.array([.45, -.35, .82])))[:, None]; c[p < 0] = np.where(d[p < 0][:, 2:] > 0, [[.55, .75, 1]], [[1, 0, 1]]); red = (bp >= 0) & (np.where(np.isfinite(t), t, 1e4) > bt + 1); c[red] = c[red] * .4 + [.6, 0, 0]
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8).reshape(h, w, 3)); g = ImageDraw.Draw(im); g.ellipse([w / 2 - 14, h / 2 - 14, w / 2 + 14, h / 2 + 14], outline='white', width=2); g.text((4, 3), f'{f["kind"]} {f["at"]} {f["what"][:46]}', fill='yellow', stroke_width=1, stroke_fill='black'); path.parent.mkdir(parents=True, exist_ok=True); im.save(path, quality=85)

def page():      # Rua Augusta and Rua da Prata with their houses, 13.3 m deep: the street page (city/) builds them, which does not run here
    return shapely.union_all([shapely.MultiPoint([p for h in d['houses'] for p in zip(h['x'], h['y'])]).convex_hull.buffer(13.3) for f in (ROOT / 'city/data').glob('*.json') if isinstance(d := json.loads(f.read_text()), dict) and isinstance(d.get('houses'), list) and d['houses'] and 'x' in d['houses'][0]])

OVER = []
def placed(name): return json.loads(next(f for f in [*(pathlib.Path(o) / 'parts' / name / 'place.json' for o in OVER), ROOT / 'parts' / name / 'place.json'] if f.is_file()).read_text())      # its place.json, the one of --over first

def run(zone, beside, light=False, over=None, tag='', near=None, pics=0):
    OVER[:] = [over] if over else []
    place = placed(zone); ways = json.loads((ROOT / 'far/cache/ways.json').read_text()); p, grid, area = spots(place, ways); k = np.full(len(p), True) if near is None else np.hypot(*(p - near).T) < 45; p, grid = p[k], grid[k]; full, beside = [zone, *beside], [b.strip('+') for b in beside]; faults, state, skipped, mine = [], {}, [0, 0], area.buffer(6).difference(shapely.union_all([shapely.Polygon(d['outline']).buffer(-.3) for o in beside if not (d := placed(o)).get('line')]).difference(area)).difference(page()); shapely.prepare(mine)      # a neighbour's own ground is judged in its own run, where it stands in full
    x0, y0, x1, y1 = area.bounds; cells = np.stack(np.meshgrid(np.arange(x0 - 6, x1 + 6, .5), np.arange(y0 - 6, y1 + 6, .5)), -1).reshape(-1, 2) + .13; cells = cells[shapely.contains_xy(mine, *cells.T)]
    groups = stations(p); boxes = [((p[g].min(0) + p[g].max(0)) / 2, (*np.maximum(p[g].min(0) - SEE, area.bounds[:2] - np.array(ROUND)), *np.minimum(p[g].max(0) + SEE, area.bounds[2:] + np.array(ROUND)))) for g in groups]; raw = f'{zone}{tag}-{os.getpid()}'; dump(full, boxes, raw, light, over)
    mids = np.array([b[0] for b in boxes]); whose = np.concatenate([np.linalg.norm(c[:, None] - mids[None], axis=2).argmin(1) for c in np.array_split(cells, len(cells) // 50000 + 1)]) if len(cells) else np.zeros(0, int); far_ = np.linalg.norm(cells - mids[whose], axis=1) > STATION if len(cells) else whose > 0; cells, whose = cells[~far_], whose[~far_]
    for n, group in enumerate(groups):
        at = boxes[n][0]; j, world, want, land, own, tri = load(OUT / f'{raw}-{n}'); state |= j['state']; q = p[group]; M = j['meshes']
        up = np.tile([0., 0., 1.], (len(q), 1)); h, k = land.first(np.c_[q, np.full(len(q), 300.)], -up); z = 300 - h; ok = (k >= 0) & (z > world.river + .1); skipped[0] += int((~ok).sum()); q, z = q[ok], z[ok]
        t, k, *_ = world.look(np.c_[q, z + 2.4], -up[:len(q)]); z = np.where((k >= 0) & (t < 5), z + 2.4 - t, z); dry = z > world.river + .1; skipped[0] += int((~dry).sum()); ok[ok] = dry; q, z = q[dry], z[dry]; eyes = np.c_[q, z + EYE]      # the place's own shore can lie under water where the simple city's does not
        _, _, bt, bp, _ = world.look(eyes, up[:len(q)]); eyes[:, 2] += np.where((bp >= 0) & (bt < 8) & (world.n[bp][:, 2] > .7), bt + EYE, 0)      # below the floor of a place that lies higher than the simple city: up onto it
        if len(eyes):      # an eye inside a body or a block sees nothing but backs, or stands with the nose at a wall
            ring = RAYS[(np.abs(RAYS[:, 2]) < 1e-6)][::7]; O = np.repeat(eyes, len(ring), 0); t, _, bt, bp, _ = world.look(O, np.tile(ring, (len(eyes), 1))); inside = ((bp >= 0) & (bt < 25)).reshape(len(eyes), -1).mean(1) > .5; near = np.where(np.isfinite(t), t, 99).reshape(len(eyes), -1); w, wk = want.first(np.c_[eyes[:, :2], eyes[:, 2]], up[:len(eyes)]); shut = inside | (near < .5).any(1) | (wk >= 0) & grid[group][ok]; skipped[1] += int(shut.sum()); eyes, free = eyes[~shut], grid[group][ok][~shut]
            a, b = np.nonzero(np.triu(np.linalg.norm(eyes[:, None] - eyes[None], axis=2) < 14, 1)); v = eyes[b] - eyes[a]; l = np.linalg.norm(v, axis=1); t, *_ = world.look(eyes[a], v / np.maximum(l, 1e-6)[:, None]); go = (t > l) & (np.abs(v[:, 2]) < .35 * np.hypot(v[:, 0], v[:, 1])); a, b = a[go], b[go]; reach = ~free | grid.all()      # (a place without any mapped street: all its spots) an open spot counts when one sees it from a street, over other spots: no closed yards
            while (new := reach | np.isin(np.arange(len(eyes)), np.r_[b[reach[a]], a[reach[b]]])).sum() > reach.sum(): reach = new
            skipped[1] += int((~reach).sum()); eyes = eyes[reach]
        rows = judge(world, want, land, eyes, lambda q: shapely.contains_xy(mine, q[:, 0], q[:, 1])); coarse = np.array([bool(re.search(r'rows / .*[12](solid|glass|veil|fac\w*)', m['name'])) for m in M] or [False]); rows = [r for r in rows if r[0] != 'back' or not coarse[own[r[4]]] or np.linalg.norm(r[3] - eyes[r[1]]) > 26]      # the coarse shapes of rows.js stand near the eye here only because it is the station's middle that chooses them
        ids = [f'{h[0]}' for h in j['houses']]; owner = [next((o for o in [zone, *beside] if hidden(o, h[1], h[2])), 'city') for h in j['houses']]
        def name(kind, tri, house):
            if kind == 'back' or house < 0 and tri >= 0: m = M[own[tri]]; return f'{m["place"]}: {m["name"] or "?"} ({m["material"]})'
            return f'{owner[house]}: house {ids[house]}' if house >= 0 else 'ground'
        faults += gather(rows, eyes, name)
        faults += patches(bald(world, land, eyes, cells[whose == n]), eyes)
        faults += along(feet(world, want, land, eyes, lambda q: shapely.contains_xy(mine, *q.T) & (np.linalg.norm(q[:, None] - mids[None], axis=2).argmin(1) == n)), eyes, name)
        big = np.nonzero(np.array([m['place'] == zone and not m['cut'] and not m['glass'] and m['side'] == 0 for m in M])[own])[0]
        faults += along([(*h[:4], int(own[big[h[4]]])) for h in hang(world, tri[big], eyes, lambda q: shapely.contains_xy(mine, *q.T) & (np.linalg.norm(q[:, None] - mids[None], axis=2).argmin(1) == n))], eyes, lambda kind, _, m: f'{M[m]["place"]}: {M[m]["name"] or "?"} ({M[m]["material"]})')
        faults += [dict(kind='bare', what=f'{M[own[q]]["place"]}: {M[own[q]]["name"] or "?"} ({M[own[q]]["material"]}), {m2:.0f} m2', at=mid.round(1).tolist(), low=round(float(mid[2] - size[1] / 2), 1), high=round(float(mid[2] + size[1] / 2), 1), wide=round(size[0], 1), picture=round(share, 3), eyes=1, score=round(share, 3), pos=eyes[i].round(2).tolist(), look=mid.round(2).tolist()) for i, m2, mid, size, q, share in bare(world, eyes, own, np.array([m['place'] == zone and not m['map'] and not m['cut'] and 'tree' not in m['material'] for m in M])[own])]
        for g, lo, hi in loose(tri, own, world, np.array([m['place'] == zone and not m['cut'] and not m['glass'] for m in M])[own], here=lambda q: np.linalg.norm(q[:, None, :2] - mids[None], axis=2).argmin(1) == n):
            mid = (lo + hi) / 2
            if coarse[own[g[0]]] or want.first(mid[None], np.array([[0., 0., 1.]]))[1][0] >= 0: continue      # goods inside a shop
            d = np.linalg.norm(eyes - mid, axis=1) if len(eyes) else np.array([99.]); c = tri[g[np.linspace(0, len(g) - 1, 12).astype(int)]].mean(1)
            for b in np.argsort(d)[:6]:
                if d[b] > 60: break
                ray = c - eyes[b]; l = np.linalg.norm(ray, axis=1); t, _, _, _, pane = world.look(np.repeat(eyes[b][None], len(c), 0), ray / l[:, None]); seen = float(((np.abs(t - l) < .05) & ~pane).mean())
                if seen > .15 and seen * min(1., (size_ := float(np.linalg.norm(hi - lo))) ** 2 / d[b] ** 2 / 3.2) > .003: m = M[own[g[0]]]; size = float(np.linalg.norm(hi - lo)); share = round(seen * min(1., (size / d[b]) ** 2 / 3.2), 4); faults.append(dict(kind='loose', what=f'{m["place"]}: {m["name"] or "?"} ({m["material"]})', at=mid.round(2).tolist(), low=round(lo[2], 2), high=round(hi[2], 2), wide=round(size, 2), picture=share, eyes=1, score=share, pos=eyes[b].round(2).tolist(), look=mid.round(2).tolist())); break
        new = sorted((f for f in faults if 'station' not in f), key=lambda f: -f['score'])
        for f in [f for f in new if f['kind'] != 'bare'][:pics] + [f for f in new if f['kind'] == 'bare'][:pics // 2]: f['seen'] = f'{zone}{tag}/{f["kind"]}_{f["at"][0]:.0f}_{f["at"][1]:.0f}.jpg'; picture(world, own, M, f, OUT / f['seen'])
        for f in new: f['station'] = n
        print(f'     {zone} {n}: {len(eyes)} spots round ({at[0]:.0f}, {at[1]:.0f}), {len(tri) / 1e6:.1f} M triangles, {len(rows)} rays of faults, {guard.taken():.1f} GB, {j["count"]}', file=sys.stderr, flush=True)
    once = []
    for f in sorted(faults, key=lambda f: -f['score']):      # the same fault from two stations
        if not any(g['kind'] == f['kind'] and (g['what'] == f['what'] or f['kind'] in ('bare', 'gap')) and math.dist(g['at'], f['at']) < 8 for g in once): once.append(f)
    return dict(place=zone, beside=beside, light=light, state=state, spots=len(p), without_land=skipped[0], shut=skipped[1], faults=once)

HIDE = {}
def hidden(zone, x, y):      # does this place take the simple house with its middle there away?
    if zone not in HIDE: d = placed(zone); HIDE[zone] = shapely.union_all([shapely.Polygon(r).buffer(0) for r in [*([] if d.get('line') else [d['outline']]), *d.get('hide', [])]])
    return bool(shapely.contains_xy(HIDE[zone], x, y))

def box(x0, y0, z0, x1, y1, z1, leave=()):      # outward faces; leave: sides left out (0 west, 1 east, 2 south, 3 north, 4 below, 5 above)
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float); f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([c[list(k)] for n, (a, b, d, e) in enumerate(f) if n not in leave for k in ((a, b, d), (a, d, e))])

def test():
    n = np.array([np.cross(t[1] - t[0], t[2] - t[0]) @ (t.mean(0) - [5, 5, 5]) for t in box(0, 0, 0, 10, 10, 10)]); assert (n > 0).all(), 'the box looks outward'
    ground = box(-100, -100, -1, 100, 100, 0); eye = np.array([[-12., 5, 1.65]]); whole = box(0, 0, -.5, 10, 10, 8)
    def kinds(house, floor=ground): want = Scene(whole); want.house, want.top = np.zeros(len(whole), int), np.array([8.]); world = Scene(np.concatenate([floor, house]) if len(house) else floor, 0); return {k: sum(SHARE[r[2]] for r in judge(world, want, Scene(ground), eye) if r[0] == k) for k in LEAST}
    ok = kinds(whole); assert not any(ok.values()), ok
    assert kinds(box(0, 0, -.5, 10, 10, 8, leave=(0,)))['through'] > .01 or kinds(box(0, 0, -.5, 10, 10, 8, leave=(0,)))['back'] > .01, 'open side'
    assert kinds(np.zeros((0, 3, 3)))['through'] > .01, 'no house at all'
    turned = whole[:, ::-1]; both = kinds(np.concatenate([turned, whole])); assert both['back'] == both['through'] == 0 and kinds(turned)['back'] > .01, both      # one wall as two opposite faces on the same spot
    bars = np.concatenate([box(x, 0, 0, x + .02, .02, 1) for x in np.arange(0, 20, .12)]); r = np.random.default_rng(1); o = np.array([10., -6, .5]) + r.normal(0, .5, (50000, 3)); d = np.stack([r.uniform(0, 20, 50000), np.full(50000, .01), r.uniform(0, 1, 50000)], 1) - o
    p, bp = np.array(Scene(bars, 0).look(o, d / np.linalg.norm(d, axis=1)[:, None]))[[1, 3]]; assert ((bp >= 0) & (p < 0)).sum() < 20, 'no cracks in thin bars'
    up = kinds(box(0, 0, 1.5, 10, 10, 8)); assert up['under'] + up['through'] > .002, up
    want = Scene(whole); want.house, want.top = np.zeros(12, int), np.array([8.]); ring = np.array([[-6., 5, 1.65], [5, -6, 1.65], [16, 5, 1.65], [5, 16, 1.65]]); every = lambda q: np.ones(len(q), bool); walls_ = lambda h: {(f['kind'], f['at'][0]) for f in along(feet(Scene(np.concatenate([ground, h]), 0), want, Scene(ground), ring, every), ring, lambda *a: 'house')}
    assert not walls_(whole) and {k for k, _ in walls_(box(0, 0, 1.5, 10, 10, 8))} == {'foot'} and walls_(box(0, 0, -.5, 10, 10, 8, leave=(0,))) == {('open', -.5)}
    hung = lambda *h: hang(Scene(np.concatenate([ground, *h]), 0), np.concatenate(h), ring, every); assert hung(box(0, 0, 1.5, 10, 10, 8, leave=(4,))) and not hung(whole) and not hung(box(0, 0, 1.5, 10, 10, 8, leave=(4,)), box(1, 1, -.5, 9, 9, 2)) and not hung(box(0, 0, 3, 10, 10, 8)), 'a wall that ends in the air; not over a set-back foot or a ceiling'
    pit = np.concatenate([box(-100, -100, -1, -9, 100, 0), box(-5, -100, -1, 100, 100, 0)]); assert kinds(whole, pit)['void'] > .002, 'pit'
    wet, want = Scene(np.concatenate([pit, whole]), 0), Scene(whole); want.house, want.top = np.zeros(12, int), np.array([8.]); dry = [r[0] for r in judge(wet, want, Scene(ground), eye)]; wet.river = 1.; assert 'void' in dry and 'void' not in [r[0] for r in judge(wet, want, Scene(ground), eye)], 'what lies under the river is water'; wet.river = -1e9; assert 'void' not in [r[0] for r in judge(wet, want, Scene(box(-100, -100, 1, 100, 100, 1.6)), eye)], 'on a stair down the street at eye height is no hole'      # the page draws it, the files do not hold it
    def gone(land): want = Scene(whole + [0, 50, 0]); want.house, want.top = np.zeros(12, int), np.array([8.]); return any(r[0] == 'void' for r in judge(Scene(land, 0), want, Scene(land), eye))
    hole = np.concatenate([pit, box(-9, -100, -1, -5, 0, 0), box(-9, 9, -1, -5, 100, 0)]); assert gone(hole) and not gone(box(-100, -100, -1, -9, 100, 0)), 'a hole in the simple city is one, the river is none'
    strip = np.concatenate([box(-100, -100, -1, -9, 100, 0), box(-8, -100, -1, 100, 100, 0)]); q = np.stack(np.meshgrid(np.arange(-15, -5, .5), np.arange(0, 10, .5)), -1).reshape(-1, 2) + .13
    got = patches(bald(Scene(strip, 0), Scene(ground), eye, q), eye); assert len(got) == 1 and got[0]['kind'] == 'gap' and not bald(Scene(ground, 0), Scene(ground), eye, q), got
    t = np.concatenate([ground, box(0, 0, 0, 1, 1, 1), box(3, 3, .5, 4, 4, 1)]); own = np.repeat([0, 1, 2], 12); got = loose(t, own, Scene(t), own > 0); assert len(got) == 1 and got[0][1][2] == .5, got
    blank = Scene(np.concatenate([ground, whole])); o = np.repeat([0, 1], 12); assert len(bare(blank, eye, o, o > 0)) == 1
    dressed = Scene(np.concatenate([ground, whole, *(box(-.1, y, z, .1, y + 1, z + 1.6) for y in range(1, 9, 2) for z in (1, 4))])); o = np.r_[o, np.full(96, 2)]; assert not bare(dressed, eye, o, o > 0)
    thin = Scene(np.concatenate([ground, box(-20, -20, .0005, 20, 20, .001)]), 0, np.arange(24) > 11); o = np.random.default_rng(2).uniform([-9, -9, 1.6], [9, 9, 1.7], (4000, 3)); d = np.random.default_rng(3).normal(0, .5, (4000, 3)) * [1, 1, 0] - [0, 0, 1]; assert np.isfinite(thin.look(o, d / np.linalg.norm(d, axis=1)[:, None])[0]).all(), 'a painted stripe hides no floor half a millimetre below it (Fanqueiros, 23 December)'
    print('ok'); return 0

def main(a):
    a = [y for x in a for y in (x.split('=', 1) if x.startswith('--') else [x])]
    if '--test' in a: return test()
    zone = a[0] if a and not a[0].startswith('-') else ''; opt = lambda n: a[a.index(n) + 1] if n in a else None
    if not zone or not (ROOT / 'parts' / zone / 'place.json').is_file(): print(__doc__); return 2
    online = json.loads((ROOT / 'app/places.json').read_text()); beside = [] if '--alone' in a else opt('--with').split(',') if '--with' in a else [n for n in seams.neighbours(zone) if n in online]; tag = ('-alone' if '--alone' in a else '') + ('-light' if '--light' in a else '') + ('-near' if '--near' in a else '')
    r = run(zone, beside, '--light' in a, opt('--over'), tag, [float(v) for v in opt('--near').split(',')] if '--near' in a else None, int(opt('--pics') or 0))
    lost = {k: v for k, v in r['state'].items() if v.startswith('failed')}
    for k, v in lost.items(): print(f'?? NOT A RESULT: {k} did not load. Nothing is listed or saved; with --over the folder needs all files of the place and of its sister parts.', v)
    if lost: return 2
    [(OUT / f'{n}.json').write_text(json.dumps(r, indent=1)) for n in {zone + tag, zone + tag + ('_' + opt('--near').replace(',', '_') if '--near' in a else '')}]      # its own file for each --near: two sessions search one place at the same time
    faults = [f for f in r['faults'] if f['kind'] != 'bare']; walls = [f for f in r['faults'] if f['kind'] == 'bare']
    seen = r['spots'] - r['without_land'] - r['shut']
    if not seen: lost['spots'] = 'none'; print(f'?? NOT A RESULT: nothing was looked at. {r["without_land"]} of {r["spots"]} spots have no ground of the simple city under them (Cristo Rei), {r["shut"]} are shut in')
    print(f'{zone} with {", ".join(beside) or "nobody"}: looked from {seen} of {r["spots"]} spots, {len(faults)} finds, {len(walls)} large bare walls to look at')
    for f in faults + walls if '--all' in a else faults[:25] + walls[:10]: print(f'{f["kind"]:8}{f["picture"]:6.1%} of the picture, {f["eyes"]:3} spots, {f["wide"]:5.1f} m, z {f["low"]} to {f["high"]}, at {f["at"]}   {f["what"][:110]}   pos {f["pos"]} look {f["look"]}')
    return 2 if lost else 1 if faults else 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
