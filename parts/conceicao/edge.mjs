// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/conceicao/edge.mjs <folder of a walk inside the project>: steps at our borders to Praça do Comércio with everybody's real floors loaded, as in the page (borders.mjs hands their file only the simple city: 13 cm there, 1 cm here). From parts/comercio/cache/kerb5.mjs
import { readFileSync } from 'node:fs'; const ROOT = ''; process.env.WALK = process.argv[2] + '/'; globalThis.walk = { covered: true }; globalThis.location = { search: '?places=comercio' };
const { T } = await import(ROOT + 'drive/route.mjs'), { Vector3 } = await import(ROOT + 'node_modules/three/build/three.module.js');
for (const [n, x, y, u, v, nx, ny] of [['Aurea x -52..-38', -52.3, -607, -38.4, -607, 0, 1], ['Prata x 92..107', 92, -608, 106.6, -608, 0, 1], ['wall stretch', -92.7, -592.6, -65.5, -592.6, 0, 1]]) {
  const e = new Vector3(x, 5, -y), t0 = performance.now(); for (let i = 0; i < 60; i++) { T.far.follow(e, e); T.spots.follow(e, .1, t0 + i * 1100, null); await new Promise(r => setTimeout(r, 40)); }
  const p = T.spots.all.find(p => p.folder === 'comercio'); for (let i = 60; i < 64; i++) { await new Promise(r => setTimeout(r, 1050)); T.far.follow(e, e); T.spots.follow(e, .1, t0 + i * 1100, null); } console.log('   up:', T.spots.all.filter(p => p.up && /comercio|crucif|juliao/.test(p.folder)).map(p => p.folder + (p.up.near ? '+' : '')).join(' '));
  const g = p.up.ground, L = Math.hypot(u - x, v - y), row = [];
  const N = Math.max(8, Math.round(L / .25)), bad = []; let far = 0, over = 0, n_ = 0;
  for (let k = 0; k <= N; k++) { const a = x + (u - x) * k / N, b = y + (v - y) * k / N, own = g(a - nx * .05, b - ny * .05)?.z; p.up.ground = () => null; const o = T.under(a + nx * .08, b + ny * .08)?.z; p.up.ground = g; if (own === undefined || o === undefined) continue; const d = 100 * Math.abs(own - o); n_++; row.push([a.toFixed(1), (100 * (own - o)).toFixed(1)]); if (d > 5) over++; if (d > far) { far = d; bad[0] = [a, b].map(q => q.toFixed(1)).join(); } }
  console.log('  ', n.padEnd(16), 'points', n_, 'largest', far.toFixed(1), 'cm at', bad[0], 'over 5 cm:', over, '\n      theirs minus ours, cm:', row.filter((_, i) => i % 2 === 0).map(r => r.join(':')).join(' '));
}
process.exit(0);
