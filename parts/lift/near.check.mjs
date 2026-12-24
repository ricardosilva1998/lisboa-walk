// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/lift/near.check.mjs   loads part.glb without pictures and deals the castings out as the walk does: right numbers, floors where one walks, triangles for each view
import assert from 'node:assert'; import { readFileSync } from 'node:fs'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { addLift, deal } from './near.js'; import { floorOf } from '../../app/places.js';
globalThis.self ??= globalThis;
const b = readFileSync(new URL('part.glb', import.meta.url)), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n));
for (const k of ['images', 'textures', 'samplers', 'extensionsUsed', 'extensionsRequired']) delete j[k];
j.materials = j.materials.map(m => ({ name: m.name, alphaMode: m.alphaMode }));
let s = Buffer.from(JSON.stringify(j)); s = Buffer.concat([s, Buffer.alloc((4 - s.length % 4) % 4, 32)]);
const head = Buffer.alloc(20); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(20 + s.length + b.length - 20 - n, 8); head.writeUInt32LE(s.length, 12); head.write('JSON', 16);
const glb = Buffer.concat([head, s, b.subarray(20 + n)]), { scene } = await new GLTFLoader().parseAsync(glb.buffer.slice(glb.byteOffset, glb.byteOffset + glb.length), '');
const floor = floorOf(scene, /^lift_(floor|cheq|stone)/), turn = deal(scene), parts = []; scene.traverse(o => o.isMesh && parts.push(o));
const tri = o => (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3 * (o.isInstancedMesh ? o.count : 1), sum = () => parts.filter(o => o.visible).reduce((a, o) => a + tri(o), 0), places = parts.filter(o => o.name === 'lift iron').map(o => o.instanceMatrix.count);
for (const o of parts.filter(o => /^lift (iron|card)$/.test(o.name))) { const { min, max } = o.boundingBox.clone().applyMatrix4(o.matrixWorld); assert(min.x > -90 && max.x < -45 && min.y > 0 && max.y < 48, `${o.name}: its box lies at ${min.toArray().map(Math.round)}, the page then loads its picture too small`); }
assert(parts.every(o => !/^lift_(iron|card)/.test(o.name)), 'a casting was left behind');
for (const [name, x, y, z] of [['street', -33, -179, 1.6], ['platform', -52, -172, 33], ['walkway', -80, -177, 33], ['middle deck', -62, -180.4, 37.5], ['top deck', -63, -178, 42], ['far away', 100, -100, 2]]) {
  turn(new THREE.Vector3(x, z, -y)); const iron = parts.filter(o => o.name === 'lift iron'), card = parts.filter(o => o.name === 'lift card');
  iron.forEach((o, i) => assert.equal(o.count + card[i].count, places[i], 'every place has exactly one form')); console.log(name.padEnd(12), Math.round(sum()), 'triangles,', iron.reduce((a, o) => a + o.count, 0), 'castings in iron');
}
for (const [name, x, y, want] of [['walkway', -80, -177, 31.30], ['platform', -52, -174.5, 31.28], ['middle deck', -62, -180.3, 35.84], ['top deck', -60, -177.5, 40.29], ['terrace', -51.5, -179.5, 1.55]]) { const f = floor(x, y, want + 1); assert(f && Math.abs(f.z - want) < .03, `${name}: floor ${f?.z}, want ${want}`); }
await addLift(new THREE.Group(), { load: async (f, { dress }) => (dress(scene), scene) }); const roof = parts.filter(o => o.material.name === 'lift_eave'); assert(roof.length && roof.every(o => o.material.side === THREE.DoubleSide), 'the ceiling of the walkway is seen from below');
console.log('OK');
