// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Ribeira das Naus in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in". Trees are the kinds of Cais do Sodré, from its files.
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { addDockWater } from './water.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const FLOOR = /^cds_ground_(asphalt|sett|calcada|loose|grass|steps)/, NEAR = 32, MID = 110;      // metres from which a tree shows its middle and far shape

// Trees: every kind is there in three levels, one InstancedMesh per mesh. set(eye) deals the copies out again after 6 m of walking.
export function addTrees(places) {
  const kinds = {}, at = new THREE.Vector3(), turn = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), size = new THREE.Vector3(), m = new THREE.Matrix4(), all = new THREE.Group(), NAME = /^([a-z]+)_(near|mid|far)_/;
  let last = null;
  function take(group) { group.traverse(o => {      // a file with some of the levels
    const [, kind, level] = NAME.exec(o.name) ?? NAME.exec(o.parent?.name) ?? []; if (!o.isMesh || !places[kind]?.length) return;
    const many = new THREE.InstancedMesh(o.geometry, o.material, places[kind].length); many.castShadow = level !== 'far'; many.receiveShadow = true; many.name = o.name; many.frustumCulled = false; many.count = 0; all.add(many); ((kinds[kind] ??= { near: [], mid: [], far: [] })[level]).push(many);
  }); last = null; }
  function drop() { for (const k of Object.values(kinds)) for (const l of ['near', 'mid']) { for (const o of k[l]) { all.remove(o); o.dispose(); } k[l] = []; } last = null; }
  return { group: all, take, drop, set(eye, near) {      // near: also the two better levels
    if (last && last.near === near && Math.hypot(eye.x - last.x, eye.z - last.z) < 6) return false; last = { x: eye.x, z: eye.z, near };
    for (const [kind, levels] of Object.entries(kinds)) {
      const n = { near: 0, mid: 0, far: 0 };
      for (const [x, y, z, w, s] of places[kind]) {
        const d = Math.hypot(x - eye.x, -y - eye.z), level = !near || d > MID ? 'far' : d > NEAR ? 'mid' : 'near'; m.compose(at.set(x, z, -y), turn.setFromAxisAngle(up, w * Math.PI / 180), size.setScalar(s)); for (const o of levels[level]) o.setMatrixAt(n[level], m); n[level]++;
      }
      for (const level in n) for (const o of levels[level]) { o.count = n[level]; o.instanceMatrix.needsUpdate = true; }
    }
    return true;
  } };
}

export async function addRibeiraDasNaus(scene, kit) {
  const [houses, walk, light, forest, feet] = await Promise.all([json('./data/houses.json'), json('./data/walk.json'), kit.load('ribeira_das_naus/far.glb', { join: true }), kit.load('cais_do_sodre/trees_far.glb'), kit.load('ribeira_das_naus/floor.glb')]);
  const kinds = {}; feet.traverse(o => { const k = o.isMesh && FLOOR.exec(o.material.name); if (k) kinds[o.material.name] = k[1]; });
  const rows = houses.length ? addRows(scene, houses) : { walls: [], full() {}, light() {}, update: () => false, dispose() {} }, trees = addTrees(walk.trees), eye0 = new THREE.Vector3(-270, 0, 800);
  trees.take(forest); trees.set(eye0, false); scene.add(light, trees.group);
  const free = g => kit.drop(g); let real = null, dock = null, job = 0, gone = false;
  return {
    ground: kit.floor(feet, FLOOR, kinds), walls: [...rows.walls, ...walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))], posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) {
      const my = ++job, [g, wood] = await Promise.all([kit.load('ribeira_das_naus/part.glb', { join: true }), kit.load('cais_do_sodre/trees_near.glb')]); await rows.full(eye); if (gone || my !== job) return [g, wood].forEach(free);
      real = [g, wood]; scene.add(g); trees.take(wood); light.visible = false; trees.set(eye ?? eye0, true); dock = addDockWater(g, kit);
    },
    light() { job++; dock?.dispose(); dock = null; trees.drop(); real?.forEach(free); real = null; rows.light(); light.visible = true; trees.set(eye0, false); },
    update(eye, dt) { dock?.update(eye, dt); const a = rows.update(eye), b = real && trees.set(eye, true); return !!(a || b); },
    dispose() { gone = true; this.light(); rows.dispose(); free(light); free(trees.group); free(forest); free(feet); },
  };
}
