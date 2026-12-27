// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Cais do Sodré in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: far.glb, floor.glb (exact ground for the feet, never drawn), light house rows, far trees. full(): part.glb, the real rows, near trees, small.glb (lamps, seats, chairs: small.py).
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { glaze } from '../windows/glass.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const FLOOR = /^cds_ground_(asphalt|sett|calcada|loose|grass|steps)/, NEAR = 32, MID = 110;      // metres from which a tree shows its middle and far shape

// Cafe parasols before the pink corner house of the square (photo c244): copies of the shared pieces, no triangles of ours.
const CAFE = [[-602.52, -618.11, -4.93], [-597.22, -619.55, -4.88], [-591.91, -620.99, -4.71]];

// The bridge of Rua do Alecrim over Rua Nova do Carvalho: under the inner edge of its coping one saw the back of the yellow outer walls, a yellow strip below each railing (27 December). A stone face closes it there; pink.py builds it too from the next build on
const CURBS = [[-562.5, -591.8, -565.6, -599.4, -.89], [-572.9, -595.9, -569.5, -588.1, -.69]];      // both faces of pink.py, left to right seen from the road, height of the wall
function curbs() {
  const pos = []; for (const [ax, ay, bx, by, top] of CURBS) { const L = Math.hypot(bx - ax, by - ay), n = [(by - ay) / L * .44, -(bx - ax) / L * .44], p = (x, y, z) => [x + n[0], z, -(y + n[1])], [a, b, c, d] = [p(ax, ay, top - .9), p(bx, by, top - .9), p(bx, by, top + .155), p(ax, ay, top + .155)]; pos.push(...a, ...b, ...c, ...a, ...c, ...d); }
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: 'cds_curb', color: new THREE.Color(.40, .39, .36), roughness: .9 })); m.name = 'bridge_curbs'; m.receiveShadow = true; return m;
}

// Trees: every kind is there in three levels, one InstancedMesh per mesh. set(eye) deals the copies out again after 6 m of walking.
function addTrees(places, mid = () => MID, close = NEAR) {      // mid(kind): metres from which only its far shape is left (small things have none)
  const kinds = {}, at = new THREE.Vector3(), turn = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), size = new THREE.Vector3(), m = new THREE.Matrix4(), all = new THREE.Group(), NAME = /^([a-z]+)_(near|mid|far)_/;
  function take(group) { group.traverse(o => {      // a file with some of the levels
    const [, kind, level] = NAME.exec(o.name) ?? NAME.exec(o.parent?.name) ?? []; if (!o.isMesh || !places[kind]) return;
    const many = new THREE.InstancedMesh(o.geometry, o.material, places[kind].length); many.castShadow = level !== 'far'; many.receiveShadow = true; many.name = o.name; many.count = 0; all.add(many); ((kinds[kind] ??= { near: [], mid: [], far: [] })[level]).push(many);
  }); last = null; }
  function drop() { for (const k of Object.values(kinds)) for (const l of ['near', 'mid']) { for (const o of k[l]) { all.remove(o); o.dispose(); } k[l] = []; } last = null; }
  let last = null;
  return { group: all, take, drop, set(eye, near) {      // near: also the two better levels
    if (last && last.near === near && Math.hypot(eye.x - last.x, eye.z - last.z) < 6) return false; last = { x: eye.x, z: eye.z, near };
    for (const [kind, levels] of Object.entries(kinds)) {
      const n = { near: 0, mid: 0, far: 0 };
      for (const [x, y, z, w, s] of places[kind]) {
        const d = Math.hypot(x - eye.x, -y - eye.z), level = !near || d > mid(kind) ? 'far' : d > close ? 'mid' : 'near'; m.compose(at.set(x, z, -y), turn.setFromAxisAngle(up, w * Math.PI / 180), size.setScalar(s)); for (const o of levels[level]) o.setMatrixAt(n[level], m); n[level]++;
      }
      for (const level in n) for (const o of levels[level]) { o.count = n[level]; o.instanceMatrix.needsUpdate = true; o.computeBoundingSphere(); }      // its sphere: the page draws far and near in two goes, and what is never culled is drawn twice
    }
    return true;
  } };
}

import { spread } from '../ground/strew.js';
import { cds } from '../ground/cds.js';

