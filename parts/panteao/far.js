// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Panteão Nacional for views from far away: the light church and its platform, one draw call per material. far.glb and floor.glb are made by make.sh.
//   import { addFarPanteao } from '/parts/panteao/far.js';  const panteao = await addFarPanteao(scene);      // stands in its place; the detailed place hides it
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export async function addFarPanteao(scene) {
  const all = new THREE.Group(); all.name = 'panteao far';
  all.userData.within = 6; // far/tiles.js: on this hill you walk on our floor even 6 m off the city's ground (platform over the retaining wall), and never under it
 
  for (const { scene: g } of await Promise.all(['far', 'floor'].map((n) => new GLTFLoader().loadAsync(`/parts/panteao/${n}.glb`)))) all.add(g);
  all.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  scene.add(all); return all;
}
