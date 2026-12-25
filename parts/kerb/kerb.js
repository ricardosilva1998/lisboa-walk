// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Parked cars, two-wheelers, signs and bollards along a kerb: a place gives a line, everything else follows from it. How: NOTES.md
//   import { kerb } from '../kerb/kerb.js';
//   const row = kerb(ground, [{ line: [[x, y], ...] }, ...]);        at once; walls.push(...row.walls); posts.push(...row.posts)
//   full():  await row.load(kit); scene.add(row.root)      update(eye): row.update(eye)      light(), dispose(): row.drop(kit)
// line: the kerb's edge in metres of the project, drawn the way the traffic goes: the road lies on its LEFT, the pavement on its right. ground(x, y): what kit.floor() or kit.ground gives, at least .z
import * as THREE from 'three';
import { KINDS, PAINT, standing } from './cars.js';

const COLOURS = [['white', 26], ['grey', 20], ['black', 17], ['silver', 14], ['dark', 11], ['blue', 6], ['red', 4], ['green', 2]], DARK = ['black', 'dark', 'grey'], VAN = { long: 4.92, wide: 1.92 }, BIKES = [['scooter', 5], ['vespa', 3], ['moto', 2]], BIKE_PAINT = [[.05, .05, .055], [.05, .05, .055], [.75, .75, .73], [.25, .26, .28], [.42, .03, .03], [.07, .13, .3]];
export const SIGNS = ['parking', 'no_parking', 'one_way', 'stop', 'give_way', 'crossing', 'no_entry'];
const random = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };      // the same line gives the same row on every visit
const pick = (r, list) => { let v = r() * list.reduce((a, q) => a + q[1], 0); for (const [k, w] of list) if ((v -= w) < 0) return k; return list[0][0]; };
export function walkOn(line) {      // the point after s metres: [x, y, dx, dy]
  const S = [0]; for (let i = 1; i < line.length; i++) S.push(S[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1])); const long = S.at(-1);
  return { long, at: s => { let i = 1; while (i < S.length - 1 && S[i] < s) i++; const [a, b] = [line[i - 1], line[i]], l = S[i] - S[i - 1] || 1, t = (s - S[i - 1]) / l; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (b[0] - a[0]) / l, (b[1] - a[1]) / l]; } };
}
const corners = ({ x, y, dx, dy, half: [w, l] }, more = 0) => [[-1, -1], [-1, 1], [1, 1], [1, -1]].map(([u, v]) => [x + dx * v * (l + more) + dy * u * (w + more), y + dy * v * (l + more) - dx * u * (w + more)]);      // clockwise
const apart = (A, B) => [A, B].some(P => P.some((a, i) => { const b = P[(i + 1) % P.length], n = [b[1] - a[1], a[0] - b[0]], on = Q => Q.map(q => q[0] * n[0] + q[1] * n[1]), [p, q] = [on(A), on(B)]; return Math.max(...p) < Math.min(...q) || Math.max(...q) < Math.min(...p); }));

/** Places everything, loads nothing. Options of a line, all but `line` optional:
 *  cars: 'along' (default), 'slant', 'across' or false      full: share of the bays taken, .8      vans: .06, bikes: .07 of the bays      against: true when they stand facing the other way (left kerb of a one-way street)
 *  ends: metres kept free at both ends, 5 (law: before a crossing)      free: [[x, y, radius], ...] kept free: gates, crossings, stops      out: metres from kerb to car, .25
 *  signs: [{ at: metres along the line or [x, y], kind, turn: 180 }]; left out: a P at the first car of a long row, no-parking where cars is false; [] for none      bollards: metres between them      bins: [{ at: metres, n: how many side by side, kind: 'wheelie' (default) or 'litter' }]
 *  seed. For all lines: { posts, walls: what stands there already (trees, lamps): no car on them; names: [{ at: [x, y, z], face: [nx, ny], text: 'RUA DO|SALITRE' }], open: 0 narrow lane to 1 avenue, for what the paint mirrors } */
