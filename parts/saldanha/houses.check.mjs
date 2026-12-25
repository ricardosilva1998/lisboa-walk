// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/saldanha/houses.check.mjs      every house builds, no broken numbers, triangles near and far
import { readFileSync } from 'node:fs';
import assert from 'node:assert';
const { house, NAMES } = await import('./houses.js'), shape = JSON.parse(readFileSync(new URL('./data/shape.json', import.meta.url))); let near = 0, far = 0;
assert.deepEqual(Object.keys(shape).filter((n) => !NAMES.includes(n)), []);
for (const [n, b] of Object.entries(shape)) { const [a, c] = [house(n, b, true), house(n, b, false)]; for (const s of [a.S, a.G, c.S, c.G]) { for (const k of ['pos', 'nor', 'col', 'win', 'wid']) assert(s[k].every(Number.isFinite), `${n}: ${k} not a number`); assert(Math.max(...[s.idx.reduce((x, y) => Math.max(x, y), 0)]) < s.pos.length / 3); assert.equal(s.wid.length * 3, s.pos.length); }
  const t = a.S.triangles + a.G.triangles, u = c.S.triangles + c.G.triangles; near += t; far += u; if (process.argv[2]) console.log(n.padEnd(12), t, u); }
console.log(Object.keys(shape).length, 'houses', near, 'triangles near,', far, 'far');
