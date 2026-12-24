// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Convento do Carmo for views from far away (from about 60 m): two draw calls, one small picture. far.glb is made by build.py -- --far.
//   import { addFarCarmo } from '/parts/carmo/far.js';  const carmo = await addFarCarmo(scene);      // stands in its place; showFar(false) takes it away
// Church, chapels, clock front, bell tower and churchyard. Of the simple city it replaces the church house, map way 96301719.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const carmo = new THREE.Group(), spot = new THREE.Group();      // all of the far convent; it hangs in spot, 'carmo far', which the scene holds
// near.js takes it away while the detailed square stands, or its shut doors stand in the open ones. Taken out, not made invisible (as parts/lift/far.js): when a neighbour goes to rest,
// app/places.js makes every far landmark visible again that was switched off meanwhile. Works before the far convent has come, too
export const showFar = (on) => void (on ? spot.add(carmo) : carmo.removeFromParent());
showFar(true);
export async function addFarCarmo(scene, { url = '/parts/carmo/far.glb' } = {}) {
  const stone = [], plain = [];
  let map;
  spot.name = 'carmo far';
  (await new GLTFLoader().loadAsync(url)).scene.traverse((o) => {
    if (!o.isMesh) return;
    if (o.material.map) { map = o.material.map; stone.push(o.geometry); } else { o.geometry.deleteAttribute('uv'); plain.push(o.geometry); }
  });
  for (const [list, more] of [[stone, { map }], [plain, {}]]) {
    // Lambert: a standard material takes its sky light from Rossio's surroundings, which come last. Until then its shaded side was black
    const mesh = new THREE.Mesh(mergeGeometries(list), new THREE.MeshLambertMaterial({ vertexColors: true, ...more }));
    mesh.castShadow = mesh.receiveShadow = true;
    carmo.add(mesh);
  }
  scene.add(spot);
  return carmo; // also when it is taken away: far/tiles.js reads the ground from it
}
