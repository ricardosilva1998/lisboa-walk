// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node far/meet.mjs     after outside.py: brings the edge of the land beyond the map (data/outside.json) to the height of the city's own ground there. It lay 30 cm to a metre lower at most streets in the east, a step one drives down but not up again. Fades out over 14 m. Run it once after each outside.py: a second run still moves some points at walls. Check: beyond.check.mjs
import { readFileSync, writeFileSync } from 'node:fs';
const ROOT = new URL('..', import.meta.url).pathname, read = f => readFileSync(ROOT + f), json = f => JSON.parse(read(f)), FADE = 14, MOST = 2.5 /* more is a wall, a quay or a bridge */;
globalThis.fetch = async u => { const b = read(u.slice(1)); return { ok: true, json: async () => JSON.parse(b), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
globalThis.document = { createElementNS: () => ({ addEventListener: (t, f) => t === 'load' && setTimeout(f), removeEventListener() {} }) }; globalThis.self = globalThis;
const { openFar, finder } = await import(ROOT + 'far/tiles.js'), far = await openFar({ add() {}, remove() {} }, { around: false }), area = json('far/data/index.json').area, o = json('far/data/outside.json'), P = o.points, land = finder([...P], o.triangles);
const near = async (x, y) => { const eye = { x, y: 81, z: -y, clone: () => eye, distanceTo: () => 0 }; while (far.follow(eye)) await new Promise(r => setTimeout(r, 2)); };
const turn = Math.sign(area.reduce((s, [x, y], i) => { const [X, Y] = area[(i + 1) % area.length]; return s + x * Y - X * y; }, 0)), inside = (x, y) => { let odd = false; for (let k = 0, j = area.length - 1; k < area.length; j = k++) { const [a, c] = area[k], [d, e] = area[j]; if (c > y !== e > y && x < (d - a) * (y - c) / (e - c) + a) odd = !odd; } return odd; };
const edges = area.map((a, i) => { const b = area[(i + 1) % area.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / L, (b[1] - a[1]) / L]; return { a, L, u, out: [u[1] * turn, -u[0] * turn] }; }), jobs = [];
for (let i = 0; i < P.length; i += 3) {
  let best = null; for (const e of edges) { const t = Math.min(e.L - .5, Math.max(.5, (P[i] - e.a[0]) * e.u[0] + (P[i + 1] - e.a[1]) * e.u[1])), q = [e.a[0] + e.u[0] * t, e.a[1] + e.u[1] * t], d = Math.hypot(P[i] - q[0], P[i + 1] - q[1]); if (!best || d < best.d) best = { d, q, e, t }; }
  if (best.d < FADE && (best.d < .3 || !inside(P[i], P[i + 1]))) jobs.push({ i, ...best });
}
jobs.sort((p, q) => edges.indexOf(p.e) - edges.indexOf(q.e) || p.t - q.t); let last = [1e9, 0], moved = 0, most = 0;
for (const { i, d, q, e } of jobs) {
  if (Math.hypot(q[0] - last[0], q[1] - last[1]) > 90) await near(...(last = q));
  const low = land(q[0] + e.out[0] * .05, q[1] + e.out[1] * .05), here = far.under(q[0] - e.out[0] * .3, q[1] - e.out[1] * .3, low ? low.z + MOST : -99); if (!low || !here || Math.abs(here.z - low.z) > MOST) continue;
  const by = (here.z - low.z) * (1 - d / FADE); if (Math.abs(by) > .02) { P[i + 2] = Math.round((P[i + 2] + by) * 100) / 100; moved++; most = Math.max(most, Math.abs(by)); }
}
writeFileSync(ROOT + 'far/data/outside.json', JSON.stringify(o)); console.log(jobs.length, 'points at the edge,', moved, 'moved, by', most.toFixed(2), 'm at most'); process.exit(0);
