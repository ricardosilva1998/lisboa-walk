// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Riverside from Cais do Sodré to Santos in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (ground, carries the walking; object "far": plain quay and houses), far trees. full(): near.glb and the better trees.
import * as THREE from 'three';
import { glaze } from '../windows/glass.js';
import { lay } from '../ground/lay.js';
import { age } from '../ground/age.js';
import { addBandeira } from '/parts/bandeira/near.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const KINDS = { road: 'asphalt', paving: 'calcada', sett: 'sett', yard: 'calcada', green: 'grass', gravel: 'loose', track: 'loose', bank: 'calcada' }, FLOOR = /^santos_(floor_|coping5)/, NEAR = 26, MID = 85;      // metres from which a tree shows its middle and far shape

// Ground floors: a shop display at most every 24 m of wall, some bright halls behind the tall doors, else rooms with curtains and blinds; lamps and tables in the two river restaurants and the kiosk of the garden square
const every = (w, m) => { const s = w.x * w.along[0] + w.y * w.along[1]; return s - m * Math.floor(s / m); }, low = w => w.w > 2.02 && w.w < 2.18 && w.h > 2.35;
const windows = (g, defines) => glaze(g, { across: 60, match: /^santos_glass$/, defines, room: w => !low(w) ? '' : w.h < 2.9 && every(w, 23.7) < 3.2 ? 'shop' : w.h > 2.9 && every(w, 31) < 9 ? 'hall' : '' }) + glaze(g, { across: 60, match: /^santos_shopglass$/, defines, room: w => w.x < -1002 || Math.hypot(w.x + 835.8, w.y + 490.1) < 3 ? 'restaurant' : 'shop' });

// Trees: every kind in three levels, one InstancedMesh per mesh; dealt out again after 6 m of walking. From parts/cais_do_sodre/near.js, which does not export it.
function addTrees(places) {
  const kinds = {}, at = new THREE.Vector3(), turn = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), size = new THREE.Vector3(), m = new THREE.Matrix4(), all = new THREE.Group(), NAME = /^([a-z]+)_(near|mid|far)_/; let last = null;
  return {
    group: all,
    take(group) { group.traverse(o => {
      const [, kind, level] = NAME.exec(o.name) ?? NAME.exec(o.parent?.name) ?? []; if (!o.isMesh || !places[kind]) return;
      const many = new THREE.InstancedMesh(o.geometry, o.material, places[kind].length); many.castShadow = level !== 'far'; many.receiveShadow = true; many.name = o.name; many.frustumCulled = false; many.count = 0; all.add(many); ((kinds[kind] ??= { near: [], mid: [], far: [] })[level]).push(many);
    }); last = null; },
    drop() { for (const k of Object.values(kinds)) for (const l of ['near', 'mid']) { for (const o of k[l]) { all.remove(o); o.dispose(); } k[l] = []; } last = null; },
    set(eye, near) {
      if (last && last.near === near && Math.hypot(eye.x - last.x, eye.z - last.z) < 6) return false; last = { x: eye.x, z: eye.z, near };
      for (const [kind, levels] of Object.entries(kinds)) {
        const n = { near: 0, mid: 0, far: 0 };
        for (const [x, y, z, w, s] of places[kind]) { const d = Math.hypot(x - eye.x, -y - eye.z), level = !near || d > MID ? 'far' : d > NEAR ? 'mid' : 'near'; m.compose(at.set(x, z, -y), turn.setFromAxisAngle(up, w * Math.PI / 180), size.setScalar(s)); for (const o of levels[level]) o.setMatrixAt(n[level], m); n[level]++; }
        for (const level in n) for (const o of levels[level]) { o.count = n[level]; o.instanceMatrix.needsUpdate = true; }
      }
      return true;
    },
  };
}
export async function addSantos(scene, kit) {
  const [walk, places, { outline }, floor, wood] = await Promise.all([json('./data/walk.json'), json('./data/trees.json'), json('./place.json'), kit.load('santos/floor.glb'), kit.load('cais_do_sodre/trees_far.glb')]);
  lay(floor, { outline, walls: walk.walls.map(([ax, ay, bx, by]) => ({ ax, ay, bx, by })), posts: walk.posts.map(([x, y, r]) => ({ x, y, r })), use: .8, only: /^santos_floor_(road|sett|paving)$/ });      // dirt at walls, kerbs and posts; then old age: relaid pieces, hollows, oil, moss (parts/ground)
  age(floor, { only: /^santos_floor_road$/, turn: -5, relaid: .8, oil: .6, sunk: .5 }); age(floor, { only: /^santos_floor_sett$/, turn: 17, relaid: .8, sunk: .7, oil: .5, moss: .4 }); age(floor, { only: /^santos_floor_paving$/, turn: 38, relaid: .7, sunk: .6 });
  windows(floor, kit.defines); const kinds = {}; floor.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = KINDS[o.material.name.slice(13)] ?? 'calcada'; });
  const ground = kit.floor(floor, FLOOR, kinds), plain = floor.getObjectByName('far'), trees = addTrees(places), start = new THREE.Vector3(-1200, 0, 560); trees.take(wood); trees.set(start, false); scene.add(floor, trees.group); let real = null, statue = null, job = 0, gone = false;
  const free = g => kit.drop(g);
  return {
    ground, walls: walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), posts: [...walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), ...Object.values(places).flat().map(([x, y, z]) => ({ x, y, r: .16, z0: z - .3, z1: z + 2.4 }))],
    async full(eye) { const my = ++job, all = await Promise.all([kit.load('santos/near.glb'), kit.load('cais_do_sodre/trees_near.glb')]); if (gone || my !== job) return all.forEach(free); real = all; windows(all[0], kit.defines); scene.add(all[0]);
      addBandeira(scene, { look: m => Object.assign(m.defines ??= {}, kit.defines) }).then(s => gone || my !== job ? s.dispose() : statue = s, e => console.error('monument', e));      // Sá da Bandeira: only with the real thing, the light version has no triangles left for it. place.json names its two files for publish/build.py
      trees.take(all[1]); plain.visible = false; trees.set(eye ?? start, true); },
    light() { job++; statue?.dispose(); statue = null; trees.drop(); real?.forEach(free); real = null; plain.visible = true; trees.set(start, false); },
    update(eye) { statue?.update(eye); return !!real && trees.set(eye, true); },
    dispose() { gone = true; this.light(); trees.group.removeFromParent(); trees.group.children.forEach(o => o.dispose()); free(floor); free(wood); },
  };
}
