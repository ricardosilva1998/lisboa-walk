// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/sapateiros_south/lanterns.check.mjs: every wall lantern hangs at least .95 m from the middle of a window, and none twice at one place
import { readFileSync } from 'node:fs'; import assert from 'node:assert';
const F = JSON.parse(readFileSync(new URL('./data/houses.json', import.meta.url))), src = readFileSync(new URL('./street.js', import.meta.url), 'utf8'), body = src.slice(src.indexOf('export function lanterns'), src.indexOf('export async function')).replace('export ', '');
const L = new Function(`const STEP = ${/STEP = (\d+)/.exec(src)[1]}; ${body}; return lanterns;`)()(F);
for (const [x, y] of L) { const f = F.map(f => { const l = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), u = [(f.b[0] - f.a[0]) / l, (f.b[1] - f.a[1]) / l], t = (x - f.a[0]) * u[0] + (y - f.a[1]) * u[1]; return { f, l, t, d: Math.abs((x - f.a[0]) * u[1] - (y - f.a[1]) * u[0]) + Math.max(0, -t, t - l) }; }).sort((a, b) => a.d - b.d)[0]; const gap = Math.min(...f.f.bays.map(b => Math.abs(b - f.t))); console.log(f.f.id, y.toFixed(1), 'nearest window', gap.toFixed(2)); assert(f.d < .05 && gap > .94, f.f.id); }
for (const p of L) assert(L.filter(q => Math.hypot(p[0] - q[0], p[1] - q[1]) < 6).length === 1, 'two lanterns within 6 m at y ' + p[1]);
console.log(L.length, 'lanterns, all between windows');
