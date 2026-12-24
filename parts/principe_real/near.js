// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Praça do Príncipe Real as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in"), after the model of parts/sao_roque/near.js.
// Ground, plain houses and small things are made in the page from data/: floor.json (ground.py), houses.json and bodies.json (houses.py). Trees are those of the castle and Cais do Sodré.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { addRows } from '../chiado/rows.js';
import { bodies } from '../sao_domingos/near.js';
import { mesh } from '../sao_roque/near.js';
import { box, railing } from '../sao_roque/things.js';
import { street } from './street.js';

// ---------- made by hand in Blender: glb/<name>.glb. A file that is not there yet is skipped and its plain stand-in stays.
// at: where the file's own zero point stands (x, y; its height comes from floor.json), null: the file is in project metres already
const HAND = {
  near: { palace: null, cedar: [-661.6, 499.1], fig: [-690.7, 549.1], things: null },
  far: { palace_far: null, cedar_far: [-661.6, 499.1], fig_far: [-690.7, 549.1] }, // with the light version
};
const KIND = { asphalt: 'asphalt', sett: 'sett', calcada: 'calcada', kerb: 'calcada', slabs: 'calcada', edge: 'calcada', sand: 'loose', soil: 'loose', grass: 'grass' };
// colour, picture, size of the picture in metres
const LOOK = { asphalt: [[1, 1, 1], 'asphalt', 6], sett: [[.62, .6, .57], 'sett', 3.75, 1.41], calcada: [[.80, .745, .65], 'stones', 3.05], kerb: [[.42, .39, .34]], sand: [[.80, .78, .74], 'sand', 4], slabs: [[.92, .92, .92], 'slabs', 3], edge: [[.52, .49, .43]], grass: [[.9, .9, .9], 'cover', 2.5], soil: [[.13, .09, .06]], wall: [[.80, .78, .72], 'wall', 2.4], rail: [[.10, .095, .09]], paint: [[.62, .62, .60]] };
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
const M = (x, y, z, turn = 0, s = 1) => new THREE.Matrix4().makeRotationY(turn).scale(new THREE.Vector3(s, s, s)).setPosition(x, z, -y);
const tint = (g, rgb) => { g = g.index ? g.toNonIndexed() : g; g.deleteAttribute('uv'); const n = g.attributes.position.count, c = new Float32Array(3 * n); for (let i = 0; i < n; i++) c.set(rgb, 3 * i); return g.setAttribute('color', new THREE.BufferAttribute(c, 3)); };

// ---------- trees: [files' names near and mid, height in the file]; evergreens lead, most of all in the north
const TREES = { oak1: ['castle_broad_1_leaf castle_broad_1_bark', 'castle_broad_1_leaf', 9.9], oak2: ['castle_broad_2_leaf castle_broad_2_bark', 'castle_broad_2_leaf', 9.5], cypress: ['castle_cypress_1_leaf', 'castle_cypress_1_leaf', 14], plane: ['plane_near_0 plane_near_1', 'plane_mid_0', 16.3], jacaranda: ['jacaranda_near_0 jacaranda_near_1', 'jacaranda_mid_0', 9.8], nettle: ['nettle_near_0 nettle_near_1', 'nettle_mid_0', 9], olive: ['olive_near_0 olive_near_1', 'olive_mid_0', 5.6], palm: ['washingtonia_near_0 washingtonia_near_1', 'washingtonia_mid_0', 10.8] };
export function kindOf([, y, , h, map], i) {
  if (map) return { Platanus: 'plane', Araucaria: 'cypress', Ceiba: 'jacaranda' }[map] ?? 'oak1';
  if (h < 6.5) return ['olive', 'oak2', 'olive', 'nettle', 'olive'][i % 5];
  if (y > 535) return ['oak1', 'oak2', 'oak1', 'plane', 'oak2', 'oak1', 'nettle'][i % 7];
  return h > 15 ? ['oak1', 'plane', 'oak2', 'plane', 'oak1'][i % 5] : ['oak2', 'nettle', 'oak1', 'jacaranda', 'oak1', 'oak2', 'palm', 'oak2'][i % 8];
}
// from afar: an uneven clump and a trunk each, one mesh
function clumps(trees) {
  const parts = trees.map(([x, y, z, h], i) => { const r = Math.min(6, .36 * h), g = new THREE.IcosahedronGeometry(r, h > 17 ? 1 : 0), v = g.attributes.position; for (let k = 0; k < v.count; k++) { const q = 1 + .2 * Math.sin(v.getX(k) * 2.1 + i) * Math.sin(v.getZ(k) * 1.7 + i); v.setXYZ(k, v.getX(k) * q, v.getY(k) * q * .85 + h - r * .9, v.getZ(k) * q); }
    return mergeGeometries([tint(g, [.075, .115 + .01 * (i % 3), .035]), tint(new THREE.CylinderGeometry(.14, .24, h * .6, 3, 1, true).translate(0, h * .3, 0), [.13, .12, .10])]).applyMatrix4(M(x, y, z, i * 2.4)); });
  const g = mergeGeometries(parts); g.computeVertexNormals(); return g;
}

