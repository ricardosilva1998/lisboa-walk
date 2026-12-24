// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/municipio/edge.check.mjs [place]: can somebody walk from the simple city's streets into a building of the place? Names stretches of its outline that are neither open ground (walk.json `open`) nor shut by a wall. Loader from far/ways.mjs
import { readFileSync } from 'node:fs';
const ROOT = new URL('../..', import.meta.url).pathname,
  BODY = 0.45;
globalThis.fetch = async (u) => {
  const b = readFileSync(ROOT + u.slice(1));
  return { ok: true, json: async () => JSON.parse(b), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
};
// pictures count as loaded at once
globalThis.document = { createElementNS: () => ({ addEventListener: (type, f) => type === 'load' && setTimeout(f), removeEventListener() {} }) };
globalThis.self = globalThis;
const { openFar } = await import(ROOT + 'far/tiles.js'),
  far = await openFar({ add() {}, remove() {} }, { around: false });
async function near([x, y]) {
  const eye = { x, y: 81, z: -y, clone: () => eye, distanceTo: () => 0 };
  while (far.follow(eye)) await new Promise((r) => setTimeout(r, 2));
}

const J = p => JSON.parse(readFileSync(ROOT + `parts/${process.argv[2] ?? 'municipio'}/` + p)), O = J('place.json').outline, w = J('data/walk.json'), h = J('data/houses.json');
const inp = (x, y, P) => { let r = false; P.forEach(([a, b], i) => { const [c, d] = P[(i + 1) % P.length]; if (b > y !== d > y && x < (c - a) * (y - b) / (d - b) + a) r = !r; }); return r; };
const lines = [...w.walls, ...h.map(f => [...f.a, ...f.b])], dist = (x, y, [a, b, c, d]) => { const L = (c - a) ** 2 + (d - b) ** 2, t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / L)); return Math.hypot(x - a - t * (c - a), y - b - t * (d - b)); };
let run = null, bad = 0; const say = () => { if (run) bad++, console.log('open side, not my floor:', run.a, '->', run.b, run.n, 'm'); run = null; };
for (let i = 0; i < O.length; i++) { const a = O[i], b = O[(i + 1) % O.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let s = .5; s < l; s += 1) { const x = a[0] + (b[0] - a[0]) * s / l, y = a[1] + (b[1] - a[1]) * s / l; let n = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; if (inp(x + n[0] * .1, y + n[1] * .1, O)) n = n.map(q => -q); await near([x, y]);
  const X = x + n[0] * .7, Y = y + n[1] * .7, g = far.under(X, Y), out = g && !far.indoors(X, Y, g.z), mine = w.open.some(q => dist(x, y, q) < .5), shut = lines.some(q => dist(x, y, q) < .8);
  if (out && !mine && !shut) { run ??= { a: [x, y].map(q => +q.toFixed(1)), n: 0 }; run.b = [x, y].map(q => +q.toFixed(1)); run.n++; } else say(); } }
say(); console.log(bad ? 'FAIL' : 'ok'); process.exit(bad ? 1 : 0);
