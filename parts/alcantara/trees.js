// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Trees of the riverside: the shared files of cais_do_sodre, three levels a kind. addTrees: from parts/cais_do_sodre/near.js (23 December; not exported there), plus tall: from afar only trees of that height.
import * as THREE from 'three';
const NEAR = 32, MID = 110, TALL = 16;      // metres from which a tree shows its middle and far shape; from afar smaller trees stay away
export function addTrees(places) {      // places: { kind: [[x, y, z, turn in degrees, size, height], ...] }
  const kinds = {}, at = new THREE.Vector3(), turn = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), size = new THREE.Vector3(), m = new THREE.Matrix4(), all = new THREE.Group(), NAME = /^([a-z]+)_(near|mid|far)_/; let last = null;
  const take = group => { group.traverse(o => {      // a file with some of the levels
    const [, kind, level] = NAME.exec(o.name) ?? NAME.exec(o.parent?.name) ?? []; if (!o.isMesh || !places[kind]) return;
    const many = new THREE.InstancedMesh(o.geometry, o.material, places[kind].length); many.castShadow = level !== 'far'; many.receiveShadow = true; many.name = o.name; many.frustumCulled = false; many.count = 0; all.add(many); ((kinds[kind] ??= { near: [], mid: [], far: [] })[level]).push(many);
  }); last = null; };
  const drop = () => { for (const k of Object.values(kinds)) for (const l of ['near', 'mid']) { for (const o of k[l]) { all.remove(o); o.dispose(); } k[l] = []; } last = null; };
  return { group: all, take, drop, set(eye, near) {      // near: also the two better levels
    if (last && last.near === near && Math.hypot(eye.x - last.x, eye.z - last.z) < 6) return false; last = { x: eye.x, z: eye.z, near };
    for (const [kind, levels] of Object.entries(kinds)) {
      const n = { near: 0, mid: 0, far: 0 };
      for (const [x, y, z, w, s, h] of places[kind]) {
        if (!near && h < TALL) continue;
        const d = Math.hypot(x - eye.x, -y - eye.z), level = !near || d > MID ? 'far' : d > NEAR ? 'mid' : 'near'; m.compose(at.set(x, z, -y), turn.setFromAxisAngle(up, w * Math.PI / 180), size.setScalar(s)); for (const o of levels[level]) o.setMatrixAt(n[level], m); n[level]++;
      }
      for (const level in n) for (const o of levels[level]) { o.count = n[level]; o.instanceMatrix.needsUpdate = true; }
    }
    return true;
  } };
}
