// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/avenida/rows.check.mjs      no window of a plain house is walled over by the house built round the corner (whole front list, as the page builds it)
import { readFileSync } from 'node:fs'; import assert from 'node:assert'; import * as THREE from 'three';
const ctx = new Proxy({}, { get: (t, k) => (k in t ? t[k] : k === 'createImageData' ? (w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }) : /Gradient/.test(k) ? () => ({ addColorStop() {} }) : () => {}), set: (t, k, v) => ((t[k] = v), true) });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx; } };
const root = new URL('../..', import.meta.url).pathname, { prepare, house } = await import('../chiado/rows.js'), { loadPieces } = await import('../../city/build.js');
const P = await loadPieces(async (u, as) => (as === 'json' ? JSON.parse(readFileSync(root + u)) : new Blob([readFileSync(root + u)])));
const list = prepare(JSON.parse(readFileSync(new URL('./data/houses.json', import.meta.url))).filter((f) => !f.style)), side = new THREE.MeshBasicMaterial();
const built = list.map((f) => { const g = house(f, P); let s; while (!(s = g.next()).done); const m = new THREE.Mesh(s.value.full, side); m.matrixAutoUpdate = false; m.matrixWorld.copy(s.value.M); return { f, m }; });
const bad = new Map(); let all = 0;
for (const { f, m } of built) { const e = m.matrixWorld, out = new THREE.Vector3(1, 0, 0).transformDirection(e), near = built.filter((o) => Math.hypot(o.f.a[0] - f.a[0], o.f.a[1] - f.a[1]) < o.f.L + f.L + 30).map((o) => o.m);
  for (const [z0] of f.floors) for (const y of f.bays) { const at = new THREE.Vector3(0, y, z0 - 4.12 + f.band + 1.1).applyMatrix4(e), R = new THREE.Raycaster(at.clone().addScaledVector(out, 2.5), out.clone().negate(), 0, 3.4), hit = R.intersectObjects(near, false)[0]; if (!hit) continue; all++; if (hit.distance < 2.85 || hit.object !== m) bad.set(f.id, (bad.get(f.id) ?? 0) + 1); } }
console.log(list.length, 'fronts,', all, 'windows, walled over:', [...bad.values()].reduce((a, b) => a + b, 0), JSON.stringify([...bad].slice(0, 12))); assert.equal(bad.size, 0);
