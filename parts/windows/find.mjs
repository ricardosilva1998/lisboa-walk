// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/windows/find.mjs parts/x/part.glb ...      what glaze() finds in a model: windows, panes, sizes, per material. No browser, no pictures
import { readFileSync } from 'node:fs'; import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'; import { panesOf, PANES } from './glass.js';
export async function bare(file) {      // the shapes without their pictures
  const b = readFileSync(file), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)); j.materials = (j.materials ?? []).map(m => ({ name: m.name })); delete j.textures; delete j.images; delete j.samplers; j.extensionsUsed = j.extensionsUsed?.filter(e => !/texture|webp|materials/i.test(e)); j.extensionsRequired = j.extensionsRequired?.filter(e => !/texture|webp|materials/i.test(e));
  let t = Buffer.from(JSON.stringify(j)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]); const rest = b.subarray(20 + n), head = Buffer.alloc(20); b.copy(head, 0, 0, 20); head.writeUInt32LE(20 + t.length + rest.length, 8); head.writeUInt32LE(t.length, 12); const all = Buffer.concat([head, t, rest]);
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder); return (await loader.parseAsync(all.buffer.slice(all.byteOffset, all.byteOffset + all.length), '')).scene;
}
if (import.meta.url === new URL(process.argv[1], 'file://' + process.cwd() + '/').href) for (const f of process.argv.slice(2)) {
  const g = await bare(f), found = new Map(); g.updateMatrixWorld(true);
  g.traverse(o => { if (!o.isMesh || !/glass|pane|window/i.test(o.material.name)) return; const r = panesOf(o), a = r.geometry.attributes.awin, w = [], h = []; for (let i = 0; i < a.count; i += 3) { w.push(a.getZ(i)); h.push(a.getW(i)); } const s = q => q.sort((x, y) => x - y), e = found.get(o.material.name) ?? { windows: 0, panes: 0, w: [], h: [], draws: 0 }; e.windows += r.windows; e.panes += r.panes; e.w.push(...w); e.h.push(...h); e.draws++; found.set(o.material.name, e); s(e.w); s(e.h); });
  console.log(f); for (const [n, e] of found) { const m = (q, p) => q[Math.floor((q.length - 1) * p)].toFixed(2); console.log(`  ${PANES.test(n) ? 'taken' : 'left '} ${n}: ${e.windows} windows, ${e.panes} panes, ${e.draws} draws; width ${m(e.w, .1)} to ${m(e.w, .9)}, height ${m(e.h, .1)} to ${m(e.h, .9)} m`); }
}
