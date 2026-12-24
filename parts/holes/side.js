// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The bare side wall of a Lisbon house: old plaster, patches of cement, the line of a roof that once leaned on it, a rain pipe, a few small windows. One call closes any open side:
//   import { sideWalls } from '../holes/side.js';   scene.add(sideWalls([{ a: [x, y], b: [x, y], z: -1.2, top: 16.4 }, …]));
// a, b: map metres, left and right end as seen from outside. z: foot, a number or [at a, at b]; put it 30 cm into the ground. top: a number, or points [metres from a, height] from left to right (a gable: [[0, 12], [5, 15.5], [10, 12]]).
// Free to leave out: paint ('d8cdb6'), seed (a number, else from the place), windows (how many; 0 for none), roof (line of a former roof: true, false, else on six walls of ten), pipe (false), patches (of new plaster, how many; 0 for a narrow strip beside a pilaster), wear (dirt of parts/walls, 0 to 1.6; 0 = none).
// One mesh and one draw for all walls whose feet lie within a metre, up to 400 triangles a wall, no picture. Check: node parts/holes/side.check.mjs
import * as THREE from 'three';
import { wearModel } from '../walls/wear.js';
const PAINT = ['d9d2c3', 'cfc6b2', 'd6c39c', 'cdb3a0', 'c9c8c2', 'd8cdb6', 'bfb8aa'], CEMENT = ['a8a49b', 'b5afa3', '9d9a93'], tone = (h, k = 1) => new THREE.Color('#' + h).multiplyScalar(k).toArray();
const dice = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

