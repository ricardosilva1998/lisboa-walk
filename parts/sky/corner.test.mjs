// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/sky/corner.test.mjs: you slide round the corner of a cafe terrace when it is only just in the way, and stop in front of its middle. Reads the rule for `solids` out of city/main.js
import { readFileSync } from 'node:fs'; import assert from 'node:assert';
const line = readFileSync(new URL('../../city/main.js', import.meta.url), 'utf8').split('\n').find(l => l.includes('of solids) {')); assert(line, 'the rule has moved');
const go = new Function('solids', 'a', 'me', 'x', 'y', line + '\nreturn [x, y];'), box = [[0, -10, 2.35, 5]];
const walk = (x, y = -4, n = 200) => { const me = { x, y }; for (let i = 0; i < n; i++) [me.x, me.y] = go(box, 0, me, me.x, me.y - .05); return me; };
for (const x of [-2.34, -2.1, 2.1, 2.34]) { const e = walk(x); assert(e.y < -13 && Math.abs(e.x) < 2.36 && Math.abs(e.x) > 2.34, `at ${x}: stands at ${e.x}, ${e.y}`); }
for (const x of [-1.5, 0, 1.5]) { const e = walk(x); assert(e.x === x && e.y === -5, `at ${x}: walked into the tables, ${e.x}, ${e.y}`); }
{ let me = { x: 3, y: -10 }; for (let i = 0; i < 50; i++) [me.x, me.y] = go(box, 0, me, me.x - .05, me.y); assert(me.x === 2.35 && me.y === -10, 'from the side it holds'); }
console.log('corners ok');
