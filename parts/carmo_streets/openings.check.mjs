// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/carmo_streets/openings.check.mjs      the painted ground-floor openings: right heights, on the street, facing it, under the triangle limit
import { readFileSync } from 'node:fs'; import assert from 'node:assert'; import * as THREE from 'three';
const { prepare } = await import('../chiado/rows.js'), { lightHouses } = await import('./openings.js'), read = n => JSON.parse(readFileSync(new URL(`data/${n}.json`, import.meta.url)));
let tris = 0, all = 0;
for (const name of ['houses', 'special']) {
  const list = prepare(read(name)), { geometry: g, facts } = lightHouses(list, {}), p = g.attributes.position, n = g.attributes.normal, i = g.index.array, v = [0, 1, 2].map(() => new THREE.Vector3()), m = new THREE.Vector3(); tris += i.length / 3; assert(p.array.every(Number.isFinite), 'broken numbers'); assert(Math.max(...i) < p.count);
  const added = facts.reduce((s, f) => s + f.tris, 0); for (let k = i.length - 3 * added; k < i.length; k += 3) { v.forEach((q, j) => q.fromBufferAttribute(p, i[k + j])); const c = v[1].sub(v[0]).cross(v[2].sub(v[0])); if (c.length() > 1e-6) assert(c.dot(m.fromBufferAttribute(n, i[k])) > 0, 'an opening looks into the house'); }
  for (const f of facts) { all += f.heights.length; for (const h of f.heights) assert(h >= 2.45 && h <= (f.id.startsWith('W3') ? 5.9 : 3.21), `${f.id}: an opening of ${h.toFixed(2)} m`); console.log(f.id.padEnd(12), f.heights.map(h => h.toFixed(1)).join(' '), '|', f.tris, 'triangles'); }
}
const floor = 2638; assert(tris + floor < 20000); console.log('good:', all, 'openings; light version', tris + floor, 'of 20,000 triangles, houses', tris);
