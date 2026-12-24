// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Cordoaria Nacional for views from away: one draw call, one picture. far.glb is made by build.py -- --far.
//   import { addFarCordoaria } from '/parts/cordoaria/far.js';  const cordoaria = await addFarCordoaria(scene);      // stands in its place; cordoaria.visible = false hides it
// Whole block between Avenida da Índia, Rua da Junqueira, Travessa das Galeotas and Rua Mécia Mouzinho de Albuquerque; no ground, no trees. Of the simple city it replaces every house in x -4960 to -4555, y -390 to -268 whose middle lies in that block.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export async function addFarCordoaria(scene, { url = '/parts/cordoaria/far.glb' } = {}) {
  let body;
  (await new GLTFLoader().loadAsync(url)).scene.traverse((o) => (body = o.isMesh ? o : body));
  const { map } = body.material;
  map.anisotropy = 8; // the long wings are seen at a flat angle
  body.material = new THREE.MeshLambertMaterial({ map, vertexColors: true });
  body.name = 'cordoaria far';
  body.castShadow = body.receiveShadow = true;
  scene.add(body);
  return body;
}
