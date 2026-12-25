// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer'; import { dequantize } from '@gltf-transform/functions';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }); await MeshoptDecoder.ready;
const pts = [[-44.52, 381.01], [-44.14, 379.82]], dir = process.argv[2];
import { readdirSync } from 'node:fs';
for (const p of ['restauradores', 'sao_domingos', 'avenida', 'lavra', 'sidewalk', 'trees_lamps']) { let l; try { l = readdirSync(`${dir}/${p}`).filter(f => f.endsWith('.glb') && !f.includes('_far')); } catch { continue; }
 for (const f of l) { let d; try { d = await io.read(`${dir}/${p}/${f}`); await d.transform(dequantize()); } catch (e) { console.log(p, f, 'not read', e.message.slice(0, 60)); continue; }
  for (const n of d.getRoot().listNodes()) { const m = n.getMesh(); if (!m) continue; const M = n.getWorldMatrix(); for (const q of m.listPrimitives()) { const P = q.getAttribute('POSITION'), I = q.getIndices(), v = [], c = I ? I.getCount() : P.getCount(), W = i => { const [x, y, z] = P.getElement(I ? I.getScalar(i) : i, []); return [M[0] * x + M[4] * y + M[8] * z + M[12], -(M[2] * x + M[6] * y + M[10] * z + M[14]), M[1] * x + M[5] * y + M[9] * z + M[13]]; };
   for (let i = 0; i < c; i += 3) { const t = [W(i), W(i + 1), W(i + 2)]; for (const o of pts) if (t.every(a => a[2] > 2.36 && a[2] < 3.5) && Math.hypot((t[0][0] + t[1][0] + t[2][0]) / 3 - o[0], (t[0][1] + t[1][1] + t[2][1]) / 3 - o[1]) < .6) v.push(t.flat().map(a => +a.toFixed(2)).join(' ')); }
   if (v.length) console.log(p, f, n.getName() || m.getName(), v.length, v[0]); } } } }
