// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/sao_roque/front.check.mjs      the front builder: faces look outwards, sizes are right
import assert from 'node:assert'; import * as THREE from 'three'; import { Front, meshes } from './front.js';
const f = new Front([0, 0], [10, 0], 5).wall('w', [[0, 0], [10, 0], [10, 8], [0, 8]], [{ s: 5, z: 1, w: 2, h: 3, arch: 1 }]), m = Object.fromEntries(meshes([f], {}, 't').map((o) => [o.name, o.geometry]));
const area = (g) => { const p = g.attributes.position, a = new THREE.Vector3(), b = a.clone(), c = a.clone(), s = a.clone(); for (let i = 0; i < p.count; i += 3) { a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1).sub(a); c.fromBufferAttribute(p, i + 2).sub(a); s.add(b.cross(c).multiplyScalar(.5)); } return s; };
const w = area(m.t_w), hole = 4 + Math.PI / 2; assert(Math.abs(w.z - (80 - hole)) < .05 && w.z > 0, 'wall faces the street (south, +z), hole cut: ' + w.z); // street south of a front that runs east
m.t_w.computeBoundingBox(); assert.deepEqual([m.t_w.boundingBox.min.y, m.t_w.boundingBox.max.y], [5, 13]);
const s = m.t_stone, c = new THREE.Vector3(5, 7.5, 0); let inward = 0, all = 0; for (let i = 0; i < s.attributes.position.count; i += 3) { const p = new THREE.Vector3().fromBufferAttribute(s.attributes.position, i), n = new THREE.Vector3().fromBufferAttribute(s.attributes.normal, i); if (Math.abs(n.z) > .1 || Math.max(...[0, 1, 2].map((k) => s.attributes.position.getZ(i + k))) > .001) continue; all++; if (n.dot(c.clone().sub(p).setZ(0)) > 0) inward++; }
assert(all && inward === all, `reveals look into the opening: ${inward} of ${all}`); console.log('ok');
