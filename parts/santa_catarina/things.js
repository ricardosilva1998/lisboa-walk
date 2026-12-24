// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Small things of the Miradouro de Santa Catarina, all made in the page from data/floor.json and plan positions: terrace bars, railings, handrails, stone blocks, kiosk with tables, lamps, bollards, museum fence with gates, plants.
// Photos: 06 07 08 11 (terrace), 09 14 24 (kiosk, upper square, terrace fence), 16 18 20 42 (museum, bend), 23 53 (stairs).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const IRON = [.022, .025, .026], GREEN = [.014, .045, .030], STONE = [.62, .59, .52], PALE = [.70, .68, .62], GLASS = [.42, .42, .38], DOME = [.075, .032, .022], WARM = [.50, .33, .15];
const KIOSK = [-811.56, -233.19, 36.7], BENCH = [[-843.6, -207.4], [-841.4, -213.2], [-839.0, -220.2], [-837.0, -225.2], [-833.8, -229.5], [-831.0, -233.7], [-827.6, -237.2]], STAIR = [[-819.56, -235.46], [-825.56, -241.7]];
const LAMPS = [[-842.2, -207.8], [-838.4, -218.2], [-834.6, -227.2], [-828.9, -235.2], [-818.6, -239.2], [-806.3, -230.2]], LANTERNS = [[-807.6, -205.8], [-795.4, -208.9], [-781.6, -207.6], [-812.4, -181.5], [-769.6, -190.3], [-752.6, -177.6], [-738.8, -168.6], [-722.6, -157.4]];
const SEATS = [[-806.4, -212.6, 4.6], [-800.6, -215.9, 4.6], [-803.6, -218.6, 3.6], [-796.6, -222.4, 4.2]]; // white blocks of the upper square, parallel to its railing (photo 14)

export const M = (x, y, z, turn = 0, s = 1) => new THREE.Matrix4().makeRotationY(turn).scale(new THREE.Vector3(s, s, s)).setPosition(x, z, -y);
export const tint = (g, rgb) => { g = g.index ? g.toNonIndexed() : g; g.deleteAttribute('uv'); const n = g.attributes.position.count, c = new Float32Array(3 * n); for (let i = 0; i < n; i++) c.set(rgb, 3 * i); return g.setAttribute('color', new THREE.BufferAttribute(c, 3)); };
const box = (w, h, d, x, y, z, rgb) => tint(new THREE.BoxGeometry(w, h, d).translate(x, y, z), rgb);
const tube = (r0, r1, h, y, n, rgb, open = true) => tint(new THREE.CylinderGeometry(r1, r0, h, n, 1, open).translate(0, y + h / 2, 0), rgb);
const lathe = (pts, n, rgb) => { const g = new THREE.LatheGeometry(pts.map((p) => new THREE.Vector2(...p)), n).toNonIndexed(); g.computeVertexNormals(); return tint(g, rgb); };
// a bar from a to b [x, y, z], w wide and h high
function beam(a, b, w, h, rgb) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), l = Math.hypot(d, b[2] - a[2]); return box(l, h, w, 0, 0, 0, rgb).applyMatrix4(new THREE.Matrix4().makeRotationZ(Math.atan2(b[2] - a[2], d))).applyMatrix4(M((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, Math.atan2(b[1] - a[1], b[0] - a[0]))); }
const lift = ([x, y, z], h) => [x, y, z + h];
// every `step` metres along pieces [ax, ay, az, bx, by, bz]
function spread(lines, step) { const out = []; for (const [ax, ay, az, bx, by, bz] of lines) { const l = Math.hypot(bx - ax, by - ay), n = Math.max(1, Math.round(l / step)), turn = Math.atan2(by - ay, bx - ax); for (let i = 0; i < n && l > .03; i++) { const t = (i + .5) / n; out.push([ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t, turn]); } } return out; }

