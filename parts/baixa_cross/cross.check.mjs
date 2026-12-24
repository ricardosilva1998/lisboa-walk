// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/baixa_cross/cross.check.mjs      opens the four places without a browser: page code runs, tables stand on the ground, a person (0.3 m) passes from end to end. Not checked here: looks, full(), speed
import { readFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url'; import assert from 'node:assert'; import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
const root = new URL('../../', import.meta.url), ctx = new Proxy({}, { get: (t, k) => k in t ? t[k] : k === 'createImageData' ? (w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }) : /Gradient/.test(k) ? () => ({ addColorStop() {} }) : () => {}, set: (t, k, v) => (t[k] = v, true) });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx; } }; globalThis.self = globalThis;
const net = globalThis.fetch; globalThis.fetch = async u => String(u.url ?? u).startsWith('file:') ? new Response(readFileSync(fileURLToPath(String(u.url ?? u)))) : net(u);
const load = f => { const b = readFileSync(new URL(`parts/${f}`, root)); return new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), '').then(g => g.scene); };
const WAY = { cross_vitoria: [[-32, 8], [-343.6, -334]], cross_justa: [[-29, -9], [-182.6, -173]] };
for (const [place, add] of Object.entries({ cross_justa: 'addCrossJusta', cross_vitoria: 'addCrossVitoria', cross_assuncao: 'addCrossAssuncao', cross_assuncao_east: 'addCrossAssuncaoEast' })) {
  const scene = new THREE.Scene(); let floor; const kit = { load, drop() {}, defines: {}, floor: (far, re, kinds) => { floor = kinds; far.updateMatrixWorld(true); return far; } };
  const up = await (await import(new URL(`parts/${place}/near.js`, root)))[add](scene, kit); assert(Object.keys(floor).length > 1, `${place}: no walkable ground`);
  const ground = []; up.ground.traverse(o => { if (o.isMesh && floor[o.material.name]) ground.push(o); }); const ray = new THREE.Raycaster(), under = (x, y) => { ray.set(new THREE.Vector3(x, 50, -y), new THREE.Vector3(0, -1, 0)); return ray.intersectObjects(ground)[0]?.point.y; };
  for (const p of up.posts) { const h = under(p.x, p.y); assert(Math.abs(h - p.z0) < .03, `${place}: piece at ${p.x}, ${p.y} is ${h - p.z0} m off the ground`); }
  let draws = 0, tris = 0; scene.traverse(o => { if (o.isInstancedMesh) { draws++; tris += o.geometry.index.count / 3 * o.count; } });
  if (WAY[place]) { const [[x0, x1], [y0, y1]] = WAY[place], s = .1, nx = Math.round((x1 - x0) / s), ny = Math.round((y1 - y0) / s), free = (i, j) => { const x = x0 + i * s, y = y0 + j * s; if (up.posts.some(p => Math.hypot(p.x - x, p.y - y) < p.r + .3)) return false;
      return !up.walls.some(w => { const dx = w.bx - w.ax, dy = w.by - w.ay, t = Math.min(1, Math.max(0, ((x - w.ax) * dx + (y - w.ay) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(w.ax + t * dx - x, w.ay + t * dy - y) < .3; }); };
    const seen = new Set(), todo = []; for (let j = 0; j <= ny; j++) if (free(0, j)) { todo.push([0, j]); seen.add(j); } let far = 0; while (todo.length) { const [i, j] = todo.pop(); far = Math.max(far, i); for (const [a, b] of [[i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]]) { const k = a * 1e4 + b; if (a >= 0 && a <= nx && b >= 0 && b <= ny && !seen.has(k) && free(a, b)) { seen.add(k); todo.push([a, b]); } } }
    assert(far === nx, `${place}: the way ends at x ${x0 + far * s}`); }
  up.update(new THREE.Vector3(0, 0, 0)); up.dispose(); console.log(place, 'opens;', up.posts.length, 'pieces on the ground,', draws, 'draws,', tris, 'triangles; ground', Object.values(floor).join(' '));
}
