// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Elevador de Santa Justa for views from far away (from about 60 m): one draw call for the iron, one for the arcades, two for railings and wire net. far.glb is made by build.py -- --far.
//   import { addFarLift } from '/parts/lift/far.js';  const lift = await addFarLift(scene);      // stands in its place; showFar(false) takes it away
// Tower, terrace with its stairs, walkway and concrete pillar. Of the simple city it replaces the map ways 115238861 and 446066424 (houses) and 75860315, 75860317, 289859187, 289859188 (steps and terrace).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const farLift = new THREE.Group(), // all of the far lift; hangs in spot
  spot = new THREE.Group(); // 'lift far', what the scene holds
// near.js takes it away while the detailed place stands: the same steps twice at one height, and two railings shining through each other.
// Taken out, not made invisible: when a neighbour goes to rest, app/places.js makes every far landmark visible again that was switched off meanwhile. Works before the far lift has come, too
export const showFar = (on) => void (on ? spot.add(farLift) : farLift.removeFromParent());
showFar(true);
export async function addFarLift(scene, { url = '/parts/lift/far.glb' } = {}) {
  const lift = farLift,
    solid = [];
  spot.name = 'lift far';
  (await new GLTFLoader().loadAsync(url)).scene.traverse((o) => {
    if (!o.isMesh) return;
    if (/orn/.test(o.material.name)) {
      const mesh = new THREE.Mesh(o.geometry, new THREE.MeshLambertMaterial({ map: o.material.map, side: THREE.DoubleSide }));      // arcades and bands with their relief painted in
      mesh.castShadow = mesh.receiveShadow = true;
      return void lift.add(mesh);
    }
    if (o.material.map) {
      const mesh = new THREE.Mesh(o.geometry, new THREE.MeshLambertMaterial({ map: o.material.map, transparent: true, depthWrite: false, side: THREE.DoubleSide }));
      mesh.receiveShadow = true;
      return void lift.add(mesh);
    }
    const { position, normal } = o.geometry.attributes,
      colour = new Float32Array(position.count * 3);
    for (let i = 0; i < colour.length; i += 3) o.material.color.toArray(colour, i);
    solid.push(new THREE.BufferGeometry().setAttribute('position', position).setAttribute('normal', normal).setAttribute('color', new THREE.BufferAttribute(colour, 3)).setIndex(o.geometry.index));
  });
  const body = new THREE.Mesh(mergeGeometries(solid), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));      // the arcade plates have no edges, seen from behind they must not vanish
  body.castShadow = body.receiveShadow = true;
  lift.add(body);
  scene.add(spot);
  return lift; // also when it is taken away: far/tiles.js reads the ground from it
}
