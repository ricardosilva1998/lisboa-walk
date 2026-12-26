// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/jose_c/street.check.mjs: everything of street.js stands on our own floor, posts on pavement, no broken numbers
import { readFileSync } from 'node:fs'; import assert from 'node:assert';
const { street } = await import('./street.js'), read = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url))), { at, mesh, plot } = read('./data/floor.json'), T = [];
for (const [kind, { v, f }] of Object.entries(mesh)) if (kind !== 'mark' && kind !== 'joint') for (let i = 0; i < f.length; i += 3) T.push([kind, ...[0, 1, 2].map((k) => [at[0] + v[3 * f[i + k]] / 100, at[1] + v[3 * f[i + k] + 1] / 100, v[3 * f[i + k] + 2] / 100])]);
const ground = (x, y) => { let best = null; for (const [kind, a, b, c] of T) { const d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); if (Math.abs(d) < 1e-6) continue; const u = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d, w = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d; if (u >= -1e-6 && w >= -1e-6 && u + w <= 1 + 1e-6) { const z = a[2] + u * (b[2] - a[2]) + w * (c[2] - a[2]); if (!best || z > best.z) best = { z, kind }; } } return best; };
const s = street({ houses: read('./data/houses.json'), ground, plot: [...plot[0], 13.75] }), p = s.geometry.attributes.position;
assert(p.array.every(Number.isFinite), 'broken numbers'); for (const q of s.posts) assert(/calcada|kerb/.test(ground(q.x, q.y).kind), `post on the road at ${q.x}, ${q.y}`);
console.log(p.count / 3, 'triangles', s.posts.length, 'posts');
for (const [n, x, y, want] of [['light', -122.42, 661.2, 'calcada'], ['light', -124.37, 645.72, 'calcada'], ['light', -109.54, 658.05, 'calcada'], ['hydrant', -110.05, 647.95, 'calcada'], ['meter', -130.7, 690.3, 'calcada']]) assert.equal(ground(x, y)?.kind, want, n);
