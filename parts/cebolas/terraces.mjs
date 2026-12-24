// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Terraces as loose triangles for look.py (pictures without a browser; the walk copies the shared pieces itself).   node parts/cebolas/terraces.mjs   -> cache/terraces.f32: x y z r g b per corner, project metres
import { readFileSync, writeFileSync } from 'node:fs';
const root = new URL('../..', import.meta.url).pathname, { loadPieces } = await import('../../city/build.js'), P = await loadPieces(async (u, as) => as === 'json' ? JSON.parse(readFileSync(root + u)) : new Blob([readFileSync(root + u)])), out = [];
for (const [name, x, y, z, turn] of JSON.parse(readFileSync(root + 'parts/cebolas/data/terraces.json')).spots) { const c = Math.cos(turn), s = Math.sin(turn), tint = name === 'parasol' ? [.80, .78, .72] : [1, 1, 1];
  for (const [part, d] of Object.entries(P[name][0])) if (part !== 'fac') for (const v of d.idx) { const [a, b, h] = d.pos.subarray(3 * v, 3 * v + 3); out.push(x + a * c - b * s, y + a * s + b * c, z + h, ...[0, 1, 2].map(i => (d.col[4 * v + i] / 255) ** 2 * (d.kind?.[4 * v + 3] ? tint[i] : 1))); } }
if (!out.every(Number.isFinite)) throw new Error('a shared piece has changed its form'); writeFileSync(root + 'parts/cebolas/cache/terraces.f32', new Float32Array(out)); console.log(out.length / 18, 'triangles');
