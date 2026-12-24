// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Passage no. 29: steps through the house W8 up to the inner yard (docs/city/carmo-streets.md, W8). Way and heights are those of the city's own steps there (far/), which our house stands on.
// The opening in the shop row is `open` of W8 in data/houses.json (houses.py); W8's two back walls are open in data/bodies.json and stand here, with the way out. Check: node parts/carmo_streets/passage.check.mjs
import * as THREE from 'three';

export const P = { at: [-108.55, -241.249], u: [.3191, .9477], n: [-.9477, .3191], half: 1, deep: 14.38, from: 11.5, to: 16.25, first: .35, steps: 28 };      // at: middle of the opening on the front line; u: along the front, uphill end to downhill; n: into the house
const BACK = [[-118.8, -226.7], [-122.3, -237], [-125.3, -246.6]], TOP = 34.85, FOOT = 9.11, HEAD = 14.55, HIGH = 2.7, GOING = (P.deep - P.first - .6) / P.steps, RISE = (P.to - P.from) / P.steps;
export const local = (x, y) => { const dx = x - P.at[0], dy = y - P.at[1]; return [dx * P.n[0] + dy * P.n[1], dx * P.u[0] + dy * P.u[1]]; };      // [metres into the house, metres beside the middle]
const world = (s, t, z) => [P.at[0] + P.n[0] * s + P.u[0] * t, P.at[1] + P.n[1] * s + P.u[1] * t, z], line = (s) => P.from + (P.to - P.from) * Math.min(1, Math.max(0, (s - P.first + GOING / 2) / (GOING * P.steps)));
/** height to walk on, a slope along the edges of the steps; null outside */
export function passage(x, y, top) { const [s, t] = local(x, y); if (Math.abs(t) > P.half || s < .02 || s > P.deep + .05) return null; const z = line(s); return z <= (top ?? Infinity) ? { z, sx: 0, sy: 0, kind: 'calcada' } : null; }
/** a wall of the walk that runs across the passage gets a gap there */
export function gap([ax, ay, bx, by, z0, z1]) {
  const [s, t] = local(ax, ay), [q, v] = local(bx, by), whole = [[ax, ay, bx, by, z0, z1]]; if (Math.abs(s) > .5 || Math.abs(q) > .5 || Math.min(t, v) > -P.half || Math.max(t, v) < P.half) return whole;
  const at = (w) => { const k = (w - t) / (v - t); return [ax + (bx - ax) * k, ay + (by - ay) * k]; }, e = Math.sign(v - t) * P.half; return [[ax, ay, ...at(-e), z0, z1], [...at(e), bx, by, z0, z1]];
}
export const sides = () => [-1, 1].map((e) => { const [ax, ay] = world(0, e * P.half, 0), [bx, by] = world(P.deep, e * P.half, 0); return { ax, ay, bx, by, z0: P.from - 1, z1: P.to + HIGH }; });

