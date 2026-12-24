// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Parque Eduardo VII for views from the avenue and from above: ground, hedges, houses, pillars and flag in one mesh, its trees as plain crowns in a second; 49,000 triangles, 2 draws. far.glb is made by build.py.
//   import { addFarParque } from '/parts/parque/far.js';  const parque = await addFarParque(scene);      // stands in its place; it brings its own ground, so the simple city's ground, trees and houses inside place.json have to go (far/data/hide.json, "stands")
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export async function addFarParque(scene, { url = '/parts/parque/far.glb' } = {}) {
  const all = new THREE.Group(); all.name = 'parque far'; all.add((await new GLTFLoader().loadAsync(url)).scene);
  all.traverse(o => { if (o.isMesh) { o.receiveShadow = true; o.castShadow = o.isInstancedMesh; } }); scene.add(all); return all;
}