function kiosk(goods) { // goods: what stands on its shelves, only seen from near
  const wares = []; // six-sided, dark green: body with lit shelves, wide eaves, clerestory, second roof, onion dome (photos 09, 24)
  const p = [tube(2.35, 2.35, .9, 0, 6, GREEN), tube(2.28, 2.28, 1.3, .9, 6, [.05, .055, .045]), tube(2.4, 2.4, .28, 2.2, 6, GREEN), tube(3.45, 2.1, .62, 2.42, 6, GREEN), tube(3.45, 3.45, .2, 2.24, 6, GREEN), tube(1.95, 1.95, .3, 3.0, 6, [.10, .13, .10]), lathe([[2.45, 3.24], [1.7, 3.42], [1.1, 3.68], [.72, 4.0]], 6, GREEN), lathe([[.72, 4.0], [.78, 4.2], [.70, 4.5], [.45, 4.8], [.14, 5.0], [.03, 5.1]], 8, DOME), tube(.03, .008, .55, 5.05, 4, IRON)];
  for (let i = 0; i < 6; i++) { const t = i * Math.PI / 3, put = (g) => p.push(g.applyMatrix4(new THREE.Matrix4().makeRotationY(t + Math.PI / 6)));
    p.push(box(.16, 2.3, .16, 0, 1.15, 2.33, GREEN).applyMatrix4(new THREE.Matrix4().makeRotationY(t))); if (i % 3 !== 2) { put(box(1.9, .06, .42, 0, .98, 2.2, GREEN)); for (const y of [1.25, 1.55, 1.85]) for (let k = -6; k <= 6; k++) if ((k * 7 + i + y * 20 | 0) % 5) wares.push(box(.09, .17, .04, k * .14, y, 1.99, [WARM, [.10, .20, .08], [.45, .10, .05], PALE][(k + 9 + i * 2) % 4]).applyMatrix4(new THREE.Matrix4().makeRotationY(t + Math.PI / 6))); }
    for (const x of [-.66, 0, .66]) put(box(.05, 1.3, .05, x, 1.55, 2.02, GREEN)); }
  return mergeGeometries(goods ? wares : p);
}
const lampShape = () => mergeGeometries([tube(.13, .11, 5.7, -.05, 10, [.04, .043, .045]), tube(.11, .11, 1.25, 5.65, 10, GLASS), tube(.14, .14, .14, 6.9, 10, [.04, .043, .045], false), tube(.14, .14, .1, 6.2, 10, [.04, .043, .045])]);
const lanternShape = () => mergeGeometries([tube(.16, .1, .5, -.04, 8, IRON), tube(.065, .04, 2.9, .44, 6, IRON), tube(.05, .13, .14, 3.3, 4, IRON), tube(.12, .21, .44, 3.44, 4, GLASS, false), tube(.27, .04, .22, 3.88, 4, IRON, false), tube(.03, 0, .16, 4.08, 4, IRON)]);
const postShape = () => mergeGeometries([tube(.05, .045, .95, -.04, 6, IRON), tint(new THREE.CircleGeometry(.045, 6).rotateX(-Math.PI / 2).translate(0, .91, 0), IRON)]);
function figureLamp() { // draped figure on a stone pedestal, holding up a lantern (photo 20), from a few metres on
  return mergeGeometries([box(.78, .56, .78, 0, -.12, 0, STONE), box(.62, .85, .62, 0, .55, 0, STONE), box(.74, .12, .74, 0, 1.03, 0, STONE), lathe([[.24, 1.09], [.26, 1.2], [.17, 1.5], [.15, 1.85], [.19, 2.1], [.17, 2.32], [.07, 2.42]], 9, GREEN), tint(new THREE.SphereGeometry(.105, 8, 6).translate(0, 2.52, 0), GREEN), beam([.12, 0, 2.3], [.27, 0, 2.62], .07, .07, GREEN), beam([.27, 0, 2.62], [.03, 0, 2.8], .06, .06, GREEN), tube(.06, .05, .35, 2.6, 6, GREEN),
    tube(.05, .13, .12, 2.92, 6, GREEN), tube(.11, .2, .42, 3.04, 6, GLASS, false), tube(.25, .05, .2, 3.46, 6, GREEN, false), tube(.04, 0, .2, 3.64, 4, GREEN)]);
}
function gate() { // two ironwork piers, closed leaves, a crest of scrolls over them (photo 16); 2.7 wide, x along the fence
  const p = [], ring = (r, x, y, w = .028) => p.push(tint(new THREE.TorusGeometry(r, w, 4, 10).translate(x, y, 0), GREEN));
  for (const s of [-1, 1]) { for (const x of [.98, 1.34]) p.push(box(.07, 2.75, .07, s * x, 1.37, 0, GREEN)); for (let y = .35; y < 2.7; y += .36) { ring(.13, s * 1.16, y); p.push(box(.36, .03, .05, s * 1.16, y + .18, 0, GREEN)); } p.push(box(.5, .1, .2, s * 1.16, 2.78, 0, GREEN), tube(.09, 0, .4, 2.83, 6, GREEN).translate(s * 1.16, 0, 0), box(.92, .62, .03, s * .47, .36, 0, GREEN)); for (const y of [.06, .7, 1.3, 2.1]) p.push(box(.94, .045, .045, s * .47, y, 0, GREEN)); for (let x = .06; x < .95; x += .125) p.push(box(.022, 2.05, .022, s * x, 1.08, 0, GREEN)); }
  p.push(box(2.0, .07, .09, 0, 2.42, 0, GREEN), box(2.0, .05, .07, 0, 2.74, 0, GREEN)); for (let x = -.84; x < .9; x += .28) ring(.12, x, 2.58, .022); for (const [x, y, r] of [[-.72, 2.88, .11], [-.45, 2.96, .16], [-.16, 3.06, .15], [.16, 3.06, .15], [.45, 2.96, .16], [.72, 2.88, .11], [0, 3.3, .13]]) ring(r, x, y); p.push(tube(.05, 0, .35, 3.4, 5, GREEN)); return mergeGeometries(p);
}

