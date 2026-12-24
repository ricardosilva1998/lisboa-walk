// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The page loader without a browser: stand-in kit, real names and lists.   node parts/santos/near.check.mjs
import { readFile } from 'node:fs/promises'; import assert from 'node:assert'; import * as THREE from 'three'; import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(s.startsWith('/parts/') ? new URL('../..' + s, import.meta.url).href : s, c) });      // the page's addresses
globalThis.fetch = async u => { const t = await readFile(new URL(u)); return { ok: true, json: async () => JSON.parse(t) }; };
const { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'), { addSantos } = await import('./near.js'), dropped = [], loaded = [];
const kit = {
  load: async p => {
    const b = await readFile(new URL('../' + p, import.meta.url)), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))), mats = j.materials.map(({ name }) => Object.assign(new THREE.MeshStandardMaterial(), { name })), g = new THREE.Group();
    for (const n of j.nodes) if (n.mesh !== undefined) { const o = new THREE.Group(); o.name = n.name; for (const q of j.meshes[n.mesh].primitives) { const m = new THREE.Mesh(new THREE.BoxGeometry(), mats[q.material]); m.name = n.name; o.add(m); } g.add(o); }
    loaded.push(p); return g;
  },
  floor: (g, re, kinds) => { kit.kinds = kinds; return () => null; }, drop: g => { dropped.push(g); g.removeFromParent(); },
};
GLTFLoader.prototype.loadAsync = async f => ({ scene: await kit.load(f.replace('/parts/', '')) });      // the monument brings its own loader
const scene = new THREE.Scene(), place = await addSantos(scene, kit), eye = new THREE.Vector3(-1480, -5, 305), shown = () => { let n = 0; scene.traverse(o => { if (o.isInstancedMesh) n += o.count; }); return n; };
console.log(kit.kinds, place.walls.length, 'walls', place.posts.length, 'posts', shown(), 'far tree meshes');
assert.equal(kit.kinds.santos_floor_road, 'asphalt'); assert.equal(kit.kinds.santos_floor_green, 'grass'); assert(shown() >= 290, 'far trees');
assert(place.walls.every(w => Object.values(w).every(Number.isFinite)) && place.posts.every(p => Object.values(p).every(Number.isFinite)));
const plain = scene.getObjectByName('far'); assert(plain?.visible); await place.full(eye); assert(!plain.visible); await new Promise(r => setTimeout(r, 200)); const at = new THREE.Vector3(-839, -5, 520); place.update(at); await new Promise(r => setTimeout(r, 200)); place.update(at); assert(loaded.includes('bandeira/far.glb') && loaded.includes('bandeira/part.glb'), 'monument'); const s = scene.children.find(o => o.position.x === -839.2); assert.deepEqual(s.children.map(o => o.visible), [false, true]); assert(place.update(new THREE.Vector3(-1450, -5, 305))); console.log(shown(), 'tree meshes near');
place.light(); assert(plain.visible); const late = place.full(eye), n = dropped.length; place.light(); await late; assert(dropped.length === n + 2, 'a late load must not stay'); place.dispose(); assert.equal(scene.children.length, 0); console.log('loader fine');
