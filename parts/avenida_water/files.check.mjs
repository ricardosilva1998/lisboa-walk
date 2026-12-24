// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/avenida_water/files.check.mjs: the four files open in three.js and stand where avenida expects them
import fs from 'node:fs'; import assert from 'node:assert'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
globalThis.self = globalThis; const AT = { west: [-237.10, 578.44, 10.15], east: [-197.48, 591.64, 9.21] }, dir = new URL('.', import.meta.url);
console.error = () => {}; // node cannot decode the pictures; everything else is read as in the browser
for (const n of ['west', 'west_far', 'east', 'east_far']) {
  const b = fs.readFileSync(new URL(`${n}.glb`, dir)), g = await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), ''), names = []; g.scene.updateMatrixWorld(true);
  g.scene.traverse((o) => { if (o.isMesh) { names.push(o.material.name + (o.material.userData.flow ? ' flow ' + o.material.userData.flow : '')); assert(o.material.vertexColors); const i = o.geometry.index; assert(Math.max(...i.array) < o.geometry.attributes.position.count); } });
  const box = new THREE.Box3().setFromObject(g.scene), [x, y, z] = AT[n.slice(0, 4)], c = box.getCenter(new THREE.Vector3()); assert(Math.hypot(c.x - x, -c.z - y) < 1 && Math.abs(box.min.y - z) < .6 && box.max.y - z > 4 && box.max.y - z < 5, n); console.log(n, names.join(', '), 'height', (box.max.y - z).toFixed(2), 'foot', (box.min.y - z).toFixed(2));
}
