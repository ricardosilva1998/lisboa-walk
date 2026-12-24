// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// An upright stone face at the edge of a place where the ground beside it is higher or lower and has none of its own (else one looks under the paving). Data: OUT=<file> node parts/ground/cache/riser.mjs <place>.
// const strip = await addStrip(scene, 'rocha_west'); in dispose(): strip.dispose()
import * as THREE from 'three';
export async function addStrip(scene, name, color = 0x8d877c) {
  const r = await fetch(new URL(`./${name}.json`, import.meta.url)); if (!r.ok) throw new Error(`ground/${name}.json: ${r.status}`);
  const P = [], g = new THREE.BufferGeometry(); for (const [ax, ay, bx, by, al, ah, bl, bh] of await r.json()) { const a = [ax, al, -ay], b = [bx, bl, -by], c = [bx, bh, -by], d = [ax, ah, -ay]; P.push(...a, ...c, ...b, ...a, ...d, ...c); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color, roughness: .9 })); m.name = `ground_strip_${name}`; m.receiveShadow = true; scene.add(m);
  return { mesh: m, dispose() { scene.remove(m); g.dispose(); m.material.dispose(); } };
}
