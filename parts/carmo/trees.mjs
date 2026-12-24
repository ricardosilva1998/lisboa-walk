// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/carmo/trees.mjs   trees.glb: only the three jacarandas of the Largo out of Rossio's parts/trees_lamps/part.glb (16.7 MB with lamps, benches and the other trees). Run again when that file changes.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { prune } from '@gltf-transform/functions'; import assert from 'node:assert'; import { statSync } from 'node:fs';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), at = f => new URL(f, import.meta.url).pathname, doc = await io.read(at('../trees_lamps/part.glb'));
for (const n of doc.getRoot().listNodes()) if (n.getMesh() && !/^jacaranda_kerb\d_/.test(n.getName())) n.dispose();
await doc.transform(prune({ keepAttributes: true, keepExtras: true })); assert.equal(doc.getRoot().listMeshes().length, 6, 'three crowns and three trunks');
await io.write(at('trees.glb'), doc); console.log('trees.glb', (statSync(at('trees.glb')).size / 1e6).toFixed(2), 'MB,', doc.getRoot().listMaterials().map(m => m.getName()).join(' '));