export function kerb(ground, lines, { posts: there = [], walls: built = [], names = [], open = .6 } = {}) {
  const things = [], boxes = [], posts = [], up = new THREE.Vector3(0, 1, 0), high = (x, y, top) => ground(x, y, top)?.z;
  const clear = b => { const big = corners(b, .15); if (boxes.some(o => Math.hypot(o.x - b.x, o.y - b.y) < 7 && !apart(big, corners(o)))) return false;
    if ([...there, ...posts].some(p => { const u = p.x - b.x, v = p.y - b.y; if (Math.abs(u) + Math.abs(v) > 8) return false; const a = Math.max(0, Math.abs(u * b.dx + v * b.dy) - b.half[1]), c = Math.max(0, Math.abs(u * b.dy - v * b.dx) - b.half[0]); return Math.hypot(a, c) < p.r + .1; })) return false;
    return !built.some(w => { if (Math.min(w.ax, w.bx) > b.x + 4 || Math.max(w.ax, w.bx) < b.x - 4 || Math.min(w.ay, w.by) > b.y + 4 || Math.max(w.ay, w.by) < b.y - 4 || w.z1 !== undefined && w.z1 < b.z + .25 || w.z0 > b.z + 1.5) return false; return !apart(big, [[w.ax, w.ay], [w.bx, w.by]]); }); };
  // stands a thing on four wheels: tilted with the road, or null where there is no even ground
  const seat = (x, y, dx, dy, l, w, side) => { const z = [[1, side], [-1, side], [1, -side], [-1, -side]].map(([a, b]) => high(x + dx * a * l + dy * b * w, y + dy * a * l - dx * b * w)); if (z.some(v => v === undefined)) return null; let [f, r, F, R] = z; if (Math.abs(F - f) > .16) F = f; if (Math.abs(R - r) > .16) R = r;      // a wheel over the kerb: the line is a little off, take the road's height
    const rise = (f + F - r - R) / 4 / l, lean = (f + r - F - R) / 4 / w; if (Math.abs(rise) > .24 || Math.abs((f - r) - (F - R)) > .15) return null; const ahead = new THREE.Vector3(dx, rise, -dy).normalize(), left = new THREE.Vector3(-dy, -side * lean, -dx).normalize(); return { z: (f + r + F + R) / 4, basis: [left, ahead.clone().cross(left).normalize(), ahead] }; };
  for (const [no, o] of lines.entries()) {
    const { line, full = .8, vans = .06, bikes = .07, against = false, ends = 5, free = [], out = .25, bollards = 0, bins = [] } = o, cars = o.cars ?? 'along', r = random((o.seed ?? 0) + no * 7919 + Math.round(line[0][0] * 10) * 31 + Math.round(line[0][1] * 10)), w = walkOn(line), way = against ? -1 : 1; let first = null, was = true, colour = '', shape = '';
    const open_ = (x, y, more) => free.every(([a, b, q]) => Math.hypot(x - a, y - b) > q + more);
    const put = (kind, x, y, dx, dy, side, size, tint) => { const [cw, cl] = [size.wide / 2, size.long / 2], q = seat(x, y, dx, dy, cl * .62, cw * .84, side); if (!q) return false; const b = { x, y, z: q.z, dx, dy, half: [cw + .02, cl] }; if (!open_(x, y, cl * .8) || !clear(b)) return false;
      const home = new THREE.Matrix4().makeBasis(...q.basis).setPosition(x, q.z, -y); boxes.push(b); things.push({ kind, home, tint, under: [size.wide + .4, size.long + .4] }); return true; };
    if (cars) {
      const slant = cars === 'slant', across = cars === 'across', turned = slant ? Math.PI / 4 : across ? Math.PI / 2 : 0, pitch = slant ? 2.5 / Math.SQRT1_2 : 2.5;
      for (let at = ends; at < w.long - ends;) {
        const taken = r() < (was ? full + (1 - full) * .25 : full - full * .25); was = taken; const kind = shape = r() < vans ? 'van' : pick(r, Object.entries(KINDS).filter(([k]) => k !== shape).map(([k, v]) => [k, v.share])), size = kind === 'van' ? VAN : KINDS[kind], room = turned ? pitch : size.long + .45 + .75 * r() ** 2, s = at + room / 2; if (s + room / 2 > w.long - ends) break;
        const [x, y, dx, dy] = w.at(s), j = (r() - .5) * .10, bike = !turned && r() < bikes; at += room; if (!taken) continue;
        if (bike) { for (let k = 0, n = Math.floor(room / .95); k < n; k++) if (r() < .8) { const [bx, by, ex, ey] = w.at(at - room + (k + .5) * .95), a = (r() - .5) * .25 + .25, c = Math.cos(a), d = Math.sin(a), hx = ey * c - ex * d, hy = -ex * c - ey * d, z = high(bx - ey * 1.1, by + ex * 1.1), b = { x: bx - ey * 1.1, y: by + ex * 1.1, z, dx: hx, dy: hy, half: [.34, .95] }; if (z === undefined || !open_(b.x, b.y, .5) || !clear({ ...b, half: [.2, .95] })) continue;      // stand across, wheel to the kerb
            boxes.push(b); things.push({ kind: pick(r, BIKES), home: new THREE.Matrix4().makeRotationY(Math.atan2(hx, -hy) + Math.PI).setPosition(b.x, z, -b.y), tint: BIKE_PAINT[Math.floor(r() * BIKE_PAINT.length)], under: [.8, 1.9] }); } continue; }
        const nose = turned && r() < .3 ? -1 : 1, deep = turned ? size.long / 2 * Math.sin(turned) + size.wide / 2 * Math.cos(turned) + out + .1 * r() : size.wide / 2 + out + j * .8, a = -turned + (r() - .5) * .025, c = Math.cos(a), d = Math.sin(a), hx = (dx * c - dy * d) * nose * way, hy = (dx * d + dy * c) * nose * way;
        for (const last = colour; (colour = pick(r, COLOURS)) === last || DARK.includes(colour) && DARK.includes(last);); const tint = kind === 'van' ? [1, 1, 1].map(v => v * (r() < .8 ? 1 : .35)) : PAINT[colour].map(v => v * (.92 + .16 * r())); if (kind === 'van') tint.fill(tint[0]);
        if (put(kind, x - dy * deep, y + dx * deep, hx, hy, turned ? 1 : -way, size, tint)) first ??= s - room / 2;
      }
    }
    const signs = o.signs ?? (cars === false ? [{ at: Math.min(6, w.long / 2), kind: 'no_parking' }] : first !== null && w.long > 25 ? [{ at: first, kind: 'parking' }] : []);
    for (const { at, kind, turn = 0 } of signs) { if (!SIGNS.includes(kind)) throw new Error('kerb: no sign ' + kind); let x, y, dx, dy; if (Array.isArray(at)) { let best = 1e9; for (let s = 0; s <= w.long; s += .5) { const q = w.at(s), e = Math.hypot(q[0] - at[0], q[1] - at[1]); if (e < best) { best = e; [, , dx, dy] = q; } } [x, y] = at; } else { [x, y, dx, dy] = w.at(at); x += dy * .5; y -= dx * .5; }
      const z = high(x, y); if (z === undefined) continue; things.push({ kind: 'sign_' + kind, tint: [1, 1, 1], home: new THREE.Matrix4().makeRotationY(Math.atan2(dx, -dy) + turn * Math.PI / 180 + (r() - .5) * .12).setPosition(x, z - .01, -y) }); posts.push({ x, y, r: .06, z0: z - .2, z1: z + 2.8 }); }      // the face (three: -Z) looks at who comes
    for (const { at, n = 1, kind = 'wheelie' } of bins) for (let k = 0; k < n; k++) { const [a, b, dx, dy] = w.at(at + k * .68), side = kind === 'wheelie' ? .62 : .5, x = a + dy * side, y = b - dx * side, z = high(x, y), q = kind === 'wheelie' ? .34 : .26; if (z === undefined || [...there, ...posts].some(p => Math.hypot(p.x - x, p.y - y) < p.r + q * .95)) continue;
      posts.push({ x, y, r: q, z0: z - .2, z1: z + 1.1 }); things.push({ kind, tint: [1, 1, 1], home: new THREE.Matrix4().makeRotationY(Math.atan2(-dy, -dx) + (r() - .5) * .16).setPosition(x, z, -y) }); }      // on the pavement, front to the road
    if (bollards) for (let s = .4; s < w.long - .3; s += bollards) { const [a, b, dx, dy] = w.at(s), x = a + dy * .3, y = b - dx * .3, z = high(x, y); if (z === undefined || [...there, ...posts].some(p => Math.hypot(p.x - x, p.y - y) < p.r + .25)) continue; things.push({ kind: 'bollard', tint: [1, 1, 1], home: new THREE.Matrix4().makeRotationAxis(up, r() * 6).setPosition(x, z - .01, -y) }); posts.push({ x, y, r: .06, z0: z - .2, z1: z + .9 }); }
  }
  const walls = boxes.flatMap(b => corners(b).map(([ax, ay], i, all) => { const [bx, by] = all[(i + 1) % 4]; return { ax, ay, bx, by, z0: b.z - 1, z1: b.z + 1.5 }; }));      // the free side on the left from a to b
  let herd = null, root = null;
  return { things, boxes, walls, posts, get root() { return root; },
    async load(kit) { if (!things.length && !names.length) { root = new THREE.Group(); return; } const one = await standing(kit, things, { open, names }); if (herd) this.drop(kit); herd = one; root = herd.root; },
    update: eye => herd?.update(eye) ?? false,
    drop(kit) { if (!herd) return; kit.drop(root); herd.free(); herd = root = null; } };
}
