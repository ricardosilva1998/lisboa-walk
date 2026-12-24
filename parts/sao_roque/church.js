// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Igreja de São Roque: body, roof and bell tower from the laser scan (eaves 71.4, ridge 77.4, platform 52.8, its steps are in ground.py), front measured in photos (STUDY.md).
import * as THREE from 'three';
import { Front } from './front.js';

const A = [-358, 68.2], B = [-337.1, 62.6], Z = 52.8, EAVE = 18.7, RIDGE = 24.7, L = 43; // heights above the platform
const at = (s, d) => { const l = Math.hypot(B[0] - A[0], B[1] - A[1]), u = [(B[0] - A[0]) / l, (B[1] - A[1]) / l]; return [A[0] + u[0] * s - u[1] * d, A[1] + u[1] * s + u[0] * d]; };

export function church(light) {
  const f = new Front(A, B, Z, light), W = f.width, m = W / 2, slope = (s) => EAVE + (RIDGE - EAVE) * (1 - Math.abs(s - m) / m);
  // Measured in photos 920 and 1166, both almost straight on (z from the platform). Two storeys of flat pilasters: a pair at each edge, one on each side of the middle
  const X = 6.45, door = (s, w, h, extra) => ({ s, z: 0, w, h, back: 'wood', leaves: [2, 4], deep: .45, frame: .22, out: .1, ...extra }), pane = (s, w) => ({ s, z: 11.45, w, h: 3.5, sill: true, panes: [4, 6], bar: .085, back: 'pale', frame: .3, out: .1 }), small = (s) => ({ s, z: 7.5, w: 1.36, h: 1.8, sill: true, frame: .16, out: .05 });
  f.wall('plaster', [[0, -1.2], [W, -1.2], [W, EAVE], [m, RIDGE], [0, EAVE]], [door(m, 2.65, 5.6, { frame: .55, out: .22 }), door(m - X, 1.34, 3), door(m + X, 1.34, 3), pane(m, 1.8), pane(m - X, 1.7), pane(m + X, 1.7), small(m - X), small(m + X), { s: m, z: 19.65, w: 3.04, h: 2.45, round: true, frame: .4, out: .14, back: 'glass' }]);
  const P = [[-10.35, .9], [-9.2, .92], [-3.8, .9], [3.8, .9], [9.2, .92], [10.35, .9]];
  for (const [c, w] of P) for (const [z0, z1] of [[2.65, 9.05], [10.45, 16.3]]) {
    const a = m + c - w / 2, b = m + c + w / 2; f.box('stone', a, b, z0, z1, 0, .16);
    f.ledge('stone', a, b, z0 - .02, [[.14, .24], [.12, .2]]).ledge('stone', a, b, z1, [[.12, .2], [.3, .17], [.14, .25], [.14, .32]]); // foot, capital
  }
  for (const [a, b] of [[-10.9, -8.55], [-4.45, -3.15], [3.15, 4.45], [8.55, 10.9]]) f.box('stone', m + a, m + b, -1.2, 2.3, 0, .3).ledge('stone', m + a, m + b, 2.3, [[.14, .4], [.2, .34]]); // pedestals
  f.ledge('stone', 0, W, 9.75, [[.32, .14], [.14, .24], [.16, .36], [.1, .42]]).ledge('stone', 0, W, 17, [[.4, .13], [.5, .1], [.18, .26], [.2, .42], [.22, .6], [.2, .7]]);
  for (const c of [-3.8, 3.8, -9.8, 9.8]) f.box('stone', m + c - (Math.abs(c) > 5 ? 1.05 : .5), m + c + (Math.abs(c) > 5 ? 1.05 : .5), 17, 17.9, 0, .24); // the frieze steps forward over the pilasters
  // gable: white bands round three panels
  for (const [a, b] of [[0, m], [W, m]]) { const up = (s, d) => [s, slope(s) + d]; f.bar('stone', up(a, .12), up(b, .12), .34, -.05, .6).bar('stone', up(a, -.2), up(b, -.2), .3, -.05, .42).bar('stone', up(a + Math.sign(m - a) * .8, -.62), up(b, -.62), .6, 0, .1); }
  f.box('stone', 0, W, EAVE, EAVE + .4, 0, .1); for (const c of [-3.8, 3.8]) f.box('stone', m + c - .42, m + c + .42, EAVE + .3, slope(m + c) - .5, 0, .1);
  // roofs over windows and doors: triangle in the middle, segments at the sides
  const roofed = (s, w, z, h, o = .32) => f.ledge('stone', s - w / 2 + .15, s + w / 2 - .15, z, [[.12, o * .5], [.14, o]]).bar('stone', [s - w / 2 - .1, z + .3], [s, z + h], .2, 0, o + .06).bar('stone', [s + w / 2 + .1, z + .3], [s, z + h], .2, 0, o + .06).prism('stone', [[s - w / 2, z + .26], [s + w / 2, z + .26], [s, z + h]], 0, .12);
  roofed(m, 3.1, 15.75, 1.15); roofed(m, 4.6, 6.65, 1.55, .45); f.ledge('stone', m - 2.0, m + 2.0, 5.85, [[.14, .3], [.66, .24]]);
  for (const c of [-X, X]) {
    const s = m + c, N = light ? 4 : 8, arc = (r) => Array.from({ length: N + 1 }, (_, i) => { const t = -1 + 2 * i / N; return [s + t * r * 1.48, 16.02 + r * .95 * (1 - t * t)]; });
    f.ledge('stone', s - 1.32, s + 1.32, 15.75, [[.12, .16], [.14, .32]]).prism('stone', [...arc(.8)], 0, .12); const line = arc(.95); line.slice(1).forEach((q, i) => f.bar('stone', line[i], q, .18, 0, .38));
    f.ledge('stone', s - .95, s + .95, 3.3, [[.14, .12], [.14, .24], [.1, .32]]); f.ledge('stone', s - 1.05, s + 1.05, 10.95, [[.18, .12]]);
    for (let i = 1; i < 4; i++) f.box('dark', s - .68 + i * .34 - .02, s - .68 + i * .34 + .02, 7.5, 9.3, -.12, -.08).box('dark', s - .68, s + .68, 7.5 + i * .45 - .02, 7.5 + i * .45 + .02, -.12, -.08);
  }
  f.ledge('stone', m - 1.1, m + 1.1, 10.95, [[.18, .12]]);
  for (let i = 0; i < 8; i++) { const t = i * Math.PI / 8, c = Math.cos(t), q = Math.sin(t); f.bar('dark', [m - 1.5 * c, 20.875 - 1.2 * q], [m + 1.5 * c, 20.875 + 1.2 * q], .035, -.36, -.32); } // spokes of the oval window
  // foot and iron cross on the ridge
  f.box('stone', m - .3, m + .3, RIDGE, RIDGE + .75, -.35, .25).ledge('stone', m - .3, m + .3, RIDGE + .75, [[.1, .1]]); f.box('dark', m - .05, m + .05, RIDGE + .85, RIDGE + 3.7, -.1, 0).box('dark', m - .85, m + .85, RIDGE + 2.75, RIDGE + 2.85, -.1, 0);
  for (const [a, b] of [[-.5, .5], [.5, .5]]) f.bar('dark', [m + a, RIDGE + 2.8 - b], [m - a, RIDGE + 2.8 + b], .05, -.08, -.02);
  for (const [a, b] of [[-.85, 2.8], [.85, 2.8], [0, 3.7]]) f.box('dark', m + a - .13, m + a + .13, RIDGE + b - .13, RIDGE + b + .13, -.12, .02);
  // body
  const side = (p, q, top, z0 = Z - 3) => new Front(p, q, z0).wall('render', [[0, 0], [Math.hypot(q[0] - p[0], q[1] - p[1]), 0], [Math.hypot(q[0] - p[0], q[1] - p[1]), top - z0], [0, top - z0]]);
  const z = Z + EAVE, body = [side(at(W, 0), at(W, L), z), side(at(0, L), at(0, 0), z), side(at(W + 2.4, L), at(W + 2.4, L + 5), 74.5), side(at(W + 2.4, L + 5), at(-4.4, L + 5), 74.5), side(at(-4.4, L + 5), at(-4.4, L), 74.5), side(at(-4.4, L), at(W + 2.4, L), 74.5)];
  const roof = new Front(at(0, 0), at(W, 0), 0); for (const [a, b] of [[-.5, m], [W + .5, m]]) { const za = Z + EAVE - .15, zb = Z + RIDGE + .1; roof.put('clay', plane([a, za, .1], [b, zb, .1], [b, zb, -L], [a, za, -L], a > b), [1.6, 1.6]); }
  roof.put('clay', plane([-4.4, 74.5, -L], [W + 2.4, 74.5, -L], [W + 2.4, 74.5, -L - 5], [-4.4, 74.5, -L - 5]), [1.6, 1.6]);
  // low building along the street, up to the tower: lean-to roof against the church (laser: eaves 64.1, 66 at the church wall)
  const P0 = [-358.35, 70.3], P1 = [-362.1, 96.4], low = new Front(P1, P0, 50.5, light), lw = low.width, rows = Array.from({ length: 7 }, (_, i) => 2.2 + i * 3.6);
  low.wall('cream', [[0, 0], [lw, 0], [lw, 13.6], [0, 13.6]], rows.flatMap((s, i) => [i === 5 ? { s, z: 2.2, w: 1.2, h: 2.4, back: 'door', leaves: [2, 3], frame: .2 } : { s, z: 4.1, w: .9, h: 1.1, sill: true, panes: [2, 2], frame: .16, out: .05 }, { s, z: 8.8, w: 1, h: 1.6, sill: true, panes: [2, 3], frame: .18, out: .06 }])).ledge('stone', 0, lw, 1.4, [[1.4, .05]]).ledge('stone', 0, lw, 13.2, [[.16, .12], [.24, .28]]);
  low.put('clay', plane([-.1, 13.62, .4], [lw + .1, 13.62, .4], [lw + .1, 15.5, -5.2], [-.1, 15.5, -5.2]), [1.6, 1.6]); body.push(low, side(P0, at(0, 1.5), 64.1, 50.5));
  // tower: map 1433472247
  const T = [[-362.1, 96.4], [-355.3, 94.5], [-353.9, 99.4], [-360.7, 101.3]], tower = [];
  T.forEach((p, i) => { const q = T[(i + 1) % 4], w = Math.hypot(q[0] - p[0], q[1] - p[1]), t = new Front(p, q, 50), n = w > 6 ? [w * .3, w * .7] : [w / 2]; t.wall('render', [[0, 0], [w, 0], [w, 26.2], [0, 26.2]], n.map((s) => ({ s, z: 20.6, w: 1.3, h: 3.4, arch: .65, back: 'dark', deep: .7, frame: .2, sill: true })));
    t.ledge('stone', 0, w, 19, [[.15, .1], [.2, .2]]).ledge('stone', 0, w, 25.6, [[.2, .12], [.22, .28], [.2, .42]]); for (const s of [.3, w - .3]) t.box('stone', s - .3, s + .3, 19.3, 25.6, 0, .08); tower.push(t); });
  const cap = new Front(T[0], T[1], 76.2), cw = cap.width, cd = 5.1; for (const [a, b] of [[[0, 0], [cw, 0]], [[cw, 0], [cw, -cd]], [[cw, -cd], [0, -cd]], [[0, -cd], [0, 0]]]) cap.put('clay', tri([a[0], 0, a[1]], [b[0], 0, b[1]], [cw / 2, 2.4, -cd / 2]), [1.6, 1.6]);
  return [f, ...body, roof, ...tower, cap];
}
// Museum and Misericórdia beside the church (photos 1094, 1154, 920): two floors, eleven windows, the first bay with a green door, the portal with the arms in the middle
export function museum(light) {
  const f = new Front([-337.1, 62.6], [-307.8, 54.9], 51.8, light), W = f.width, E = 9.7, p = W / 11, mid = 5.5 * p, open = [], frame = { frame: .22, out: .07 };
  for (let i = 0; i < 11; i++) {
    const s = (i + .5) * p; if (i === 0 || i === 5) { open.push({ s, z: .05, w: i ? 1.75 : 1.6, h: i ? 3.1 : 2.7, back: i ? 'dark' : 'door', leaves: [2, 4], frame: i ? .5 : .24, out: i ? .16 : .08 }, { s, z: 4.55, w: 1.25, h: 2.7, panes: [2, 1], ...frame }); continue; }
    open.push({ s, z: 1, w: 1.35, h: 1.95, sill: true, panes: [2, 1], bar: .1, ...frame }, { s, z: 5.05, w: 1.3, h: 2.2, sill: true, panes: [2, 1], bar: .1, ...frame });
    f.ledge('stone', s - .85, s + .85, 7.75, [[.12, .1], [.12, .24]]).box('white', s - .6, s + .6, 6.6, 6.68, -.36, -.3);
  }
  f.wall('cream', [[0, -.6], [W, -.6], [W, E], [0, E]], open).ledge('stone', 0, W, -.6, [[1.25, .05]]).ledge('white', 0, W, E - .55, [[.15, .12], [.2, .26], [.2, .42]]);
  for (const s of [2 * p, 4.05 * p, 6.95 * p, 9 * p]) f.box('cream', s - .05, s + .05, .4, E - .5, 0, .1);
  const balcony = (s, w, d) => { f.box('stone', s - w / 2, s + w / 2, 4.2, 4.45, 0, d).box('stone', s - w / 2, s + w / 2, 5.3, 5.44, d - .2, d); for (const e of [-1, 1]) f.box('stone', s + e * (w / 2 - .1) - .1, s + e * (w / 2 - .1) + .1, 4.45, 5.4, d - .2, d).box('stone', s + e * (w / 2 - .1) - .1, s + e * (w / 2 - .1) + .1, 5.3, 5.44, 0, d).box('stone', s + e * (w / 2 - .3) - .12, s + e * (w / 2 - .3) + .12, 3.8, 4.2, 0, d * .7); const n = light ? 0 : Math.round(w / .22); for (let i = 1; i < n; i++) f.put('stone', new THREE.CylinderGeometry(.05, .06, .86, 5, 1, true).translate(s - w / 2 + i * w / n, 4.87, d - .1)); };
  const hood = (s, w, z, h) => f.ledge('stone', s - w / 2 + .1, s + w / 2 - .1, z, [[.12, .28]]).bar('stone', [s - w / 2, z + .14], [s, z + h], .14, 0, .32).bar('stone', [s + w / 2, z + .14], [s, z + h], .14, 0, .32);
  balcony(.5 * p, 2.2, .75); hood(.5 * p, 2.1, 7.7, .65);
  balcony(mid, 3.2, 1); f.box('stone', mid - 1.75, mid + 1.75, 7.6, E + 1.3, 0, .2).ledge('stone', mid - 1.75, mid + 1.75, E + .1, [[.14, .3], [.14, .5]]).ledge('stone', mid - 1.35, mid + 1.35, 7.9, [[.14, .3]]);
  for (const e of [-1, 1]) f.box('stone', mid + e * 1.45 - .22, mid + e * 1.45 + .22, 3.4, E, 0, .22).bar('stone', [mid + e * 1.95, E + 1.25], [mid + e * 1.2, E + 1.72], .2, -.1, .5).box('stone', mid + e * 1.5 - .3, mid + e * 1.5 + .3, 7.4, 8, 0, .42);
  if (light) { f.put('stone', new THREE.SphereGeometry(1, 10, 7).scale(.75, 1.05, .32).translate(mid, E + 1.95, .2)).put('stone', new THREE.SphereGeometry(1, 8, 5).scale(.55, .4, .35).translate(mid, E + 3, .2)); for (const e of [-1, 1]) f.put('stone', new THREE.SphereGeometry(1, 7, 5).scale(.35, .6, .25).translate(mid + e * .8, E + 1.6, .2)); } // the carved arms as a heap from afar; near: statues.glb
  f.put('clay', plane([-.05, E - .1, .3], [W + .05, E - .1, .3], [W + .05, 12.4, -4], [-.05, 12.4, -4]), [1.6, 1.6]);
  return [f];
}
const tri = (...p) => new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(p.flat(), 3));
const plane = (a, b, c, d, flip) => tri(...(flip ? [a, c, b, a, d, c] : [a, b, c, a, c, d]));
