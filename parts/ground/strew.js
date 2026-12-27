// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Strips of stone or paint laid over any floor that is already there, while the page loads: zebras, lane and edge lines, stone strips, black bands, crane rails. No zone has to build anything again. How: parts/ground/NOTES.md, "Strips on a finished floor"
//   const bands = await kit.load('ground/basalt.glb', { dress: strew(ground, shapes) }); scene.add(bands);      later kit.drop(bands)
//   or a whole piece of floor: { area: [[x, y], ...], of: root, only: /_asphalt$/, turn, tone }: a convex outline cut out of the floor's own triangles, follows every slope and kerb. root: the loaded floor.glb
//   ground: what kit.floor() returned.   shapes: [{ path: [[x, y], ...], width, tone, wear, step, top, lift }] (lift .012 for a strip over another piece, or both flicker), metres of the project.   The models (one material each, one draw each): pale square basalt worn asphalt kerb paint rail
import * as THREE from 'three';
import { shade } from './lay-next.js';
const SIZE = { pale: 3, square: 3, basalt: 3, worn: 3, asphalt: 3, kerb: 2.4, paint: 1, rail: 1 }, CLIFF = .04;      // metres of one picture; where the floor between the corners is further than CLIFF from straight there is a kerb or a stair: that piece is left out, nothing hangs over it
const dice = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };

