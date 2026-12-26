// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Shop openings of the simple (far) form of a house: distant() in city/build.js paints each as one near-black rectangle, and that form stands close to the visitor while a place loads or two others are nearer (app/places.js).
// Here: a door with fanlight, a shutter with slats, or a window with frame, transom and a dim room with a few goods. Flat, colours on the corners, no picture, no draw call of its own. Which display stands in a window: choose() of show.js, so it stays the same when the full form takes over. Check: node parts/windows/far_shops.check.mjs
import { choose } from './show.js';
const STONE = [.52, .49, .43], FRAMES = [[.012, .012, .013], [.05, .022, .012], [.014, .03, .024], [.1, .095, .085]], LEAVES = { green: [.028, .085, .062], white: [.42, .42, .40], wine: [.115, .038, .032], brown: [.155, .074, .040], iron: [.045, .052, .052] };      // the joinery of city/build.js with the light of the sky on its paint
// what stands in a window of the kind 'display', as in show.js: never the same two dummies in every window
const row = (z, n, w, lo, hi, C) => Array.from({ length: n }, (_, i) => [(i + .5) / n, w, z, z + lo + (hi - lo) * (i * 7 % 5) / 4, C[i % C.length]]), board = z => [.5, 3, z - .035, z, [150, 135, 112]], RED = [128, 58, 48], BLUE = [66, 84, 112], SAND = [150, 132, 104], GREEN = [70, 92, 76], PINK = [156, 118, 110], INK = [46, 46, 52];
const HUNG = [[92, 96, 84], [128, 116, 96], [104, 84, 76], [88, 92, 98]];
const DISPLAYS = [[],      // 1 to 12 as in show.js: pair, dress, bags, books, hats, cloth, lamps, stores, blind, brown paper, (door), shoes on shelves
  [[.3, .34, 1.15, 1.7, BLUE], [.3, .26, .45, 1.15, SAND], [.68, .34, 1.15, 1.7, RED], [.68, .26, .45, 1.15, INK]], [[.36, .44, .55, 1.2, PINK], [.36, .3, 1.2, 1.62, PINK], [.36, .1, 1.62, 1.8, SAND], [.74, .34, .45, .78, INK]],
  [board(.75), ...row(.75, 5, .2, .16, .3, [SAND, RED, INK]), board(1.35), ...row(1.35, 4, .24, .2, .34, [BLUE, SAND, GREEN])], [board(.7), ...row(.7, 9, .15, .3, .5, [RED, BLUE, SAND, GREEN, INK]), board(1.3), ...row(1.3, 8, .16, .3, .48, [GREEN, SAND, INK, RED])],
  [...row(.75, 3, .3, .1, .14, [INK, SAND, GREEN]), board(1.3), ...row(1.3, 4, .28, .1, .15, [SAND, INK, RED]), board(1.95), ...row(1.95, 4, .28, .1, .14, [GREEN, SAND, INK])], [[.5, 3, 2.02, 2.06, [70, 50, 38]], ...HUNG.map((c, i) => [.14 + .24 * i, .54, .62 + .11 * (i * 3 % 4), 2.02, c]), [.5, .9, .4, .58, SAND]],
  [...row(1.75, 4, .24, .1, .3, [[214, 196, 158], GREEN, [208, 188, 150]]), ...row(.55, 5, .18, .2, .36, [SAND, BLUE, RED])], [.7, 1.1, 1.5].flatMap((z, k) => [board(z), ...row(z, 8, .17, .14, .26, [[RED, SAND, BLUE, GREEN], [SAND, GREEN, INK], [BLUE, RED, SAND]][k])]), Array.from({ length: 12 }, (_, i) => [.5, 9, .75 + .2 * i, .94 + .2 * i, [112, 107, 95]]), [[.5, 9, .4, 2.5, [100, 80, 58]]], [], [...[.95, 1.35, 1.75].flatMap(z => [[.35, 1.4, z, z + .03, [70, 50, 38]], ...row(z + .03, 8, .17, .08, .12, [INK, RED, SAND]).filter(q => q[0] < .68)]), [.35, 1.4, .4, .62, SAND], [.86, .4, .8, 1.15, RED]]];
