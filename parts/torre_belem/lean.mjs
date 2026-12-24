// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Takes out of part.glb what nobody can see (pack.py calls it): detail smaller than half a pixel or so from the nearest place a visitor can stand (eyes.json, from the walking test), and the lightmap places (near.js does not use them; part.blend keeps them for a later bake).
// Also writes the floor people walk on: exact, the same for the light and the full version, never drawn.
// node parts/torre_belem/lean.mjs <in.glb> <out.glb> <floor.glb>
import { readFileSync } from 'node:fs';
import { Document, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { joinPrimitives, prune, weld } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';
const [, , from, to, ground] = process.argv,
  EYES = [...new Map(JSON.parse(readFileSync(new URL('eyes.json', import.meta.url))).map((e) => [e.map((c) => Math.round(c / 3)).join(), e])).values()], // x, y, z of eyes, project metres; one every 3 m is enough
  PIXEL = 0.001, // metres per metre away: a pixel of a 1600 px wide picture
  TERRACE = [[8, -29], [-8, -29], [8, -12], [-8, -12], [0, -28]].map(([u, v]) => [-7079.82 + u * 0.8862 + v * 0.4633, -264.03 - u * 0.4633 + v * 0.8862]), // place.py
  STEPS = [2, 3, 4.5, 7, 10, 14, 19, 25, 32];
await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS),
  doc = await io.read(from);
{
  const floors = new Map(),
    p = [0, 1, 2].map(() => []);
  for (const node of doc.getRoot().listNodes())
    for (const prim of node.getMesh() && !/^belem_stone_/.test(node.getName()) ? node.getMesh().listPrimitives() : []) {
      const name = prim.getMaterial().getName(),
        paved = /_(deck|steps|sand|cobble|floor)$/.test(name);
      if (/_(rail|chain|iron|dark)$/.test(name)) continue;
      const M = node.getWorldMatrix(),
        at = prim.getAttribute('POSITION'),
        idx = prim.getIndices().getArray();
      if (!floors.has(name)) floors.set(name, []);
      for (let i = 0; i < idx.length; i += 3) {
        const [a, b, c] = p.map((q, k) => {
          const [x, y, z] = at.getElement(idx[i + k], q);
          return [0, 1, 2].map((r) => M[r] * x + M[4 + r] * y + M[8 + r] * z + M[12 + r]);
        });
        let up = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]); // twice the area seen from above
        // the bridge: not the planks with their gaps, but the closed sheet 5 cm under them, at their height
        if (/_deck$/.test(name) && Math.abs(up) < 1) continue;
        if (/_deck$/.test(name) && up < 0) for (const q of [a, b, c]) q[1] += 0.05;
        else if (up <= 1e-6) continue;
        else if (!paved) {
          // edges, ledges and the sloping foot of the walls, as far as feet get to them
          const [n0, n1] = [(b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])];
          if (up < 0.6 * Math.hypot(up, n0, n1) || a[1] > -6 || a[1] < -10.6 || up < 0.002) continue;
        }
        floors.get(name).push(...a, ...(up < 0 ? c : b), ...(up < 0 ? b : c));
      }
    }
  const out = new Document(),
    buffer = out.createBuffer(),
    scene = out.createScene();
  let n = 0;
  for (const [name, v] of floors) {
    n += v.length / 9;
    const prim = out.createPrimitive().setMaterial(out.createMaterial(name)).setAttribute('POSITION', out.createAccessor().setType('VEC3').setArray(new Float32Array(v)).setBuffer(buffer)).setIndices(out.createAccessor().setType('SCALAR').setArray(Uint32Array.from({ length: v.length / 3 }, (_, i) => i)).setBuffer(buffer));
    scene.addChild(out.createNode(name).setMesh(out.createMesh(name).addPrimitive(prim)));
  }
  await out.transform(weld());
  await io.write(ground, out);
  console.log('FLOOR', n, 'triangles');
}
for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) p.setAttribute('TEXCOORD_1', null);
await doc.transform(weld());
let before = 0,
  after = 0;
