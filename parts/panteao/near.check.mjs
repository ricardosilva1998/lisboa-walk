// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/panteao/near.check.mjs      the place without a browser: near and light, ways over the ground with the page's own floor and obstacle code, nothing left at the end
import { existsSync, readFileSync } from 'node:fs'; import assert from 'node:assert'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
globalThis.self ??= globalThis; globalThis.requestAnimationFrame = (f) => setTimeout(f, 0); globalThis.createImageBitmap = async () => ({ width: 4, height: 4, close() {} });
globalThis.fetch = async (u) => { const b = readFileSync(new URL(u)); return { ok: true, json: async () => JSON.parse(b), blob: async () => new Blob([b]), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
const root = new URL('../..', import.meta.url).pathname, { floorOf, obstacles } = await import(root + 'app/places.js'), { addPanteao } = await import('./near.js'), error = console.error; console.error = () => {};          // Node cannot open the pictures inside a GLB
const loaded = new Set(), scene = new THREE.Scene(), kit = { floor: floorOf, drop: (g) => { g.traverse((o) => loaded.delete(o)); g.removeFromParent(); }, load: async (f, { dress } = {}) => { const b = readFileSync(root + 'parts/' + f), g = (await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '')).scene; dress?.(g); loaded.add(g); return g; } };
const copy = new THREE.Group(); copy.name = 'panteao far'; scene.add(copy);
const place = await addPanteao(scene, kit), solid = obstacles(place.walls, place.posts), A = 13 * Math.PI / 180, W = (u, v) => [1252.9 + u * Math.cos(A) - v * Math.sin(A), -272.2 + u * Math.sin(A) + v * Math.cos(A)];
for (const w of [...place.walls, ...place.posts]) assert(Object.values(w).every(Number.isFinite) && w.z1 > w.z0, JSON.stringify(w));
const blocked = (x, y, z) => solid(x, y, .15).find((t) => t.z0 < z + 1.6 && t.z1 > z + .3);
function go(name, pts, open = true) {
  let z = place.ground(...pts[0], 40)?.z, last = pts[0]; assert(z, `${name}: no ground at the start`);
  for (const p of pts.slice(1)) { const n = Math.ceil(Math.hypot(p[0] - last[0], p[1] - last[1]) / .1); for (let i = 0; i <= n; i++) { const x = last[0] + (p[0] - last[0]) * i / n, y = last[1] + (p[1] - last[1]) * i / n, g = place.ground(x, y, z + .5), t = blocked(x, y, z), at = `${name}: at ${x.toFixed(1)}, ${y.toFixed(1)}, z ${z.toFixed(2)}`; if (t && !open) return console.log(name, 'closed, as it should be'); assert(!t, `${at} stopped by ${JSON.stringify(t)}`); assert(g && Math.abs(g.z - z) < .31, `${at} floor ${g?.z}`); z = g.z; } last = p; }
  assert(open, `${name}: nothing stops you`); console.log(name, 'open, ends at', z.toFixed(2));
}
const ways = () => {
  go('north-west street over the podium to the door', [[1213, -257], W(-42, 4), W(-36, 0), W(-26.8, 0)]); for (const t of [1, 8, 15]) { const f = (s) => [1201.2 - .98 * s + .2 * t, -277.2 - .2 * s - .98 * t]; go(`west stair, ${t} m from its north side`, [f(5.85), f(-1.5)]); }
  go('round the church', [W(-40, 14), W(-27, 25.5), W(27, 25.5), W(29, 0), W(27, -25.8), W(-26, -25.8), W(-40, -16)]); go('north-east out to the street', [W(27, 25.5), [1286, -239.5]]); go('north side out', [[1250, -244], [1250, -240]]);
  go('over the wall in the south', [[1240, -303], [1240, -312]], false); go('into the church', [W(-30, 0), W(-20, 0)], false); go('over the low white wall', [[1204, -270], [1197, -270]], false); go('up from the grass', [[1230, -311.5], [1230, -300]], false);
};
const seen = () => { let t = 0, d = 0; scene.traverseVisible((o) => { if (o.isMesh) { d++; t += (o.geometry.index ?? o.geometry.attributes.position).count / 3; } }); return `${Math.round(t)} triangles, ${d} draws`; }, first = loaded.size;
assert(!copy.visible); ways(); console.log('light:', seen()); if (!existsSync(root + 'parts/panteao/part.glb')) { console.log('part.glb not built yet: only the light version is tested'); process.exit(0); }
await place.full(); console.log('near:', seen()); { let panes = 0; scene.traverse((o) => { if (o.material?.name === 'windows') { panes++; assert(o.geometry.attributes.awin && o.geometry.attributes.awid); } assert(!/glass/.test(o.material?.name ?? ''), 'old glass left'); }); assert.equal(panes, 1, 'the new glass is not on'); } assert.equal(loaded.size, first + 1);
const late = place.full(); place.light(); await late; const p = place.full(); place.light(); await p; assert.equal(loaded.size, first, 'near file stays loaded'); place.dispose(); assert.equal(loaded.size, 0); assert(copy.visible); copy.removeFromParent(); assert.equal(scene.children.length, 0); console.log('OK');
