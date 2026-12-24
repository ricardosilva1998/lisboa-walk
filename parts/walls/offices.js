// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Stone slabs with joints, runs below the sills and a dirty foot that follows the slope, for the office fronts of parts/avenida/modern.js. No picture to download, no triangle and no draw more:
//   const pair = modern(list, stone, glass); offices(pair[0], list);      stone: a material without pictures. Each mesh gets a copy of it, with the runs of its own houses; the copy goes when the mesh's geometry goes
import * as THREE from 'three';
import { clothe } from './surfaces.js';
export function offices(mesh, fronts) {
  const at = fronts.flatMap(({ a, b, z }) => z.map((h, i) => { const u = i / (z.length - 1); return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, h]; })), known = new Map();
  const foot = (x, y) => { const k = Math.round(x) * 1e5 + Math.round(y); if (!known.has(k)) { let far = 1e9, z = 0; for (const p of at) { const d = (p[0] - x) ** 2 + (p[1] - y) ** 2; if (d < far) { far = d; z = p[2]; } } known.set(k, z); } return known.get(k); };      // pavement of the nearest front
  const m = mesh.material.clone(); m.defines = { ...mesh.material.defines }; m.name = 'av_office'; mesh.material = m;      // clone() forgets the defines, and with them the page's sun shadow
  const root = new THREE.Group(); root.add(mesh); clothe(root, [{ of: m.name, look: 'office_slabs', kind: 'stone', much: .35, mine: true, foot }]); mesh.removeFromParent();
  mesh.geometry.addEventListener('dispose', () => m.dispose()); return mesh;
}