export function addThings({ data, material, ground, spot }) {
  const snap = ([x, y]) => data.posts.reduce((a, b) => (Math.hypot(a[0] - x, a[1] - y) < Math.hypot(b[0] - x, b[1] - y) ? a : b)), LIGHTS = [...new Set(LANTERNS.map(snap))], BOLLARDS = data.posts.filter((p) => !LIGHTS.includes(p)) /* a lantern takes the place of the nearest bollard */, near = Object.assign(new THREE.Group(), { name: 'sc things' }), far = Object.assign(new THREE.Group(), { name: 'sc things from afar' }), shapes = [], walls = [], posts = [], Z = (x, y) => ground(x, y)?.z ?? 0;
  const paint = material({ name: 'sc_things', vertexColors: true, roughness: .62 }), flat = material({ name: 'sc_stone', vertexColors: true, roughness: .9 });
  const one = (to, list, m, name) => { const g = mergeGeometries(list.map((g) => (g.index ? g.toNonIndexed() : g))), o = Object.assign(new THREE.Mesh(g, m), { name: 'sc ' + name, castShadow: true, receiveShadow: true }); shapes.push(g); to.add(o); return o; };
  const many = (g, m, at, name, to = near) => { const o = Object.assign(new THREE.InstancedMesh(g, m, at.length), { name: 'sc ' + name, castShadow: true, receiveShadow: true }); at.forEach((x, i) => o.setMatrixAt(i, x)); shapes.push(g); to.add(o); return o; };
  const solid = (x, y, r, z, h) => posts.push({ x, y, r, z0: z - .5, z1: z + h });
  // a block standing on the ground, l long, d deep, turned; its four sides stop the walker
  const slab = (x, y, l, d, h, turn, z = Z(x, y), rgb = PALE) => { const c = Math.cos(turn), s = Math.sin(turn), q = [[-l / 2, -d / 2], [l / 2, -d / 2], [l / 2, d / 2], [-l / 2, d / 2]].map(([a, b]) => [x + a * c - b * s, y + a * s + b * c]); q.forEach((a, i) => { const b = q[(i + 1) % 4]; walls.push({ ax: b[0], ay: b[1], bx: a[0], by: a[1], z0: z - .3, z1: z + h }); }); return box(l, h + .3, d, 0, h / 2 - .15, 0, rgb).applyMatrix4(M(x, y, z, turn)); };

  // terrace: flat dark bars close together, leaning out a little, with a round top; their rail; knee-high rope fence along the planting
  const bars = spread(data.bars, .115); many(mergeGeometries([box(.045, 1.16, .012, 0, .56, 0, IRON), box(.045, .05, .012, 0, 1.15, -.03, IRON)]), paint, bars.map(([x, y, z, t], i) => new THREE.Matrix4().makeRotationX(.05 + .02 * Math.sin(i * .9)).scale(new THREE.Vector3(1, .97 + .06 * Math.abs(Math.sin(i * 1.7)), 1)).premultiply(M(x, y, z, t))), 'terrace bars');
  one(near, data.bars.map(([a, b, c, d, e, f]) => beam([a, b, c + .16], [d, e, f + .16], .03, .05, IRON)), paint, 'terrace rail');
  const stakes = spread(data.rope, 1.6); many(tube(.035, .03, .62, -.05, 5, [.17, .12, .075]), paint, stakes.map(([x, y, z, t]) => M(x, y, z, t)), 'rope stakes');
  one(near, data.rope.flatMap(([a, b, c, d, e, f]) => [.5, .3].map((h) => beam([a, b, c + h], [d, e, f + h], .018, .018, [.30, .25, .17]))), paint, 'rope');
  // plain railings over walls, handrails in the middle of the stairs
  const rail = []; for (const [a, b, c, d, e, f] of data.fence) for (const [h, t] of [[1.05, .05], [.12, .03]]) rail.push(beam([a, b, c + h], [d, e, f + h], t, t, IRON)); many(new THREE.CylinderGeometry(.01, .01, .94, 4, 1, true).translate(0, .58, 0), Object.assign(material({ name: 'sc_iron', color: new THREE.Color(...IRON), roughness: .6 })), spread(data.fence, .125).map(([x, y, z]) => M(x, y, z)), 'railing uprights');
  for (const line of data.rails) for (let i = 0; i < line.length; i++) { const on = (a) => a && [a[0], a[1], Z(a[0], a[1]) || a[2]], p = on(line[i]), q = on(line[i + 1]); if (q) { const l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, n = [-(q[1] - p[1]) / l * .16, (q[0] - p[0]) / l * .16]; for (const s of [-1, 1]) rail.push(beam([p[0] + n[0] * s, p[1] + n[1] * s, p[2] + .92], [q[0] + n[0] * s, q[1] + n[1] * s, q[2] + .92], .045, .045, IRON)); } rail.push(box(.04, .95, .04, 0, .45, 0, IRON).applyMatrix4(M(...p)), box(.36, .03, .03, 0, .9, 0, IRON).applyMatrix4(M(...p, q ? Math.atan2(q[1] - p[1], q[0] - p[0]) + Math.PI / 2 : 0))); solid(p[0], p[1], .16, p[2], 1); }
  one(near, rail, paint, 'railings');

  // stone blocks in two steps along the foot of the bank (photos 07, 08), and on the upper square (photo 14)
  const stone = [], along = []; let gone = 0; for (let i = 1; i < BENCH.length; i++) { const [a, b] = [BENCH[i - 1], BENCH[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); for (; gone < l; gone += 2.5) along.push([a[0] + (b[0] - a[0]) * gone / l, a[1] + (b[1] - a[1]) * gone / l, Math.atan2(b[1] - a[1], b[0] - a[0])]); gone -= l; }
  const clear = (x, y) => { const [[ax, ay], [bx, by]] = STAIR, l = Math.hypot(bx - ax, by - ay), t = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l; return Math.abs((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / l > 3.1 || t > l + 3; };
  along.forEach(([x, y, t], i) => { const n = [Math.sin(t), -Math.cos(t)], shift = .3 * Math.sin(i * 2.3), back = [x + n[0] * (.75 + shift * .5), y + n[1] * (.75 + shift * .5)], front = [x + n[0] * (2.0 + shift), y + n[1] * (2.0 + shift)], tone = PALE.map((v) => v * (.93 + .1 * Math.abs(Math.sin(i * 5.1)))); if (i % 4 !== 3 && clear(...back)) stone.push(slab(...back, 2.42, 1.15, .86, t, undefined, tone)); if (i % 3 !== 1 && clear(...front)) stone.push(slab(...front, 2.42, 1.3, .43, t, undefined, tone)); });
  for (const [x, y, l] of SEATS) stone.push(slab(x, y, l, .95, .46, Math.atan2(-231.3 + 218.1, 23.8)));
  for (const s of [-1, 1]) { const [ax, ay] = [-809.96, -225.46], u = [-.69, -.72], [x, y] = [ax - u[1] * s * 1.85 + u[0] * .2, ay + u[0] * s * 1.85 + u[1] * .2]; stone.push(slab(x, y, .5, .5, 1.75, Math.atan2(u[1], u[0]), Math.max(Z(x, y), 36.7), STONE)); } // piers of the terrace gate, which stands open (photo 24)
  one(near, stone, flat, 'blocks');

  // kiosk, its tables, lamp columns, lanterns, bollards
  const [kx, ky, kz] = KIOSK, stand = M(kx, ky, kz, .30); one(far, [kiosk(false).applyMatrix4(stand)], paint, 'kiosk'); one(near, [kiosk(true).applyMatrix4(stand)], paint, 'kiosk goods'); for (let i = 0; i < 6; i++) solid(kx + 1.3 * Math.cos(i * Math.PI / 3), ky + 1.3 * Math.sin(i * Math.PI / 3), 1.15, kz, 3);
  for (const [i, [x, y]] of [[-816.6, -235.0], [-817.9, -237.0], [-814.8, -238.0], [-812.6, -239.4], [-815.9, -240.1], [-806.6, -235.6]].entries()) { const z = Z(x, y), t = i * 1.3; if (Math.abs(z - kz) > .25 || Math.hypot(x - kx, y - ky) < 3.2) continue; spot('table', x, y, z, t); solid(x, y, .4, z, .8); for (const s of [0, Math.PI]) { const cx = x + .72 * Math.cos(t + s), cy = y + .72 * Math.sin(t + s); spot('chair', cx, cy, z, t + s); solid(cx, cy, .24, z, .9); } if (i % 3 === 0) { spot('parasol', x + .5, y + .5, z, 0, { tint: [.86, .80, .68] }); solid(x + .5, y + .5, .12, z, 2.4); } }
  for (const [shape, list, r, h, name] of [[lampShape(), LAMPS, .16, 7, 'lamp columns'], [lanternShape(), LIGHTS, .16, 4, 'lanterns'], [postShape(), BOLLARDS, .06, .95, 'bollards']]) { many(shape, paint, list.map(([x, y]) => M(x, y, Z(x, y), 0)), name); for (const [x, y] of list) solid(x, y, r, Z(x, y), h); }

  // stone edge and earth round the trunks on the pavement
  const pits = data.trees.slice(5, 11).flatMap(([x, y], i) => { const r = i === 1 || i === 3 ? .85 : .5, c = Math.cos(-.47) * r, d = Math.sin(-.47) * r /* along the street; two trunks are the wide kind */, q = [[-c + d, -d - c], [c + d, d - c], [c - d, d + c], [-c - d, -d + c]].map(([a, b]) => [x + a, y + b, Z(x + a, y + b)]); if (q.some((p) => !p[2])) return []; const mid = (i, j) => q[i].map((v, k) => (v + q[j][k]) / 2); return [...q.map((p, i) => beam(p, q[(i + 1) % 4], .12, .07, STONE)), beam(mid(0, 3), mid(1, 2), 2 * r, .03, [.09, .07, .05])]; }); one(near, pits, flat, 'tree pits');

  // museum: spear fence on the low wall, two gates, a figure lamp beside each
  const fence = [...spread(data.iron, .145)]; many(mergeGeometries([box(.024, 1.75, .024, 0, .87, 0, GREEN), tube(.035, 0, .16, 1.72, 4, GREEN)]), paint, fence.map(([x, y, z, t]) => M(x, y, z, t)), 'museum fence'); one(near, data.iron.flatMap(([a, b, c, d, e, f]) => [.12, 1.05, 1.5].map((h) => beam([a, b, c + h], [d, e, f + h], .035, .045, GREEN))), paint, 'museum fence rails');
  const gates = data.gates.map(([x, y, z]) => { const [a, b] = [...data.iron].map((q) => [q, Math.hypot((q[0] + q[3]) / 2 - x, (q[1] + q[4]) / 2 - y)]).sort((p, q) => p[1] - q[1]).map(([q]) => q), t = Math.atan2(a[4] - a[1], a[3] - a[0]), n = [Math.sin(t), -Math.cos(t)], s = Math.hypot(x + n[0] + 789, y + n[1] + 182) > Math.hypot(x - n[0] + 789, y - n[1] + 182) ? 1 : -1; return { x, y, z, t, out: [n[0] * s, n[1] * s] }; });
  one(near, gates.map((g) => box(2.9, .4, .34, 0, -.17, 0, STONE).applyMatrix4(M(g.x, g.y, g.z, g.t))), flat, 'museum gate sills');
  one(near, gates.map((g) => gate().applyMatrix4(M(g.x, g.y, g.z, g.t))), paint, 'museum gates');
  const lamps = gates.map((g, i) => { const s = i ? 1.95 : -1.95, x = g.x + Math.cos(g.t) * s + g.out[0] * .55, y = g.y + Math.sin(g.t) * s + g.out[1] * .55; solid(x, y, .42, Z(x, y), 3.5); return figureLamp().applyMatrix4(M(x, y, Z(x, y), g.t)); }); one(near, lamps, flat, 'figure lamps');

  near.visible = false;
  return { near, far, walls, posts, dispose() { for (const g of shapes) g.dispose(); near.traverse((o) => o.isInstancedMesh && o.dispose()); } };
}
