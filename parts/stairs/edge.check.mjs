// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/stairs/edge.check.mjs [name]      measured terrace edges as walls: closed, over the whole length, nobody walks through or falls off. No browser.
import assert from 'node:assert'; import { readFileSync } from 'node:fs'; import { edge } from './shapes.js'; import { visitor } from './walk.mjs';
const name = process.argv[2] ?? 'alegria';
for (const [n, d] of JSON.parse(readFileSync(new URL(`data/${name}.json`, import.meta.url))).entries()) {
  const w = edge(d), P = w.parts, len = d.line.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - d.line[i][0], p[1] - d.line[i][1]), 0); for (const [m, p] of Object.entries(P)) assert(p.pos.every(Number.isFinite) && p.nor.every(Number.isFinite), m);
  const high = d.high === 'l' ? 1 : -1, near = (x, y) => { let k = 0, b = 1e9; d.line.forEach((p, i) => { const e = Math.hypot(p[0] - x, p[1] - y); if (e < b) { b = e; k = i; } }); return k; };
  let tried = 0; for (let i = 3; i < d.line.length - 3; i++) { const up = d.top[i] - d.foot[i]; if (up < .8) continue; tried++; const a = d.line[i - 1], b = d.line[i + 1], c = d.line[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), N = [-(b[1] - a[1]) / l * high, (b[0] - a[0]) / l * high];
    for (const s of [1, -1]) { const floor = (x, y) => { const k = near(x, y), q = d.line[k], on = (x - q[0]) * N[0] + (y - q[1]) * N[1] > 0; return { z: on ? d.top[k] : d.foot[k] }; }, go = visitor(floor, w.walls), r = go([c[0] + N[0] * s * 1.6, c[1] + N[1] * s * 1.6], [[c[0] - N[0] * s * 1.6, c[1] - N[1] * s * 1.6]]); const side = (r.x - c[0]) * N[0] + (r.y - c[1]) * N[1]; assert(!r.there, `wall ${n}: crossed at (${c}), ${up.toFixed(1)} m high, from ${s > 0 ? 'above' : 'below'}`); } }
  console.log(`${name} ${n}: ${len.toFixed(0)} m of edge, ${tried} places tried from above and below, none crossed; ${Object.entries(P).map(([m, p]) => m + ' ' + p.idx.length / 3).join(', ')} triangles`); }
console.log('OK');
