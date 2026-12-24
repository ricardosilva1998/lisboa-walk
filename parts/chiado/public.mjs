// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/chiado/public.mjs      <name>_public.glb beside every glb with brand_ nodes: those meshes and their pictures taken out (publish/build.py takes these). Run by pack.sh
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, rmSync } from 'node:fs';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { prune } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const dir = new URL('glb/', import.meta.url).pathname, head = f => { const b = readFileSync(f); return JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))); };
const brand = o => o.name?.startsWith('brand_');
for (const n of readdirSync(dir).filter(n => n.endsWith('.glb') && !n.endsWith('_public.glb'))) {
  const out = dir + n.replace('.glb', '_public.glb'); rmSync(out, { force: true });
  if (!head(dir + n).nodes.some(brand)) continue;
  const doc = await io.read(dir + n), before = doc.getRoot().listTextures().map(t => t.getName());
  for (const node of doc.getRoot().listNodes().filter(x => x.getName().startsWith('brand_'))) { node.getMesh()?.listPrimitives().forEach(p => p.dispose()); node.getMesh()?.dispose(); node.dispose(); }
  await doc.transform(prune({ keepAttributes: true, keepLeaves: true })); await io.write(out, doc);
  const j = head(out), left = doc.getRoot().listTextures().map(t => t.getName());
  assert(!j.nodes.some(brand) && !(j.meshes ?? []).some(brand), out + ' still holds brand_');
  console.log(`${n}: pictures out [${before.filter(t => !left.includes(t))}] kept [${left}] materials [${(j.materials ?? []).map(m => m.name)}]`);
}
