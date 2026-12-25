// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/sao_vicente/near.check.mjs      the place without a browser: near and light, ways over the ground with the page's own floor and obstacle code, nothing left at the end
import { readFileSync } from 'node:fs'; import assert from 'node:assert'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
globalThis.self ??= globalThis; globalThis.requestAnimationFrame = (f) => setTimeout(f, 0); globalThis.createImageBitmap = async () => ({ width: 4, height: 4, close() {} });
globalThis.fetch = async (u) => { const b = readFileSync(new URL(u)); return { ok: true, json: async () => JSON.parse(b), blob: async () => new Blob([b]), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
const root = new URL('../..', import.meta.url).pathname, { floorOf, obstacles } = await import(root + 'app/places.js'), { addSaoVicente } = await import('./near.js'), error = console.error; console.error = () => {};          // Node cannot open the pictures inside a GLB
const loaded = new Set(), scene = new THREE.Scene(), kit = { floor: floorOf, drop: (g) => { g.traverse((o) => loaded.delete(o)); g.removeFromParent(); }, load: async (f, { dress } = {}) => { const b = readFileSync(root + 'parts/' + f), g = (await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '')).scene; dress?.(g); loaded.add(g); return g; } };
const copy = new THREE.Group(); copy.name = 'sao_vicente far'; scene.add(copy);
const place = await addSaoVicente(scene, kit), solid = obstacles(place.walls, place.posts), A = -11.5 * Math.PI / 180, W = (u, v) => [1006 + u * Math.cos(A) - v * Math.sin(A), -205.6 + u * Math.sin(A) + v * Math.cos(A)];
for (const w of [...place.walls, ...place.posts]) assert(Object.values(w).every(Number.isFinite) && w.z1 > w.z0, JSON.stringify(w));
const blocked = (x, y, z) => solid(x, y, .15).find((t) => t.z0 < z + 1.6 && t.z1 > z + .3);
function go(name, pts, open = true) {
  let z = place.ground(...pts[0], 60)?.z, last = pts[0]; assert(z, `${name}: no ground at the start`);
  for (const p of pts.slice(1)) { const n = Math.ceil(Math.hypot(p[0] - last[0], p[1] - last[1]) / .1); for (let i = 0; i <= n; i++) { const x = last[0] + (p[0] - last[0]) * i / n, y = last[1] + (p[1] - last[1]) * i / n, g = place.ground(x, y, z + .5), t = blocked(x, y, z), at = `${name}: at ${x.toFixed(1)}, ${y.toFixed(1)}, z ${z.toFixed(2)}`; if (t && !open) return console.log(name, 'closed, as it should be'); assert(!t, `${at} stopped by ${JSON.stringify(t)}`); assert(g && Math.abs(g.z - z) < .31, `${at} floor ${g?.z}`); z = g.z; } last = p; }
  assert(open, `${name}: nothing stops you`); console.log(name, 'open, ends at', z.toFixed(2));
}
const ways = () => {
  go('square, great stairs, terrace', [W(-76, 2), W(-62.5, .5), W(-48.6, .5)]); go('south stairs', [W(-64, -20.5), W(-48.3, -20.5)]); go('along the terrace', [W(-48.8, 15), W(-48.8, -25)]);
  go('street through the arch', [W(-84, 17), W(-45, 19.3), W(45, 19.6), W(68.5, 20.5)]); go('square to the street', [W(-70, -15), W(-70, 17)]); go('foot of the stairs, both sides', [W(-59, 12), W(-63, .5), W(-59.5, -12)]); go('east and south of the monastery', [W(68.3, 19), W(68.3, -58.3), W(-46.5, -58.3)]);
  go('into the church', [W(-48.6, .5), W(-42, .5)], false); go('over the parapet', [W(-75, -10), W(-90, -10)], false); go('off the terrace', [W(-49, 12), W(-57, 12)], false); go('up the terrace wall', [W(-57, -11), W(-49, -11)], false); go('through the north wall', [W(-10, 19), W(-10, 27)], false);
};
const seen = () => { let t = 0, d = 0; scene.traverseVisible((o) => { if (o.isMesh) { d++; t += (o.geometry.index ?? o.geometry.attributes.position).count / 3; } }); return `${Math.round(t)} triangles, ${d} draws`; }, first = loaded.size;
assert(!copy.visible); ways(); console.log('light:', seen()); await place.full(); console.log('near:', seen()); { const names = new Set(); scene.traverseVisible((o) => { if (o.isMesh) names.add(o.material.name); }); assert(names.has('windows') && !names.has('sao_vicente_glass'), 'the monastery windows are not glazed: ' + [...names]); } assert.equal(loaded.size, first + 1);
const late = place.full(); place.light(); await late; const p = place.full(); place.light(); await p; assert.equal(loaded.size, first, 'near file stays loaded'); place.dispose(); assert.equal(loaded.size, 0); assert(copy.visible); copy.removeFromParent(); assert.equal(scene.children.length, 0); console.log('OK');
