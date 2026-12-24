// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/ground/strew.test.mjs     strips, dashes and zebras without a browser
import assert from 'node:assert'; import * as THREE from 'three'; import { strew, strips, dashes, zebra, parallel } from './strew.js';
const slope = (x, y) => x < 0 || x > 100 ? null : { z: .05 * x + (y > 5 ? .14 : 0) };      // a street that climbs 5 %, a kerb of 14 cm at y 5
const area = p => { let a = 0; for (let i = 0; i < p.length; i += 9) { const u = [p[i + 3] - p[i], p[i + 5] - p[i + 2]], v = [p[i + 6] - p[i], p[i + 8] - p[i + 2]]; a += -(u[0] * v[1] - u[1] * v[0]) / 2; } return a; };      // positive: faces up
let s = strips(slope, [{ path: [[10, 0], [30, 0]], width: 2 }]); assert(Math.abs(area(s.position) - 40) < 1e-6); for (let i = 0; i < s.position.length; i += 3) assert(Math.abs(s.position[i + 1] - .05 * s.position[i] - .008) < 1e-6);
s = strips(slope, [{ path: [[10, 0], [30, 0], [30, 4]], width: 1 }]); assert(Math.abs(area(s.position) - 24) < 1e-6);      // a corner: neither hole nor overlap
s = strips(slope, [{ path: [[10, 0], [10, 8]], width: 1 }]); assert(area(s.position) < 7.6 && area(s.position) > 6);      // nothing hangs over the kerb
s = strips(slope, [{ path: [[90, 0], [110, 0]], width: 1 }]); assert(Math.abs(area(s.position) - 10) < 1.01);      // stops where the floor ends
s = strips(slope, zebra([20, -4], [20, 4], { wear: .9 })); assert(Math.abs(area(s.position) - 16) < 1e-6 && Math.min(...s.color) < .5 && Math.min(...s.color) > .32);      // worn bars are grey, never holed
const d = dashes([[0, 0], [10, 0], [10, 10]], 2, 3); assert.equal(d.length, 4); assert.deepEqual(d[2], [[10, 0], [10, 2]]);
const z = zebra([20, -4], [20, 4]); assert.equal(z.length, 8); assert(z.every(q => q.path.every(p => Math.abs(p[1]) < 4)) && Math.abs(z[0].path[0][0] - z[0].path[1][0]) > 3.99);
assert.deepEqual(parallel([[0, 0], [10, 0], [10, 10]], 1).map(p => p.map(v => +v.toFixed(6))), [[0, 1], [9, 1], [9, 10]]);
const g = new THREE.Group(), m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({ name: 'ground_floor_calcada_pale' })); g.add(m); let after = 0; strew(slope, [{ path: [[1, 0], [9, 0]], width: 3 }], { then: () => after++ })(g); assert(after === 1 && m.geometry.attributes.normal.getY(0) > .99 && Math.abs(m.geometry.attributes.uv.getX(1) - 1 / 3) < 1e-6);
console.log('STREW OK');
{ // a piece cut out of a floor: right size, follows the slope, leaves the wall alone; either way round the outline
  const T = await import('three'), { strips } = await import('./strew.js'), g = new T.Mesh(new T.PlaneGeometry(10, 10, 3, 3).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ name: 'x_floor' })), wall = new T.Mesh(new T.PlaneGeometry(10, 10), g.material), root = new T.Group().add(g, wall); { const p = g.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, p.getX(i) * .1); }
  for (const area of [[[-2, -1], [2, -1], [2, 1], [-2, 1]], [[-2, 1], [2, 1], [2, -1], [-2, -1]]]) { const { position: p } = strips(() => null, [{ area, of: root, only: /floor/ }]); let m = 0; for (let i = 0; i < p.length; i += 9) { const a = (p[i + 5] - p[i + 2]) * (p[i + 6] - p[i]) - (p[i + 3] - p[i]) * (p[i + 8] - p[i + 2]); if (a < 0) throw new Error('upside down'); m += a / 2; } for (let i = 0; i < p.length; i += 3) if (Math.abs(p[i + 1] - p[i] * .1 - .008) > 1e-6) throw new Error('off the slope'); if (Math.abs(m - 8) > 1e-6) throw new Error(`area ${m}`); }
  console.log('INLAY OK');
}
