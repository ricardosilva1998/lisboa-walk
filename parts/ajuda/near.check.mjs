// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/ajuda/near.check.mjs      the plug-in without a browser: every way out is reached on foot from the forecourt, no step over 10 cm, triangles and draws per view
// before: build.py, around.py (the simple city's ground at the ways out), houses.mjs (its houses)
import { readFileSync, writeFileSync } from 'node:fs';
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
const { addAjuda } = await import('./near.js'), { floorOf, obstacles } = await import('../../app/places.js');
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), B = ([x, y, z]) => new THREE.Vector3(x, z, -y);
async function load(name) { const g = new THREE.Group(); g.name = name; for (const q of (await io.read(ROOT + 'parts/' + name)).getRoot().listNodes()) for (const p of q.getMesh()?.listPrimitives() ?? []) { const a = p.getAttribute('POSITION'), m = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(a.getArray()), 3)).setIndex(new THREE.BufferAttribute(p.getIndices().getArray(), 1)), new THREE.MeshStandardMaterial({ name: p.getMaterial().getName() })); m.name = q.getName(); m.applyMatrix4(new THREE.Matrix4().fromArray(q.getWorldMatrix())); g.add(m); } return g; }
// the ground round us: the simple city
const soup = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(read('./cache/around.json').flat(1).flatMap(([x, y, z]) => [x, z, -y])), 3)), new THREE.MeshStandardMaterial({ name: 'city' })), town = new THREE.Group(); town.add(soup);
const around = floorOf(town, /city/);
const scene = new THREE.Scene(), kit = { defines: {}, toSun: new THREE.Vector3(1, 1, 1), far: { index: { river: -12 } }, load, drop: (g) => scene.remove(g), floor: floorOf, ground: around };
const place = await addAjuda(scene, kit), hit = obstacles(place.walls, place.posts), start = [-5005, 915], walk = read('./walk.json');
const HOUSES = new Set(read('./cache/houses.json')), house = (x, y, r) => [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]].some(([a, b]) => HOUSES.has(Math.round((x + a) * 2) + 20000 * Math.round((y + b) * 2)));
// 1. walking: every 25 cm, a body of 30 cm, the ground looked at every 5 cm. Outside our floor the simple city's ground counts. Twice: on the smooth floor, then on the real one
const D = 0.25, W = 3000, key = (x, y) => Math.round((x + 5490) / D) + W * Math.round((y - 765) / D), GOAL = read('./data/goals.json');
function tour(state) {
  const G = (x, y, top) => { const a = place.ground(x, y, top); return a ? a.z : around(x, y, top)?.z; }, seen = new Map([[key(...start), G(...start, 85)]]), queue = [start]; let worst = [0], steep = 0; const drops = [];
  for (const [x0, y0] of queue) { const z0 = seen.get(key(x0, y0));
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = x0 + a * D, y = y0 + b * D, k = key(x, y); if (seen.has(k) || x < -5488 || x > -4845 || y < 767 || y > 1098) continue; if (house(x, y, 0.3) || hit(x, y, 0.3).some((o) => z0 > o.z0 && z0 < o.z1)) continue; let z = z0, ok = true;
      for (let s = 1; s <= 5; s++) { const px = x0 + (a * D * s) / 5, py = y0 + (b * D * s) / 5, n = G(px, py, z + 1); if (n === undefined || n === null) { ok = false; break; } const d = Math.abs(n - z), mine = place.ground(px, py, z + 1); if (mine && d > worst[0]) worst = [d, x, y, z, n]; if (d > 0.1) { ok = false; steep++; if (d > 0.25) drops.push([x, y, z, n]); break; } z = n; }
      if (ok) { seen.set(k, z); queue.push([x, y]); } } }
  console.log(`${state}: walked ${(seen.size * D * D).toFixed(0)} m2; places where a step over 10 cm stops one: ${steep}; greatest ${(worst[0] * 100).toFixed(0)} cm at ${worst.slice(1).map((v) => v.toFixed(2))}`);
  const by = (x, y, r) => { for (let a = -r; a <= r; a += D) for (let b = -r; b <= r; b += D) if (Math.hypot(a, b) <= r && seen.has(key(x + a, y + b))) return seen.get(key(x + a, y + b)); }; let lost = 0;
  for (const [n, [x, y, z]] of Object.entries(GOAL)) { const got = by(x, y, 1.5), ok = got !== undefined && (z === undefined || Math.abs(got - z) < 1.6); if (!ok) { lost++; console.log(`  NOT REACHED ${n} (${x}, ${y})${got === undefined ? '' : ' height ' + got.toFixed(1)}`); } }
  const open = walk.open.filter(([ax, ay, bx, by_]) => Math.hypot(bx - ax, by_ - ay) > 1); let shut = 0; for (const [ax, ay, bx, by_] of open) { const l = Math.hypot(bx - ax, by_ - ay), m = [(ax + bx) / 2 + (by_ - ay) / l, (ay + by_) / 2 - (bx - ax) / l]; if (by(...m, 0.8) === undefined) { shut++; if (shut < 12) console.log(`  border not crossed at ${m.map((v) => v.toFixed(1))}, ours ${place.ground(m[0] - 1.4 * (by_ - ay) / l, m[1] + 1.4 * (bx - ax) / l, 200)?.z.toFixed(2)}, theirs ${around(...m, 200)?.z.toFixed(2)}`); } }
  console.log(`  open border: ${open.length - shut} of ${open.length} pieces crossed; goals: ${Object.keys(GOAL).length - lost} of ${Object.keys(GOAL).length}`); return { lost, seen, drops };
}
// --ways: ways.json for look.mjs --walk: from goal to goal in the order of goals.json, on the real floor, 70 cm from every wall, no bank over 45 degrees, as few corners as possible
function ways() {
  const G = (x, y, top) => (place.ground(x, y, top) ?? around(x, y, top))?.z, R = 0.7;
  const line = (x0, y0, z, x1, y1) => { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 0.05); for (let s = 1; s <= n; s++) { const x = x0 + ((x1 - x0) * s) / n, y = y0 + ((y1 - y0) * s) / n, h = G(x, y, z + 1); if (h === undefined || Math.abs(h - z) > 0.05) return; if (s % 4 === 0 || s === n) if (house(x, y, R) || hit(x, y, R).some((o) => h > o.z0 && h < o.z1)) return; z = h; } return z; };
  const out = {}, list = Object.entries(GOAL); let [px, py] = start, pz = G(...start, 85);
  for (const [name, [gx, gy]] of list) { const from = new Map([[key(px, py), null]]), q = [[px, py, pz]]; let end;
    for (const [x, y, z] of q) { if (Math.hypot(x - gx, y - gy) < 1.5) { end = [x, y, z]; break; } for (const [a, b] of [[D, 0], [-D, 0], [0, D], [0, -D], [D, D], [D, -D], [-D, D], [-D, -D]]) { const k = key(x + a, y + b); if (from.has(k) || x < -5488 || x > -4845 || y < 767 || y > 1098) continue; const n = line(x, y, z, x + a, y + b); if (n === undefined) continue; from.set(k, [x, y, z]); q.push([x + a, y + b, n]); } }
    if (!end) { console.log('no way to', name); continue; }
    const path = []; for (let p = end; p; p = from.get(key(p[0], p[1]))) path.unshift(p); const slim = [path[0]]; for (let i = 0; i < path.length - 1;) { let j = path.length - 1; while (j > i + 1 && !(Math.hypot(path[j][0] - path[i][0], path[j][1] - path[i][1]) < 60 && Math.abs((line(...path[i], path[j][0], path[j][1]) ?? 1e9) - path[j][2]) < 0.05)) j = j - i > 60 ? j - 20 : j - 1; slim.push(path[j]); i = j; }
    out[name] = slim.map(([x, y]) => [+x.toFixed(2), +y.toFixed(2)]); [px, py, pz] = end; }
  writeFileSync(here('./ways.json'), JSON.stringify(out).replaceAll('],"', ']\n,"')); console.log('ways:', Object.values(out).map((w) => w.length).join(' '), 'corners,', Object.values(out).reduce((s, w) => s + w.slice(1).reduce((t, p, i) => t + Math.hypot(p[0] - w[i][0], p[1] - w[i][1]), 0), 0).toFixed(0), 'm');
}
const one = tour('smooth floor'); await place.full(B([...start, 80])); const two = tour('real floor'); if (process.argv.includes('--ways')) ways(); place.light(); const lost = one.lost + two.lost;
writeFileSync(here('./cache/drops.json'), JSON.stringify([one.drops, two.drops]));
for (const [n, t] of [['seen', two], ['seen_smooth', one]]) writeFileSync(here(`./cache/${n}.json`), JSON.stringify([...t.seen.keys()]));
// 2. what a view costs, near state: our files, bodies and the row houses, without shadows
const cam = new THREE.PerspectiveCamera(), f = new THREE.Frustum(); let most = [0, 0];
for (const [name, [pos, look, mm]] of Object.entries(read('./views.json'))) { const eye = B(pos); await place.full(eye); for (let i = 0; i < 40; i++) place.update(eye, 0.1); cam.fov = (2 * Math.atan(12 / mm) * 180) / Math.PI; cam.aspect = 1.5; cam.near = 0.1; cam.far = 700; cam.position.copy(eye); cam.lookAt(B(look)); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); scene.updateMatrixWorld(true); f.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); let t = 0, c = 0, r = 0;
  scene.traverseVisible((o) => { if (!o.isMesh || !(o.isInstancedMesh ? o.count : 1) || !f.intersectsObject(o)) return; const g = o.geometry, n = ((g.index?.count ?? g.attributes.position.count) / 3) * (o.isInstancedMesh ? o.count : 1); t += n; c++; if (o.isInstancedMesh) r += n; }); most = [Math.max(most[0], t), Math.max(most[1], c)]; console.log(name.padEnd(8), `${(t / 1e3).toFixed(0)} k triangles (${(r / 1e3).toFixed(0)} k instanced), ${c} draws`); place.light(); }
console.log(`most: ${(most[0] / 1e3).toFixed(0)} k triangles, ${most[1]} draws`); assert(most[0] < 1e6 && most[1] < 250, 'over the budget'); assert.equal(lost, 0, 'a place or way is not reached'); place.dispose(); assert.equal(scene.children.length, 0, 'something stays in the scene'); console.log('ok');
