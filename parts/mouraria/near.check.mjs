// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/mouraria/near.check.mjs      opens the place in Node with stand-ins for the two glb files: form of what it returns, walls, start and end. No picture, no browser
import { readFileSync } from 'node:fs'; import assert from 'node:assert'; import * as THREE from 'three';
const ctx = new Proxy({}, { get: (t, k) => k in t ? t[k] : k === 'createImageData' ? (w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }) : /Gradient/.test(k) ? () => ({ addColorStop() {} }) : () => {}, set: (t, k, v) => (t[k] = v, true) });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx; } };
globalThis.fetch = async u => { const b = readFileSync(String(u)[0] === '/' ? new URL('../..' + u, import.meta.url) : new URL(u)); return { ok: true, json: async () => JSON.parse(b), blob: async () => new Blob([b]), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) }; };
globalThis.createImageBitmap = async () => ({ width: 4, height: 4, close() {} }); THREE.TextureLoader.prototype.loadAsync = async () => new THREE.Texture();
THREE.TextureLoader.prototype.load = () => new THREE.Texture();      // parts/stairs loads its pictures this way
const { addMouraria } = await import('./near.js'), scene = new THREE.Scene(), dropped = []; let floors = 0;
const mesh = n => new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ name: n })), glb = () => { const g = new THREE.Group(); g.add(mesh('mouraria_floor_calcada'), mesh('mouraria_floor_steps'), mesh('mouraria_shell')); return g; };
const kit = { load: async () => glb(), drop: g => { scene.remove(g); dropped.push(g); }, floor: (g, re, kinds) => { g.traverse(o => { if (o.isMesh && re.test(o.material.name)) { floors++; assert(kinds[o.material.name]); assert(!o.visible); } }); return () => 0; } };
const before = scene.children.length, p = await addMouraria(scene, kit); assert.equal(floors, 2); assert(p.walls.length > 500 && p.walls.every(w => ['ax', 'ay', 'bx', 'by', 'z0', 'z1'].every(k => Number.isFinite(w[k])) && w.z1 > w.z0), 'walls');
for (const k of ['ground', 'full', 'light', 'update', 'dispose']) assert.equal(typeof p[k], 'function', k);
let full = 'full() not run: it needs the browser'; try { await p.full(new THREE.Vector3(490, 10, -118)); p.update(new THREE.Vector3(500, 11, -100)); p.light(); full = 'full(), update(), light() ran'; } catch (e) { full += ` (${e.message.slice(0, 90)})`; }
p.dispose(); assert.equal(scene.children.length, before, 'something stays in the scene'); console.log(p.walls.length, 'walls,', floors, 'floors,', full + ', nothing left after dispose()');
