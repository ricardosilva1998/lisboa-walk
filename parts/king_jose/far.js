// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// King José I on his horse in the middle of Praça do Comércio, for views from away (from about 60 m): made by far.py. One mesh, one draw call.
//   import { addFarKing } from '/parts/king_jose/far.js';  const king = await addFarKing(scene);      // in its place in the city; king.visible = false hides it
// It has no ground: it stands about 0.7 m into the city's own ground.
import * as THREE from 'three';

export async function addFarKing(scene, { url = '/parts/king_jose/far.bin' } = {}) {
  const answer = await fetch(url);
  if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
  const data = await answer.arrayBuffer(),
    [corners, indices] = new Uint32Array(data, 0, 2);
  // colours are stored as seen on a screen, three.js counts with light
  const colours = Float32Array.from(new Uint8Array(data, 16 + corners * 12, corners * 4), (v, i) => (i % 4 === 3 ? 1 : (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  const solid = new THREE.BufferGeometry();
  solid.setAttribute('position', new THREE.BufferAttribute(new Float32Array(data, 16, corners * 3), 3));
  solid.setAttribute('color', new THREE.BufferAttribute(colours, 4));
  solid.setIndex(new THREE.BufferAttribute(new Uint32Array(data, 16 + corners * 16, indices), 1));
  const king = new THREE.Mesh(solid, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }));
  king.name = 'king_jose far';
  king.castShadow = king.receiveShadow = true;
  scene.add(king);
  return king;
}
