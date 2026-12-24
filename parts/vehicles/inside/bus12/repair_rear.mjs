// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// repair.mjs <old.glb> <new.glb>: the rear wall of the 12 m bus takes the calm strip of pale plastic (that of the ceiling cover) once over its whole face, instead of the
// scuffed foot-of-the-wall picture repeated up to the ceiling. Only one block of the file changes (TEXCOORD_0 of the inside); all others keep their bytes, later ones move.
import { MeshoptDecoder as D, MeshoptEncoder as E } from 'meshoptimizer'; import { readFileSync, writeFileSync } from 'node:fs'; import assert from 'node:assert';
await D.ready; await E.ready; const b = readFileSync(process.argv[2]), n = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n), M = 'EXT_meshopt_compression';
const node = g.nodes.find(q => q.name === 'in_body'), p = g.meshes[node.mesh].primitives.find(q => g.materials[q.material].name === 'inside');
const view = i => g.bufferViews[g.accessors[i].bufferView].extensions[M], open = i => { const v = view(i), o = new Uint8Array(v.count * v.byteStride); D.decodeGltfBuffer(o, v.count, v.byteStride, bin.subarray(v.byteOffset, v.byteOffset + v.byteLength), v.mode, v.filter); return o; };
const A = p.attributes, P = new Int16Array(open(A.POSITION).buffer), raw = open(A.TEXCOORD_0), U = new Uint16Array(raw.buffer), I = new Uint32Array(open(p.indices).buffer);
// place in metres: all nodes above in_body included
const chain = []; for (let k = g.nodes.indexOf(node); k >= 0; k = g.nodes.findIndex(q => q.children?.includes(k))) chain.push(g.nodes[k]);
const at = i => { let v = [0, 1, 2].map(k => Math.max(-1, P[i * 4 + k] / 32767)); for (const q of chain) { assert(!q.rotation && !q.matrix); v = v.map((x, k) => x * (q.scale?.[k] ?? 1) + (q.translation?.[k] ?? 0)); } return v; };
const px = i => [U[i * 2] / 65535 * 2048, U[i * 2 + 1] / 65535 * 2048], rear = new Set(), others = new Set(); let faces = 0;
for (let t = 0; t < I.length; t += 3) { const T = [I[t], I[t + 1], I[t + 2]], ok = T.every(i => { const [u, v] = px(i), [, , z] = at(i); return u < 402 && v > 904 && v < 1306 && Math.abs(z - 5.77) < .012; }); faces += ok; T.forEach(i => (ok ? rear : others).add(i)); }
const shared = [...rear].filter(i => others.has(i)); assert.equal(shared.length, 0); const W = [...rear].map(at), lo = k => Math.min(...W.map(w => w[k])), hi = k => Math.max(...W.map(w => w[k])), [x0, x1, y0, y1] = [lo(0), hi(0), lo(1), hi(1)];
for (const i of rear) { const [x, y] = at(i); U[i * 2] = Math.round((968 + 132 * (y - y0) / (y1 - y0)) / 2048 * 65535); U[i * 2 + 1] = Math.round((910 + 388 * (x - x0) / (x1 - x0)) / 2048 * 65535); }      // the strip lies on its side: long way across the bus
const v = view(A.TEXCOORD_0), head = bin[v.byteOffset], enc = E.encodeGltfBuffer(raw, v.count, v.byteStride, v.mode, head & 15), back = new Uint8Array(raw.length); D.decodeGltfBuffer(back, v.count, v.byteStride, enc, v.mode, v.filter); assert(Buffer.compare(back, raw) === 0); assert.equal(enc[0], head);
const pad = k => (k + 3) & ~3, from = v.byteOffset, end = pad(from + v.byteLength), shift = pad(enc.length) - (end - from); v.byteLength = enc.length;
for (const q of g.bufferViews) { const w = q.extensions?.[M] ?? q; if (w.buffer === 0 && w.byteOffset > from) w.byteOffset += shift; }
const body = Buffer.concat([bin.subarray(0, from), enc, Buffer.alloc(pad(enc.length) - enc.length), bin.subarray(end, g.buffers[0].byteLength)]); g.buffers[0].byteLength = body.length;
let j = Buffer.from(JSON.stringify(g)); j = Buffer.concat([j, Buffer.alloc(pad(j.length) - j.length, 32)]); const tail = Buffer.alloc(pad(body.length) - body.length), H = Buffer.alloc(20), B = Buffer.alloc(8);
H.write('glTF', 0); H.writeUInt32LE(2, 4); H.writeUInt32LE(28 + j.length + body.length + tail.length, 8); H.writeUInt32LE(j.length, 12); H.write('JSON', 16); B.writeUInt32LE(body.length + tail.length, 0); B.write('BIN\0', 4);
writeFileSync(process.argv[3], Buffer.concat([H, j, B, body, tail])); console.log({ faces, corners: rear.size, x0, x1, y0, y1, head, oldBlock: end - from, newBlock: enc.length, shift });
