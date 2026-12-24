// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/walls/sheds.check.mjs      no browser: walls and doors of the three port sheds of Rocha, and only those, get the painted brick; no triangle is lost; the shader goes together
import assert from 'node:assert'; import * as THREE from 'three'; import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
globalThis.location ??= { search: '' }; const { portSheds } = await import('./sheds.js'), root = new THREE.Group(), mats = new Map();
for (const q of (await new NodeIO().registerExtensions(ALL_EXTENSIONS).read(new URL('../rocha/floor.glb', import.meta.url).pathname)).getRoot().listNodes()) for (const p of q.getMesh()?.listPrimitives() ?? []) {
  const g = new THREE.BufferGeometry(); for (const [k, n] of [['POSITION', 'position'], ['NORMAL', 'normal'], ['COLOR_0', 'color'], ['TEXCOORD_0', 'uv']]) { const a = p.getAttribute(k); if (a) g.setAttribute(n, new THREE.BufferAttribute(a.getArray(), a.getElementSize(), a.getNormalized())); }
  g.setIndex([...p.getIndices().getArray()]); const name = p.getMaterial().getName(), m = new THREE.Mesh(g, mats.get(name) ?? mats.set(name, new THREE.MeshStandardMaterial({ name, vertexColors: true })).get(name)); new THREE.Matrix4().fromArray(q.getWorldMatrix()).decompose(m.position, m.quaternion, m.scale); root.add(m); }
const count = () => { let n = 0, d = 0; root.traverse(o => { if (o.isMesh) { n += o.geometry.index.count / 3; d++; } }); return [n, d]; }, before = count(), made = portSheds(root), after = count();
assert.equal(after[0], before[0], 'triangles lost'); assert.equal(after[1], before[1] + 2); assert.deepEqual(made.map(m => m.material.name).sort(), ['riv_brick', 'riv_shed_door']);
const n = Object.fromEntries(made.map(m => [m.material.name, m.geometry.index.count / 3])); assert(n.riv_brick >= 24 && n.riv_brick < 40 && n.riv_shed_door > 140, JSON.stringify(n));
for (const m of made) { const l = THREE.ShaderLib.physical, s = { vertexShader: l.vertexShader, fragmentShader: l.fragmentShader, uniforms: {} }; m.material.onBeforeCompile(s); assert(s.fragmentShader.includes('shedWall(u') && s.fragmentShader.includes('worn(')); }
console.log('ok:', JSON.stringify(n), `triangles ${before[0]} as before, meshes ${before[1]} -> ${after[1]}`);
