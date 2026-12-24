// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Miradouro de Santa Catarina as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in"), after the model of parts/sao_roque and parts/principe_real.
// Everything is made in the page from data/: floor.json (ground.py), houses.json and bodies.json (houses.py), roofs.json (parts/roofs, delivered 23 December), small things (things.js). Trees are those of the castle and Cais do Sodré, the Adamastor (adamastor.glb: statues.py) comes from the statues session, the evergreen behind it and the planted bank from trees_lamps.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { addRows } from '../chiado/rows.js';
import { bodies } from '../sao_domingos/near.js';
import { mesh } from '../sao_roque/near.js';
import { M, addThings, tint } from './things.js';
import { palaces } from './palaces.js';

const ADAMASTOR = [-826.0, -227.2, 36.4];
const KIND = { calcada: 'calcada', cubes: 'sett', sett: 'sett', kerb: 'calcada', slabs: 'calcada', stair: 'steps', grass: 'grass' };
// colour, picture, size of the picture in metres
const LOOK = { calcada: [[.80, .745, .65], 'stones', 3.05], cubes: [[.86, .78, .66], 'sett', 3.1, 1.2], sett: [[.62, .59, .55], 'sett', 3.75, 1.41], kerb: [[.46, .43, .38]], slabs: [[.95, .95, .95], 'slabs', 4.8], stair: [[.70, .66, .58], 'stones', 3.05], grass: [[.72, .66, .52], 'cover', 2.5], wall: [[.80, .77, .70], 'wall', 2.4] };
const PICTURES = { stones: ['data/stones_c.webp', 'data/stones_n.webp'], sett: ['data/sett_c.webp', 'data/sett_n.webp'], slabs: ['data/esplanade_c.webp'], cover: ['data/cover_c.webp'], wall: ['data/wall_c.webp'] };
// trees: names near and mid, height in the file
const TREES = { round: ['castle_broad_1_leaf castle_broad_1_bark', 'castle_broad_1_leaf', 9.9], wide: ['castle_broad_2_leaf castle_broad_2_bark', 'castle_broad_2_leaf', 9.5], plane: ['plane_near_0 plane_near_1', 'plane_mid_0', 16.3], ferny: ['fern_tree', 'fern_tree_mid', 9.3], nettle: ['nettle_near_0 nettle_near_1', 'nettle_mid_0', 9] };
const WOOD = ['plane', 'plane', 'nettle', 'ferny', 'nettle', 'nettle', 'wide', 'nettle', 'wide', 'nettle', 'nettle', 'round'];
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };

// from afar: an uneven clump and a trunk each, one mesh
function clumps(trees) {
  const g = mergeGeometries(trees.map(([x, y, z, h, r], i) => { const c = new THREE.IcosahedronGeometry(1, 1), v = c.attributes.position; for (let k = 0; k < v.count; k++) { const q = 1 + .2 * Math.sin(v.getX(k) * 9 + i) * Math.sin(v.getZ(k) * 7 + i); v.setXYZ(k, v.getX(k) * q * r, v.getY(k) * q * h * .32 + h * .66, v.getZ(k) * q * r); } return mergeGeometries([tint(c, [.075, .115 + .01 * (i % 3), .035]), tint(new THREE.CylinderGeometry(.16, .28, h * .5, 4, 1, true).translate(0, h * .25, 0), [.13, .12, .10])]).applyMatrix4(M(x, y, z, i * 2.4)); }));
  g.computeVertexNormals(); return g;
}