const part = (id, k) => { let h = 2166136261 ^ k; for (const c of String(id)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); return ((h ^ h >>> 15) >>> 0) / 2 ** 32; }, dim = (c, k) => c.map(v => v * k);
/** shop: [middle, width, height, kind] in metres along the front; goods: what stands in it, list [middle 0..1, width, from, to, colour as square root of light, 0..255] of that kind (GOODS in rows.js); doors: the house's door colours; show: number of its display
 *  -> plates [from, to, low, high, metres before the wall, colour below, colour above], colours in light */
export function farShop([y, w, h, kind], id, n, { goods, doors, show } = {}) {
  const out = [], a = y - w / 2, b = y + w / 2, r = k => part(id, 31 * n + k), plate = (y0, y1, z0, z1, o, low, high = low) => { if (y1 - y0 > .01 && z1 - z0 > .01) out.push([y0, y1, z0, z1, o, low, high]); };
  // stone surround, and the shadow it throws: the opening lies back in the wall
  plate(a - .16, a, .1, h + .17, .03, STONE); plate(b, b + .16, .1, h + .17, .03, STONE); plate(a, b, h, h + .17, .03, STONE);
  if (/^shutter/.test(kind)) { const c = [[.045, .085, .072], [.16, .165, .16], [.05, .06, .075]][Math.floor(r(1) * 3)], k = 14; for (let i = 0; i < k; i++) plate(a, b, .1 + (h - .1) * i / k, .1 + (h - .1) * (i + 1) / k, .03, dim(c, .62), dim(c, 1.15)); return out; }
  if (/^house/.test(kind)) { const own = doors ?? ['green', 'brown', 'wine'], c = LEAVES[own[Math.floor(r(1) * own.length)]] ?? LEAVES.green, top = Math.min(h - .3, 2.45), m = (a + b) / 2;
    plate(a, b, .1, top, .03, c); for (const [p, q] of [[a + .1, m - .05], [m + .05, b - .1]]) for (const [s, t] of [[.3, .95], [1.1, top - .15]]) plate(p, q, s, t, .045, dim(c, .7), dim(c, .9));
    plate(a, b, top, h, .03, [.06, .07, .082], [.13, .155, .185]); plate(a, b, top - .04, top + .06, .06, dim(STONE, .62)); return out; }
  // a room in the shade behind glass that mirrors a little sky at the top
  const wall = z => { const up = .11 + .12 * Math.min(1, z / 3); return [1, .86, .68].map(k => up * k); }, f = FRAMES[Math.floor(r(2) * 4)], bar = h > 2.6 ? h * .76 : 0;
  plate(a, b, .1, .55, .03, [.04, .035, .03], wall(.4)); plate(a, b, .55, h, .03, wall(.55), wall(h).map((v, i) => v + [.02, .03, .045][i]));
  let o = .045; for (const [m, l, z0, z1, c] of show ? DISPLAYS[show] : goods ?? []) { const at = a + .06 + (w - .12) * m, light = c.map(v => (v / 255) ** 2 * .9); plate(Math.max(a, at - l / 2), Math.min(b, at + l / 2), z0, Math.min(z1, h - .05), o, dim(light, .8), light); o += .0005; }      // each a little before the last: in a narrow window they overlap
  for (const q of [[a, b, .1, .4], [a, a + .07, .4, h], [b - .07, b, .4, h], [a, b, h - .07, h], ...bar ? [[a, b, bar, bar + .06]] : [], ...w > 1.7 ? [[(a + b) / 2 - .03, (a + b) / 2 + .03, .4, bar || h]] : []]) plate(...q, .068, f);
  return out;
}
/** All openings of a house. GOODS: of rows.js */
export function farShops(f, GOODS) {
  const show = choose(f.id, f.shops.map(s => s[3] === 'arcshow' ? s.with(3, 'display') : s));
  return f.shops.flatMap((s, n) => { const kind = s[3].replace(/^arc/, ''); return farShop(s, f.id, n, { goods: (GOODS[kind] ?? GOODS[kind.replace(/d$/, '')])?.(), doors: f.doors, show: show[n] }); });
}
