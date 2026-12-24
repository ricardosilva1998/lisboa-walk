// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Mosteiro dos Jerónimos for views from far away (from about 60 m): two draw calls, one small picture. far.glb is made by build.py -- --far.
//   import { addFarJeronimos } from '/parts/jeronimos/far.js';  const jeronimos = await addFarJeronimos(scene);      // stands in its place; jeronimos.visible = false hides it
// Long wing with its four turrets, church, bell tower, transept, choir and the blocks round the courts; no ground.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export async function addFarJeronimos(scene, { url = '/parts/jeronimos/far.glb' } = {}) {
  const group = new THREE.Group(), stone = [], plain = [];
  let map;
  group.name = 'jeronimos far';
  (await new GLTFLoader().loadAsync(url)).scene.traverse((o) => {
    if (!o.isMesh) return;
    if (o.material.map) { map = o.material.map; stone.push(o.geometry); } else { o.geometry.deleteAttribute('uv'); plain.push(o.geometry); }
  });
  for (const [list, more] of [[stone, { map }], [plain, {}]]) {
    const mesh = new THREE.Mesh(mergeGeometries(list), new THREE.MeshLambertMaterial({ vertexColors: true, ...more }));
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
  }
  scene.add(group);
  return group;
}
