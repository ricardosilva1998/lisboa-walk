// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Plain stand-ins of the main structure, all from data/floor.json and plan positions: cheek walls of the big stair, lion blocks, copings along every drop, railing of Calçada da Estrela, rails and wire of tram 28, gates of the car park, fountain, José Estêvão.
// The kits' finished pieces replace them later (ORDERS.md). Photos: 244, 251, 265 (stair, lamps), 238 (statue).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { M, tint } from '../santa_catarina/things.js';
import { world } from './palace.js';

export const PALE = [.74, .70, .64];
const IRON = [.03, .045, .036], STEEL = [.10, .095, .09], GROOVE = [.012, .012, .012], WIRE = [.05, .05, .05], BRONZE = [.10, .12, .09], WATER = [.10, .16, .15];
export const LIONS = [.72, .66, .60];      // stone of the lions' blocks
export const TURN = Math.atan2(.7140, .7001);      // direction of the palace's front
const LAMPS = [[-20.4, -38.3], [20.6, -38.3], [-20.4, -19.4], [20.7, -19.4]], PAIR = [[-1195.3, 199.5], [-1178.9, 216.2]], ESTEVAO = [88.5, 62], POOL = [-1323.9, 178.9];
export const FOUNTAIN = [-1329.9, 172.5];
const plain = (g) => { g = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(k)) g.deleteAttribute(k); return g; }, join = (l) => mergeGeometries(l.map(plain));
const box = (w, h, d, x, y, z, rgb) => tint(new THREE.BoxGeometry(w, h, d).translate(x, y, z), rgb), tube = (r0, r1, h, y, n, rgb) => tint(new THREE.CylinderGeometry(r1, r0, h, n).translate(0, y + h / 2, 0), rgb);
// a bar from a to b [x, y, z], w wide, h high, its middle on the line
function beam(a, b, w, h, rgb) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), l = Math.hypot(d, b[2] - a[2]); return box(l, h, w, 0, 0, 0, rgb).applyMatrix4(new THREE.Matrix4().makeRotationZ(Math.atan2(b[2] - a[2], d))).applyMatrix4(M((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, Math.atan2(b[1] - a[1], b[0] - a[0]))); }

