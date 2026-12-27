// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/ground/rails.check.mjs     rails.js without a browser: the patch fits three.js' own shader, goes on once, and Alecrim's painted rails really pass the mask (27 December: modelled face down, so not one of them turned to steel)
import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import * as THREE from 'three'; import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { rails } from './rails.js';
const mesh = name => { const m = new THREE.Mesh(new THREE.PlaneGeometry(), new THREE.MeshStandardMaterial({ vertexColors: true })); m.material.name = name; return m; }, root = new THREE.Group().add(mesh('a_rail'), mesh('a_asphalt'));
assert.deepEqual(rails(root), ['a_rail']); assert.deepEqual(rails(root), [], 'twice on one material');
const s = { vertexShader: THREE.ShaderLib.standard.vertexShader, fragmentShader: THREE.ShaderLib.standard.fragmentShader, uniforms: {} }; root.children[0].material.onBeforeCompile(s); assert.match(s.fragmentShader, /float steel = 1\./);
const tint = [.17, .17, .175], painted = new THREE.Group().add(mesh('cds_paint')), t = { ...s, vertexShader: THREE.ShaderLib.standard.vertexShader, fragmentShader: THREE.ShaderLib.standard.fragmentShader }; rails(painted, { only: /^cds_paint$/, tint }); painted.children[0].material.onBeforeCompile(t);
const [from, to] = t.fragmentShader.match(/smoothstep\(([.\d]+), ([.\d]+), distance\(vColor/).slice(1).map(Number), flat = +t.fragmentShader.match(/step\(([.\d]+), vRailUp\)/)[1], way = /vRailUp = abs\(/.test(t.vertexShader) ? Math.abs : y => y;
// the numbers in the file, with the page's own decoder
await MeshoptDecoder.ready; const f = readFileSync(new URL('../alecrim/part.glb', import.meta.url)), n = f.readUInt32LE(12), j = JSON.parse(f.subarray(20, 20 + n)), bin = new Uint8Array(f).subarray(28 + n), seen = new Map();
function read(i) {
  const a = j.accessors[i], v = j.bufferViews[a.bufferView], x = v.extensions?.EXT_meshopt_compression, size = { VEC3: 3, VEC4: 4 }[a.type], [T, top] = { 5120: [Int8Array, 127], 5121: [Uint8Array, 255], 5122: [Int16Array, 32767], 5123: [Uint16Array, 65535], 5126: [Float32Array, 1] }[a.componentType]; let raw = bin.subarray(v.byteOffset ?? 0), step = v.byteStride ?? size * T.BYTES_PER_ELEMENT;
  if (x) { if (!seen.has(v)) { const out = new Uint8Array(x.count * x.byteStride); MeshoptDecoder.decodeGltfBuffer(out, x.count, x.byteStride, bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength), x.mode, x.filter); seen.set(v, out); } raw = seen.get(v); step = x.byteStride; }
  return Array.from({ length: a.count }, (_, k) => { const o = (a.byteOffset ?? 0) + k * step; return Array.from(new T(raw.slice(o, o + size * T.BYTES_PER_ELEMENT).buffer), c => c / top); });
}
let all = 0, steel = 0;
for (const p of j.meshes.find(m => m.name === 'cds_ground_floor').primitives) { if (j.materials[p.material].name !== 'cds_paint') continue; const c = read(p.attributes.COLOR_0), up = read(p.attributes.NORMAL); c.forEach((q, i) => { all++; if (Math.hypot(...tint.map((v, k) => q[k] - v)) < (from + to) / 2 && way(up[i][1] / Math.hypot(...up[i])) > flat) steel++; }); }
assert.ok(all > 1000, 'no rails found in the file'); assert.ok(steel / all > .95, `only ${steel} of ${all} rail points turn to steel`); console.log(`RAILS OK, ${steel} of ${all} points of Alecrim's rails are steel`);
