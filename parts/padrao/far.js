// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Padrão dos Descobrimentos in Belém with its square, compass rose, quay and pier, for views from away (from about 60 m): made by far.py and art.py. One mesh, two draw calls.
//   import { addFarPadrao, PADRAO } from '/parts/padrao/far.js';  const padrao = await addFarPadrao(scene);      // in its place in the city; padrao.visible = false hides it
// It brings its own ground: hide the simple city's ground, trees and houses inside PADRAO.outline.
import * as THREE from 'three';

// ground this place brings, in project metres (x east, y north); the same as ground.py
export const PADRAO = {
  outline: [
    [-6236, -347], [-6200, -350.6], [-6185, -352.4], [-6172, -354.3], [-6160, -355.2], [-6150, -356], [-6124, -358.6], [-6100, -361.4], [-6076, -363.6], [-6052, -365.2], [-6040, -366],
    [-6034.5, -364.6], [-6031, -361], [-6029.6, -356], [-6030.4, -351], [-6033.6, -347.2], [-6038.5, -345.6],
    [-6046, -345.2], [-6124.5, -338.2], [-6129.4, -337.6], [-6131, -335.6], [-6133.2, -250], [-6132.2, -247], [-6129.4, -245.6], [-6040, -251],
    [-6040, -232.29], [-6050, -231.47], [-6100, -227.21], [-6150, -222.81], [-6200, -218.25], [-6204.5, -217.83],
    [-6203.7, -234], [-6197.4, -234.5], [-6192.2, -241.2], [-6209.6, -317.2], [-6230.7, -315.3], [-6231.7, -325.4], [-6236, -325],
  ],
};
const [WEST, SOUTH, WIDE, HIGH] = [-6240, -372, 214, 160.5]; // what far.webp covers

export async function addFarPadrao(scene, { url = '/parts/padrao/far.bin', picture = '/parts/padrao/far.webp', defines = {} } = {}) {
  const [answer, map] = await Promise.all([fetch(url), new THREE.TextureLoader().loadAsync(picture)]);
  if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
  const data = await answer.arrayBuffer(),
    [corners, indices, first, paved] = new Uint32Array(data, 0, 4),
    position = new Float32Array(data, 16, corners * 3);
  // colours are stored as seen on a screen, three.js counts with light
  const colours = Float32Array.from(new Uint8Array(data, 16 + corners * 12, corners * 4), (v, i) => (i % 4 === 3 ? 1 : (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  const uv = new Float32Array(corners * 2);
  for (let i = 0; i < corners; i++) {
    uv[2 * i] = (position[3 * i] - WEST) / WIDE;
    uv[2 * i + 1] = (-position[3 * i + 2] - SOUTH) / HIGH;
  }
  const solid = new THREE.BufferGeometry();
  solid.setAttribute('position', new THREE.BufferAttribute(position, 3));
  solid.setAttribute('color', new THREE.BufferAttribute(colours, 4));
  solid.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  solid.setIndex(new THREE.BufferAttribute(new Uint32Array(data, 16 + corners * 16, indices), 1));
  solid.addGroup(0, first, 0);
  solid.addGroup(first, paved, 1);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 8;
  // the walk's soft sun only knows MeshStandardMaterial
  const padrao = new THREE.Mesh(solid, [{ vertexColors: true }, { map }].map((m) => new THREE.MeshStandardMaterial({ ...m, flatShading: true, roughness: 0.9 })));
  padrao.material.forEach((m) => Object.assign(m.defines, defines));
  padrao.name = 'padrao far';
  padrao.castShadow = padrao.receiveShadow = true;
  scene.add(padrao);
  return padrao;
}