export function sideWall(w, out) {      // out: { pos, nor, col }, numbers one after the other
  const [a, b] = [w.a, w.b], L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (!(L > .05)) throw new Error('side wall without length: ' + JSON.stringify(w));
  const d = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n = [d[1], -d[0]], r = dice(w.seed ?? Math.round(a[0] * 73 + a[1] * 179 + L * 31)), [f0, f1] = [w.z].flat().length > 1 ? w.z : [w.z, w.z].flat(), foot = u => f0 + (f1 - f0) * u / L;
  const line = Array.isArray(w.top) ? w.top.map(p => [Math.min(L, Math.max(0, p[0])), p[1]]) : [[0, w.top], [L, w.top]]; if (line[0][0] > 0) line.unshift([0, line[0][1]]); if (line.at(-1)[0] < L - 1e-3) line.push([L, line.at(-1)[1]]); line.at(-1)[0] = L;
  const top = u => { const k = line.findIndex(p => p[0] >= u), i = k < 0 ? line.length - 1 : Math.max(1, k), [p, q] = [line[i - 1], line[i]]; return p[1] + (q[1] - p[1]) * (u - p[0]) / Math.max(1e-6, q[0] - p[0]); }, lowest = (u0, u1) => Math.min(top(u0), top(u1), ...line.filter(p => p[0] > u0 && p[0] < u1).map(p => p[1])), highest = (u0, u1) => Math.max(foot(u0), foot(u1));
  const put = (p, m, c) => { out.pos.push(a[0] + d[0] * p[0] + n[0] * p[2], p[1], -(a[1] + d[1] * p[0] + n[1] * p[2])); out.nor.push(d[0] * m[0] + n[0] * m[2], m[1], -(d[1] * m[0] + n[1] * m[2])); out.col.push(...c); };
  const face = (q, m, c) => { for (const i of [0, 1, 2, 0, 2, 3]) put(q[i], m, c); }, flat = (u0, z0, u1, z1, o, c) => face([[u0, z0, o], [u1, z0, o], [u1, z1, o], [u0, z1, o]], [0, 0, 1], c);      // every point: metres from the left end, height, metres before the wall
  const slab = (q, o, c, edge = c) => { face(q.map(p => [...p, o]), [0, 0, 1], c); q.forEach((p, i) => { const s = q[(i + 1) % 4], l = Math.hypot(s[0] - p[0], s[1] - p[1]); if (l > 1e-4) face([[...p, 0], [...s, 0], [...s, o], [...p, o]], [(s[1] - p[1]) / l, (p[0] - s[0]) / l, 0], edge); }); };
  const box = (u0, z0, u1, z1, o, c, e) => slab([[u0, z0], [u1, z0], [u1, z1], [u0, z1]], o, c, e);
  const paint = w.paint ?? PAINT[Math.floor(r() * PAINT.length)], cement = CEMENT[Math.floor(r() * CEMENT.length)], H = lowest(0, L) - highest(0, L), taken = [], free = (u0, z0, u1, z1) => u0 > .15 && u1 < L - .15 && z0 > highest(u0, u1) + .1 && z1 < lowest(u0, u1) - .15 && !taken.some(t => u0 < t[2] && u1 > t[0] && z0 < t[3] && z1 > t[1]) && taken.push([u0, z0, u1, z1]);
  // the wall itself: it covers the whole outline, whatever comes on top
  const cuts = [...new Set(line.map(p => p[0]))].sort((p, q) => p - q); for (let i = 0; i + 1 < cuts.length; i++) { const [u, v] = [cuts[i], cuts[i + 1]], e = 1e-7, p = [[u, foot(u), 0], [v, foot(v), 0], [v, top(v - e), 0], [u, top(u + e), 0]]; face(p, [0, 0, 1], tone(paint)); }
  if (w.pipe !== false && H > 4 && L > 2.5) { const u = r() < .5 ? .35 : L - .35, z0 = highest(u - .1, u + .1) + .1, z1 = lowest(u - .1, u + .1) - .1, R = .055, c = tone('8d8f8c'), k = 6; taken.push([u - .15, z0, u + .15, z1]);
    for (let i = 0; i < k; i++) { const [p, q] = [i, i + 1].map(j => [Math.sin(2 * Math.PI * j / k), -Math.cos(2 * Math.PI * j / k)]), m = [(p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2], l = Math.hypot(m[0], m[2]); face([[u + R * p[0], z0, .1 + R * p[1]], [u + R * p[0], z1, .1 + R * p[1]], [u + R * q[0], z1, .1 + R * q[1]], [u + R * q[0], z0, .1 + R * q[1]]], [m[0] / l, 0, m[2] / l], c); }
    for (let z = z0 + 1; z < z1; z += 2.4) box(u - .09, z, u + .09, z + .05, .1, c); }
  if ((w.roof ?? r() < .6) && H > 7 && L > 5) {      // a lower house stood here: below its roof line the wall never had fine plaster, along the line runs a strip of mortar
    const wide = L * (.45 + .3 * r()), left = r() < .5, [u0, u1] = left ? [.6, wide] : [L - wide, L - .6], z0 = highest(0, L) + H * (.32 + .2 * r()), rise = (u1 - u0) * .3, um = (u0 + u1) / 2, rough = tone(paint).map((v, i) => .5 * v + .5 * tone(cement, 1.05)[i]), strip = tone('77736b');
    if (z0 + rise < lowest(u0, u1) - .5) for (const [s, e, zs, ze] of [[u0, um, z0, z0 + rise], [um, u1, z0 + rise, z0]]) { slab([[s, foot(s)], [e, foot(e)], [e, ze], [s, zs]], .02, rough); slab([[s, zs], [e, ze], [e, ze + .14], [s, zs + .14]], .05, strip); }
  }
  const many = w.windows ?? (H > 5 && L > 3 ? Math.floor(r() * Math.min(4, L * H / 45)) + 1 : 0); for (let i = 0, tries = 0; i < many && tries < 40; tries++) { const W = .55 + .25 * r(), h = .7 + .4 * r(), u = .5 + (L - 1 - W) * r(), z = highest(0, L) + 2.6 + 3.1 * Math.floor(r() * Math.max(1, (H - 3) / 3.1)); if (!free(u - .2, z - .2, u + W + .2, z + h + .2)) continue; i++;
    const c = tone('cbc5b8'), o = .07; box(u - .1, z - .1, u + W + .1, z, o + .02, c); box(u - .1, z + h, u + W + .1, z + h + .1, o, c); box(u - .1, z, u, z + h, o, c); box(u + W, z, u + W + .1, z + h, o, c); flat(u, z, u + W, z + h, .03, tone('1d2226')); box(u + W / 2 - .02, z, u + W / 2 + .02, z + h, .05, tone('d8d5cc')); }
  for (let i = 0, tries = 0; i < (w.patches ?? Math.min(5, L * H / 28)) && tries < 30; tries++) { const W = .5 + 1.6 * r(), h = .4 + 1.3 * r(), u = .3 + (L - .6 - W) * r(), z = highest(0, L) + .2 + (H - h) * r(); if (!free(u, z, u + W, z + h)) continue; i++; const j = () => .12 * (r() - .5); slab([[u + j(), z + j()], [u + W + j(), z + j()], [u + W + j(), z + h + j()], [u + j(), z + h + j()]], .03, r() < .6 ? tone(cement, .9 + .15 * r()) : tone(paint, .8 + .08 * r())); }      // patches of new plaster
}

export function sideWalls(list, defines = { PLAIN: '' }) {      // PLAIN: else the page takes a wall at x -56 to -47 below z 4.5 for the shop rooms on Rossio and draws it nearly black (app/shaders.js; Comercio, 24 December)
  const root = new THREE.Group(), by = new Map(); root.name = 'side_walls';
  for (const w of list) { const z = Math.min(...[w.z].flat()), k = (w.wear ?? 1) + '|' + Math.round(z); if (!by.has(k)) by.set(k, { much: w.wear ?? 1, z, pos: [], nor: [], col: [] }); const q = by.get(k); sideWall(w, q); }
  for (const [k, q] of by) { const g = new THREE.BufferGeometry(); for (const [name, v] of [['position', q.pos], ['normal', q.nor], ['color', q.col]]) g.setAttribute(name, new THREE.Float32BufferAttribute(v, 3)); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: 'side_plaster', vertexColors: true, roughness: .94, metalness: 0 })); Object.assign(m.material.defines, defines); m.name = 'side_wall_' + k; m.castShadow = m.receiveShadow = true; root.add(m); if (q.much) wearModel(root, o => o === m && { kind: 'plaster', much: q.much, ground: q.z + .3 }); }
  return root;
}
