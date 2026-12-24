// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Every kind of shadow shader the town needs, worn once by a shape without area while the loading picture is up. three.js makes a shadow shader only when the first such thing throws a shadow, and the browser stops the walk for it: 60 to 100 ms each (24 December). Found with WHO=1 in parts/sky/cache/w/quiet.mjs over four walks.
import * as THREE from 'three';
const { FrontSide: F, DoubleSide: D } = THREE;
const KINDS = [      // picture, cut out by it, side, copies (2: each with a colour of its own)
  [1, 1, D, 0], [1, 1, D, 1], [1, 1, D, 2], [1, 1, F, 0],
  // everything that is not cut out shares ONE shadow material, and three.js looks at its side and picture only when copies follow a single thing or the other way round: so these go in turns, else a kind is left out and made in the middle of the walk (136 and 84 ms, 24 December)
  ...[1, 0].flatMap(picture => [[F], [D], [F, F]].flatMap(([side, shadowSide]) => [[picture, 0, side, 1, shadowSide], [picture, 0, side, 0, shadowSide]]))];      // F, F: throws its shadow with its front, as the simple city's arch
export function casters() {
  const all = new THREE.Group(), map = new THREE.DataTexture(new Uint8Array(4).fill(255), 1, 1), shape = new THREE.BufferGeometry(); map.needsUpdate = true;
  shape.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)); shape.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(9).fill(1), 3)); shape.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(6), 2));
  for (const [picture, cut, side, copies, shadowSide = null] of KINDS) {
    const m = new THREE.MeshBasicMaterial({ map: picture ? map : null, alphaTest: cut ? .5 : 0, side, shadowSide, colorWrite: false, depthWrite: false }), o = copies ? new THREE.InstancedMesh(shape, m, 1) : new THREE.Mesh(shape, m); if (copies === 2) o.setColorAt(0, new THREE.Color(1, 1, 1));
    o.castShadow = true; o.frustumCulled = false; all.add(o); }
  return all;      // taken out of the scene again, but never disposed: the shaders would go with it
}
