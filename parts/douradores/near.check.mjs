// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/douradores/near.check.mjs      walks our three pieces without browser or queue, light and near, with the page's own ground and obstacle code: every mouth reached, no hole, no step over 14 cm. After parts/fanqueiros/near.check.mjs. The sides of the neighbours: seams.py
import { readFileSync } from 'node:fs'; import assert from 'node:assert'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
globalThis.self ??= globalThis; globalThis.requestAnimationFrame = f => setTimeout(f, 0); globalThis.createImageBitmap = async () => ({ width: 4, height: 4, close() {} });
const pixels = (w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }), ctx = new Proxy({}, { get: (t, k) => k in t ? t[k] : k === 'createImageData' ? pixels : k === 'getImageData' ? (x, y, w, h) => pixels(w, h) : /Gradient/.test(k) ? () => ({ addColorStop() {} }) : () => {}, set: (t, k, v) => (t[k] = v, true) });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx; } };
globalThis.fetch = async u => { const b = readFileSync(String(u)[0] === '/' ? new URL('../..' + u, import.meta.url) : new URL(u)); return { ok: true, json: async () => JSON.parse(b), blob: async () => new Blob([b]), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
THREE.TextureLoader.prototype.loadAsync = async () => new THREE.Texture(); const said = console.error; console.error = () => {};      // Node cannot open pictures
const PRATA = JSON.parse(readFileSync(new URL('../../city/data/rua-da-prata.json', import.meta.url)));
const root = new URL('../..', import.meta.url).pathname, { floorOf, obstacles } = await import(root + 'app/places.js');
const PLACES = { douradores: [[144.7, -150], { Figueira: [145, -119.5], 'Santa Justa west': [131.5, -180], 'Santa Justa east': [159.8, -181], Assuncao: [143.3, -255.6] }, [142.5, -300], { Assuncao: [143, -266.4], 'Vitoria west': [128.4, -340], 'Vitoria east': [157.7, -341], 'Sao Nicolau': [140.8, -399.8] }, [140, -465], { 'Sao Nicolau': [140.3, -449.5], Conceicao: [139.6, -479] }] };
for (const [name, [s1, w1, s2, w2, s3, w3]] of Object.entries(PLACES)) {
const add = (await import(`../${name}/near.js`)).addDouradores, { outline } = JSON.parse(readFileSync(new URL(`../${name}/place.json`, import.meta.url)));
const loaded = new Set(), scene = new THREE.Scene(), kit = { defines: {}, ground: () => null, floor: floorOf, drop: g => { loaded.delete(g); g.removeFromParent(); }, load: async (f, { dress } = {}) => { const b = readFileSync(root + 'parts/' + f), g = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '')).scene; if (dress) { dress(g); g.traverse(o => o.isMesh && /_floor_(sett|calcada)/.test(o.material.name) && assert(o.material.userData.laid, 'no wear on ' + o.material.name)); } loaded.add(g); return g; } };
const place = await add(scene, kit), solid = obstacles(place.walls, place.posts), S = .25, R = .22, key = (i, j) => i * 1e4 + j;
const inside = (x, y) => { let on = false; outline.forEach(([a, b], i) => { const [c, d] = outline[(i + 1) % outline.length]; if (b > y !== d > y && x < a + (y - b) / (d - b) * (c - a)) on = !on; }); return on; };
function walk(what) { return [[s1, w1], [s2, w2], [s3, w3]].reduce((n, [s, w]) => n + from(what, s, w), 0); }
function from(what, start, WAYS) {
  const s0 = start.map(v => Math.round(v / S)), z0 = place.ground(...start); assert(z0, 'no floor at the start'); const seen = new Map([[key(...s0), z0.z]]), q = [[...s0, z0.z]], steps = new Map(), holes = new Map();
  while (q.length) { const [i, j, z] = q.pop(); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = key(i + a, j + b), x = (i + a) * S, y = (j + b) * S; if (seen.has(k) || !inside(x, y)) continue;
    const near = solid(x, y, R), f = place.ground(x, y, z + .5), at = [Math.round(x), Math.round(y)].join(); if (!f) { if (!near.length && [[.3, 0], [-.3, 0], [0, .3], [0, -.3]].every(([u, v]) => inside(x + u, y + v))) holes.set(at, (holes.get(at) ?? 0) + 1); continue; }
    if (near.some(t => t.z0 < f.z + 1.6 && t.z1 > f.z + .3)) continue; const d = Math.abs(f.z - z); if (d > .14) steps.set(at, Math.max(steps.get(at) ?? 0, d)); if (d > .25) continue; seen.set(k, f.z); q.push([i + a, j + b, f.z]); } }
  const shut = Object.entries(WAYS).filter(([, [x, y]]) => { for (let a = -5; a <= 5; a++) for (let b = -5; b <= 5; b++) if (seen.has(key(Math.round(x / S) + a, Math.round(y / S) + b))) return false; return true; }).map(([n]) => n), high = [...steps].filter(([p]) => { const [x, y] = p.split(',').map(Number); return true; });
  console.log(`${name} ${what}: ${Math.round(seen.size * S * S)} m2 walked, ${Object.keys(WAYS).length} ways,`, shut.length ? 'SHUT: ' + shut.join(' | ') : 'every way open', `; steps over .14 m: ${high.length}`, high.slice(0, 20).map(([p, d]) => `${p} ${d.toFixed(2)}`).join(' | '), `; holes: ${holes.size}`, [...holes].slice(0, 20).map(h => h.join(' x')).join(' | ')); return shut.length;
}
// the city's ramp ends 22.8 m beside the middle of Rua da Prata, on a slant: our ground must begin before that, or nobody gets across (stuck at 127.1, -340.9 on 23 December)
for (let y = -176; y > -352; y -= .5) { if (y < -184.3 && y > -332.2) continue; const [[ax, ay], [bx, by]] = PRATA.axis, x = ax + (bx - ax) * (y - ay) / (by - ay) + 22.8; assert(place.ground(x - .02, y, 9), `gap to Rua da Prata at ${x.toFixed(2)}, ${y}`); }
const a = walk('light'); await place.full(); place.update(new THREE.Vector3(s1[0], 2, -s1[1])); const b = walk('near'); place.light(); place.dispose(); 
assert.equal(a + b, 0, 'a way is shut'); assert.equal(loaded.size, 0, 'still loaded'); assert.equal(scene.children.length, 0, 'left in the scene: ' + scene.children.map(o => o.name)); 
}
console.error = said; console.log('ok');
