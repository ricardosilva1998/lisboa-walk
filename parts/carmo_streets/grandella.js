// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Armazéns Grandella (E7), the richest front of Rua do Carmo, built in the page: six equal bays, no picture of its own. After photos 0, 147 and 148 (docs/city/carmo-streets.md, E7); heights estimated from them, cornice and roof from the laser.
// Local metres: X along the front from its lower end (north) uphill, Y height (project z), Z out to the street. Uphill bays 3 to 5 have a gallery of small columns and the carved gable, bays 0 to 2 end lower, with round dormers. Check: node parts/carmo_streets/grandella.check.mjs
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const WHITE = [.66, .63, .57], PINK = [.60, .43, .38], SAND = [.60, .53, .43], TILE = [.74, .71, .62], DARK = [.030, .040, .036], GREEN = [.016, .046, .036], RENDER = [.36, .30, .22], ZINC = [.17, .205, .25];
const N = 6, BEAM = 15, ARCH = 15.7, SPRING = 19.5, R = 2.35, FLOOR = 18.1, BALCONY = 22.75, TOP = 25.2, LOW = 26.6, HIGH = 29.1;
const ROOF = [[-.8, 28.2], [-1.5, 30], [-2.6, 31.4], [-4.2, 32.5], [-9, 34], [-15, 32.6], [-15, 25.5]];