/** own: { stone2_color, stone2_normal, plaster_normal }, the street's own pictures (near.js); without them plain colours */
export function addPassage(kit, own = {}) {
  const parts = { stone: { pos: [], col: [], uv: [], tread: [] }, plaster: { pos: [], col: [], uv: [], tread: [] } }, c = new THREE.Color(), dark = (s) => .3 + .7 * Math.max(0, 1 - Math.min(Math.max(0, s), Math.max(0, P.deep - s)) / 4.5);      // the middle gets little daylight
  // corners [x, y, z, dirt 0 to 1]; shift: another piece of the picture, so that no two stones look alike
  const face = (to, q, hex, { shade = true, tread = false, shift = 0 } = {}) => { const { pos, col, uv, tread: up } = parts[to], L = q.map((v) => [...local(v[0], v[1]), v[2]]), e = [0, 1, 2].map((k) => L[1][k] - L[0][k]), f = [0, 1, 2].map((k) => L[2][k] - L[0][k]), n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]].map(Math.abs), flat = n[2] > n[0] && n[2] > n[1] ? [1, 0] : n[0] > n[1] ? [1, 2] : [0, 2];
    c.set(hex); for (const [i, j, k] of [[0, 1, 2], [0, 2, 3]]) for (const w of [i, j, k]) { const v = q[w], g = (shade ? dark(L[w][0]) : 1) * (v[3] ?? 1); pos.push(v[0], v[2], -v[1]); col.push(c.r * g, c.g * g, c.b * g); uv.push(L[w][flat[0]] / 2.4 + shift * .37, L[w][flat[1]] / 2.4 + shift * .23); up.push(tread); } };
  const WALL = '#d8d2c4', DADO = '#a9a59b', STEP = '#b3aea2', RISER = '#8f8a80', STONE = '#c9c5bc', h = P.half, ceil = (s) => Math.max(HEAD, line(s) + HIGH), w4 = (s, t, z, f) => [...world(s, t, z), f];
  const WORN = [[-h, .72], [-h * .6, .95], [h * .5, 1], [h, .75]];      // people walk in the middle, dirt stays along the walls
  const across = (draw) => { for (let k = 0; k < 3; k++) draw(...WORN[k], ...WORN[k + 1]); };
  const flat = (s, e, y, i) => across((t0, f0, t1, f1) => face('stone', [w4(e, t0, y, f0 * .86), w4(e, t1, y, f1 * .86), w4(s, t1, y, f1), w4(s, t0, y, f0)], STEP, { tread: true, shift: i })), up = (s, z, y, i) => across((t0, f0, t1, f1) => face('stone', [w4(s, t1, z, f1 * .8), w4(s, t0, z, f0 * .8), w4(s, t0, y, f0), w4(s, t1, y, f1)], RISER, { shift: i }));
  up(-.02, P.from - .3, P.from, 40); flat(-.02, P.first, P.from, 41);
  for (let i = 0; i < P.steps; i++) { const s = P.first + GOING * i, z = P.from + RISE * i; up(s, z, z + RISE, i); flat(s, i === P.steps - 1 ? P.deep + .05 : s + GOING, z + RISE, i); }
  for (let i = 0; i < 12; i++) { const s = P.deep * i / 12, e = P.deep * (i + 1) / 12, a = line(s), b = line(e), [y, z] = [ceil(s), ceil(e)];
    for (const k of [-1, 1]) { const quad = (to, z0, z1, z2, z3, hex, low, high) => { const q = [w4(s, k * h, z0, low), w4(e, k * h, z1, low), w4(e, k * h, z2, high), w4(s, k * h, z3, high)]; face(to, k > 0 ? q.reverse() : q, hex, { shift: to === 'stone' ? i * 3 + k : 0 }); };
      quad('stone', a - .3, b - .3, b + .25, a + .25, DADO, .6, .88); quad('stone', a + .25, b + .25, b + 1.08, a + 1.08, DADO, .88, 1); quad('stone', a + 1.08, b + 1.08, b + 1.1, a + 1.1, DADO, .5, .5); quad('plaster', a + 1.1, b + 1.1, b + 1.7, a + 1.7, WALL, .86, 1); quad('plaster', a + 1.7, b + 1.7, z, y, WALL, 1, .93); }
    face('plaster', [w4(s, -h, y, .93), w4(s, h, y, .93), w4(e, h, z, .93), w4(e, -h, z, .93)], WALL); }
  // stone frame in the shop row: jambs of four stones and a lintel of three, with joints, 6 cm proud of the front, over the whole of `open`
  const block = (t0, t1, z0, z1, i, s0 = -.06, f = 1) => { const s1 = .02, g = f * (.94 + .06 * ((i * 7) % 5) / 4), o = { shade: false, shift: i }, foot = z0 < P.from ? .72 : 1, put = (...q) => face('stone', q.map(([s, t, z]) => w4(s, t, z, g * (z === z0 ? foot : 1))), STONE, o);
    put([s0, t1, z0], [s0, t0, z0], [s0, t0, z1], [s0, t1, z1]); put([s0, t0, z0], [s1, t0, z0], [s1, t0, z1], [s0, t0, z1]); put([s1, t1, z0], [s0, t1, z0], [s0, t1, z1], [s1, t1, z1]); put([s0, t1, z0], [s1, t1, z0], [s1, t0, z0], [s0, t0, z0]); put([s0, t0, z1], [s1, t0, z1], [s1, t1, z1], [s0, t1, z1]); };
  const J = .006, CUTS = [P.from - .6, 12.2, 13, 13.75, HEAD]; for (const [n, t0, t1] of [[1, -h - .26, -h], [6, h, h + .26]]) { block(t0, t1, P.from - .6, HEAD, 0, -.045, .45); for (let i = 0; i < 4; i++) block(t0, t1, CUTS[i], CUTS[i + 1] - J * 2, n + i); }
  block(-h - .26, h + .26, HEAD, HEAD + .4, 0, -.045, .45); for (const [i, t0, t1] of [[11, -h - .26, -.42], [12, -.42, .42], [13, .42, h + .26]]) block(t0 + (i > 11 ? J : 0), t1 - (i < 13 ? J : 0), HEAD, HEAD + .4, i);
  // W8's back walls with the way out
  const cross = (a, b, t) => { const [s0, t0] = local(...a), [s1, t1] = local(...b), k = (t - t0) / (t1 - t0); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; }, H = [cross(BACK[0], BACK[1], h), BACK[1], cross(BACK[1], BACK[2], -h)], top = ceil(P.deep), wall = (a, b, z0, z1) => face('plaster', [[...b, z0], [...a, z0], [...a, z1], [...b, z1]].reverse(), '#d3c6ae', { shade: false });
  wall(BACK[0], H[0], FOOT, TOP); wall(H[2], BACK[2], FOOT, TOP); for (const [a, b] of [[H[0], H[1]], [H[1], H[2]]]) { wall(a, b, FOOT, P.to); wall(a, b, top, TOP); }
  const mesh = (name, { pos, col, uv, tread }, normal, much) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.computeVertexNormals();
    tread.forEach((on, i) => { if (on) g.attributes.normal.setXYZ(i, -P.n[0], .15, P.n[1]); });      // treads lit like the risers: under a roof the open sky must not colour them blue
    const map = own.stone2_color?.clone(), relief = own[normal]?.clone(); if (map) { map.colorSpace = THREE.SRGBColorSpace; map.needsUpdate = relief.needsUpdate = true; }
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name, vertexColors: true, roughness: .9, side: THREE.DoubleSide, ...map && { map, normalMap: relief, normalScale: new THREE.Vector2(much, much), color: new THREE.Color(1.5, 1.54, 1.56) } }));      // the picture is a light grey (.67, .64, .63 linear): the colour takes that out again
    m.material.defines = { ...m.material.defines, ...kit.defines }; m.material.shadowSide = THREE.DoubleSide; m.castShadow = m.receiveShadow = true; return m; };
  const m = mesh('carmo_passage', parts.stone, 'stone2_normal', .6); m.name = 'carmo passage'; m.add(mesh('carmo_passage_wall', parts.plaster, 'plaster_normal', .5)); return m;
}
/** for addRows' `dress`: the row draws a back wall 11 m deep in every house, in W8 across our steps. It goes; the walls at the way out close the house */
export function noBack(h) {
  const [x, y] = world(.5, 0, 0), at = new THREE.Vector3(x, 0, -y).applyMatrix4(h.M.clone().invert()); if (Math.abs(at.x) > 1 || at.y < 5 || at.y > 16) return;      // the only house with our opening in its middle
  for (const k of ['full', 'light']) { const g = h[k], p = g.attributes.position, I = g.index.array, keep = []; let deep = 0; for (let i = 0; i < p.count; i++) deep = Math.min(deep, p.getX(i));
    for (let i = 0; i < I.length; i += 3) if (![0, 1, 2].every((j) => p.getX(I[i + j]) < deep + .05)) keep.push(I[i], I[i + 1], I[i + 2]); g.setIndex(keep); }
}