// ---------- low green plants of the beds: 44 small leaves in a tuft
function tuft() {
  const pos = [], col = [], idx = []; for (let i = 0; i < 44; i++) { const a = i * 2.4, r = .06 + .42 * Math.sqrt(i / 44), l = .085 + .03 * (i % 3), h = .10 + .22 * (1 - r) + .05 * Math.sin(i * 1.7), [c, s] = [Math.cos(a), Math.sin(a)], w = l * .34, n = pos.length / 3, t = .7 + .11 * (i % 5);
    pos.push(r * c, h - .05, r * s, (r + l * .5) * c - w * s, h + .02, (r + l * .5) * s + w * c, (r + l) * c, h - .03, (r + l) * s, (r + l * .5) * c + w * s, h + .02, (r + l * .5) * s - w * c); for (let k = 0; k < 4; k++) col.push(.075 * t, .125 * t, .04 * t); idx.push(n, n + 1, n + 2, n, n + 2, n + 3); }
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

// ---------- things on fronts, in metres along the front, up from its ground floor and out from the wall
const onFront = ({ a, b, base }) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; return new THREE.Matrix4().makeBasis(new THREE.Vector3(u[0], 0, -u[1]), new THREE.Vector3(0, 1, 0), new THREE.Vector3(u[1], 0, u[0])).setPosition(a[0], base, -a[1]); };
const block = (x0, x1, y0, y1, z0, z1, rgb) => tint(box(x1 - x0, y1 - y0, z1 - z0).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), rgb);
function lattice(front) { // closed balcony of dark blue lattice on the blue house at the corner (photo 116)
  const blue = [.016, .05, .10], [x0, x1, y0, y1, d] = [.5, 9.3, 4.15, 7.45, .95], p = [block(x0 + .1, x1 - .1, y0, y1, 0, d - .1, [.008, .014, .022]), block(x0, x1, y0 - .12, y0 + .75, 0, d, blue), block(x0 - .06, x1 + .06, y1 - .12, y1 + .12, 0, d + .08, blue), block(x0, x1, y0 + 1.95, y0 + 2.02, 0, d, blue)];
  for (let i = 0, n = 66; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, w = i % 11 ? .018 : .05; p.push(block(x - w, x + w, y0, y1, d - .05, d + (i % 11 ? 0 : .03), blue)); }
  for (let y = y0 + .9; y < y1; y += .13) p.push(block(x0, x1, y - .014, y + .014, d - .06, d - .01, blue)); for (const x of [x0, x1]) for (let z = .1; z < d; z += .14) p.push(block(x - .03, x + .03, y0, y1, z, z + .04, blue));
  return mergeGeometries(p).applyMatrix4(onFront(front));
}
function gable(left, right) { // middle part of Faria: three arched windows and a pediment with a round field in front of the slate roof (photo 22)
  const m = onFront(left), w = Math.hypot(right.b[0] - left.a[0], right.b[1] - left.a[1]), y = left.top - left.base, wall = [.62, .63, .50], pale = [.72, .70, .63], dark = [.03, .035, .04], tri = new THREE.Shape([[-.3, 0], [w + .3, 0], [w / 2, 2.3]].map((q) => new THREE.Vector2(...q)));
  const p = [block(0, w, y, y + 3.5, -1.2, .02, wall), block(-.3, w + .3, y + 3.5, y + 3.8, -1.2, .4, pale), tint(new THREE.ExtrudeGeometry(tri, { depth: 1.3, bevelEnabled: false }).translate(0, y + 3.8, -1.1), pale), tint(new THREE.CircleGeometry(.62, 20).translate(w / 2, y + 4.7, .215), [.45, .44, .36]), ...[0, w - .4].map((x) => block(x, x + .4, y, y + 3.5, 0, .12, pale))];
  for (const x of [.24, .5, .76]) for (const [r, z, c] of [[.72, .03, pale], [.55, .05, dark]]) p.push(block(w * x - r, w * x + r, y + .3, y + 2.2, 0, z, c), tint(new THREE.CircleGeometry(r, 12, 0, Math.PI).translate(w * x, y + 2.2, z), c));
  return mergeGeometries(p).applyMatrix4(m);
}
// plain stand-ins for things.glb: basin, two kiosks, foot of the monument
function standIns({ pond, level }) {
  const stone = [.42, .40, .35], c = [-690, 503.2], p = [], ring = (h0, h1, k0, k1) => pond.forEach((a, i) => { const b = pond[(i + 1) % pond.length], q = (v, k, z) => [c[0] + (v[0] - c[0]) * k, z, -(c[1] + (v[1] - c[1]) * k)], [A, B, C, D] = [q(a, k0, h0), q(b, k0, h0), q(b, k1, h1), q(a, k1, h1)]; for (const t of [[A, C, B, A, D, C], [A, B, C, A, C, D]]) p.push(tint(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(t.flat(), 3)), stone)); });
  const z = level.pond; ring(z - .4, z + .9, 1, 1); ring(z + .9, z + .9, 1, .95); ring(z + .9, z + .2, .95, .95); for (const g of p) g.computeVertexNormals();
  for (const [[x, y], h, rgb] of [[[-618.6, 487], level.kiosks[0], [.05, .10, .07]], [[-701.5, 587.7], level.kiosks[1], [.45, .07, .07]]]) p.push(tint(new THREE.CylinderGeometry(2.1, 2.1, 2.7, 8).translate(0, 1.35, 0), rgb).applyMatrix4(M(x, y, h, .4)), tint(new THREE.CylinderGeometry(.3, 2.9, .9, 8).translate(0, 3.1, 0), [.55, .55, .52]).applyMatrix4(M(x, y, h, .4)));
  p.push(tint(new THREE.CylinderGeometry(.55, .8, 3, 4).translate(0, 1.5, 0), stone).applyMatrix4(M(-644, 487.6, level.monument, .4)));
  const water = new THREE.ShapeGeometry(new THREE.Shape(pond.map(([x, y]) => new THREE.Vector2(c[0] + (x - c[0]) * .96, c[1] + (y - c[1]) * .96)))).rotateX(-Math.PI / 2).translate(0, z + .55, 0);
  return { solid: mergeGeometries(p.map((g) => (g.attributes.normal || g.computeVertexNormals(), g))), water };
}