export async function addCaisDoSodre(scene, kit) {
  const [houses, walk, things, light, forest, feet] = await Promise.all([json('./data/houses.json'), json('./data/walk.json'), json('./data/things.json'), ...['far', 'trees_far', 'floor'].map(n => kit.load(`cais_do_sodre/${n}.glb`, { join: n === 'far' }))]);
  const kinds = {}; feet.traverse(o => { const k = o.isMesh && FLOOR.exec(o.material.name); if (k) kinds[o.material.name] = k[1]; });
  const ground = kit.floor(feet, FLOOR, kinds);      // the paving list below cuts its pieces out of this floor
  const rows = addRows(scene, houses, { near: 20 }); for (const [x, y, z] of CAFE) { rows.spot('parasol', x, y, z, 0, { tint: [.80, .78, .72] }); rows.spot('table', x + .9, y, z); for (const s of [-.6, .6]) rows.spot('chair', x + .9 + s, y, z, s < 0 ? 0 : Math.PI); }
  const trees = addTrees(walk.trees), eye0 = new THREE.Vector3(-590, 0, 660); trees.take(forest); const small = addTrees(walk.small, k => /^(chair|table|bollard|dome)/.test(k) ? 90 : Infinity, 18); trees.set(eye0, false); const curb = curbs(); scene.add(light, trees.group, small.group, curb);
  // market side (_w), station (_s) and port houses (_p) of part.glb: further off than SIDE metres their light shapes stand there instead
  const SIDE = 110, parts = {}, spot = new THREE.Vector3(); light.updateMatrixWorld(true); light.traverse(o => { if (!o.isMesh) return; const r = /_([wsp])$/.exec(o.material.name)?.[1] ?? 'rest', q = parts[r] ??= { light: [], near: [], box: new THREE.Box3(), on: false }; q.light.push(o); q.box.expandByObject(o); });
  function sides(eye) { let changed = false; for (const [r, q] of Object.entries(parts)) { const on = r === 'rest' || q.box.distanceToPoint(spot.set(eye.x, eye.y, eye.z)) < SIDE + (q.on ? 8 : 0); if (q.on === on && q.set) continue; q.on = on; q.set = changed = true; for (const o of q.light) o.visible = !on; for (const o of q.near) o.visible = on; } return changed; }
  const free = g => { scene.remove(g); kit.drop ? kit.drop(g) : g.traverse(o => o.geometry?.dispose()); }; let real = null, room = null, job = 0, gone = false;
  const behind = () => !scene.children.some(o => o.name === 'cais_platforms room'), dark = () => { if (!room || room.visible === behind()) return false; room.visible = !room.visible; return true; };      // our doors stand open: until parts/cais_platforms is there with its hall, its dark room closes the view through them
  return {
    ground, walls: [...rows.walls, ...walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))], posts: [...walk.posts, ...CAFE.map(([x, y, z]) => [x, y, .25, z, z + 2]), ...things.map(([, x, y, z, r]) => [x, y, r, z, z + 2])].map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    // cais_things, cais_bikes: posts, lights, bikes before the terminal; where they stand: data/things.json, a copy of parts/trees_lamps/cais_things.json
    async full(eye) { const my = ++job, [g, wood, bits, box, ...paving] = await Promise.all([...['part', 'trees_near', 'small'].map(n => kit.load(`cais_do_sodre/${n}.glb`, { join: n === 'part' })), kit.load('cais_platforms/room.glb', { join: true }), kit.load('trees_lamps/cais_things.glb'), kit.load('trees_lamps/cais_bikes.glb'), ...spread(kit, ground, cds(ground, feet))]); await rows.full(eye); if (gone || my !== job) return [g, wood, bits, box, ...paving].forEach(free); g.traverse(o => { const r = o.isMesh && /_([wsp])$/.exec(o.material.name)?.[1]; if (r) parts[r].near.push(o); }); glaze(g, { across: 20, defines: kit.defines }); real = [g, wood, bits, box, ...paving]; room = box; room.visible = behind(); scene.add(g, box, ...paving); trees.take(wood); small.take(bits); sides(eye ?? eye0); trees.set(eye ?? eye0, true); small.set(eye ?? eye0, true); },
    light() { job++; trees.drop(); small.drop(); real?.forEach(free); real = room = null; rows.light(); for (const q of Object.values(parts)) { q.near = []; q.set = q.on = false; for (const o of q.light) o.visible = true; } trees.set(eye0, false); },
    update(eye) { const a = rows.update(eye), b = real && trees.set(eye, true), d = real && small.set(eye, true), c = dark(), e = real && sides(eye); return !!(a || b || c || d || e); },
    dispose() { gone = true; this.light(); rows.dispose(); free(light); free(trees.group); free(small.group); free(forest); scene.remove(curb); curb.geometry.dispose(); curb.material.dispose(); },
  };
}
