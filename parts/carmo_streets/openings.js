// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Ground-floor openings of the houses seen from far: stone surround, frame, glass that is darker at the foot and holds some sky at the top, fanlight or sign band. 10 to 40 triangles each, painted corners, no pictures.
// Takes the place of the one dark block per shop that distant() of city/build.js draws. Check: node parts/carmo_streets/openings.check.mjs
import * as THREE from 'three';
import { B } from '../../city/build.js';
import { bender, farMesh } from '../chiado/rows.js';

const STONE = [.50, .46, .40], LOW = [.055, .062, .068], HIGH = [.20, .235, .27], JOIN = { green: [.035, .065, .045], white: [.27, .27, .26] };
const SIGN = { clothes: [.025, .026, .028], gold: [.05, .035, .02], souvenir: [.14, .05, .03], display: [.03, .05, .08], cafe: [.10, .06, .03], cakes: [.10, .06, .03] }, PALE = [.45, .43, .37];
// the arcade of W3: [middle from the uphill end, half width] of its basket arches; they spring at 7.18 m above the sea and rise 1.41 m
const ARCH = { W3a: [[2.5, 2.5], [8.5, 2.5]], W3s: [[5.5, 2.5]] }, SPRING = 7.18, RISE = 1.41, OWN = { W3s: [[1.5, 1.6, 3, 'gold']] };
// the wall above the arcade as w3.py builds it, heights above the sea: ledge, blind arches with their middles, pilasters. No windows there
const LEDGE = 8.8, UPPER = { W3a: [[2.6, 8.6], [5.62, 11.62]], W3s: [[5.5], [.38, 2.5, 8.62]], W3b: [[3.52, 9.73, 15.94, 22.15], [.39, 6.6, 12.81, 19.02]] }, plain = f => ({ ...f, shops: [], ...UPPER[f.id] && { floors: [], band: LEDGE - f.base } });

