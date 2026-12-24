// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/alfama/feet.mjs <houses.json>      footprint of each front as the house tool really builds it (parts/chiado/rows.js prepare()): used by feet.py
import { readFileSync } from 'node:fs';
const ctx = new Proxy({}, { get: (t, k) => k in t ? t[k] : k === 'createImageData' ? (w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }) : /Gradient/.test(k) ? () => ({ addColorStop() {} }) : () => {}, set: (t, k, v) => (t[k] = v, true) });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx; } };
const { prepare } = await import('../chiado/rows.js');
console.log(JSON.stringify(prepare(JSON.parse(readFileSync(process.argv[2]))).map(f => ({ id: f.id, a: f.a, b: f.b, z: f.z, cut: f.cut, corner: f.corner ?? [], lane: !!f.lane }))));