for (const node of doc.getRoot().listNodes()) {
  const mesh = node.getMesh();
  if (!mesh || /^belem_stone_|_sand$|_steps$/.test(node.getName())) continue; // floors stay exact: people stand on them
  const M = node.getWorldMatrix(),
    was = before,
    now = after;
  for (const prim of mesh.listPrimitives()) {
    const at = prim.getAttribute('POSITION').getArray(),
      idx = Uint32Array.from(prim.getIndices().getArray()),
      n = at.length / 3;
    before += idx.length / 3;
    if (/_(deck|floor|wall|skirt)$/.test(prim.getMaterial().getName())) {
      after += idx.length / 3;
      continue;
    }
    const far = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const [a, b, c] = [at[3 * i], at[3 * i + 1], at[3 * i + 2]],
        x = M[0] * a + M[4] * b + M[8] * c + M[12],
        y = -(M[2] * a + M[6] * b + M[10] * c + M[14]),
        z = M[1] * a + M[5] * b + M[9] * c + M[13];
      let d = Infinity;
      for (const [u, v, w] of EYES) d = Math.min(d, (x - u) ** 2 + (y - v) ** 2 + (z - w) ** 2);
      far[i] = Math.min(Math.sqrt(d), 2.5 * Math.min(...TERRACE.map(([u, v]) => Math.hypot(x - u, y - v, z + 1)))); // nobody gets up to the terrace on foot: coarser there
    }
    // one bin of triangles per step of distance; what two bins share stays where it is
    const bins = new Map(),
      owner = new Int32Array(n).fill(-1),
      lock = new Uint8Array(n);
    for (let i = 0; i < idx.length; i += 3) {
      const d = Math.min(far[idx[i]], far[idx[i + 1]], far[idx[i + 2]]),
        k = STEPS.findLastIndex((s) => s <= d);
      if (!bins.has(k)) bins.set(k, []);
      bins.get(k).push(idx[i], idx[i + 1], idx[i + 2]);
      for (let j = 0; j < 3; j++) {
        const q = idx[i + j];
        if (owner[q] !== -1 && owner[q] !== k + 1) lock[q] = 1;
        owner[q] = k + 1;
      }
    }
    const out = [];
    for (const [k, list] of bins) {
      const [less] = MeshoptSimplifier.simplifyWithAttributes(Uint32Array.from(list), at, 3, at, 3, [0, 0, 0], lock, 0, PIXEL * (k < 0 ? 1 : STEPS[k]), ['ErrorAbsolute', 'Sparse', 'Prune', 'Permissive']);
      for (const q of less) out.push(q);
    }
    after += out.length / 3;
    prim.setIndices(doc.createAccessor().setType('SCALAR').setArray(Uint32Array.from(out)).setBuffer(doc.getRoot().listBuffers()[0]));
  }
  console.log(node.getName(), before - was, '->', after - now);
}
// one mesh per material: few drawing calls, and nothing left to join while people walk. All pieces stand on the same spot (build.py, PLACE)
const groups = new Map(),
  scene = doc.getRoot().listScenes()[0];
let spot = null;
for (const node of doc.getRoot().listNodes()) {
  if (!node.getMesh() || /^belem_stone_/.test(node.getName())) continue;
  spot ??= node.getMatrix();
  if (node.getMatrix().some((v, i) => Math.abs(v - spot[i]) > 1e-6)) throw new Error(`${node.getName()} stands elsewhere`);
  for (const prim of node.getMesh().listPrimitives()) {
    const m = prim.getMaterial();
    if (m.getName() !== 'belem_wall') prim.setAttribute('TEXCOORD_2', null); // only the big walls have the weather sheet
    if (!groups.has(m)) groups.set(m, []);
    groups.get(m).push(prim);
  }
  node.dispose();
}
for (const [m, prims] of groups) scene.addChild(doc.createNode(m.getName()).setMatrix(spot).setMesh(doc.createMesh(m.getName()).addPrimitive(prims.length > 1 ? joinPrimitives(prims) : prims[0])));
await doc.transform(prune({ keepAttributes: true }));
await io.write(to, doc);
console.log('LEAN', before, '->', after);
