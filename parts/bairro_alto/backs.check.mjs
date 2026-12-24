// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/bairro_alto/backs.check.mjs [place]      does the back or side of one house stand in the doors and windows of another front (less than 1.2 m behind it, or before it)?  shortcut: walls only, on the plan; look at pictures for roofs
import { readFileSync } from 'node:fs'; import { prepare, within } from '../chiado/rows.js';
const place = process.argv[2] ?? 'bairro_alto', list = prepare(JSON.parse(readFileSync(new URL(`../${place}/data/houses.json`, import.meta.url)))), bad = [];
const corner = (f, x, y, back) => { const u = [(f.b[0] - f.a[0]) / f.L, (f.b[1] - f.a[1]) / f.L], [d, w] = within(f, x, y, back); return [f.a[0] + u[0] * w + u[1] * d, f.a[1] + u[1] * w - u[0] * d]; };
const cross = (a, b, c, d) => { const o = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0; };
for (const g of list) { const hit = new Map(); for (const [y] of g.bays.map(y => [y])) { const u = [(g.b[0] - g.a[0]) / g.L, (g.b[1] - g.a[1]) / g.L], at = d => [g.a[0] + u[0] * y + u[1] * d, g.a[1] + u[1] * y - u[0] * d], p = at(1), q = at(-1.2);
  for (const f of list) if (f !== g && Math.hypot(f.a[0] - g.a[0], f.a[1] - g.a[1]) < f.L + g.L + 15) { const box = back => [[0, 0], [0, f.L], [-11, f.L], [-11, 0]].map(v => corner(f, ...v, back)), whole = box(), rear = box(true); if ([1, 2, 3].some(i => { const c = i === 2 ? rear : whole; return !(i === 1 && f.corner?.[1] || i === 3 && f.corner?.[0]) && cross(p, q, c[i], c[(i + 1) % 4]); })) hit.set(f.id, (hit.get(f.id) ?? 0) + 1); } }
  if (hit.size) bad.push([g.id, g.bays.length, [...hit].map(v => v.join(':')).join(' ')]); }
console.log(place, list.length, 'fronts;', bad.length, 'with another house in their openings'); for (const b of bad.slice(0, 25)) console.log(' ', ...b); process.exit(bad.length ? 1 : 0);
