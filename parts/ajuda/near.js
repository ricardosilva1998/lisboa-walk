// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Palacio da Ajuda, Torre do Galo and the Jardim Botanico in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: smooth ground with walls (carries the walking), palace, tower and houses from the far version, trees from afar. full(): real ground with stairs and hedges, palace, statues, near trees
import * as THREE from 'three';
import { addTrees } from '../alcantara/trees.js';
import { meet } from '../comercio/near.js';
import { ajuda as windows } from '../windows/zones.js';

// written out one by one: publish/build.py looks for these lines
export const PARTS = [
  (kit) => kit.load('ajuda/floor.glb', { join: true }),
  (kit) => kit.load('ajuda/palace.glb', { join: true }),
  (kit) => kit.load('ajuda/figures.glb', { join: true }),
  (kit) => kit.load('cais_do_sodre/trees_near.glb'),
  (kit) => kit.load('trees_lamps/kit_cypress.glb'),
];
export const FLOOR = /^aj_(stone|court|flag|asphalt|sett|calcada|floor_gravel|grass|soil|ramp)/; // aj_steps, aj_wall and the caps of the walls are only looked at
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
const named = (g, re) => { const out = []; g.traverse((o) => { if (o.isMesh && re.test(o.material.name)) out.push(o); }); return out; };

// the cypress of the shared kit (9 m, slim; ours are 2.8 m wide in photo 262) on our places from the laser: [x, y, z of the foot, height]
function cypresses(wood, places) {
  let one; wood.traverse((o) => { if (o.isMesh && (o.name === 'cypress' || o.parent.name === 'cypress')) one = o; }); if (!one) throw new Error('ajuda: kit_cypress.glb has no cypress');
  const all = new THREE.InstancedMesh(one.geometry, one.material, places.length), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  places.forEach(([x, y, z, h], i) => all.setMatrixAt(i, new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), q.setFromAxisAngle(up, i * 1.7), new THREE.Vector3(1.8, h / 9, 1.8))));
  all.name = 'ajuda_cypress'; all.castShadow = all.receiveShadow = true; all.computeBoundingSphere(); return all;
}
export async function addAjuda(scene, kit) {
  const [walk, places, tall, light, above, far] = await Promise.all([json(new URL('./walk.json', import.meta.url)), json(new URL('./trees.json', import.meta.url)), json(new URL('./data/cypress.json', import.meta.url)), kit.load('ajuda/floor_light.glb', { join: true }), kit.load('ajuda/above.glb'), kit.load('cais_do_sodre/trees_far.glb')]);
  above.traverse((o) => { if (o.name === 'ground') o.visible = false; }); // the far version's own ground: ours lies there now
  meet(light, walk.open, kit.ground);
  const trees = addTrees(places), smooth = kit.floor(light, FLOOR);
  trees.take(far);
  scene.add(light, above, trees.group);
  let real = [], ground = smooth, job = 0, over = false, twin;
  const alone = (on) => { let top = scene; while (top.parent) top = top.parent; twin ??= top.getObjectByName('ajuda far'); if (twin) twin.visible = !on; }; alone(true); // the far version of far/above.js is away while we stand
  const free = (g) => kit.drop(g);
  return {
    ground: (x, y, top) => ground(x, y, top),
    walls: walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) {
      const my = ++job, got = await Promise.all(PARTS.map((load) => load(kit)));
      if (over || my !== job) return got.forEach(free);
      meet(got[0], walk.open, kit.ground);
      ground = kit.floor(got[0], FLOOR);
      for (const o of named(got[0], /^aj_ramp/)) o.visible = false; // one walks on it, one sees the steps
      const slim = cypresses(got[4], tall.places); got[4].clear(); got[4].add(slim);
      windows(got[1], kit.defines);
      real = got;
      trees.take(got[3]);
      trees.set(eye, true);
      scene.add(got[0], got[1], got[2], got[4]);
      light.visible = above.visible = false;
    },
    light() { job++; ground = smooth; trees.drop(); real.forEach(free); real = []; light.visible = above.visible = true; },
    update(eye) { alone(true); return trees.set(eye, real.length > 0); },
    dispose() { over = true; alone(false); this.light(); free(light); free(above); free(far); scene.remove(trees.group); },
  };
}
