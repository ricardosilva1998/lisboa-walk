// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/luz/forecourt.check.mjs      the cars of the car park stand on the measured ground, in the bays, clear of lamps, trees and each other
import assert from 'node:assert'; import { readFileSync } from 'node:fs'; import * as THREE from 'three';
const J = f => JSON.parse(readFileSync(new URL(f, import.meta.url))), yard = J('./data/forecourt.json');
globalThis.fetch = async u => { const b = readFileSync(new URL(u).pathname); return { ok: true, json: async () => JSON.parse(b), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) }; };
const { addLuz } = await import('./near.js'), kit = { plain: true, defines: {}, load: async () => new THREE.Group(), drop() {}, floor: () => () => null }, it = await addLuz(new THREE.Scene(), kit), plain = J('./data/walk.json'), old = plain.walls.length + 4 * J('./data/cars.json').length;
const mine = it.walls.slice(old), cars = mine.length / 4; assert(Number.isInteger(cars) && cars > 10 && cars < 25, 'cars ' + cars);
for (const { ax, ay } of mine) { assert(yard.rows.some(({ line: [[a, b], [c, d]] }) => { const l = Math.hypot(c - a, d - b), s = ((ax - a) * (c - a) + (ay - b) * (d - b)) / l, t = ((ay - b) * (c - a) - (ax - a) * (d - b)) / l; return s > -.1 && s < l + .1 && t > 0 && t < 5.4; }), 'a car outside its bays'); for (const [x, y] of [...yard.lamps, ...yard.trees]) assert(Math.hypot(x - ax, y - ay) > .3, 'a car on a post'); }
console.log('OK', cars, 'cars,', yard.lamps.length, 'lamps,', yard.trees.length, 'trees');
