// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/sao_roque/near.check.mjs [places.js]      the place without a browser: near and light, the ways through it with the page's own floor and obstacle code, nothing left loaded at the end
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import assert from 'node:assert';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
globalThis.self ??= globalThis; globalThis.requestAnimationFrame = (f) => setTimeout(f, 0);
globalThis.createImageBitmap = async () => ({ width: 4, height: 4, close() {} });
const pixels = (w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }), ctx = new Proxy({}, { get: (t, k) => (k in t ? t[k] : k === 'createImageData' ? pixels : k === 'getImageData' ? (x, y, w, h) => pixels(w, h) : /Gradient/.test(k) ? () => ({ addColorStop() {} }) : () => {}), set: (t, k, v) => ((t[k] = v), true) });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx; } };
globalThis.fetch = async (u) => { const b = readFileSync(String(u)[0] === '/' ? new URL('../..' + u, import.meta.url) : new URL(u)); return { ok: true, json: async () => JSON.parse(b), blob: async () => new Blob([b]), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
THREE.TextureLoader.prototype.loadAsync = async () => new THREE.Texture();
const root = new URL('../..', import.meta.url).pathname, old = root + 'parts/sky/cache/w/', page = process.argv[2] ?? [root + 'app/places.js', ...(existsSync(old) ? readdirSync(old).sort().reverse().map((d) => old + d + '/app/places.js') : [])].find(existsSync);
const { floorOf, obstacles } = await import(page), { addSaoRoque } = await import('./near.js');
const quiet = console.error; console.error = () => {}; // Node cannot open the pictures inside a GLB
const loaded = new Set(), scene = new THREE.Scene(), kit = { defines: {}, ground: () => ({ z: -99 }), floor: floorOf, drop: (g) => { g.traverse((o) => loaded.delete(o)); g.removeFromParent(); }, load: async (f, { dress } = {}) => { const b = readFileSync(root + 'parts/' + f), g = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '')).scene; g.name = f; dress?.(g); loaded.add(g); return g; } };
const place = await addSaoRoque(scene, kit), first = loaded.size, solid = obstacles(place.walls, place.posts);
for (const w of [...place.walls, ...place.posts]) assert(Object.values(w).every(Number.isFinite) && w.z1 > w.z0, JSON.stringify(w));
const WAYS = { // [height at the start or null for the highest floor, points]
  'street, south to north': [null, [-354, 8], [-356, 45], [-359.8, 68.7], [-363.3, 87.1], [-368.4, 119.2], [-372.7, 151.2], [-374.1, 173.9], [-377, 197], [-386, 245], [-392, 300], [-399, 322], [-410, 330]],
  'round the Largo': [null, [-356, 9], [-350, 16], [-330, 16], [-309.2, 13], [-309.2, 16.5], [-311, 19.7], [-311, 30], [-325, 49], [-345, 53.5], [-354, 47]],
  'street into the garden and along it': [null, [-383, 272], [-374, 272], [-368, 276.5], [-355.5, 276.5], [-348.7, 283], [-353, 318], [-348.7, 283], [-355.5, 276.5], [-368, 276.5], [-370.5, 266], [-371.5, 215], [-369, 200]],
  'south stair down': [null, [-345, 238.5], [-340.4, 239.5], [-340.6, 241.5], [-341.9, 253], [-341.6, 255.5], [-337, 258]],
  'south stair up': [53.8, [-341.6, 255.5], [-341.9, 253], [-340.6, 241.5], [-340.4, 239.5], [-345, 238.5]],
  'north stair down': [null, [-356, 340.5], [-352, 340], [-351.9, 338], [-350.75, 327], [-350.6, 324], [-345, 319]],
  'north stair up': [53.8, [-345, 319], [-350.6, 324], [-350.75, 327], [-351.9, 338], [-352, 340], [-356, 340.5]],
  'lower garden': [53.8, [-341.5, 256], [-340.5, 282], [-347, 319], [-331, 319], [-324, 262]],
};
const walk = (what) => { for (const [name, [z0, ...pts]] of Object.entries(WAYS)) { let z = z0 ?? place.ground(...pts[0], 99)?.z, last = pts[0]; for (const p of pts.slice(1)) { const n = Math.ceil(Math.hypot(p[0] - last[0], p[1] - last[1]) / .1); for (let i = 0; i <= n; i++) { const x = last[0] + (p[0] - last[0]) * i / n, y = last[1] + (p[1] - last[1]) * i / n, g = place.ground(x, y, z + .5); assert(g && Math.abs(g.z - z) < .3, `${what}, ${name}: floor ${g?.z} after ${z} at ${x.toFixed(1)}, ${y.toFixed(1)}`); z = g.z; const t = solid(x, y, .15).find((t) => t.z0 < z + 1.6 && t.z1 > z + .3); assert(!t, `${what}, ${name}: ${JSON.stringify(t)} in the way at ${x.toFixed(1)}, ${y.toFixed(1)}`); } last = p; } console.log(what, name, 'open, ends at', z.toFixed(2)); } };
const seen = () => { let tris = 0, draws = 0; scene.traverseVisible((o) => { if (o.isMesh) { draws++; tris += (o.geometry.index ?? o.geometry.attributes.position).count / 3; } }); return `${Math.round(tris)} triangles, ${draws} draws`; };
walk('light'); console.log('light:', seen()); await place.full(new THREE.Vector3(-365, 60, -250)); place.update(new THREE.Vector3(-365, 60, -250)); walk('near'); console.log('near:', seen());
place.dispose(); assert.equal(loaded.size, 0); assert.equal(scene.children.length, 0, 'left in the scene: ' + scene.children.map((o) => o.name)); console.log('ok');
