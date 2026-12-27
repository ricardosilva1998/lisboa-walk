// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Where two places meet in the road, their edges are cut 1 to 3 cm apart and the sky shows through: a bright line across the street. A strip of asphalt close under both edges, all lines in one draw:
//   import { seam } from '../ground/seam.js';   scene.add(seam([[[x, y, height], ...], ...]));      height: of the ground at the line, 12 mm above the strip; or [x, y, height left, height right] of both floors at the strip's edges, 4 mm above it: closer, so nobody looks under the far floor from a distance
import * as THREE from 'three';
export function seam(lines, from = -.05, to = .1) {      // metres to the right and to the left of the line
  const pos = [], idx = [];
  for (const line of lines) {
    const first = pos.length / 3;
    line.forEach(([x, y, z, zr], i) => {
      const a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), left = [-(b[1] - a[1]) / l, (b[0] - a[0]) / l];
      for (const [d, h] of zr === undefined ? [[from, z - .012], [to, z - .012]] : [[from, zr - .004], [to, z - .004]]) pos.push(x + left[0] * d, h, -(y + left[1] * d));
    });
    for (let i = 0; i + 1 < line.length; i++) idx.push(...[0, 2, 1, 1, 2, 3].map(k => first + 2 * i + k));
  }
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: 'seam_asphalt', color: '#474745', roughness: .9 })); m.name = 'seam'; m.receiveShadow = true; return m;
}
