// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import * as THREE from 'three';
import { rim } from '../props/skin.js';
import { addStadium } from '../stadium_kit/near.js';

// Worn edge of city's lawn along the foot of the white steps (our border, points 65 and 66 of place.json; level to 2 cm). The lawn itself is city's, so the edge is laid on two strips of its own that are never drawn. Lawn on the left of the line
const FOOT = [[.76, 5474.58], [-25.38, 5445.64]], LEVEL = 70.41;
function lawnEdge() {
  const [[ax, ay], [bx, by]] = FOOT, l = Math.hypot(bx - ax, by - ay), n = [-(by - ay) / l, (bx - ax) / l], root = new THREE.Group();
  for (const [name, a, b] of [['foot_lawn', 0, 1.5], ['foot_path', -1.5, 0]]) root.add(new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([[ax, ay, a], [bx, by, a], [bx, by, b], [ax, ay, b]].flatMap(([x, y, d]) => [x + n[0] * d, LEVEL, -(y + n[1] * d)]), 3)).setIndex([0, 1, 2, 0, 2, 3]), new THREE.MeshBasicMaterial({ name })));
  const edge = rim(root, { lines: [FOOT] }); root.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); return edge;
}
export async function addAlvalade(scene, kit) {
  const place = await addStadium(scene, kit, 'alvalade', import.meta.url, { cars: true }), edge = lawnEdge(); scene.add(edge);
  return { ...place, dispose() { edge.removeFromParent(); edge.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); place.dispose(); } };
}
