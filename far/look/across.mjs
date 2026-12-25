// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The edge between the big city and a piece, with the page's own step, no browser: WALK=$PWD/far/cache/look/piece/ node far/look/across.mjs saldanha
// 1. every road and path of the plan's `joints` walked over the edge both ways; 2. the ground 3 cm on either side of the edge, every metre
import { readFileSync } from 'node:fs';
globalThis.walk = { covered: true }; globalThis.location = { search: '' };
const name = process.argv[2], { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'), J = JSON.parse(readFileSync(new URL(`../../parts/roads_plan/${name}.json`, import.meta.url)));
const [A, B] = J.edge, L = Math.hypot(B[0] - A[0], B[1] - A[1]), u = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], n = [-u[1], u[0]]; // n: into the piece, whose corners turn left
let now = performance.now(), told = new Set();
const settle = async (x, y, z) => { const e = new Vector3(x, z + 1.7, -y); for (let i = 0; i < 2500; i++) { const gone = T.far.follow(e, e); T.spots?.follow(e, 0.1, (now += 300), null); await new Promise((r) => setTimeout(r, 4)); if (i > 30 && !gone) return true; } console.log('NOT LOADED', x, y); return false; };
const go = (x, y, p, q, z) => { for (let i = 0; i < 700; i++) { const d = Math.hypot(p - x, q - y); if (d < 0.25) return z; const s = T.step(x, y, ((p - x) / d) * 0.12, ((q - y) / d) * 0.12, z, () => false); if (!s || Math.hypot(s[0] - x, s[1] - y) < 1e-4) return null; [x, y, z] = s; } return null; };
let ok = 0; const shut = [];
for (const j of J.joints) {
  const s = (j.at[0] - A[0]) * u[0] + (j.at[1] - A[1]) * u[1]; await settle(...j.at);
  let best = 0;
  for (const [o, lean] of [0, 1, -1, 2, -2, 3.5, -3.5].flatMap((o) => [0, 0.5, -0.5, 1, -1, 2, -2].map((l) => [o, l]))) {
    const P = (m) => [A[0] + u[0] * (s + o + lean * m) + n[0] * m, A[1] + u[1] * (s + o + lean * m) + n[1] * m], a = P(-5), b = P(5), za = T.ground(...a, j.at[2] + 2.5), zb = T.ground(...b, j.at[2] + 2.5); if (za == null || zb == null) continue;
    const there = go(...a, ...b, za.z ?? za) != null, back = go(...b, ...a, zb.z ?? zb) != null; best = Math.max(best, there + back); if (best === 2) break;
  }
  best === 2 ? ok++ : shut.push([j.name || j.kind, j.at.map(Math.round).join(), best]);
}
console.log(name, J.joints.length, 'joints', ok, 'free both ways; not:', JSON.stringify(shut));
const off = []; let holes = [], at = 0;
for (let s = 1; s < L - 1; s++) {
  if (s - at > 40 || s === 1) await settle(A[0] + u[0] * (at = s + 20), A[1] + u[1] * at, 70);
  const z = (m) => { const q = T.ground(A[0] + u[0] * s + n[0] * m, A[1] + u[1] * s + n[1] * m, 200); return q?.z ?? q; }, a = z(-0.03), b = z(0.03);
  if (a == null || b == null) holes.push([s, a ?? '-', b ?? '-']); else off.push([Math.abs(a - b), s, a - b]);
}
off.sort((a, b) => b[0] - a[0]);
console.log('edge', off.length, 'points, within 5 cm', off.filter((q) => q[0] <= 0.05).length, 'over 15 cm', off.filter((q) => q[0] > 0.15).length, 'holes', JSON.stringify(holes.slice(0, 10)), 'worst', JSON.stringify(off.slice(0, 14).map((q) => [q[1], +q[2].toFixed(2), ...[0, 1].map((k) => Math.round(A[k] + u[k] * q[1]))])));
for (const w of (process.argv[3] ?? '').split(',').filter(Boolean)) { // profile round some metres of the edge
  await settle(A[0] + u[0] * w, A[1] + u[1] * w, 70);
  for (let s = +w - 3; s <= +w + 3; s++) console.log(s, [-1, -0.3, -0.03, 0.03, 0.3, 1].map((m) => { const q = T.ground(A[0] + u[0] * s + n[0] * m, A[1] + u[1] * s + n[1] * m, 200); return q == null ? '-' : (q.z ?? q).toFixed(2) + (q.kind ?? ''); }).join('  '));
}
process.exit(0);