/** f: the entry E7 of data/special.json (a, b: ends of the front; z: pavement along it). glass: material of the panes; stone: { map, normalMap } */
export function grandella(f, { glass, stone, defines = {} }) {
  const L = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), W = L / N, u = [(f.b[0] - f.a[0]) / L, (f.b[1] - f.a[1]) / L], parts = { stone: [], iron: [], glass: [], room: [], zinc: [] };
  const ground = (s) => { const t = Math.min(1, Math.max(0, s / L)) * (f.z.length - 1), i = Math.min(f.z.length - 2, Math.floor(t)); return f.z[i] + (f.z[i + 1] - f.z[i]) * (t - i); };
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const put = (kind, g, c) => {
    if (g.index) g = g.toNonIndexed(); if (!g.attributes.normal) g.computeVertexNormals(); const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2), col = new Float32Array(p.count * 3);
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i)), q = typeof c === 'function' ? c(x, y, z) : c; uv.set(ay > ax && ay > az ? [x / 2.4, z / 2.4] : ax > az ? [z / 2.4, y / 2.4] : [x / 2.4, y / 2.4], i * 2); col.set(q, i * 3); }
    const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p.array), 3)); o.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n.array), 3)); o.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); o.setAttribute('color', new THREE.BufferAttribute(col, 3)); parts[kind].push(o);
  };
  const box = (kind, c, s0, s1, z0, z1, o0, o1) => put(kind, new THREE.BoxGeometry(s1 - s0, z1 - z0, o1 - o0).translate((s0 + s1) / 2, (z0 + z1) / 2, (o0 + o1) / 2), c);
  const lump = new THREE.OctahedronGeometry(1, 1), blob = (kind, c, s, z, o, a, b = a, d = a, turn = 0) => put(kind, lump.clone().scale(a, b, d).rotateZ(turn).translate(s, z, o), c);
  const lathe = (kind, c, pts, s, z, o, seg = 8) => put(kind, new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg).translate(s, z, o), c);
  const sweep = (kind, c, pts, s0, s1) => { const v = []; for (let i = 0; i + 1 < pts.length; i++) { const [o, z] = pts[i], [p, y] = pts[i + 1]; v.push(s0, z, o, s1, z, o, s1, y, p, s0, z, o, s1, y, p, s0, y, p); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); put(kind, g, c); };      // points (out, height) from bottom to top
  const rect = (x0, x1, z0, z1) => new THREE.Path([[x0, z0], [x0, z1], [x1, z1], [x1, z0]].map(([x, y]) => new THREE.Vector2(x, y))), round = (m, r, z0, z1) => { const p = new THREE.Path(); p.moveTo(m - r, z0); p.lineTo(m - r, z1); p.absarc(m, z1, r, Math.PI, 0, true); p.lineTo(m + r, z0); p.closePath(); return p; };
  const curl = (s, z, o, r, c = WHITE) => { put('stone', new THREE.TorusGeometry(r, r * .3, 5, 12).translate(s, z, o), c); blob('stone', c, s, z, o + .05, r * .5, r * .5, r * .35); };
  // a room behind glass: back, sides, floor and ceiling, lit by itself. shade(x, height, depth) gives its light
  const room = (s0, s1, z0, z1, o0, o1, shade) => { for (const q of [[[s0, z0, o0], [s1, z0, o0], [s1, z1, o0], [s0, z1, o0]], [[s0, z0, o1], [s0, z0, o0], [s0, z1, o0], [s0, z1, o1]], [[s1, z0, o0], [s1, z0, o1], [s1, z1, o1], [s1, z1, o0]], [[s0, z0, o1], [s1, z0, o1], [s1, z0, o0], [s0, z0, o0]], [[s0, z1, o0], [s1, z1, o0], [s1, z1, o1], [s0, z1, o1]]]) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 1, 2, 0, 2, 3].flatMap((k) => q[k]), 3)); put('room', g, shade); } };

  for (let i = 0; i < N; i++) {
    const s0 = i * W, s1 = s0 + W, m = (s0 + s1) / 2, up = i > 2, e0 = m - 2.75, e1 = m + 2.75, low = Math.min(ground(e0), ground(e1)), high = Math.max(ground(e0), ground(e1)), sill = high + .42, top = up ? 28.3 : 25.95;
    // the wall in one piece, with its openings
    const wall = new THREE.Shape([[s0, low - .9], [s1, low - .9], [s1, top], [s0, top]].map(([x, y]) => new THREE.Vector2(x, y))), door = [m - .85, m + .85];
    wall.holes.push(rect(e0, e1, sill, BEAM), round(m, R, ARCH, SPRING), round(m, .8, BALCONY, 24)); for (const e of [-1, 1]) wall.holes.push(round(m + e * 2.05, .36, BALCONY + .3, 24));
    const gal = up ? [m - 1.75, m, m + 1.75] : []; for (const g of gal) wall.holes.push(rect(g - .62, g + .62, 26.45, 28.05));
    put('stone', new THREE.ExtrudeGeometry(wall, { depth: .42, bevelEnabled: false, curveSegments: 9 }).translate(0, 0, -.42), (x, y) => y < BEAM ? SAND : WHITE);
    // shop: plinth, dark green frame, transoms, door; behind it a fashion shop
    box('stone', SAND, door[1], e1, low - .5, sill, -.3, .05); box('stone', SAND, e0, door[0], low - .5, sill, -.3, .05); const step = Math.max(ground(door[0]), ground(door[1])) + .06; box('stone', SAND, ...door, low - .5, step, -.45, .06);
    const bars = [e0, door[0], door[1], e1], tr = [step + 2.55, ...(BEAM - step > 5.2 ? [step + 4.3] : [])];
    for (const x of bars) box('iron', GREEN, x - .06, x + .06, step, BEAM, -.24, -.1); for (const x of [(e0 + door[0]) / 2, (door[1] + e1) / 2]) box('iron', GREEN, x - .03, x + .03, sill, BEAM, -.21, -.13);
    for (const z of [...tr, BEAM - .06]) box('iron', GREEN, e0, e1, z - .06, z + .06, -.24, -.09); box('iron', GREEN, e0, door[0], sill, sill + .1, -.24, -.08); box('iron', GREEN, door[1], e1, sill, sill + .1, -.24, -.08);
    box('iron', GREEN, m - .04, m + .04, step, tr[0], -.2, -.12); for (const e of [-1, 1]) { box('iron', GREEN, m + e * .42 - .42, m + e * .42 + .42, step, step + .3, -.19, -.13); box('iron', [.35, .33, .28], m + e * .13 - .015, m + e * .13 + .015, step + .8, step + 1.5, -.1, -.06); }
    put('glass', new THREE.PlaneGeometry(e1 - e0, BEAM - step).translate(m, (BEAM + step) / 2, -.17), WHITE);
    const ceil = Math.min(BEAM, step + 4.4), tone = [[1, .86, .66], [.95, .9, .82], [1, .8, .58]][i % 3];
    room(e0 - .2, e1 + .2, step, BEAM, -3.2, -.3, (x, y, z) => { const l = .16 + .30 * Math.max(0, 1 - Math.abs(y - step - 2.4) / 3) + (z < -3 ? .1 : 0); return tone.map((q) => q * l * (y > BEAM - .01 ? .7 : 1)); });
    for (let k = 0; k < 5; k++) box('room', [1.6, 1.45, 1.2], e0 + .5 + k * 1.05, e0 + .85 + k * 1.05, ceil - .1, ceil - .06, -2.2, -1.9);
    const cloth = [[.32, .05, .05], [.05, .07, .13], [.42, .36, .27], [.03, .03, .035], [.55, .52, .47], [.10, .15, .10], [.38, .22, .08], [.30, .28, .30]];
    for (const [o, z] of [[-2.9, 1.95], [-2.9, .95], [-2.1, 1.35]]) { box('room', [.12, .12, .12], e0 + .3, e1 - .3, step + z, step + z + .03, o - .015, o + .015); for (let x = e0 + .4; x < e1 - .4; x += .09 + .05 * rnd()) { if (o > -2.5 && Math.abs(x - m) < .9) continue; const c = cloth[Math.floor(rnd() * 1.99 + Math.floor((x - e0) / .8) * 3 + i) % 8], l = .55 + .25 * rnd(), k = .6 + .5 * rnd(); box('room', c.map((q) => q * k), x, x + .05, step + z - l, step + z - .04, o - .2, o + .2); } }
    for (const [e, k] of [[-1, 0], [1, 1], [-1, 2], [1, 3]]) { const x = m + e * (k < 2 ? 1.45 : 2.2), c = cloth[(i * 3 + k * 5) % 8], b = sill + .02, skin = [.42, .38, .33], fit = k % 2 ? [[.10, .15], [.11, .8], [.17, .92], [.13, 1.12], [.19, 1.36], [.06, 1.46]] : [[.27, .42], [.19, .85], [.13, 1.08], [.18, 1.32], [.06, 1.44]]; lathe('room', (X, y, Z) => c.map((q) => q * (.75 + .5 * (Z + .75))), fit, x, b, -.75, 9); for (const h of [-1, 1]) { box('room', k % 2 ? c.map((q) => q * .6) : skin, x + h * .08 - .045, x + h * .08 + .045, b, b + .8, -.79, -.7); put('room', new THREE.CylinderGeometry(.04, .035, .62, 6).rotateZ(h * .16).translate(x + h * .24, b + 1.06, -.75), c); } blob('room', skin, x, b + 1.62, -.75, .085, .125, .1); lathe('room', skin, [[.045, 1.42], [.04, 1.54]], x, b, -.75, 6); }
    // beam over the shop, great arch of iron and glass, carved panel at the floor between
    sweep('iron', GREEN, [[-.1, BEAM], [.08, BEAM], [.12, BEAM + .15], [.12, BEAM + .45], [.24, BEAM + .55], [.24, ARCH], [-.1, ARCH]], m - 2.95, m + 2.95);
    put('glass', new THREE.ShapeGeometry(new THREE.Shape(round(m, R, ARCH, SPRING).getPoints(9)), 9).translate(0, 0, -.24), WHITE);
    room(m - R, m + R, ARCH, SPRING + R, -1.6, -.42, (x, y, z) => { const t = (y - ARCH) / 6; return z < -1.5 ? [.10 + .05 * t, .105 + .05 * t, .105 + .05 * t] : [.07, .07, .068]; });
    for (const [x, w] of [[-R + .06, .1], [-1.25, .055], [-.42, .055], [.42, .055], [1.25, .055], [R - .06, .1]]) box('iron', GREEN, m + x - w, m + x + w, ARCH, Math.abs(x) > 2 ? SPRING : SPRING + Math.sqrt(R * R - x * x), -.28, -.14);
    for (const z of [ARCH + 1.15, SPRING, SPRING + 1.05]) { const h = z > SPRING ? Math.sqrt(R * R - (z - SPRING) ** 2) : R; box('iron', GREEN, m - h, m + h, z - .035, z + .035, -.27, -.15); }
    box('iron', GREEN, m - R, m + R, FLOOR, FLOOR + .7, -.28, -.12); box('iron', GREEN, m - R, m + R, FLOOR - .06, FLOOR + .06, -.28, -.02); box('iron', GREEN, m - R, m + R, FLOOR + .64, FLOOR + .76, -.28, -.02);
    for (let k = 0; k < 7; k++) { const x = m - 1.98 + k * .66; put('iron', new THREE.TorusGeometry(.17, .04, 4, 9).translate(x, FLOOR + .35, -.1), [.03, .075, .06]); blob('iron', [.03, .075, .06], x, FLOOR + .35, -.09, .07); }
    put('iron', new THREE.TorusGeometry(R - .06, .09, 4, 14, Math.PI).translate(m, SPRING, -.2), GREEN);
    // moulding round the arch, shield above, bowed balcony with carved front
    put('stone', new THREE.TorusGeometry(R + .16, .13, 5, 16, Math.PI).translate(m, SPRING, .02), WHITE); for (const e of [-1, 1]) { box('stone', WHITE, m + e * (R + .16) - .11, m + e * (R + .16) + .11, ARCH, SPRING, -.02, .12); curl(m + e * (R + .1), SPRING - .1, .1, .2); }
    blob('stone', WHITE, m, SPRING + R + .32, .3, .36, .52, .24); blob('stone', SAND, m, SPRING + R + .34, .46, .2, .3, .14); for (const e of [-1, 1]) { curl(m + e * .42, SPRING + R + .55, .28, .17); blob('stone', WHITE, m + e * .78, SPRING + R + .3, .14, .4, .14, .1, e * .5); }
    const bow = (t) => .28 + .72 * Math.sin(Math.PI * t), arc = (o, z, p, y, c, a0 = 0, a1 = 1, n = 12) => { const v = []; for (let k = 0; k < n; k++) { const t = a0 + (a1 - a0) * k / n, q = a0 + (a1 - a0) * (k + 1) / n, x = m - 2.6 + 5.2 * t, X = m - 2.6 + 5.2 * q, A = [x, z, bow(t) * o], B = [X, z, bow(q) * o], C = [X, y, bow(q) * p], D = [x, y, bow(t) * p]; v.push(...A, ...B, ...C, ...A, ...C, ...D); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); put('stone', g, c); };
    const B = BALCONY - .15; for (const [o, z, p, y, c] of [[.15, B - .75, .55, B - .4, SAND], [.55, B - .4, .92, B - .18, WHITE], [.92, B - .18, 1.04, B - .14, WHITE], [1.04, B - .14, 1.04, B, WHITE], [1.04, B, .9, B + .02, WHITE], [.86, B, .86, B + .86, WHITE], [.86, B + .84, 1, B + .86, WHITE], [1, B + .86, 1, B + .98, WHITE], [1, B + .98, .6, B + .98, WHITE], [.6, B + .98, .6, B + .1, SAND], [.9, B + .02, 0, B + .02, SAND]]) arc(o, z, p, y, c);
    for (let k = 0; k < 13; k++) { const t = .06 + .88 * k / 12, x = m - 2.6 + 5.2 * t, o = bow(t) * .88; if (k % 2) curl(x, B + .45, o, .19); else { blob('stone', WHITE, x, B + .45, o, .13, .3, .09); blob('stone', SAND, x, B + .22, o + .02, .2, .09, .07); } }
    // small arched windows over the balcony
    for (const [x, r] of [[m, .8], [m - 2.05, .36], [m + 2.05, .36]]) { const z = r > .5 ? BALCONY : BALCONY + .3; put('glass', new THREE.ShapeGeometry(new THREE.Shape(round(x, r, z, 24).getPoints(7)), 7).translate(0, 0, -.26), WHITE); put('stone', new THREE.TorusGeometry(r + .08, .06, 4, 10, Math.PI).translate(x, 24, .02), WHITE); box('iron', GREEN, x - .03, x + .03, z, 24 + r, -.28, -.2); box('iron', GREEN, x - r, x + r, 23.96, 24.04, -.28, -.18); for (const e of [-1, 1]) box('iron', GREEN, x + e * (r - .04) - .04, x + e * (r - .04) + .04, z, 24.1, -.28, -.18); }
    room(m - 2.5, m + 2.5, BALCONY, 24.95, -1.1, -.42, (x, y, z) => z < -1 ? [.09, .095, .1] : [.05, .05, .05]);
    for (const e of [-1, 1]) { box('stone', WHITE, m + e * 1.3 - .2, m + e * 1.3 + .2, BALCONY, 24.7, 0, .1); box('stone', WHITE, m + e * 1.3 - .27, m + e * 1.3 + .27, 24.05, 24.25, 0, .18); }
    // what ends the bay
    if (up) {
      for (const x of [m - 2.62, m - .875, m + .875, m + 2.62]) { lathe('stone', WHITE, [[.24, 0], [.24, .12], [.17, .2], [.15, 1.35], [.2, 1.45], [.25, 1.58], [.25, 1.65]], x, 26.42, .14, 9); }
      for (const g of gal) { put('glass', new THREE.PlaneGeometry(1.24, 1.6).translate(g, 27.25, -.25), WHITE); box('iron', GREEN, g - .03, g + .03, 26.45, 28.05, -.28, -.2); box('iron', GREEN, g - .62, g + .62, 27.5, 27.56, -.28, -.2); } room(m - 2.5, m + 2.5, 26.4, 28.1, -1, -.42, () => [.08, .085, .09]);
    } else {
      box('stone', WHITE, m - 1.35, m + 1.35, LOW, LOW + 1.9, -2.2, -.35); put('stone', new THREE.CylinderGeometry(1.42, 1.42, 1.9, 14, 1, false, 0, Math.PI).rotateX(Math.PI / 2).rotateZ(Math.PI / 2).scale(1, .75, 1).translate(m, LOW + 1.85, -1.25), WHITE); put('stone', new THREE.TorusGeometry(1.4, .13, 5, 14, Math.PI).scale(1, .75, 1).translate(m, LOW + 1.85, -.28), WHITE);
      for (const x of [-.55, .55]) { const p = round(m + x, .42, LOW + .3, LOW + 1.45); put('room', new THREE.ShapeGeometry(new THREE.Shape(p.getPoints(6)), 6).translate(0, 0, -.33), [.045, .055, .065]); box('stone', WHITE, m + x - .015 - .02, m + x + .035, LOW + .3, LOW + 1.85, -.35, -.3); } for (const e of [-1, 0, 1]) lathe('stone', WHITE, [[.13, 0], [.1, .1], [.09, 1.2], [.15, 1.4]], m + e * 1.14, LOW + .25, -.28, 7);
    }
  }
  // seven pilasters: carved wreath at the shops, dark bronze foot, pink shaft, nearly black capital; above, a scroll or a plain block
  for (let i = 0; i <= N; i++) {
    const s = Math.min(L - .42, Math.max(.42, i * W)), g = ground(s), up = i > 2;
    box('stone', SAND, s - .46, s + .46, g - .9, ARCH - .1, -.1, .1); box('stone', SAND, s - .52, s + .52, g - .9, g + .75, -.1, .17); box('stone', SAND, s - .56, s + .56, BEAM + .1, BEAM + .45, -.1, .26);
    for (let k = 0; k < 24; k++) { const a = Math.PI * 2 * k / 12, z = BEAM - 1.15; k < 12 ? blob('stone', SAND, s + .27 * Math.sin(a), z + .62 * Math.cos(a) * 1.05, .15, .12 + .03 * rnd(), .13, .1 + .04 * rnd(), a) : blob('stone', SAND, s + .16 * (rnd() - .5), z + .5 - (k - 12) * .1, .13, .08, .1, .07); }
    box('iron', DARK, s - .42, s + .42, ARCH - .15, ARCH + .5, -.1, .32); box('iron', DARK, s - .32, s + .32, ARCH + .5, ARCH + 1.05, -.1, .24); lathe('iron', DARK, [[.2, 0], [.24, .15], [.1, .4], [.05, .62], [0, .7]], s, ARCH + 1.05, .12, 7);
    box('stone', PINK, s - .4, s + .4, ARCH, 23.75, -.1, .16); for (const e of [-1, 1]) box('stone', WHITE, s + e * .53 - .12, s + e * .53 + .12, ARCH, TOP, -.1, .07);
    box('iron', DARK, s - .36, s + .36, 23.75, 24.95, -.1, .2); box('iron', DARK, s - .56, s + .56, 24.92, 25.12, -.1, .42); for (const [z, r, q] of [[24, .13, 4], [24.4, .15, 4]]) for (let k = 0; k < q; k++) blob('iron', DARK, s - .36 + .24 * k, z, .25, r * .8, r * 1.4, r); for (const e of [-1, 1]) put('iron', new THREE.TorusGeometry(.13, .055, 4, 9).translate(s + e * .37, 24.76, .3), DARK);
    if (up) { box('stone', WHITE, s - .34, s + .34, 26.2, 28.3, -.1, .16); curl(s, 27.85, .42, .27); for (let k = 0; k < 6; k++) blob('stone', WHITE, s, 27.6 - k * .22, .5 - k * .06, .25 - k * .022, .17, .16); }
    const z = i > 2 ? HIGH : LOW; if (i !== 4 && i !== 5) { box('stone', WHITE, s - .42, s + .42, z, z + .75, -.55, .3); lathe('stone', WHITE, [[.3, 0], [.16, .14], [.2, .3], [.44, .62], [.46, .85], [.2, 1.08], [.26, 1.16], [.12, 1.35], [0, 1.5]], s, z + .75, -.1, 10); for (let k = 0; k < 8; k++) blob('stone', WHITE, s + .42 * Math.sin(k * Math.PI / 4), z + 1.5, -.1 + .42 * Math.cos(k * Math.PI / 4), .12, .16, .12); }
  }
  // tiled band and cornices, with brackets
  const cornice = (z, s0, s1) => { sweep('stone', WHITE, [[0, z - .8], [.12, z - .8], [.12, z - .55], [.2, z - .5], [.62, z - .3], [.75, z - .28], [.75, z - .12], [.86, z], [-.7, z + .02]], s0, s1); for (let s = s0 + .25; s < s1; s += .5) box('stone', WHITE, s - .09, s + .09, z - .55, z - .3, .1, .56); for (const s of [s0, s1]) box('stone', WHITE, s - .01, s + .01, z - .8, z, -.4, .8); };
  sweep('stone', WHITE, [[0, TOP - .1], [.3, TOP - .02], [.3, TOP + .08], [.08, TOP + .1]], 0, L); box('stone', TILE, 3 * W, L, TOP + .08, 26.15, -.1, .06); sweep('stone', WHITE, [[.06, 26.1], [.26, 26.2], [.26, 26.32], [0, 26.42]], 3 * W, L); cornice(LOW, 0, 3 * W); cornice(HIGH, 3 * W, L);
  // the curved gable over bay 4 with its figures, the square pier with finial behind it
  { const m = 4.5 * W, r = 3.3, h = 2.9, S = new THREE.Shape(); S.moveTo(m - r, HIGH); for (let k = 0; k <= 16; k++) { const a = Math.PI * (1 - k / 16); S.lineTo(m + r * Math.cos(a), HIGH + .15 + h * Math.sin(a) ** .8); } S.lineTo(m + r, HIGH); put('stone', new THREE.ExtrudeGeometry(S, { depth: .9, bevelEnabled: false }).translate(0, 0, -.95), WHITE);
    const edge = new THREE.CatmullRomCurve3(Array.from({ length: 17 }, (_, k) => { const a = Math.PI * (1 - k / 16); return new THREE.Vector3(m + (r + .05) * Math.cos(a), HIGH + .15 + (h + .05) * Math.sin(a) ** .8, .1); })); put('stone', new THREE.TubeGeometry(edge, 24, .24, 6), WHITE);
    for (const [x, z, a, b, d] of [[0, .9, .42, .7, .34], [0, 1.85, .26, .3, .26], [-.7, .75, .35, .55, .28], [-.75, 1.5, .2, .24, .2], [.72, .7, .36, .5, .28], [.8, 1.4, .2, .24, .2], [-1.45, .5, .55, .3, .24], [1.5, .5, .55, .3, .24], [-2.1, .35, .4, .2, .2], [2.15, .35, .4, .2, .2], [-.35, 1.35, .3, .12, .14], [.4, 1.3, .3, .12, .14], [-1.2, 1.1, .25, .3, .16], [1.25, 1.05, .25, .3, .16]]) blob('stone', WHITE, m + x, HIGH + .1 + z, .05, a, b, d, x * .3);
    for (const e of [-1, 1]) { curl(m + e * 3.35, HIGH + .5, .12, .42); curl(m + e * 1.9, HIGH + 1.15, 0, .26); }
    box('stone', WHITE, m - .75, m + .75, 29.5, 34.2, -2.6, -1.3); for (const [z, d] of [[34.2, .1], [34.42, .2], [34.64, .1], [34.86, 0]]) box('stone', WHITE, m - .75 - d, m + .75 + d, z, z + .2, -2.6 - d, -1.3 + d); put('room', new THREE.ShapeGeometry(new THREE.Shape(round(m, .42, 31.2, 33).getPoints(7)), 7).translate(0, 0, -1.285), [.05, .055, .06]);
    lathe('stone', WHITE, [[.3, 0], [.18, .2], [.14, .5], [.34, .8], [.3, 1.05], [.12, 1.25], [.09, 1.5], [.17, 1.65], [.08, 1.8], [0, 2.1]], m, 35.05, -1.95, 9); }
  // zinc roof with standing seams, rendered fire walls at both ends, a small window beside the gable
  const curve = (from) => [[-.6, from], ...ROOF.filter(([, z], k) => z > from || k > 4)];
  for (const [s0, s1, from] of [[0, 3 * W, LOW], [3 * W, L, HIGH]]) { sweep('zinc', ZINC, curve(from).map(([o, z]) => [o, z]), s0, s1); for (let s = s0 + .3; s < s1; s += .6) { const p = curve(from).slice(0, -1); sweep('zinc', ZINC.map((q) => q * .8), p.map(([o, z]) => [o + .05, z + .05]), s - .02, s + .02); } }
  for (const [s, from] of [[0, LOW], [L, HIGH]]) { const g = new THREE.ShapeGeometry(new THREE.Shape([[.6, 8], ...curve(from).map(([o, z]) => [-o, z]), [15, 8]].map(([x, y]) => new THREE.Vector2(x, y)))); g.rotateY(Math.PI / 2).translate(s, 0, 0); if (!s) { const p = g.index.array; for (let k = 0; k < p.length; k += 3) [p[k], p[k + 1]] = [p[k + 1], p[k]]; g.computeVertexNormals(); } put('stone', g, RENDER); }

  const merged = (k) => mergeGeometries(parts[k]), mat = (name, o) => { const m = new THREE.MeshStandardMaterial({ name, vertexColors: true, ...o }); Object.assign(m.defines, defines); return m; };
  const looks = { stone: Object.assign(mat('east_stone_grandella', { color: new THREE.Color(1.49, 1.57, 1.60), ...stone, roughness: .8 }), { side: THREE.DoubleSide }), iron: mat('grandella_iron', { roughness: .5 }), zinc: mat('grandella_zinc', { roughness: .45, metalness: .25, side: THREE.DoubleSide }), glass, room: new THREE.MeshBasicMaterial({ name: 'grandella_rooms', vertexColors: true, side: THREE.DoubleSide }) };
  // soot below the ledges and at the foot, joints of the stone, small tiles of the band: by the place on the front
  looks.stone.onBeforeCompile = (s) => {
    const put = (key, at, code) => { if (!s[key].includes(at)) throw new Error(`grandella: three.js changed, no ${at}`); s[key] = s[key].replace(at, `${at}\n${code}`); };
    put('vertexShader', '#include <common>', 'varying vec3 vOn;'); put('vertexShader', '#include <begin_vertex>', 'vOn = position;'); put('fragmentShader', '#include <common>', 'varying vec3 vOn; float gLine(float x, float w) { float d = abs(fract(x - .5) - .5), a = fwidth(x); return (1. - smoothstep(w, w + a, d)) * clamp(w * 2. / max(a, 1e-4), 0., 1.); }');
    put('fragmentShader', '#include <color_fragment>', `
{ float n = sin(vOn.x * 7.3 + 2. * sin(vOn.x * 2.9)) * .5 + .5, run = .55 + .45 * sin(vOn.x * 23. + 3. * sin(vOn.x * 5.1)), d = 0.;
  float e = vOn.x > ${(3 * W).toFixed(2)} ? ${HIGH - .8} : ${LOW - .8}; d += .42 * run * smoothstep(1.3 + n, 0., e - vOn.y) * step(vOn.y, e); d += .34 * run * smoothstep(1.4 * n + .3, 0., ${B0()} - vOn.y) * step(vOn.y, ${B0()}); d += .3 * smoothstep(1.3, 0., vOn.y - ${f.z[0].toFixed(2)} - vOn.x * ${((f.z.at(-1) - f.z[0]) / L).toFixed(5)}); d += .16 * n * sin(vOn.y * 1.7 + n * 2.) * .5;
  float tile = step(${(3 * W).toFixed(2)}, vOn.x) * step(${TOP + .1}, vOn.y) * step(vOn.y, 26.1) * step(.055, vOn.z), g = max(gLine(vOn.x / .15, .03), gLine(vOn.y / .15, .03)), j = gLine(vOn.y / .62, .006);
  diffuseColor.rgb *= (1. - clamp(d, 0., .6)) * mix(1. - .35 * j, 1. - .3 * g, tile); }`);
  };
  const root = new THREE.Group(); root.name = 'grandella'; let tris = 0;
  for (const k of Object.keys(parts)) { const g = merged(k), o = new THREE.Mesh(g, looks[k]); o.name = `grandella_${k}`; o.castShadow = k === 'stone' || k === 'zinc'; o.receiveShadow = k !== 'room' && k !== 'glass'; tris += g.attributes.position.count / 3; root.add(o); }
  root.matrixAutoUpdate = false; root.matrix.makeBasis(new THREE.Vector3(u[0], 0, -u[1]), new THREE.Vector3(0, 1, 0), new THREE.Vector3(u[1], 0, u[0])).setPosition(f.a[0], 0, -f.a[1]); root.matrixWorldNeedsUpdate = true; root.userData.triangles = tris; return root;
}
const B0 = () => (BALCONY - .9).toFixed(2);