// all meshes of a hand-made file that share a material become one: things.glb has 40, one draw each
function joined(root) {
  root.updateMatrixWorld(true); const by = new Map(), back = root.matrixWorld.clone().invert(); root.traverse((o) => o.isMesh && by.set(o.material, [...by.get(o.material) ?? [], o]));
  for (const [material, list] of by) { if (list.length < 2) continue; const keys = Object.keys(list[0].geometry.attributes).filter((k) => list.every((o) => o.geometry.attributes[k]));
    const one = mergeGeometries(list.map((o) => { const g = o.geometry.clone(); for (const k of Object.keys(g.attributes)) if (!keys.includes(k)) g.deleteAttribute(k); return g.applyMatrix4(back.clone().multiply(o.matrixWorld)); }));
    if (!one) continue; for (const o of list) { o.removeFromParent(); o.geometry.dispose(); }
    root.add(Object.assign(new THREE.Mesh(one, material), { name: material.name, castShadow: true, receiveShadow: true })); }
  return root;
}

export async function addPrincipeReal(scene, kit) {
  const data = (name) /* names in full: publish/build.py copies what it finds in quotes */ => json(new URL('./' + name, import.meta.url)), pic = async (file, space) => Object.assign(await new THREE.TextureLoader().loadAsync(new URL('./' + file, import.meta.url).href), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8, colorSpace: space });
  const PICTURES = { asphalt: ['data/asphalt_c.webp', 'data/asphalt_n.webp'], stones: ['data/stones_c.webp', 'data/stones_n.webp'], sett: ['data/sett_c.webp', 'data/sett_n.webp'], slabs: ['data/slabs_c.webp', 'data/slabs_n.webp'], sand: ['data/sand_c.webp'], cover: ['data/cover_c.webp'], wall: ['data/wall_c.webp'] };
  const [plan, houses, behind, garden, ...sheets] = await Promise.all([data('data/floor.json'), data('data/houses.json'), data('data/bodies.json'), data('data/solid.json') /* benches, busts, basin fence, roots: things.py */, ...Object.values(PICTURES).map((l) => Promise.all(l.map((f, i) => pic(f, i ? THREE.NoColorSpace : THREE.SRGBColorSpace))))]);
  const maps = Object.fromEntries(Object.keys(PICTURES).map((k, i) => [k, sheets[i]])), own = [], shapes = [], { level } = plan;
  const material = (o) => { const m = new THREE.MeshStandardMaterial({ roughness: .9, ...o }); Object.assign(m.defines, kit.defines); own.push(m); return m; };
  const show = (g, m, name, shadow = true) => { const o = Object.assign(new THREE.Mesh(g, m), { name: 'pr ' + name, castShadow: shadow, receiveShadow: true }); shapes.push(g); return o; };
  const floor = Object.assign(new THREE.Group(), { name: 'pr floor' }), feet = new THREE.Group();
  for (const [name, part] of Object.entries(plan.mesh)) { const [rgb, sheet, w = 1, h = w] = LOOK[name], [map = null, normalMap = null] = maps[sheet] ?? [], o = mesh(name, part, plan.at, material({ name: 'pr_' + name, map, normalMap, color: new THREE.Color(...rgb), ...(name === 'rail' ? { roughness: .5, metalness: .6 } : {}) }), [w, h]); o.name = 'pr_' + name; shapes.push(o.geometry); floor.add(o); if (KIND[name]) feet.add(new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({ name }))); }
  const ground = kit.floor(feet, /./, KIND), paint = material({ name: 'pr_painted', vertexColors: true, roughness: .8, side: THREE.DoubleSide });
  const rows = addRows(scene, houses, { near: 14, dense: true }), backs = Object.assign(bodies(behind.filter((b) => !b.hand), kit), { name: 'pr backs' }), palace = Object.assign(bodies(behind.filter((b) => b.hand), kit), { name: 'pr palace, stand-in' });
  const front = (id) => houses.find((f) => f.id.startsWith(id)), part = (id, l) => houses.find((f) => f.id.startsWith(id) && f.id.endsWith(l)), extras = show(gable(part(96494536, 'b'), part(96494536, 'd')), paint, 'gable'), stand = standIns(plan);
  const trees = plan.trees.map((t, i) => ({ at: t, kind: kindOf(t, i), turn: i * 2.4 })), stood = { fig: { at: [-690.7, 549.1, level.fig, 15.5], kind: 'oak1', turn: 1 }, cedar: { at: [-661.6, 499.1, level.cedar, 9], kind: 'oak2', turn: 2 } };
  const put = (list) => Promise.all(Object.entries(list).map(async ([name, at]) => { try { const g = await kit.load(`principe_real/glb/${name}.glb`); if (at) g.position.set(at[0], level[name.split('_')[0]], -at[1]); return [name, g]; } catch { return null; } })).then((l) => Object.fromEntries(l.filter(Boolean))); // not made yet: the stand-in stays
  const far = await put(HAND.far);
  const clump = show(clumps([...plan.trees.filter((t) => t[3] > 7), ...(far.fig_far ? [] : [stood.fig.at])]), paint, 'trees from afar'), basin = Object.assign(new THREE.Group(), { name: 'pr stand-ins' }); basin.add(show(stand.solid, paint, 'basin and kiosks'), show(stand.water, material({ name: 'pr_water', color: new THREE.Color(.03, .035, .02), roughness: .06 }), 'water', false));
  const fine = floor.children.filter((o) => /paint|rail/.test(o.name)), detail = (on) => { for (const o of fine) o.visible = on; }; detail(false); // paint and rails only with the real thing
  scene.add(floor, backs, palace, extras, basin, clump);
  for (const g of Object.values(far)) scene.add(g); palace.visible = !far.palace_far;

  // near: real trees, plants, railing and posts
  const near = Object.assign(new THREE.Group(), { name: 'pr near' }), iron = material({ name: 'pr_iron', color: new THREE.Color(.035, .05, .04), roughness: .6, metalness: .3 }), leaf = material({ name: 'pr_plants', vertexColors: true, roughness: .85, side: THREE.DoubleSide });
  const { bars, spots } = railing(plan.fence), many = (g, m, list, name) => { const o = new THREE.InstancedMesh(g, m, list.length); list.forEach((x, i) => o.setMatrixAt(i, x)); o.name = 'pr ' + name; o.castShadow = o.receiveShadow = true; shapes.push(g); near.add(o); return o; };
  near.add(show(bars, iron, 'railing'), show(lattice(front('96494500_0')), paint, 'lattice balcony')); many(new THREE.CylinderGeometry(.009, .009, .86, 4, 1, true).translate(0, .5, 0), iron, spots.map(([x, y, z]) => M(x, y, z)), 'railing uprights'); many(mergeGeometries([new THREE.CylinderGeometry(.05, .06, .82, 8).translate(0, .41, 0), new THREE.SphereGeometry(.07, 8, 5).translate(0, .87, 0)]), iron, plan.posts.map(([x, y, z]) => M(x, y, z)), 'posts');
  const tufts = many(tuft(), leaf, plan.shrubs.map(([x, y, z], i) => M(x, y, z - .03, i * 1.9, .85 + .5 * Math.abs(Math.sin(i * 7.3)))), 'plants'), all = tufts.instanceMatrix.array.slice(); tufts.castShadow = tufts.frustumCulled = false; near.visible = false; scene.add(near);
  const things = street({ plan, ground, material, leaves: maps.cover[0] }); near.add(things.group); shapes.push(...things.geometries);
  let real = null, job = 0, last = null;
  function plant(woods, list) { // the shapes of each kind, near and mid, once for all its trees
    const shape = new Map(); for (const w of woods) { w.updateMatrixWorld(true); w.traverse((o) => o.isMesh && shape.set((w === woods[0] ? 'near ' : w === woods[1] ? 'mid ' : '') + o.name, o)); } const sets = [], step = list.map(() => 1), group = Object.assign(new THREE.Group(), { name: 'pr trees' });
    for (const [kind, [fine, mid, tall]] of Object.entries(TREES)) { const mine = list.map((t, i) => [t, i]).filter(([t]) => t.kind === kind); if (mine.length) [fine, mid].forEach((names, l) => names.split(' ').forEach((n) => { const o = shape.get((n.startsWith('castle') ? ['near ', 'mid '][l] : '') + n); if (!o) throw new Error(`tree ${n} is gone`); const m = new THREE.InstancedMesh(o.geometry, o.material, mine.length); m.name = 'pr ' + n; m.castShadow = m.receiveShadow = true; m.frustumCulled = false; group.add(m); sets.push({ m, l, mine, own: o.matrixWorld.clone(), tall }); })); }
    const deal = () => { for (const { m, l, mine, own: at, tall } of sets) { let n = 0; for (const [{ at: [x, y, z, h], turn }, i] of mine) if (step[i] === l) m.setMatrixAt(n++, M(x, y, z - .05, turn, Math.min(1.75, Math.max(.6, h / tall))).multiply(at)); m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; } }; deal();
    return { group, update(eye) { let change = false; list.forEach(({ at: [x, y] }, i) => { const d = Math.hypot(x - eye.x, y + eye.z), s = d < 32 + (step[i] ? 0 : 3) ? 0 : 1; if (s !== step[i]) { step[i] = s; change = true; } }); if (change) deal(); return change; }, dispose() { group.removeFromParent(); for (const { m } of sets) m.dispose(); } };
  }
  function grow(eye) { // plants within 28 m
    if (last && last.distanceTo(eye) < 3) return false; last = eye.clone(); let n = 0; const to = tufts.instanceMatrix.array; plan.shrubs.forEach(([x, y], i) => { if (Math.hypot(x - eye.x, y + eye.z) < 28) to.set(all.subarray(16 * i, 16 * i + 16), 16 * n++); }); tufts.count = n; tufts.visible = n > 0; tufts.instanceMatrix.needsUpdate = true; return true;
  }
  const RING = (r, n, from = 0) => Array.from({ length: n }, (_, i) => [-661.6 + r * Math.cos(from + i * 2 * Math.PI / n), 499.1 + r * Math.sin(from + i * 2 * Math.PI / n)]), solid = ([x, y], r, z, h = 3) => ({ x, y, r, z0: z - 1, z1: z + h });
  const place = {
    ground,
    walls: [...plan.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), ...things.walls, ...garden.walls, ...houses.filter((f) => f.id.startsWith('96494628')).map((f) => ({ ax: f.a[0], ay: f.a[1], bx: f.b[0], by: f.b[1], z0: f.base - 1, z1: f.base + 3 }))], street: things,
    posts: [...things.posts, ...garden.posts, ...plan.trees.map(([x, y, z, h]) => solid([x, y], h > 12 ? .4 : .25, z)), ...plan.posts.map(([x, y, z]) => solid([x, y], .07, z, .9)), solid([-661.6, 499.1], 3.5, level.cedar), ...[...RING(12.3, 16), ...RING(7.6, 8)].map((p) => solid(p, .09, level.cedar)), // cedar.py: fence round the trunk, posts of the trellis
      solid([-690.7, 549.1], 1.6, level.fig), solid([-618.6, 487], 2.2, level.kiosks[0]), solid([-701.5, 587.7], 2.2, level.kiosks[1]), solid([-644, 487.6], .9, level.monument)],
    async full(eye) {
      if (real) return; const my = ++job, [fine, mid, others, hand] = await Promise.all([kit.load('castle/trees_near.glb'), kit.load('castle/trees.glb'), kit.load('cais_do_sodre/trees_near.glb'), put(HAND.near), rows.full(eye)]), woods = [fine, mid, others];
      if (my !== job) { for (const g of [...woods, ...Object.values(hand)]) kit.drop(g); return; }
      for (const k of ['things', 'palace']) if (hand[k]) joined(hand[k]); const wood = plant(woods, [...trees, ...Object.keys(stood).filter((k) => !hand[k]).map((k) => stood[k])]); real = { woods, wood, hand }; scene.add(wood.group, ...Object.values(hand)); near.visible = true; detail(true); clump.visible = false; for (const g of Object.values(far)) g.visible = false; palace.visible = !hand.palace; basin.visible = !hand.things;
      last = null; place.update(eye ?? new THREE.Vector3(-690, 68, -480));
    },
    light() { job++; if (real) { real.wood.dispose(); for (const g of [...real.woods, ...Object.values(real.hand)]) kit.drop(g); real = null; } rows.light(); near.visible = false; detail(false); clump.visible = basin.visible = true; for (const g of Object.values(far)) g.visible = true; palace.visible = !far.palace_far; },
    update(eye) { const a = rows.update(eye); if (!real) return a; const b = real.wood.update(eye), c = grow(eye); return a || b || c; },
    dispose() { place.light(); rows.dispose(); for (const g of Object.values(far)) kit.drop(g); scene.remove(floor, backs, palace, extras, basin, clump, near); near.traverse((o) => o.isInstancedMesh && o.dispose()); for (const o of [backs, palace]) { o.geometry.dispose(); o.material.dispose(); } for (const g of shapes) g.dispose(); for (const m of own) m.dispose(); for (const t of [...Object.values(maps).flat(), ...things.textures]) t.dispose(); },
  };
  return place;
}