/** f: a front that went through prepare() of rows.js. Returns { height of each opening, tris } and fills pos, nor, col, idx */
export function openings(f, { pos, nor, col, idx }) {
  const b = bender(f), u = [(f.b[0] - f.a[0]) / f.L, (f.b[1] - f.a[1]) / f.L], out = [u[1], -u[0]], n = B(out[0], out[1], 0), first = idx.length, heights = [];
  const add = (o, pts, low, high = low) => { const i = pos.length / 3, z0 = Math.min(...pts.map(p => p[1])), z1 = Math.max(...pts.map(p => p[1])); for (const [y, z] of pts) { const v = B(f.a[0] + u[0] * y + out[0] * o, f.a[1] + u[1] * y + out[1] * o, f.base + z), t = (z - z0) / (z1 - z0 || 1); pos.push(v.x, v.y, v.z); nor.push(n.x, n.y, n.z); col.push(...low.map((c, k) => c + (high[k] - c) * t)); } for (let k = 1; k + 1 < pts.length; k++) idx.push(i, i + k, i + k + 1); };
  const quad = (o, y0, y1, z0, z1, low, high) => add(o, [[y0, z0], [y1, z0], [y1, z1], [y0, z1]], low, high), wood = JOIN[f.joinery] ?? JOIN.green;
  const curve = (y, a, r, z) => Array.from({ length: 13 }, (_, i) => { const t = Math.PI * i / 12; return [y + a * Math.sign(Math.cos(t)) * Math.abs(Math.cos(t)) ** .8, z + r * Math.sin(t) ** .8]; });
  const [blind, posts] = UPPER[f.id] ?? [[], []], low = LEDGE + .95 - f.base, spring = 11.72 - f.base, round = (y, r) => Array.from({ length: 13 }, (_, i) => [y + r * Math.cos(Math.PI * i / 12), spring + r * Math.sin(Math.PI * i / 12)]);
  for (const y of blind) { add(.02, [[y - 2.35, low], [y + 2.35, low], ...round(y, 2.35)], STONE); add(.03, [[y - 2.05, low], [y + 2.05, low], ...round(y, 2.05)], [.50, .43, .28]); }
  for (const y of posts) { quad(.04, y - .36, y + .36, low, 16.1 - f.base, STONE); quad(.05, y - .42, y + .42, 11.8 - f.base, 12.45 - f.base, STONE.map(c => c * .8), STONE); }
  for (const [y, a] of ARCH[f.id] ?? []) { const s = Math.max(b.ground(y - a), b.ground(y + a)), z = SPRING - f.base; add(.02, [[y - a - .3, s - .5], [y + a + .3, s - .5], ...curve(y, a + .3, RISE + .22, z)], STONE); add(.035, [[y - a, s], [y + a, s], ...curve(y, a, RISE, z)], [.022, .03, .026]); quad(.05, y - a + .2, y - .5, s + .5, s + 2.5, LOW, HIGH); quad(.05, y + .5, y + a - .2, s + .5, s + 2.5, LOW, HIGH); quad(.05, y - .42, y + .42, s + .1, s + 2.5, LOW.map(c => c * .7), HIGH); quad(.05, y - a + .15, y + a - .15, s + 2.75, s + 3.1, PALE); add(.05, [[y - a + .35, z + .05], [y + a - .35, z + .05], ...curve(y, a - .35, RISE - .3, z + .05).slice(1, -1)], LOW, HIGH); heights.push(z + RISE - s); }
  for (const [y, w0, , kind] of OWN[f.id] ?? (ARCH[f.id] ? [] : f.shops)) {
    const w = w0 / 2, trade = kind.replace(/d$/, ''), s = b.ground(y), H = Math.min(3.2, (UPPER[f.id] ? LEDGE - f.base : f.band) - s - .30), door = Math.min(2.45, H - .4), y0 = y - w, y1 = y + w; heights.push(H);
    quad(.02, y0 - .17, y1 + .17, s - .02, s + H + .16, STONE.map(c => c * .92), STONE);
    if (f.open && y > f.open[0] && y < f.open[1]) { quad(.05, y0, y1, s, s + H, [.09, .085, .075], [.03, .03, .028]); continue; }      // a passage through the house
    if (trade === 'house') { quad(.035, y0, y1, s, s + H, wood.map(c => c * .7)); for (const e of [0, 1]) { quad(.05, y0 + .08 + e * (w - .02), y0 + w - .06 + e * (w - .02), s + .12, s + .95, wood.map(c => c * 1.3)); quad(.05, y0 + .08 + e * (w - .02), y0 + w - .06 + e * (w - .02), s + 1.07, s + door - .1, wood.map(c => c * 1.3)); } quad(.05, y0 + .08, y1 - .08, s + door + .05, s + H - .08, LOW, HIGH); continue; }
    if (trade === 'shutter') { quad(.035, y0, y1, s, s + H, [.15, .155, .15], [.21, .215, .21]); for (let z = s + .3; z < s + H - .5; z += .42) quad(.05, y0 + .04, y1 - .04, z, z + .05, [.09, .092, .09]); quad(.05, y0, y1, s + H - .38, s + H, [.12, .124, .12]); continue; }
    const frame = f.n % 3 ? [.03, .032, .034] : wood, side = (f.n + Math.round(y)) % 2, d = Math.min(.95, w * .8), [p, q, r, t] = side ? [y0 + d, y1, y0, y0 + d] : [y0, y1 - d, y1 - d, y1];      // window and door, the door left or right
    quad(.035, y0, y1, s, s + H, frame); quad(.05, p + .06, q - .06, s + .45, s + door - .05, LOW, HIGH); quad(.05, r + .08, t - .06, s + .08, s + door - .05, LOW.map(c => c * .7), HIGH.map(c => c * .8));
    if ((f.n + Math.round(y * 3)) % 3) { quad(.05, y0, y1, s + door + .04, s + H - .02, SIGN[trade] ?? SIGN.display); quad(.06, y - w * .55, y + w * .55, s + (door + H) / 2 - .04, s + (door + H) / 2 + .12, PALE); } else for (const e of [0, 1]) quad(.05, y0 + .06 + e * w, y0 + w - .05 + e * w, s + door + .05, s + H - .07, HIGH.map(c => c * .8), HIGH);
  }
  return { heights, tris: (idx.length - first) / 3 };
}

/** list: fronts from prepare(). One geometry for all of them: the painted houses of rows.js without their dark blocks, and the openings above */
export function lightHouses(list, defines) {
  const m = farMesh(list.map(plain), defines), g = m.geometry, to = { pos: [...g.attributes.position.array], nor: [...g.attributes.normal.array], col: [...g.attributes.color.array], idx: [...g.index.array] }, facts = list.map(f => ({ id: f.id, ...openings(f, to) }));
  g.dispose(); m.material.dispose(); const o = new THREE.BufferGeometry(); for (const [name, key] of [['position', 'pos'], ['normal', 'nor'], ['color', 'col']]) o.setAttribute(name, new THREE.Float32BufferAttribute(to[key], 3)); o.setIndex(to.idx); return { geometry: o, facts };
}