export function parallel(path, off) {      // the same way, so many metres to its left; corners mitred
  return path.map(([x, y], i) => { const way = k => { const a = path[k], b = path[k + 1]; if (!a || !b) return null; const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; }, p = way(i - 1) ?? way(i), q = way(i) ?? p, k = Math.min(2, 1 / Math.max(.1, 1 + p[0] * q[0] + p[1] * q[1])); return [x + (p[0] + q[0]) * k * off, y + (p[1] + q[1]) * k * off]; });
}
function points(path, step) {      // [x, y, metres from the start, corner's left hand x, y]: every corner, and between them one at least every step
  const left = parallel(path, 1), out = []; let s = 0;
  path.forEach((a, i) => { const h = [left[i][0] - a[0], left[i][1] - a[1]]; out.push([...a, s, ...h]); const b = path[i + 1]; if (!b) return; const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(l / step - 1e-6)), o = [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; for (let k = 1; k < n; k++) out.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, s + l * k / n, ...o]); s += l; });
  return out;
}
export function dashes(path, on, off, start = 0) {      // broken line: pieces of `on` metres with `off` between them
  const p = points(path, 1e9), long = p.at(-1)[2], at = s => { const i = Math.max(0, p.findLastIndex(q => q[2] <= s + 1e-9)), a = p[i], b = p[i + 1]; if (!b) return a.slice(0, 2); const t = (s - a[2]) / (b[2] - a[2]); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; }, out = [];
  for (let s = start; s + on <= long + 1e-6; s += on + off) out.push([at(s), ...p.filter(q => q[2] > s + 1e-6 && q[2] < s + on - 1e-6).map(q => q.slice(0, 2)), at(s + on)]); return out;
}
export function zebra(a, b, { wide = 4, bar = .5, gap = .5, ...more } = {}) {      // from kerb a to kerb b, `wide` metres broad; the bars lie along the traffic
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], n = Math.floor((l + gap) / (bar + gap)), first = (l - n * (bar + gap) + gap) / 2 + bar / 2, out = [];
  for (let i = 0; i < n; i++) { const s = first + i * (bar + gap), x = a[0] + u[0] * s, y = a[1] + u[1] * s; out.push({ path: [[x + u[1] * wide / 2, y - u[0] * wide / 2], [x - u[1] * wide / 2, y + u[0] * wide / 2]], width: bar, step: .5, wear: .3, ...more }); } return out;
}
export const round = (x, y, r, n = 20) => Array.from({ length: n }, (_, i) => [x + r * Math.cos(i * 2 * Math.PI / n), y + r * Math.sin(i * 2 * Math.PI / n)]);      // the outline of an iron cover
function inlay({ area, of, only = /./, turn = 0, tone = [1, 1, 1] }, size, lift, { position, uv, color }) {
  const side = area.reduce((s, a, i) => { const b = area[(i + 1) % area.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0) > 0 ? 1 : -1, xs = area.map(p => p[0]), ys = area.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), c = Math.cos(turn), s = Math.sin(turn), v = new THREE.Vector3(); of.updateMatrixWorld(true);
  of.traverse(o => { if (!o.isMesh || !only.test(o.material.name)) return; const p = o.geometry.attributes.position, ix = o.geometry.index, n = ix ? ix.count : p.count;
    for (let i = 0; i < n; i += 3) {
      let poly = [0, 1, 2].map(k => { v.fromBufferAttribute(p, ix ? ix.getX(i + k) : i + k).applyMatrix4(o.matrixWorld); return [v.x, -v.z, v.y]; }); const [a, b, d] = poly;
      if (Math.max(a[0], b[0], d[0]) < x0 || Math.min(a[0], b[0], d[0]) > x1 || Math.max(a[1], b[1], d[1]) < y0 || Math.min(a[1], b[1], d[1]) > y1) continue;
      const e = [0, 1, 2].map(k => b[k] - a[k]), f = [0, 1, 2].map(k => d[k] - a[k]), up = e[0] * f[1] - e[1] * f[0]; if (up < .7 * Math.hypot(e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], up)) continue;      // walls and kerb faces stay as they are
      for (let k = 0; k < area.length && poly.length; k++) { const [px, py] = area[k], [qx, qy] = area[(k + 1) % area.length], out = q => side * ((qx - px) * (q[1] - py) - (qy - py) * (q[0] - px)), next = []; poly.forEach((q, j) => { const r = poly[(j + 1) % poly.length], m = out(q), w = out(r); if (m >= 0) next.push(q); if (m >= 0 !== w >= 0) next.push(q.map((g, h) => g + (r[h] - g) * m / (m - w))); }); poly = next; }
      for (let k = 1; k + 1 < poly.length; k++) for (const [X, Y, Z] of [poly[0], poly[k], poly[k + 1]]) { position.push(X, Z + lift, -Y); uv.push((X * c + Y * s) / size, (Y * c - X * s) / size); color.push(...tone); }
    } });
}
export function strips(ground, shapes, size = 3, lift = .008) {      // the triangles: { position, uv, color }
  const position = [], uv = [], color = [];
  shapes.forEach((shape, id) => {
    if (shape.area) return inlay(shape, size, shape.lift ?? lift, { position, uv, color }); const { path, width, tone = [1, 1, 1], wear = 0, step = 1, top = Infinity } = shape, high = shape.lift ?? lift;
    const rows = points(path, step), n = Math.max(1, Math.ceil(width / Math.max(step, 1) - 1e-6)), at = rows.map(([x, y, s, ox, oy], i) => Array.from({ length: n + 1 }, (_, k) => { const t = (k / n - .5) * width, X = x + ox * t, Y = y + oy * t, z = ground(X, Y, top)?.z; return z === undefined ? null : [X, Y, z + high, s / size, t / size, 1 - wear * .75 * dice(id + .37 * k, i)]; }));      // worn paint is greyer, softly from corner to corner; never a piece missing, that looks like a loading fault
    for (let i = 0; i + 1 < rows.length; i++) for (let k = 0; k < n; k++) {
      const q = [at[i][k], at[i + 1][k], at[i + 1][k + 1], at[i][k + 1]]; if (q.includes(null) || [[0, 1], [1, 2], [2, 3], [3, 0], [0, 2], [1, 3]].some(([a, b]) => [.25, .5, .75].some(t => { const m = [0, 1, 2].map(c => q[a][c] * (1 - t) + q[b][c] * t); return !(Math.abs((ground(m[0], m[1], top)?.z ?? NaN) + high - m[2]) < CLIFF); }))) continue;
      for (const j of [0, 1, 2, 0, 2, 3]) { const [X, Y, Z, u, v, c] = q[j]; position.push(X, Z, -Y); uv.push(u, v); color.push(tone[0] * c, tone[1] * c, tone[2] * c); }
    }
  });
  return { position, uv, color };
}
export const strew = (ground, shapes, { then = null, lift } = {}) => g => {      // for kit.load's dress. then: g => lay(g, ...), wear for stone
  g.traverse(o => { if (!o.isMesh) return; o.material.vertexColors = true; const kind = o.material.name.split('_').at(-1), made = strips(ground, shapes, SIZE[kind], lift), geometry = new THREE.BufferGeometry();
    for (const [name, k] of [['position', 3], ['uv', 2], ['color', 3]]) geometry.setAttribute(name, new THREE.Float32BufferAttribute(made[name], k));
    geometry.computeVertexNormals(); o.geometry.dispose(); o.geometry = geometry; o.position.set(0, 0, 0); o.quaternion.identity(); o.scale.set(1, 1, 1); o.castShadow = false; o.receiveShadow = true; Object.assign(o.material, { polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4 }); });      // no flicker against the floor 8 mm below
  then?.(g); shade(g, { only: /_paint$/, skip: /^$/ });      // white lines were slate blue in the shade. The stones stay as the place wants them
};
export const castIron = { then: g => g.traverse(o => { if (o.material?.name === 'ground_rail') Object.assign(o.material, { roughness: .85, metalness: .2 }); }) };      // how of spread(): covers are dull cast iron; as polished as a rail they mirrored the sky and lay there like white paper
// every list of a place at once: const got = await Promise.all(spread(kit, ground, { pale: [...], paint: [...] })); scene.add(...got).   place.json then needs "files": ["ground/pale", "ground/paint"], or publish/build.py does not find them
// what a street's data file names (parts/kerb/alecrim.py): iron covers [x, y, radius] and crossings [kerb, kerb]. of, only: the floor they lie on
export const marks = ({ covers, zebra: over }, of, only) => ({ rail: covers.flatMap(([x, y, r]) => [{ area: round(x, y, r), of, only, lift: .012, tone: [.16, .17, .18] }, { area: round(x, y, r - .045), of, only, lift: .015, tone: [.36, .36, .36] }]), paint: over.flatMap(([a, b]) => zebra(a, b, { wide: 3, wear: .5, step: 1 })) });
export const spread = (kit, ground, lists, how) => Object.entries(lists).map(([model, shapes]) => kit.load(`ground/${model}.glb`, { dress: strew(ground, shapes, how) }));
