// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// São Vicente de Fora for views from far away: the light church, monastery and their ground, one draw call per material. far.glb and floor.glb are made by build.py.
//   import { addFarSaoVicente } from '/parts/sao_vicente/far.js';  const saoVicente = await addFarSaoVicente(scene);      // stands in its place; the detailed place hides it
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export async function addFarSaoVicente(scene) {
  const all = new THREE.Group(); all.name = 'sao_vicente far';
  for (const { scene: g } of await Promise.all(['far', 'floor'].map((n) => new GLTFLoader().loadAsync(`/parts/sao_vicente/${n}.glb`)))) all.add(g);
  all.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  scene.add(all); return all;
}
