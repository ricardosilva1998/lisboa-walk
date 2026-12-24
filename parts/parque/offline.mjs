// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Loads a part's GLB in node without its pictures, as parts/alcantara/near.check.mjs does.
import { readFileSync } from 'node:fs'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
export const PARTS = new URL('../', import.meta.url);
globalThis.fetch = async u => { const b = readFileSync(new URL(String(u).replace(/^\/parts\//, ''), PARTS)); return { ok: true, json: async () => JSON.parse(b) }; };
const bare = o => { if (Array.isArray(o)) return o.map(bare); if (o && typeof o === 'object') return Object.fromEntries(Object.entries(o).filter(([k]) => !/Texture$|^images$|^textures$|^samplers$/.test(k)).map(([k, v]) => [k, bare(v)])); return o; };
export async function load(path, { dress } = {}) {
  const f = readFileSync(new URL(path, PARTS)), n = f.readUInt32LE(12), j = Buffer.from(JSON.stringify(bare(JSON.parse(f.subarray(20, 20 + n))))), pad = Buffer.concat([j, Buffer.alloc(-j.length & 3, 32)]), head = Buffer.alloc(20), rest = f.subarray(20 + n);
  head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(20 + pad.length + rest.length, 8); head.writeUInt32LE(pad.length, 12); head.write('JSON', 16); const all = Buffer.concat([head, pad, rest]);
  const { scene } = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(all.buffer.slice(all.byteOffset, all.byteOffset + all.length), ''); dress?.(scene); return scene;
}
