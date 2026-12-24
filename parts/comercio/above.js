// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Praça do Comércio with its arch for views from the sky, 400 m and more: 0.5 MB, true heights. Made by above.py and ../arch/above.py.
//   import { addAboveComercio } from '/parts/comercio/above.js';  const square = await addAboveComercio(scene);      // take it out: square.removeFromParent()
// It stands instead of the simple city inside `outline` of place.json, and instead of 'comercio far', 'arch far' and the detailed square.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { matt } from './far.js';

export async function addAboveComercio(scene, { load = async (f) => (await new GLTFLoader().loadAsync('/parts/' + f)).scene } = {}) {
  const [square, arch] = await Promise.all([load('comercio/above.glb'), load('arch/above.glb')]),
    group = new THREE.Group();
  group.name = 'comercio above';
  arch.position.y = -6.35;
  for (const part of [square, arch])
    part.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = !/floor/.test(o.material.name);
      o.receiveShadow = true;
      if (o.material.map) o.material.map.anisotropy = 8;
      if (/fronts/.test(o.material.name)) matt(o.material);
    });
  group.add(square, arch);
  scene.add(group);
  return group;
}
