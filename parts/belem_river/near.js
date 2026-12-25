// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Belém river front between MAAT and the Padrão in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addBelemRiver(scene, kit)   at once: floor.glb (carries the walking), marks_far.glb and things.glb (trees; from afar only those east of x -5250, which Junqueira sees from close by).  full(): near.glb and the shared boats (parts/boats) at our berths
import * as THREE from 'three';
import { lay } from '../ground/lay.js';
import { addBoats } from '../boats/addBoats.js';
import { glaze } from '../windows/glass.js';
import { belemWalls } from '../walls/riverside.js';
import { wearModel } from '../walls/wear.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^belemr_floor_(asphalt|sett|calcada|loose|grass|steps)/;

function dry(m) {      // what swims never goes under: without the dark green tide mark that parts/river/water.js puts on everything standing in the river
  const make = m.onBeforeCompile, key = m.customProgramCacheKey(), whole = THREE.ShaderChunk.opaque_fragment, at = whole.lastIndexOf('#ifdef OPAQUE'); if (at < 0) return; m.needsUpdate = true;
  m.customProgramCacheKey = () => `dry ${key}`; m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', whole.slice(at)); };
}
function painted(root) {      // river station: clean white paint with a trace of wear. Panes of the canopy: clear glass
  wearModel(root, o => o.material.name === 'belemr_paint' ? { much: .12, kind: 'plaster', ground: -6.65 } : null);
  root.traverse(o => { if (o.isMesh && o.material.name === 'belemr_clear') { Object.assign(o.material, { transparent: true, opacity: .2, alphaTest: 0, depthWrite: false }); o.castShadow = false; } });
}
function stretches(root, size = 250) {      // copies in groups by stretch of the river front: the camera and the sun maps leave out those they do not see
  const M = new THREE.Matrix4(), sets = []; root.traverse(o => { if (o.isInstancedMesh) sets.push(o); });
  for (const o of sets) {
    const by = new Map(); for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, M); const k = Math.floor(M.elements[12] / size); by.has(k) ? by.get(k).push(i) : by.set(k, [i]); }
    for (const list of by.values()) { const m = new THREE.InstancedMesh(o.geometry, o.material, list.length); list.forEach((i, n) => { o.getMatrixAt(i, M); m.setMatrixAt(n, M); }); m.castShadow = o.castShadow; m.receiveShadow = o.receiveShadow; m.layers.mask = o.layers.mask; m.name = o.name; m.userData.east = M.elements[12] > -5250; m.applyMatrix4(o.matrix); o.parent.add(m); }
    o.removeFromParent(); o.dispose();
  }
}

const flat = eye => ({ x: eye.x, y: -eye.z });      // the page gives the camera's position, the boats want metres east and north
export async function addBelemRiver(scene, kit) {
  const [place, solid, berths, floor, marks, trees] = await Promise.all([json('./place.json'), json('./data/solid.json'), json('./data/berths.json'), kit.load('belem_river/floor.glb'), kit.load('belem_river/marks_far.glb'), kit.load('belem_river/things.glb', { join: true })]);
  const kinds = {}; floor.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const walls = solid.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), posts = solid.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), ground = kit.floor(floor, FLOOR, kinds), far = [floor, marks]; scene.add(...far, trees); let real, ships, twin;
  stretches(trees); const leaves = all => trees.traverse(o => { if (o.isInstancedMesh) o.visible = all || o.userData.east; }); leaves(false);
  const alone = on => { let top = scene; while (top.parent) top = top.parent; twin ??= top.getObjectByName('belem_river far'); if (twin) twin.visible = !on; }; alone(true);
  let job = 0, gone = false; const drop = () => { if (!real) return; scene.remove(ships.group); ships.dispose(); real.forEach(g => kit.drop(g)); real = ships = undefined; };
  return {
    ground, walls, posts,
    async full(eye) {
      const my = ++job, got = await Promise.all([kit.load('belem_river/near.glb', { join: false, dress: g => { belemWalls(g); painted(g); return lay(g, { outline: place.outline, walls, posts }); } }), addBoats(kit, berths)]);
      if (gone || my !== job) { got.pop().dispose(); got.forEach(g => kit.drop(g)); return; }
      got[0].traverse(o => { if (o.isMesh && /plank|swim/.test(o.material.name) && !o.material.userData.dry) { o.material.userData.dry = true; dry(o.material); } });      // jetties and the ferry's landing stage swim, they never go under
      glaze(got[0], { across: 100, defines: kit.defines });      // rooms behind the panes and the sky in them
      drop(); ships = got.pop(); real = got; if (eye) ships.update(flat(eye)); scene.add(got[0], ships.group); far.forEach(g => g.visible = false); leaves(true);
    },
    light() { job++; drop(); far.forEach(g => g.visible = true); leaves(false); },
    update(eye) { alone(true); if (eye) ships?.update(flat(eye)); },
    dispose() { gone = true; this.light(); alone(false); [...far, trees].forEach(g => kit.drop(g)); scene.remove(trees); },
  };
}
