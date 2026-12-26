// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Everything on walls and pavements that is no house, car or shared model: wall lamps, cables, washing, dishes, posts, drains, the wall of the open plot. One mesh with vertex colours. Photos 01 to 05.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const DARK = [.014, .017, .017], GREEN = [.012, .045, .032], GREY = [.30, .31, .31], IRON = [.05, .055, .055], LENS = [.62, .60, .52], STONE = [.46, .42, .35], WHITE = [.68, .67, .63];
const LINEN = [[.72, .71, .68], [.16, .26, .42], [.52, .12, .10], [.70, .62, .40], [.30, .42, .36], [.66, .50, .50]];
const tint = (g, rgb) => { g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, c = new Float32Array(3 * n); for (let i = 0; i < n; i++) c.set(rgb, 3 * i); g.deleteAttribute('uv'); return g.setAttribute('color', new THREE.BufferAttribute(c, 3)); };
const box = (w, h, d, x, y, z, rgb) => tint(new THREE.BoxGeometry(w, h, d).translate(x, y, z), rgb);
const tube = (r0, r1, h, y, n, rgb) => tint(new THREE.CylinderGeometry(r1, r0, h, n).translate(0, y + h / 2, 0), rgb);
// at plan x, y, height z, the local z axis looks towards (fx, fy)
const stand = (x, y, z, fx, fy) => new THREE.Matrix4().makeBasis(new THREE.Vector3(-fy, 0, -fx), new THREE.Vector3(0, 1, 0), new THREE.Vector3(fx, 0, -fy)).setPosition(x, z, -y);
const V = (p) => new THREE.Vector3(p[0], p[2], -p[1]);
function rod(p, q, r, rgb, n = 4) { const a = V(p), d = V(q).sub(a), l = d.length(); return tint(new THREE.CylinderGeometry(r, r, l, n, 1, true).translate(0, l / 2, 0).applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.divideScalar(l))).translate(a.x, a.y, a.z), rgb); }
function wire(p, q, sag, r = .011, n = 8) { const at = (t) => p.map((v, i) => v + (q[i] - v) * t - (i === 2 ? 4 * sag * t * (1 - t) : 0)); return Array.from({ length: n }, (_, i) => rod(at(i / n), at((i + 1) / n), r, DARK, 3)); }

// photo 04: an iron arm with a scroll, the grey oval head hangs over the road
function lampShape() {
  const arm = (z) => .42 * Math.sin(Math.min(1, z / 1.5) * Math.PI / 2), pts = [0, .3, .7, 1.1, 1.5, 1.75].map((z) => [0, -z, arm(z)]), g = pts.slice(1).map((p, i) => rod(pts[i], p, .022, IRON, 5));
  for (let i = 0; i < 9; i++) { const t = (k) => [0, -(.16 + .13 * (1 - k / 16) * Math.cos(k * .8)), -.12 + .13 * (1 - k / 16) * Math.sin(k * .8)]; g.push(rod(t(i), t(i + 1), .011, IRON, 3)); }
  const head = new THREE.SphereGeometry(1, 10, 6).scale(.15, .085, .36).rotateX(.12).translate(0, .43, 2.0), lens = new THREE.SphereGeometry(1, 10, 4, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2).scale(.12, .09, .24).rotateX(.12).translate(0, .395, 2.08);
  return mergeGeometries([...g, box(.1, .5, .03, 0, .02, .015, IRON), tint(head, GREY), tint(lens, LENS)]);
}
const postShape = () => mergeGeometries([tube(.05, .042, .84, -.04, 8, GREEN), tube(.062, .062, .05, .72, 8, GREEN), tint(new THREE.SphereGeometry(.062, 8, 6).translate(0, .86, 0), GREEN)]);
const cabinetShape = () => mergeGeometries([box(.86, .16, .36, 0, .02, 0, STONE), box(.8, 1.15, .3, 0, .66, 0, [.36, .38, .37]), box(.86, .05, .36, 0, 1.25, 0, [.42, .44, .43]), box(.012, 1.05, .01, 0, .66, .152, DARK)]);
const dishShape = () => mergeGeometries([rod([0, 0, 0], [0, -.3, .05], .018, GREY), tint(new THREE.SphereGeometry(.5, 12, 3, 0, Math.PI * 2, 0, .62).scale(1, .55, 1).rotateX(-1.15).translate(0, .12, .1), WHITE), rod([0, -.33, -.05], [0, -.66, .1], .01, GREY)]);