export async function addSantaCatarina(scene, kit) {
  const data = (name) => json(new URL('./' + name, import.meta.url)), picture = async (file, space) => Object.assign(await new THREE.TextureLoader().loadAsync(new URL('./' + file, import.meta.url).href), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8, colorSpace: space });
  const [plan, houses, roofs, behind, giant, ...sheets] = await Promise.all([data('data/floor.json'), data('data/houses.json'), data('data/roofs.json'), data('data/bodies.json'), kit.load('santa_catarina/data/adamastor_far.glb'), ...Object.values(PICTURES).map((l) => Promise.all(l.map((f, i) => picture(f, i ? THREE.NoColorSpace : THREE.SRGBColorSpace))))]);
  const maps = Object.fromEntries(Object.keys(PICTURES).map((k, i) => [k, sheets[i]])), own = [], shapes = [], material = (o) => { const m = new THREE.MeshStandardMaterial({ roughness: .9, ...o }); Object.assign(m.defines, kit.defines); own.push(m); return m; };
  const floor = Object.assign(new THREE.Group(), { name: 'sc floor' }), feet = new THREE.Group();
  for (const [name, part] of Object.entries(plan.mesh)) { const [rgb, sheet, w = 1, h = w] = LOOK[name], [map = null, normalMap = null] = maps[sheet] ?? [], o = mesh(name, part, plan.at, material({ name: 'sc_' + name, map, normalMap, color: new THREE.Color(...rgb), ...(name === 'slabs' ? { roughness: .55 } : {}) }), [w, h]); o.name = 'sc_' + name; shapes.push(o.geometry); floor.add(o); if (KIND[name]) feet.add(new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({ name }))); }
  const ground = kit.floor(feet, /./, KIND), rows = addRows(scene, houses, { near: 14, dense: true, roofs, reach: 115 }), backs = Object.assign(bodies(behind, kit), { name: 'sc backs' }), things = addThings({ data: plan, material, ground, spot: (...a) => rows.spot(...a) });
  const clump = Object.assign(new THREE.Mesh(clumps(plan.trees), material({ name: 'sc_far_trees', vertexColors: true, roughness: .95 })), { name: 'sc trees from afar', castShadow: true, receiveShadow: true }); shapes.push(clump.geometry); giant.position.set(ADAMASTOR[0], ADAMASTOR[2], -ADAMASTOR[1]); giant.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  const dress = Object.assign(new THREE.Mesh(palaces(houses), material({ name: 'sc_palaces', vertexColors: true, roughness: .85 })), { name: 'sc palaces', castShadow: true, receiveShadow: true }); shapes.push(dress.geometry);
  scene.add(floor, backs, clump, giant, dress, things.near, things.far);
  let real = null, job = 0;
  function plant(woods) { // the shapes of each kind, near and mid, once for all its trees
    const shape = new Map(); for (const [k, w] of woods.entries()) { w.updateMatrixWorld(true); w.traverse((o) => o.isMesh && shape.set((['near ', 'mid '][k] ?? '') + o.name, o)); } const sets = [], step = plan.trees.map(() => 1), group = Object.assign(new THREE.Group(), { name: 'sc trees' });
    for (const [kind, [fine, mid, tall]] of Object.entries(TREES)) { const mine = plan.trees.map((t, i) => [t, i]).filter(([, i]) => WOOD[i] === kind); if (mine.length) [fine, mid].forEach((names, l) => names.split(' ').forEach((n) => { const o = shape.get((n.startsWith('castle') ? ['near ', 'mid '][l] : '') + n); if (!o) throw new Error(`tree ${n} is gone`); const m = Object.assign(new THREE.InstancedMesh(o.geometry, o.material, mine.length), { name: 'sc ' + n, castShadow: true, receiveShadow: true, frustumCulled: false }); group.add(m); sets.push({ m, l, mine, own: o.matrixWorld.clone(), tall, kind }); })); }
    const deal = () => { for (const { m, l, mine, own: at, tall, kind } of sets) { let n = 0; for (const [[x, y, z, h], i] of mine) if (step[i] === l) m.setMatrixAt(n++, M(x, y, z - .05, i * 2.4, Math.min(kind === 'ferny' ? 2.05 : 1.7, Math.max(.6, h / tall))).multiply(at)); m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; } }; deal();
    let built = -1e4;
  return { group, update(eye) { let change = false; plan.trees.forEach(([x, y], i) => { const s = Math.hypot(x - eye.x, y + eye.z) < 34 + (step[i] ? 0 : 3) ? 0 : 1; if (s !== step[i]) { step[i] = s; change = true; } }); if (change) deal(); return change; }, dispose() { group.removeFromParent(); for (const { m } of sets) m.dispose(); } };
  }
  // the planted bank (photos 03, 07, 08, 37): low, dull brown-pink cover and grey tufts below, green higher up, in small mixed patches, clear of the rope and of the rock. Four little plants a spot, each with half of a shrub's leaves, one draw a kind.
  async function bank(g) {
    g.updateMatrixWorld(true); const group = Object.assign(new THREE.Group(), { name: 'sc bank' }), spots = [[], [], [], []], SIZE = [[.42, .42], [.42, .55], [.45, .5], [.45, .5]], TINT = [[.9, 1.75, 1.7], [.85, .85, .9], [.85, .66, .95], [.75, .62, .9]], rnd = (i) => { const v = Math.sin(i * 127.1) * 43758.5453; return v - Math.floor(v); };
    const rope = (x, y) => Math.min(...plan.rope.map(([ax, ay, , bx, by]) => { const t = Math.min(1, Math.max(0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2 || 1))); return Math.hypot(ax + t * (bx - ax) - x, ay + t * (by - ay) - y); }));
    for (const [i, [sx, sy, sz]] of plan.shrubs.entries()) { if (i % 90 === 89) await new Promise((r) => setTimeout(r, 0)); /* in ten pieces: at once it held up a walker in Bairro Alto by .25 s (24 December) */ for (let q = 0; q < 4; q++) {
      const n = i * 4 + q, x = sx + .7 * rnd(n) - .35, y = sy + .7 * rnd(n + .5) - .35, z = ground(x, y)?.z; if (z === undefined || Math.abs(z - sz) > .6 || rope(x, y) < .4 || Math.hypot(x - ADAMASTOR[0], y - ADAMASTOR[1]) < 2.5) continue;
      const patch = Math.sin(x * 1.3 + 1.9 * Math.sin(y * .9)) + Math.sin(y * 1.1 + 1.6 * Math.sin(x * .7)) + .5 * rnd(n + .25), k = (z - 35.6) * .75 + patch * .8 < 1 ? +(patch > .15) : 2 + +(patch < 1.1);
      spots[k].push([M(x, y, z - .03, n * 1.9, .8 + .5 * rnd(n + .75)).multiply(new THREE.Matrix4().makeScale(SIZE[k][0], SIZE[k][1], SIZE[k][0])), .75 + .5 * rnd(n + .3)]); } }
    spots.forEach((list, k) => { const o = g.getObjectByName('bank_' + k), half = o.geometry.clone(); half.setIndex(half.index.clone()); half.setDrawRange(0, half.index.count >> 1); const m = Object.assign(new THREE.InstancedMesh(half, o.material, list.length), { name: 'sc bank ' + k, receiveShadow: true, frustumCulled: false }); list.forEach(([at, l], i) => { m.setMatrixAt(i, at.multiply(o.matrixWorld)); m.setColorAt(i, new THREE.Color(...TINT[k].map((v) => v * l))); }); group.add(m); }); return group;
  }
  const clear = (b) => { b.removeFromParent(); b.children.forEach((m) => { m.geometry.dispose(); m.dispose(); }); };
  const [ax, ay, az] = ADAMASTOR, place = {
    ground, things, busy: rows.busy,
    get moving() { if (rows.busy()) built = performance.now(); return performance.now() - built < 900; },      // the page averages the picture while you stand still, and starts anew only when a place is `moving`: houses finished meanwhile stayed half transparent (24 December)

    walls: [...plan.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), ...things.walls,
      // house fronts and the houses inside the blocks: the floor's own walls follow the map, up to .4 m behind the drawn fronts and the back walls under the roofs, and the eye saw into the house (Ground, 24 December)
      ...rows.walls.map((w) => ({ ...w, z0: w.z0 + .5 })), ...[...behind.map((b) => [b.p, b.z, b.top]), ...roofs.map((r) => [r.ring, r.foot, r.z])].flatMap(([p, z, top]) => p.map((q, i) => [p[(i + 1) % p.length], q]).map(([[ax, ay], [bx, by]]) => ({ ax, ay, bx, by, z0: z - .5, z1: top })))], posts: [...plan.trees.map(([x, y, z]) => ({ x, y, r: .35, z0: z - 1, z1: z + 3 })), { x: ax, y: ay, r: 1.8, z0: az - 1, z1: az + 5 }, ...things.posts],
    async full(eye) {
      if (real) return; const my = ++job, woods = await Promise.all([kit.load('castle/trees_near.glb'), kit.load('castle/trees.glb'), kit.load('cais_do_sodre/trees_near.glb'), kit.load('trees_lamps/santa_catarina_tree.glb'), kit.load('trees_lamps/santa_catarina_bank.glb'), kit.load('santa_catarina/adamastor.glb'), rows.full(eye)]).then((l) => l.slice(0, 6));
      const planted = my === job && await bank(woods[4]); if (my !== job) { for (const g of woods) kit.drop(g); if (planted) clear(planted); return; }
      const near = woods[5]; near.position.copy(giant.position); near.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
      real = { woods, wood: plant(woods), bank: planted, near }; scene.add(real.wood.group, real.bank, near); things.near.visible = true; clump.visible = giant.visible = false; place.update(eye ?? new THREE.Vector3(-835, 37, 225));
    },
    light() { job++; if (real) { real.wood.dispose(); clear(real.bank); for (const g of real.woods) kit.drop(g); real = null; } rows.light(); things.near.visible = false; clump.visible = giant.visible = true; },
    update(eye) { const a = rows.update(eye); return (real?.wood.update(eye) ?? false) || a; },
    dispose() { place.light(); rows.dispose(); kit.drop(giant); scene.remove(floor, backs, clump, dress, things.near, things.far); things.dispose(); backs.geometry.dispose(); backs.material.dispose(); for (const g of shapes) g.dispose(); for (const m of own) m.dispose(); for (const t of Object.values(maps).flat()) t.dispose(); },
  };
  return place;
}
