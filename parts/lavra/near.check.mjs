// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/lavra/near.check.mjs      the plug-in without a browser: every way out is reached on foot from the Sao Domingos side, no step over 10 cm, triangles and draws per view
// before: build.py, around.py (the simple city's ground at the ways out)
import { existsSync, readFileSync } from 'node:fs';
import assert from 'node:assert';
import * as THREE from 'three';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
const ROOT = new URL('../../', import.meta.url).pathname, here = (f) => new URL(f, import.meta.url), read = (f) => JSON.parse(readFileSync(here(f)));
const ctx = new Proxy({}, { get: (t, k) => (k in t ? t[k] : k === 'getImageData' ? (x, y, w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }) : k === 'createImageData' ? (w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }) : k === 'measureText' ? () => ({ width: 10 }) : /Gradient/.test(k) ? () => ({ addColorStop() {} }) : () => {}), set: (t, k, v) => ((t[k] = v), true) });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx; } };
const file = (u) => { u = String(u); return u.startsWith('file:') ? new URL(u).pathname : ROOT + u.replace(/^\//, ''); };
globalThis.fetch = async (u) => { const b = readFileSync(file(u)); return { ok: true, json: async () => JSON.parse(b), blob: async () => new Blob([b]), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) }; };
globalThis.requestAnimationFrame = (f) => setImmediate(() => f(0));
globalThis.createImageBitmap = async () => ({ width: 4, height: 4, close() {} });
THREE.TextureLoader.prototype.loadAsync = async () => new THREE.Texture();
const { addLavra } = await import('./near.js'), { floorOf, obstacles } = await import('../../app/places.js');
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), B = ([x, y, z]) => new THREE.Vector3(x, z, -y);
async function load(name) { const g = new THREE.Group(); g.name = name; for (const q of (await io.read(ROOT + 'parts/' + name)).getRoot().listNodes()) for (const p of q.getMesh()?.listPrimitives() ?? []) { const a = p.getAttribute('POSITION'), m = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(a.getArray()), 3)).setIndex(new THREE.BufferAttribute(p.getIndices().getArray(), 1)), new THREE.MeshStandardMaterial({ name: p.getMaterial().getName() })); m.name = q.getName(); m.applyMatrix4(new THREE.Matrix4().fromArray(q.getWorldMatrix())); g.add(m); } return g; }
// the ground round us: Sao Domingos, the Avenida's light ground, the simple city
const soup = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(read('./cache/around.json').flat(1).flatMap(([x, y, z]) => [x, z, -y])), 3)), new THREE.MeshStandardMaterial({ name: 'city' })), town = new THREE.Group(); town.add(soup);
const owners = [[floorOf(await load('sao_domingos/floor_light.glb'), /^sd_(field|slab|grate)/)], [existsSync(ROOT + 'parts/avenida/light.glb') ? floorOf(await load('avenida/light.glb'), /^av_/) : () => null], [floorOf(town, /city/)]].map(([f]) => f), around = (x, y, top) => { for (const f of owners) { const g = f(x, y, top); if (g) return g; } return null; };
const scene = new THREE.Scene(), kit = { defines: {}, toSun: new THREE.Vector3(1, 1, 1), far: { index: { river: -12 } }, load, drop: (g) => scene.remove(g), floor: floorOf, ground: around };
const place = await addLavra(scene, kit), hit = obstacles(place.walls, place.posts), start = [-46, 400], walk = read('./walk.json');
// 1. walking: every 25 cm, a body of 30 cm, the ground looked at every 5 cm. Outside our floor the neighbours' ground counts
const G = (x, y, top) => { const a = place.ground(x, y, top), b = around(x, y, top); return a ? a.z : b?.z; }, D = 0.25, key = (i, j) => i + 10000 * j, seen = new Map([[key(0, 0), G(...start, 4)]]), queue = [[0, 0]]; let worst = [0];
for (const [i, j] of queue) { const z0 = seen.get(key(i, j)), x0 = start[0] + i * D, y0 = start[1] + j * D;
  for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = key(i + a, j + b); if (seen.has(k)) continue; const x = x0 + a * D, y = y0 + b * D; if (y < 396 || y > 548 || x < -146 || x > 114) continue; if (hit(x, y, 0.3).some((o) => z0 > o.z0 && z0 < o.z1)) continue; let z = z0, ok = true;
    for (let s = 1; s <= 5; s++) { const n = G(x0 + (a * D * s) / 5, y0 + (b * D * s) / 5, z + 1); if (n === undefined || n === null) { ok = false; break; } const d = Math.abs(n - z), mine = place.ground(x0 + (a * D * s) / 5, y0 + (b * D * s) / 5, z + 1); if (mine && d > worst[0]) worst = [d, x, y]; if (d > 0.1) { ok = false; break; } z = n; }
    if (ok) { seen.set(k, z); queue.push([i + a, j + b]); } } }
