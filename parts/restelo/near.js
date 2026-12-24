// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Estádio do Restelo in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (light version of everything, carries the walking) and the row houses from far.  full(): part.glb, about 20,000 seats, the real row houses
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { lay } from '../ground/lay.js';
import { spread } from '../ground/strew.js';
import { restelo } from '../ground/restelo.js';
import { clothe } from '../walls/surfaces.js';
import { addTrees } from '../alcantara/trees.js';
const get = async u => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r; };
const FLOOR = /^rs_floor_/, WORN = /^rs_floor_(asphalt|calcada|kerb)$/, KIND = { rs_floor_asphalt: 'asphalt', rs_floor_grass: 'grass', rs_floor_lawn: 'grass', rs_floor_steps: 'steps' };
const TINT = [[.17, .37, .53], [.035, .10, .40], [.42, .50, .58], [.55, .56, .54]], CLOSE = 14, MOST = 1600;      // seats: lower sides, upper tier, south end, lower north (photos 10, 28)

// one seat; x points away from the pitch, y up. The plain one is a pan and a back, the close one has a rounded lip, thickness and a foot
function seat(close) {
  const p = [], quad = (a, b, c, d) => p.push(...a, ...b, ...c, ...a, ...c, ...d), sheet = (line, w) => { for (let i = 0; i + 1 < line.length; i++) { const [x0, y0] = line[i], [x1, y1] = line[i + 1]; quad([x0, y0, w], [x0, y0, -w], [x1, y1, -w], [x1, y1, w]); } };
  if (!close) sheet([[-.2, .42], [.2, .40], [.25, .80]], .21);
  else {
    const top = [[-.23, .37], [-.22, .425], [-.17, .44], [0, .415], [.13, .405], [.2, .43], [.225, .55], [.245, .72], [.262, .80], [.285, .805]], under = [[.285, .805], [.275, .74], [.25, .55], [.225, .40], [.15, .375], [0, .385], [-.17, .405], [-.23, .37]];
    sheet(top, .215); sheet(under, .215);
    for (const g of [1, -1]) for (let i = 0; i < 5; i++) { const a = top[i + 2], b = top[i + 3], k = v => under[Math.max(0, Math.min(7, 6 - Math.round(v * 5 / 5)))], q = [[...a, g * .215], [...b, g * .215], [...k(i + 1), g * .215], [...k(i), g * .215]]; quad(...(g > 0 ? q.reverse() : q)); }
    for (const z of [-.12, .12]) quad([.06, .40, z], [.06, 0, z], [.12, 0, z], [.12, .40, z]);
  }
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g;
}
function seats(data, kit) {
  const n = data.length / 5, M = new THREE.Matrix4(), c = new THREE.Color(), at = new Float32Array(16 * n), group = new THREE.Group(); group.name = 'rs_seats';
  const look = new THREE.MeshStandardMaterial({ name: 'rs_seat', roughness: .5, side: THREE.DoubleSide }); Object.assign(look.defines, kit.defines);
  const all = new THREE.InstancedMesh(seat(false), look, n), near = new THREE.InstancedMesh(seat(true), look, MOST); all.name = 'rs_seats_all'; near.name = 'rs_seats_close';
  for (let i = 0; i < n; i++) {
    const [x, y, z, turn, k] = data.subarray(5 * i, 5 * i + 5), old = .86 + .28 * (Math.sin(i * 12.9898) * 43758.5453 % 1 + 1) % 1 * .9;      // some more faded than others
    M.makeRotationY(turn).setPosition(x - 6046, z, -(y + 652)); M.toArray(at, 16 * i); all.setMatrixAt(i, M); all.setColorAt(i, c.setRGB(...TINT[k].map(v => v * old)));
  }
  near.setColorAt(0, c); near.count = 0; near.frustumCulled = false; for (const m of [all, near]) { m.receiveShadow = true; group.add(m); } let was = null;
  return {
    group,
    set(eye) {      // the close seats stand over the plain ones, which are thinner and stay inside them
      if (was && was.distanceTo(eye) < 1.5) return; was = eye.clone(); let k = 0;
      for (let i = 0; i < n && k < MOST; i++) if ((at[16 * i + 12] - eye.x) ** 2 + (at[16 * i + 13] - eye.y) ** 2 + (at[16 * i + 14] - eye.z) ** 2 < CLOSE ** 2) { near.instanceMatrix.array.set(at.subarray(16 * i, 16 * i + 16), 16 * k); near.instanceColor.array.set(all.instanceColor.array.subarray(3 * i, 3 * i + 3), 3 * k++); }
      near.count = k; near.visible = k > 0; near.instanceMatrix.needsUpdate = near.instanceColor.needsUpdate = true;
    },
    drop() { group.removeFromParent(); for (const m of [all, near]) { m.geometry.dispose(); m.dispose(); } look.dispose(); },
  };
}

