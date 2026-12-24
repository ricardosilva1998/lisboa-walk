// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/figueira/things.mjs      the pieces of other parts named in ground.json -> things.glb, each at the origin (near.js puts the copies out). Run again when ground.json or those parts change.
import { readFileSync } from 'node:fs'; import { MeshoptSimplifier } from 'meshoptimizer'; import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { mergeDocuments, prune, dedup, unpartition, weld, simplifyPrimitive, joinPrimitives } from '@gltf-transform/functions'; import sharp from 'sharp';
const root = new URL('..', import.meta.url).pathname, io = new NodeIO().registerExtensions(ALL_EXTENSIONS), want = Map.groupBy(JSON.parse(readFileSync(root + 'figueira/ground.json')).instances, i => i.file), THIN = { lamp_ornate: .4, signs_shelter: .4, bench: .6, props_nicola_table_0: .6, props_umbrella_0: .6 }; let out;
// fewer draw calls: [node, piece, takes the material of]. A plain-coloured piece looks at one even spot of the other's picture and gets its own colour as a corner colour; `true`: both use the same picture already
const INTO = [['street_bin_a', 'ink', 'print'], ['street_bin_a', 'grey', 'print'], ['street_bin_a', 'dirt', 'print', true], ['street_metro_post', 'red', 'print'], ['street_metro_post', 'joint', 'print'], ['signs_head_south', 'rubber', 'paint_grey'], ['signs_ped_south', 'rubber', 'paint_dark'], ['signs_ped_south', 'frame_dust', 'frame_worn'], ['signs_pole_south', 'rubber', 'paint_green'], ['signs_shelter', 'frame_dust', 'frame_worn'], ['signs_shelter', 'panel_back', 'sign_face']], DROP = [['signs_shelter', 'cover_sheet']];      // the sheet over the map: two see-through triangles
// share of the triangles kept, error at most 1 per mille of the piece
for (const [file, list] of want) {
  const doc = await io.read(root + file), names = new Set(list.map(i => i.node)), scene = doc.getRoot().listScenes()[0], nodes = doc.getRoot().listNodes(), keep = nodes.filter(n => names.has(n.getName()));
  const lost = [...names].filter(n => !keep.some(k => k.getName() === n)); if (lost.length) throw new Error(`${file}: no ${lost}`);
  for (const n of keep) { n.detach(); n.setTranslation([0, 0, 0]).setRotation([0, 0, 0, 1]); for (const p of n.getMesh()?.listPrimitives() ?? []) for (const s of p.listSemantics()) if (/^TEXCOORD_[1-9]/.test(s)) p.setAttribute(s, null); }      // their lightmap belongs to the place they were baked for
  for (const c of scene.listChildren()) scene.removeChild(c); for (const n of nodes) if (!keep.includes(n)) n.dispose(); for (const n of keep) scene.addChild(n);
  if (!out) out = doc; else { mergeDocuments(out, doc); const [a, ...rest] = out.getRoot().listScenes(); for (const s of rest) { for (const c of s.listChildren()) a.addChild(c); s.dispose(); } }
}
// the word on the metro post is a company's sign: its four faces (1.5 mm in front of the red block) become a child of their own, brand_metro_post, which publish/build.py empties. near.js puts it out with the post
{ const post = out.getRoot().listNodes().find(n => n.getName() === 'street_metro_post'), p = post.getMesh().listPrimitives().find(p => p.getMaterial().getName().endsWith('_print')), P = p.getAttribute('POSITION'), I = [...p.getIndices().getArray()], sign = [], rest = [];
  for (let i = 0; i < I.length; i += 3) { const t = I.slice(i, i + 3), on = t.every(k => { const [x, y, z] = P.getElement(k, []); return y > 3.42 && Math.max(Math.abs(x), Math.abs(z)) > .2008; }); (on ? sign : rest).push(...t); }
  if (sign.length !== 24) throw new Error(`the sign on the metro post: ${sign.length / 3} triangles, not 8`); const part = l => out.createAccessor().setType('SCALAR').setArray(new Uint32Array(l)).setBuffer(P.getBuffer()), q = p.clone().setIndices(part(sign)); p.setIndices(part(rest));
  post.addChild(out.createNode('brand_metro_post').setMesh(out.createMesh('brand_metro_post').addPrimitive(q))); }
