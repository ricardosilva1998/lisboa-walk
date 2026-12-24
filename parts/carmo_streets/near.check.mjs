// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/carmo_streets/near.check.mjs      the backs of E2 and E3, cut at Rua Áurea's back wall; the lift's steps, tread by tread against parts/lift/part.glb
import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { floorOf } from '../../app/places.js'; import { flights, westOf } from './near.js';
const all = JSON.parse(readFileSync(new URL('data/bodies.json', import.meta.url))), edge = (g, k) => [g.p[k], g.p[(k + 1) % g.p.length]].flat().join(), area = p => p.reduce((s, a, k) => { const b = p[(k + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0) / 2;
for (const id of ['96295426', '96295449']) {
  const g = all.find(b => b.id === id), c = westOf(g, -56.5); assert(c.p.every(p => p[0] <= -56.5)); assert(area(c.p) > 0 && area(c.p) < area(g.p)); assert.deepEqual(c.front.map(k => edge(c, k)).sort(), g.front.map(k => edge(g, k)).sort(), 'the fronts are the same edges');
  assert.equal(c.p.filter((p, k) => p[0] === -56.5 && c.p[(k + 1) % c.p.length][0] === -56.5 && !c.front.includes(k)).length, 1, 'one cut edge, with a wall'); assert.deepEqual(westOf(g, 0).p, g.p);
}
// the lift's floor as the walk reads it (loaded without pictures, as in parts/lift/near.check.mjs)
globalThis.self ??= globalThis; const b = readFileSync(new URL('../lift/part.glb', import.meta.url)), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)); for (const k of ['images', 'textures', 'samplers', 'extensionsUsed', 'extensionsRequired']) delete j[k]; j.materials = j.materials.map((m) => ({ name: m.name }));
let s = Buffer.from(JSON.stringify(j)); s = Buffer.concat([s, Buffer.alloc((4 - s.length % 4) % 4, 32)]); const head = Buffer.alloc(20); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(20 + s.length + b.length - 20 - n, 8); head.writeUInt32LE(s.length, 12); head.write('JSON', 16);
const glb = Buffer.concat([head, s, b.subarray(20 + n)]), { scene } = await new GLTFLoader().parseAsync(glb.buffer.slice(glb.byteOffset, glb.byteOffset + glb.length), ''), lift = floorOf(scene, /^lift_(floor|cheq|stone)/);
let seen = 0, off = []; for (const y of [-172.6, -173.6, -174.7, -179.3, -180.2, -181.1]) for (let x = -79.9; x < -58; x += .05) { const a = flights(x, y, 7), l = lift(x, y, 7); if (!a && (!l || l.z < 1.7)) continue; seen++; if (!a || !l || Math.abs(a.z - l.z) > .03) off.push([x.toFixed(2), y, a?.z, l?.z]); }
console.log(seen, 'places on the steps,', off.length, 'differ', off.slice(0, 4)); assert(seen > 2000 && off.length < seen * .1, 'our steps are the lift\'s (single points at the worn noses may differ)');
console.log('ok');