// small-objects' trees for addTrees: their near shape up to 110 m, then the far one. places: { kind: [[x, y, z, turn, height], ...] }
function forest(file, places) {
  const all = new THREE.Group(), tall = {}, S = new THREE.Vector3(), M = new THREE.Matrix4();
  file.traverse(o => {
    const [, kind, f] = /^([a-z]+?)(_far)?$/.exec(o.name) ?? []; if (!o.isMesh || !places[kind]) return;
    if (!f) { const p = o.geometry.attributes.position; let top = 0; for (let i = 0; i < p.count; i++) top = Math.max(top, p.getY(i)); tall[kind] = top; }
    for (const l of f ? ['far'] : ['near', 'mid']) { const m = new THREE.Mesh(o.geometry, o.material); m.name = `${kind}_${l}_`; all.add(m); }
  });
  const lost = Object.keys(places).filter(k => !tall[k]); if (lost.length) throw new Error(`restelo: trees_restelo.glb has no ${lost}`);
  const trees = addTrees(Object.fromEntries(Object.entries(places).map(([k, l]) => [k, l.map(([x, y, z, w, h]) => [x, y, z, w, h / tall[k], h])]))); trees.take(all); return trees;
}

export async function addRestelo(scene, kit) {
  const [houses, walk, place, places, data, far] = await Promise.all([get(new URL('./data/houses.json', import.meta.url)).then(r => r.json()), get(new URL('./data/walk.json', import.meta.url)).then(r => r.json()), get(new URL('./place.json', import.meta.url)).then(r => r.json()), get(new URL('./data/trees.json', import.meta.url)).then(r => r.json()),
    get(new URL('./data/seats.bin', import.meta.url)).then(r => r.arrayBuffer()).then(b => new Float32Array(b)), kit.load('restelo/floor.glb')]);
  const rows = addRows(scene, houses), walls = [...rows.walls, ...walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))], posts = walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 }));
  const ground = kit.floor(far, FLOOR, KIND), worn = g => lay(g, { outline: place.outline, walls, posts, only: WORN }); worn(far); scene.add(far); let real = null, wood = null, trees = null, chairs = null, job = 0, gone = false;
  return {
    ground, walls, posts,
    async full(eye) {
      const my = ++job, [part, file, , ...lines] = await Promise.all([kit.load('restelo/part.glb', { dress: g => clothe(g, 'restelo') }), kit.load('trees_lamps/trees_restelo.glb'), rows.full(eye), ...spread(kit, ground, restelo(ground))]); part.add(...lines);
      if (gone || my !== job) { kit.drop(part); kit.drop(file); return; }
      if (real) this.light(), job = my;
      worn(part); real = part; wood = file; trees = forest(file, places); trees.set(eye, true); chairs = seats(data, kit); chairs.set(eye); scene.add(part, chairs.group, trees.group); far.visible = false;
    },
    light() { job++; if (real) { kit.drop(real); chairs.drop(); trees.drop(); trees.group.removeFromParent(); kit.drop(wood); } real = chairs = trees = wood = null; rows.light(); far.visible = true; },
    update(eye) { chairs?.set(eye); const moved = trees?.set(eye, true); return rows.update(eye) || !!moved; },
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(far); },
  };
}
