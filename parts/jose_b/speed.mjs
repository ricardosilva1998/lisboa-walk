// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures a second along the street, both ways at walking height, in CHROME:  python3 tools/slot.py --web timeout 200 node parts/jose_b/speed.mjs
import { readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const way = JSON.parse(readFileSync(new URL('data/way.json', import.meta.url))), w = await walkPage('jose_b', { width: 1920, height: 1080 });
try {
  const all = [];
  for (const [pos, look] of way.filter((_, i) => i % 2 === 0)) { await w.go(pos, look, 24);
    const t = await w.run(`(async () => { const p0 = ${JSON.stringify(pos)}, p1 = ${JSON.stringify(look)}, d = city.square.town.drop(p0[1]), l = [], n = 180; let was = 0; for (let i = 0; i < n; i++) { const k = i / n * .4, p = p0.map((v, j) => v + (p1[j] - v) * k); city.setCamera({ pos: [p[0], p[1], p[2] - d], look: [p1[0], p1[1], p1[2] - d], mm: 24 }); const now = await new Promise(requestAnimationFrame); if (was) l.push(now - was); was = now; } l.sort((a, b) => a - b); return [l.length / l.reduce((a, b) => a + b), l[Math.floor(l.length * .95)], l.at(-1)]; })()`);
    all.push(t); console.log(pos.slice(0, 2).join(), (1000 * t[0]).toFixed(1) + ' a second, 95 % under', t[1].toFixed(1) + ' ms, longest', t[2].toFixed(1)); }
  console.log(w.errors.join('\n') || 'no errors');
} finally { await w.close(); }