const lin = c => c < .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4, pixels = async t => { const { data, info } = await sharp(t.getImage()).removeAlpha().raw().toBuffer({ resolveWithObject: true }); return { w: info.width, h: info.height, at: (x, y) => [0, 1, 2].map(k => lin(data[(y * info.width + x) * info.channels + k] / 255)) }; };
const mean = l => [0, 1, 2].map(k => l.reduce((s, c) => s + c[k], 0) / l.length);
async function spot(tex, want) {      // middle of the evenest 8 x 8 pixels that are at least as bright as the wanted colour
  const im = await pixels(tex); let best; for (let y = 4; y < im.h - 12; y += 8) for (let x = 4; x < im.w - 12; x += 8) { const l = []; for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) l.push(im.at(x + i, y + j)); const m = mean(l); if (m.some((v, k) => v < want[k])) continue; const e = Math.max(...l.map(c => Math.max(...c.map((v, k) => Math.abs(v - m[k]) / m[k])))); if (!best || e < best.e) best = { e, uv: [(x + 4) / im.w, (y + 4) / im.h], m }; }
  if (!best || best.e > .25) throw new Error(`no even spot of ${want} in the picture, best ${best?.e}`); return best;
}
for (const [node, a, b, same] of [...INTO, ...DROP]) {
  const mesh = out.getRoot().listNodes().find(n => n.getName() === node)?.getMesh(), of = k => mesh?.listPrimitives().find(p => p.getMaterial().getName().endsWith('_' + k)), p = of(a), q = b && of(b); if (!p || (b && !q)) throw new Error(`${node}: no ${a} or ${b}`); if (!b) { mesh.removePrimitive(p); continue; }
  if (!same) {
    const m = p.getMaterial(), pic = m.getBaseColorTexture(), uv = p.getAttribute('TEXCOORD_0'); let want = m.getBaseColorFactor().slice(0, 3); if (pic) { const im = await pixels(pic), l = []; for (let i = 0; i < uv.getCount(); i++) { const [u, v] = uv.getElement(i, []); l.push(im.at(Math.floor((u - Math.floor(u)) * im.w) % im.w, Math.floor((v - Math.floor(v)) * im.h) % im.h)); } want = mean(l); }
    const s = await spot(q.getMaterial().getBaseColorTexture(), want), n = p.getAttribute('POSITION').getCount(), c = p.getAttribute('COLOR_0'), t = q.getAttribute('COLOR_0'), size = t.getElementSize(), col = new Float32Array(n * size).fill(1), u = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { const e = c.getElement(i, []); for (let k = 0; k < 3; k++) col[i * size + k] = e[k] * want[k] / s.m[k]; u.set(s.uv, i * 2); }
    p.setAttribute('COLOR_0', out.createAccessor().setType(t.getType()).setArray(col).setBuffer(c.getBuffer())).setAttribute('TEXCOORD_0', out.createAccessor().setType('VEC2').setArray(u).setBuffer(c.getBuffer())); console.log(node, a, '->', b, want.map(v => v.toFixed(3)).join(' '), 'unevenness', s.e.toFixed(3));
  }
  p.setMaterial(q.getMaterial()); const j = joinPrimitives([q, p]); mesh.removePrimitive(p).removePrimitive(q).addPrimitive(j);
}
await MeshoptSimplifier.ready; await out.transform(prune(), dedup(), weld()); const size = n => n.getMesh().listPrimitives().reduce((s, p) => s + p.getIndices().getCount() / 3, 0);
for (const n of out.getRoot().listNodes()) if (THIN[n.getName()]) { const was = size(n); for (const p of n.getMesh().listPrimitives()) simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: THIN[n.getName()], error: .001 }); console.log(n.getName(), was, '->', size(n), 'triangles'); }
// the shared walk joins everything that has one material into one mesh, away from its node (prepare() in app/rossio.js): near.js then no longer finds it and chairs lose their legs. So no two nodes may share a material
const used = new Set(); for (const n of out.getRoot().listNodes()) for (const p of n.getMesh()?.listPrimitives() ?? []) { const m = p.getMaterial(); if (used.has(m)) p.setMaterial(m.clone().setName(`${m.getName()}_${n.getName()}`)); used.add(p.getMaterial()); }
if (used.size !== out.getRoot().listNodes().reduce((s, n) => s + (n.getMesh()?.listPrimitives().length ?? 0), 0)) throw new Error('two pieces share a material');
await out.transform(prune({ keepLeaves: false }), unpartition()); await io.write(root + 'figueira/things.glb', out);
console.log('draw calls', out.getRoot().listNodes().reduce((s, n) => s + (n.getMesh()?.listPrimitives().length ?? 0), 0)); console.log('things.glb', out.getRoot().listNodes().map(n => n.getName()).join(' '), out.getRoot().listTextures().length, 'pictures');
