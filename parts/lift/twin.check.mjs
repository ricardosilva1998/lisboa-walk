// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/lift/twin.check.mjs   exactly one lift is drawn at any time: ours or the city's far one, whichever comes first, from high up too, and beside a neighbour that goes to rest. Real app/places.js, near.js and far.js, made-up models
import assert from 'node:assert'; import { registerHooks } from 'node:module'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const mesh = () => new THREE.Group().add(new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshStandardMaterial())), box = x => [[x, 0], [x + 50, 0], [x + 50, 50], [x, 50]];
GLTFLoader.prototype.loadAsync = async () => ({ scene: mesh() });
globalThis.make = async scene => { scene.add(new THREE.Group()); return { ground: () => null, full: async () => {}, light() {}, dispose() {} }; };
registerHooks({ resolve: (s, c, next) => s === '/parts/lift/near.js' ? { url: new URL('near.js', import.meta.url).href, shortCircuit: true } : /^\/parts\/\w+\/near\.js$/.test(s) ? { url: 'data:text/javascript,export const add = globalThis.make;', shortCircuit: true } : next(s, c) });
const { places } = await import('../../app/places.js'), { addFarLift, showFar } = await import('./far.js');
async function world(spots) {
  showFar(false); (await addFarLift(new THREE.Group())).clear(); showFar(true); // the module keeps its one far lift; every world starts with an empty one
  const scene = new THREE.Scene(), town = { scene, hide() {}, redraw() {}, answer() {} }; let now = 1000;
  const P = await places({ names: Object.keys(spots), get: async u => { const n = u.split('/')[2]; return { name: n, add: n === 'lift' ? 'addLift' : 'add', outline: box(spots[n]) }; }, town, load: async f => Object.assign(mesh(), { name: f }), drop: g => g.removeFromParent(), survey() {}, below: () => null });
  const drawn = () => { const l = []; scene.traverseVisible(o => { if (o.isMesh) { let r = o; while (r.parent !== scene) r = r.parent; l.push(r.name); } }); return l.join(); };
  return { P, drawn, far: async () => assert((await addFarLift(scene)).children.length, 'the ground is read from the model also while it is not drawn'), go: async (x, h = 2, n = 30) => { for (let i = 0; i < n; i++) { P.follow({ x, y: h, z: -25 }, .1, now += 300); await new Promise(r => setTimeout(r)); assert(drawn().split(',').length < 2, 'two lifts: ' + drawn()); } } };
}
const FAR = 'lift far', LOW = 'lift/far.glb', NEAR = 'lift/part.glb';
let w = await world({ lift: 0 }); await w.go(25); assert.equal(w.drawn(), NEAR); await w.far(); assert.equal(w.drawn(), NEAR, 'ours first, the far one later');
await w.go(25, 400); assert.equal(w.drawn(), LOW, 'from high up'); await w.go(5000); assert.equal(w.drawn(), FAR, 'far away'); await w.go(5000, 400); assert.equal(w.drawn(), FAR); await w.go(25); assert.equal(w.drawn(), NEAR, 'back again');
w = await world({ lift: 0 }); await w.far(); assert.equal(w.drawn(), FAR); await w.go(25); assert.equal(w.drawn(), NEAR, 'the far one first'); await w.go(25, 400); assert.equal(w.drawn(), LOW); await w.go(5000, 400); assert.equal(w.drawn(), FAR);
w = await world({ lift: 0, carmo: 400 }); await w.far(); await w.go(640); assert.equal(w.drawn(), FAR, 'only the neighbour stands'); assert(w.P.all.find(p => p.folder === 'carmo').real);
await w.go(300); assert(w.P.all.find(p => p.folder === 'lift').up, 'now the lift opens'); for (const [x, h] of [[300, 400], [25, 2], [25, 400], [425, 2], [225, 2], [25, 2]]) { await w.go(x, h); assert.notEqual(w.drawn(), FAR, `the neighbour rests: ${x}, ${h}`); assert(w.drawn(), 'none'); }
console.log('OK');
