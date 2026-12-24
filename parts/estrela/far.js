// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Basilica da Estrela for views from far away: church, convent, garden buildings and ground, one draw call per material. far.glb: church.py --far, floor.glb: ground.py.
//   import { addFarEstrela } from '/parts/estrela/far.js';  const estrela = await addFarEstrela(scene);      // stands in its place; the detailed place hides it
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export async function addFarEstrela(scene) {
  const all = new THREE.Group(); all.name = 'estrela far';
  for (const { scene: g } of await Promise.all(['far', 'floor'].map(n => new GLTFLoader().loadAsync(`/parts/estrela/${n}.glb`)))) all.add(g);
  all.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  scene.add(all); return all;
}