const area = (seen.size * D * D).toFixed(0), at = (x, y) => seen.get(key(Math.round((x - start[0]) / D), Math.round((y - start[1]) / D))); console.log(`walked from ${start}: ${area} m2; greatest step ${(worst[0] * 100).toFixed(1)} cm at ${worst.slice(1)}`); let lost = 0;
for (const [n, [ax, ay, bx, by]] of walk.open.entries()) { const l = Math.hypot(bx - ax, by - ay), nx = -(by - ay) / l, ny = (bx - ax) / l, m = [(ax + bx) / 2, (ay + by) / 2], got = (o) => [-0.25, 0, 0.25].some((t) => at(m[0] + nx * o + t * (bx - ax) / l, m[1] + ny * o + t * (by - ay) / l) !== undefined), inn = got(-0.6), out = got(1) , z = place.ground(m[0] - nx * 0.3, m[1] - ny * 0.3)?.z, zo = around(m[0] + nx, m[1] + ny, (z ?? 0) + 2)?.z; if (!inn) lost++; console.log(`way out ${n} at ${m.map((v) => v.toFixed(1))}: reached ${inn}, 1 m beyond ${out}, ours ${z?.toFixed(2)}, theirs ${zo?.toFixed(2)}`); }
// 2. what a view costs, near state: our files, bodies and the row houses, without shadows
const cam = new THREE.PerspectiveCamera(), f = new THREE.Frustum(); let most = [0, 0];
for (const [name, [pos, look, mm]] of Object.entries(read('./views.json'))) { const eye = B(pos); await place.full(eye); for (let i = 0; i < 40; i++) place.update(eye, 0.1); cam.fov = (2 * Math.atan(12 / mm) * 180) / Math.PI; cam.aspect = 1.5; cam.near = 0.1; cam.far = 700; cam.position.copy(eye); cam.lookAt(B(look)); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); scene.updateMatrixWorld(true); f.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); let t = 0, c = 0, r = 0;
  scene.traverseVisible((o) => { if (!o.isMesh || !(o.isInstancedMesh ? o.count : 1) || !f.intersectsObject(o)) return; const g = o.geometry, n = ((g.index?.count ?? g.attributes.position.count) / 3) * (o.isInstancedMesh ? o.count : 1); t += n; c++; if (o.isInstancedMesh) r += n; }); most = [Math.max(most[0], t), Math.max(most[1], c)]; console.log(name.padEnd(8), `${(t / 1e3).toFixed(0)} k triangles (${(r / 1e3).toFixed(0)} k windows, doors), ${c} draws`); place.light(); }
console.log(`most: ${(most[0] / 1e3).toFixed(0)} k triangles, ${most[1]} draws`); assert(most[0] < 1e6 && most[1] < 250, 'over the budget'); assert.equal(lost, 0, 'a way out is not reached'); assert(worst[0] <= 0.1, 'a step over 10 cm'); place.dispose(); assert.equal(scene.children.length, 0, 'something stays in the scene'); console.log('ok');