export function street({ houses, ground, plot }) {
  const parts = [], posts = [], walls = [], H = Object.fromEntries(houses.map((h) => [h.id.slice(3), h]));
  // on(front, metres from its left end, height over its base, metres before the wall)
  const on = (id, s, h = 0, o = 0) => { const { a, b, base } = H[id], L = Math.hypot(b[0] - a[0], b[1] - a[1]), t = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n = [t[1], -t[0]]; return { x: a[0] + t[0] * s + n[0] * o, y: a[1] + t[1] * s + n[1] * o, z: base + h, n, t, L }; };
  const put = (shape, { x, y, z, n }) => parts.push(shape.clone().applyMatrix4(stand(x, y, z, ...n)));
  const foot = (x, y) => { const g = ground(x, y); if (!g) throw new Error(`street.js: no floor at ${x}, ${y}`); return g.z; }, P = ({ x, y, z }) => [x, y, z];
  const lamp = lampShape(), post = postShape(), dish = dishShape();
  for (const [id, s, h] of [['w47', 5.2, 6.3], ['w61', 2.15, 6.6], ['p1a', 2.75, 6.7], ['e80', 2.55, 6.6], ['w93', 5.05, 6.8], ['e86', 7.45, 6.4], ['e68', 1.8, 6.5], ['t1b', 10.8, 6.6], ['p2b', 5.3, 7.2], ['t2b', 5.95, 6.9]]) put(lamp, on(id, s, h, .02));
  // cables under the first floor of every house, and over the street
  for (const h of houses) { if (/t2[st]$/.test(h.id)) continue; const id = h.id.slice(3), L = on(id, 0).L, z = h.band - .12; parts.push(...wire(P(on(id, .02, z, .16)), P(on(id, L / 2, z + .05, .16)), .05, .012, 5), ...wire(P(on(id, L / 2, z + .05, .16)), P(on(id, L - .02, z, .16)), .06, .012, 5)); if (h.id.length % 2) parts.push(...wire(P(on(id, .02, z - .12, .14)), P(on(id, L - .02, z - .1, .14)), .09, .009, 7)); }
  for (const [a, s, b, u, h, sag] of [['w53', 6, 'e34', 9.4, 9.2, .35], ['w67', 3.4, 'e34', .4, 7.4, .3], ['w93', 2.6, 'e68', 3.5, 8.4, .4], ['w99', 5, 'e86', 5, 7.9, .45], ['p2b', 7.9, 'p1b', 2.4, 8.4, .4], ['p2a', 6.1, 'e64', 2.1, 9.1, .4]]) { const p = P(on(a, s, h)), q = P(on(b, u, h + .3)); parts.push(...wire(p, q, sag, .012, 10), ...wire([p[0], p[1], p[2] + .22], [q[0], q[1], q[2] + .1], sag * .8, .009, 10)); }
  // washing: a line on two short irons before a window, clothes hang from it
  let k = 0; for (const [id, s, w, h] of [['w67', 1.2, 2., 9.05], ['e68', 3.7, 1.7, 6.55], ['w73', 2.6, 1.9, 6.1], ['e74', 1.2, 1.9, 6.1], ['w61', .5, 1.5, 9.5], ['e86', 9.2, 2., 5.75], ['p2a', 6.6, 2.2, 6.9]]) {
    for (const e of [0, w]) parts.push(rod(P(on(id, s + e, h)), P(on(id, s + e, h + .04, .42)), .012, IRON)); parts.push(...wire(P(on(id, s, h + .03, .4)), P(on(id, s + w, h + .03, .4)), .03, .005, 4));
    for (let u = .12; u < w - .35; k++) { const c = LINEN[(k * 5 + 1) % 6], b = .3 + .13 * (k * 7 % 3), d = .5 + .16 * (k * 5 % 3), g = new THREE.PlaneGeometry(b, d, 4, 1).translate(u + b / 2, h - d / 2, .4), v = g.attributes.position; for (let i = 0; i < v.count; i++) v.setZ(i, .4 + .035 * Math.sin(v.getX(i) * 17 + k) * (v.getY(i) < h - .1 ? 1 : .2)); g.computeVertexNormals(); const at = on(id, s, 0), back = g.clone(); back.index.array.reverse(); back.computeVertexNormals(); for (const f of [g, back]) parts.push(tint(f, c).applyMatrix4(stand(at.x, at.y, at.z, ...at.n)).clone()); u += b + .06; }
  }
  for (const [id, s, h] of [['w53', 12.4, 11.4], ['e34', 12.6, 12.2], ['w93', 7.6, 12.3], ['e80', 6.3, 8.6]]) put(dish, on(id, s, h, .05));
  // railing before the set-back top floor of 2-2B (photo 01)
  for (const id of ['t2a', 't2b']) { const L = on(id, 0).L, z = H[id].top - H[id].base + .12, at = (s, h) => P(on(id, s, z + h, -.3)); for (const h of [.08, 1]) parts.push(rod(at(.3, h), at(L - .3, h), .02, DARK)); for (let s = .3; s < L - .25; s += .13) parts.push(rod(at(s, 0), at(s, 1), .009, DARK, 3)); }
  // posts along two kerbs of the crossing (photos 03, 04), a third of a metre inside
  const line = ([ax, ay], [bx, by], step) => { const l = Math.hypot(bx - ax, by - ay), n = Math.floor(l / step); for (let i = 0; i <= n; i++) { const x = ax + (bx - ax) * i / n, y = ay + (by - ay) * i / n, z = foot(x, y); parts.push(post.clone().applyMatrix4(stand(x, y, z, 0, -1))); posts.push({ x, y, r: .06, z0: z - .5, z1: z + .95 }); } };
  line([-110.6, 649.93], [-102.75, 654.55], 1.5); line([-122.2, 646.5], [-127.9, 644.5], 1.5);
  const cab = on('t2b', 4.35, 0, .24); cab.z = foot(cab.x, cab.y); put(cabinetShape(), cab); posts.push({ x: cab.x, y: cab.y, r: .4, z0: cab.z - .5, z1: cab.z + 1.3 });
  // flat on the ground: drains beside the kerb, round and square covers
  const flat = (x, y, ring, rgb, lift = .008) => { const q = ring.map(([u, v]) => [x + u, y + v, foot(x + u, y + v) + lift]), pos = []; for (let i = 1; i + 1 < q.length; i++) for (const p of [q[0], q[i], q[i + 1]]) pos.push(p[0], p[2], -p[1]); const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); parts.push(tint(g, rgb)); };
  const oblong = (w, h, a) => [[-w, -h], [w, -h], [w, h], [-w, h]].map(([u, v]) => [(u * Math.cos(a) - v * Math.sin(a)) / 2, (u * Math.sin(a) + v * Math.cos(a)) / 2]), circle = (r) => Array.from({ length: 14 }, (_, i) => [r * Math.cos(i * Math.PI / 7), r * Math.sin(i * Math.PI / 7)]);
  for (const [x, y] of [[-119.05, 668.6], [-122.8, 681.7], [-109.6, 634.9], [-106.45, 625.4], [-102.35, 616.6]]) { const a = x < -115 ? -1.29 : -1.2; flat(x - .1, y, oblong(.62, .34, a), [.10, .10, .095]); for (let i = -3; i < 4; i++) flat(x - .1 + Math.cos(a) * i * .078, y + Math.sin(a) * i * .078, oblong(.03, .26, a), [.008, .008, .008], .013); }
  for (const [x, y, r] of [[-122.4, 673.5, .32], [-117.0, 652.6, .32], [-112.5, 641.3, .32], [-108.0, 626.8, .3], [-102.2, 613.6, .32], [-107.4, 656.0, .3], [-124.9, 648.5, .32]]) { flat(x, y, circle(r + .05), [.17, .165, .155]); flat(x, y, circle(r), [.055, .055, .055], .013); }
  // the open plot: coping and steel gate; its plaster wall is a side wall (near.js)
  const [a, b] = plot, L = Math.hypot(b[0] - a[0], b[1] - a[1]), t = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n = [-t[1], t[0]], frame = (s, z) => stand(a[0] + t[0] * s, a[1] + t[1] * s, z, ...n), top = plot[2], g0 = foot(a[0] + n[0] * .3, a[1] + n[1] * .3), g1 = foot(b[0] + n[0] * .3, b[1] + n[1] * .3), gate = foot(a[0] + t[0] * 7.6 + n[0] * .3, a[1] + t[1] * 7.6 + n[1] * .3);
  parts.push(box(L, .1, .42, 0, 0, -.12, STONE).applyMatrix4(frame(L / 2, top + .05)));
  parts.push(box(3.3, 2.75, .05, 0, 1.3, .06, GREY).applyMatrix4(frame(7.6, gate)), box(3.1, 2.5, .03, 0, 1.3, .09, [.05, .10, .09]).applyMatrix4(frame(7.6, gate))); for (let i = -7; i < 8; i++) parts.push(box(i ? .035 : .07, 2.5, .03, i * .2, 1.3, .11, i ? [.035, .075, .068] : DARK).applyMatrix4(frame(7.6, gate)));
  walls.push({ ax: a[0], ay: a[1], bx: b[0], by: b[1], z0: Math.min(g0, g1) - .5, z1: top });
  const geometry = mergeGeometries(parts.map((g) => { g = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(k)) g.deleteAttribute(k); return g; }));
  return { geometry, posts, walls };
}
