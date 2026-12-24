// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What the main thread did in the longest frames of a walk: PROFILE=x.json node parts/aurea_south/walkview.mjs --root <site> --pause, then node parts/aurea_south/stalls.mjs x.json [how many frames]
import { readFileSync } from 'node:fs';
const { began, end, F, profile: p } = JSON.parse(readFileSync(process.argv[2])), by = new Map(p.nodes.map((n) => [n.id, n])), up = new Map(); for (const n of p.nodes) for (const c of n.children ?? []) up.set(c, n.id);
let t = p.startTime; const S = p.samples.map((id, i) => [(t += p.timeDeltas[i], (t - p.startTime) / 1000 + began), id, p.timeDeltas[i] / 1000]), frames = []; let e = end; for (let i = F.length - 1; i >= 0; i--) { frames.push([e - F[i][0], e, ...F[i]]); e -= F[i][0]; }
const call = (id) => { const f = by.get(id).callFrame; return `${f.functionName || '(anonymous)'} ${f.url.split('/').slice(-2).join('/')}:${f.lineNumber + 1}`; };
for (const [a, b, dt, x, y] of frames.sort((p, q) => q[2] - p[2]).slice(0, +(process.argv[3] ?? 6))) {
  const self = new Map(), all = new Map(), add = (m, k, v) => m.set(k, (m.get(k) ?? 0) + v), top = (m, n) => [...m].sort((p, q) => q[1] - p[1]).slice(0, n).map(([k, v]) => `${v.toFixed(0).padStart(6)} ${k}`).join('\n');
  for (const [s, id, d] of S) if (s > a && s <= b) { add(self, call(id), d); const seen = new Set(); for (let n = id; n; n = up.get(n)) { const k = call(n); if (!seen.has(k)) add(all, k, d); seen.add(k); } }
  console.log(`\n=== ${dt.toFixed(0)} ms at ${x.toFixed(0)},${y.toFixed(0)}, ${((a - began) / 1000).toFixed(1)} s\n own time\n${top(self, 9)}\n with what it calls\n${top(all, 22)}`);
}
