// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// MAAT, Tejo power station, their quay, jetties and footbridge for views from far away (from about 60 m): three draw calls, no picture. far.glb is made by build.py -- --far.
//   import { addFarMaat } from '/parts/maat/far.js';  const maat = await addFarMaat(scene);      // stands in its place; near.js swaps its pieces 'maat far museum', 'maat far station', 'maat far ground'
// It brings its own ground between the river and z = -10.3: what of the simple city it replaces is in NOTES.md.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export async function addFarMaat(scene, { url = '/parts/maat/far.glb' } = {}) {
  const maat = new THREE.Group(),
    paint = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85 }); // not Lambert: the detailed walk lights only this kind
  maat.name = 'maat far';
  (await new GLTFLoader().loadAsync(url)).scene.traverse((o) => {
    if (!o.isMesh) return;
    const mesh = new THREE.Mesh(o.geometry, paint);
    mesh.name = o.name.replace('maat_', 'maat far ');
    mesh.castShadow = mesh.receiveShadow = true;
    maat.add(mesh);
  });
  scene.add(maat);
  return maat;
}