export function addThings({ data, material, ground }) {
  const near = Object.assign(new THREE.Group(), { name: 'sb things', visible: false }), far = Object.assign(new THREE.Group(), { name: 'sb things from afar' }), walls = [], posts = [], shapes = [], stone = [], iron = [], always = [];
  const paint = material({ name: 'sb_stone', vertexColors: true, roughness: .88 }), metal = material({ name: 'sb_iron', vertexColors: true, roughness: .55 }), Z = (x, y, or = 0) => ground(x, y)?.z ?? or;
  const add = (list, m, name, to = near) => { const g = join(list); shapes.push(g); const o = Object.assign(new THREE.Mesh(g, m), { name: 'sb ' + name, castShadow: true, receiveShadow: true }); to.add(o); return o; };
  const many = (g, m, at, name) => { const o = Object.assign(new THREE.InstancedMesh(g, m, at.length), { name: 'sb ' + name, castShadow: true, receiveShadow: true }); at.forEach((x, i) => o.setMatrixAt(i, x)); shapes.push(g); near.add(o); return o; };
  const solid = (x, y, r, z, h) => posts.push({ x, y, r, z0: z - .5, z1: z + h });
  const block = (x, y, turn, l, d, z0, z1) => { const c = Math.cos(turn), s = Math.sin(turn), q = [[-l / 2, -d / 2], [-l / 2, d / 2], [l / 2, d / 2], [l / 2, -d / 2]].map(([a, b]) => [x + a * c - b * s, y + a * s + b * c]); q.forEach((a, i) => { const b = q[(i + 1) % 4]; walls.push({ ax: a[0], ay: a[1], bx: b[0], by: b[1], z0, z1 }); }); };      // clockwise: the free side lies on the left

  // lions' blocks: 2 m along the front, 4 m deep, two low steps on top; seen from everywhere
  for (const [x, y] of PAIR) { const z = Math.min(Z(x + .71 * 2, y - .7 * 2, 10), 10.1); for (const [w, d, a, b] of [[2.3, 4.3, z - .5, 12.95], [2.15, 4.15, 12.95, 13.18], [2.0, 4.0, 13.18, 13.4]]) always.push(box(w, b - a, d, 0, (a + b) / 2, 0, LIONS).applyMatrix4(M(x, y, 0, TURN))); block(x, y, TURN, 2.3, 4.3, z - .5, 14.5); }
  // cheek walls: a sloping slab beside each upper flight, a level piece at its head (u of the flight's edge, v and z of foot and head)
  for (const s of [-1, 1]) for (const [u, v0, z0, v1, z1] of [[s < 0 ? -11.6 : 11.95, -37.9, 11.7, -33.9, 13.2], [s < 0 ? -13.6 : 13.95, -31.2, 13.4, -26.7, 15.2], [s < 0 ? -15.6 : 15.95, -24, 15.6, -19.3, 17.5]]) { const o = u + s * .4, a = [...world(o, v0), z0 + .15], b = [...world(o, v1), z1 + .15], c = [...world(o, v1 + 1.5), z1 + .15]; always.push(beam(a, b, .8, 1.1, PALE), beam(b, c, .82, 1.12, PALE)); walls.push({ ax: world(u, v0)[0], ay: world(u, v0)[1], bx: world(u, v1 + 1.5)[0], by: world(u, v1 + 1.5)[1], z0: 9, z1: 19 }, { bx: world(u, v0)[0], by: world(u, v0)[1], ax: world(u, v1 + 1.5)[0], ay: world(u, v1 + 1.5)[1], z0: 9, z1: 19 }); }
  add(always, paint, 'stair cheeks and blocks', far);

  // a low coping along every drop the walker is stopped at
  for (const [ax, ay, az, bx, by, bz] of data.edge) if (Math.hypot(bx - ax, by - ay) > .15) stone.push(beam([ax, ay, az + .22], [bx, by, bz + .22], .32, .5, PALE));
  // Calçada da Estrela: wall and spiked railing
  const spears = [], dense = (l, step, f) => { for (let i = 1; i < l.length; i++) { const [a, b] = [l[i - 1], l[i]], d = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(d / step)); for (let k = 0; k < n; k++) f(a.map((v, j) => v + (b[j] - v) * (k + .5) / n)); } };
  for (const l of data.railing) { for (let i = 1; i < l.length; i++) { const [a, b] = [l[i - 1], l[i]], up = (h) => [[a[0], a[1], a[2] + h], [b[0], b[1], b[2] + h]]; stone.push(beam(...up(.1), .42, 1.1, PALE)); for (const h of [.85, 2.0]) iron.push(beam(...up(h), .04, .05, IRON)); } dense(l, .17, ([x, y, z]) => spears.push(M(x, y, z + .62))); }
  many(join([tint(new THREE.CylinderGeometry(.013, .013, 1.6, 4, 1, true).translate(0, .8, 0), IRON), tint(new THREE.ConeGeometry(.03, .16, 4, 1, true).translate(0, 1.66, 0), IRON)]), metal, spears, 'railing');
  // tram 28: two rails 90 cm apart level with the road, one wire 5.8 m up
  for (const l of data.rails.map((q) => q.map(([x, y, z]) => [x, y, Z(x, y, z)]))) for (let i = 1; i < l.length; i++) { const [a, b] = [l[i - 1], l[i]], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n = [-(b[1] - a[1]) / d, (b[0] - a[0]) / d], move = (p, o, h) => [p[0] + n[0] * o, p[1] + n[1] * o, p[2] + h]; for (const o of [-.48, .48]) iron.push(beam([...move(a, o, 0).slice(0, 2), Z(...move(a, o, 0).slice(0, 2), a[2]) + .012], [...move(b, o, 0).slice(0, 2), Z(...move(b, o, 0).slice(0, 2), b[2]) + .012], .07, .05, STEEL), beam([...move(a, o * .86, 0).slice(0, 2), Z(...move(a, o * .86, 0).slice(0, 2), a[2]) + .006], [...move(b, o * .86, 0).slice(0, 2), Z(...move(b, o * .86, 0).slice(0, 2), b[2]) + .006], .06, .05, GROOVE)); if (i % 4 === 0 || i === l.length - 1) { const from = l[Math.max(0, i - (i % 4 || 4))]; iron.push(beam([...from.slice(0, 2), from[2] + 5.8], [b[0], b[1], b[2] + 5.8], .02, .02, WIRE)); } }
  // the car park's two ramps: closed gate at the top, dark door at the bottom
  for (const [a, b] of data.pits) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], n = [-u[1], u[0]], q = [b[0] - u[0] * .3, b[1] - u[1] * .3], z = Z(...q, 14), e = [-3.2, 3.2].map((o) => [q[0] + n[0] * o, q[1] + n[1] * o, z]); for (const h of [.2, 1.25]) iron.push(beam([...e[0].slice(0, 2), z + h], [...e[1].slice(0, 2), z + h], .05, .06, IRON)); for (let o = -3.2; o < 3.21; o += .2) iron.push(box(.025, 1.1, .025, 0, .72, 0, IRON).applyMatrix4(M(q[0] + n[0] * o, q[1] + n[1] * o, z)));
    walls.push({ ax: e[0][0], ay: e[0][1], bx: e[1][0], by: e[1][1], z0: z - 1, z1: z + 2 }, { ax: e[1][0], ay: e[1][1], bx: e[0][0], by: e[0][1], z0: z - 1, z1: z + 2 }); const f = [a[0] + u[0] * .15, a[1] + u[1] * .15], y = Z(...f, 11.5); iron.push(box(6.4, 2.7, .1, 0, 1.35, 0, [.05, .05, .05]).applyMatrix4(M(...f, y, Math.atan2(n[1], n[0])))); }
  // lamps (shapes: assets.py), statue, fountain and pool
  const lights = LAMPS.map((p) => world(...p)); for (const [x, y] of lights) solid(x, y, .5, Z(x, y, 10), 9);
  { const [x, y] = world(...ESTEVAO), z = Z(x, y, 15), at = M(x, y, z, TURN); for (const g of [box(2.1, 1.1, 2.1, 0, .05, 0, PALE), box(1.95, .15, 1.95, 0, .67, 0, PALE), box(1.55, 2, 1.55, 0, 1.7, 0, PALE), box(1.75, .1, 1.75, 0, 2.7, 0, PALE), box(1.95, .12, 1.95, 0, 2.8, 0, PALE)]) stone.push(g.applyMatrix4(at)); block(x, y, TURN, 2.1, 2.1, z - .5, z + 4); }      // photo 238; the bronze man stands on it (assets.py, SPEAKER)
  // photo 316: eight round basins about a thick drum; a stone figure sits on it (near.js)
  { const [x, y] = FOUNTAIN, z = Z(x, y, 18.4), at = M(x, y, z), lathe = (l, n) => tint(new THREE.LatheGeometry(l.map(([r, h]) => new THREE.Vector2(r, h)), n), PALE), list = [lathe([[.58, 0], [.58, .3], [.5, .36], [.5, 3.3], [.62, 3.4], [.62, 3.62], [.55, 3.7], [.55, 4.0], [0, 4.0]], 20)];
    for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, m = new THREE.Matrix4().makeTranslation(1.32 * Math.cos(a), 0, 1.32 * Math.sin(a)); list.push(lathe([[.6, -.2], [.63, .6], [.68, .68], [.66, .9], [.58, .94], [.5, .9], [.46, .5]], 14).applyMatrix4(m), tint(new THREE.CircleGeometry(.5, 12).rotateX(-Math.PI / 2).translate(0, .62, 0), WATER).applyMatrix4(m)); }
    for (const g of list) stone.push(g.applyMatrix4(at)); solid(x, y, 2, z, 2); }
  { const [x, y] = POOL, z = Z(x, y, 18.4), t = Math.atan2(178.9 - 172.5, 6); for (const g of [box(9, .4, 2.6, 0, .1, 0, PALE), box(8.5, .02, 2.1, 0, .31, 0, WATER)]) stone.push(g.applyMatrix4(M(x, y, z, t))); block(x, y, t, 9, 2.6, z - .5, z + 1); }
  add(stone, paint, 'copings and stone'); add(iron, metal, 'rails, wire, gates');
  return { near, far, walls, posts, lights, dispose() { for (const g of shapes) g.dispose(); near.traverse((o) => o.isInstancedMesh && o.dispose()); } };
}
