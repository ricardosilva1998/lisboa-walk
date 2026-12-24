// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/sail.check.mjs : a round of the ferry without a browser: no jumps, no hard turns, clear of the quay and the other boat, exactly at the pier
import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { BERTH, sway, timetable } from './sail.js';
const R = timetable(), LAND = JSON.parse(readFileSync(new URL('sail.land.json', import.meta.url)));
const inside = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const [a, b] = p[i], [d, e] = p[j]; if (b > y !== e > y && x < ((d - a) * (y - b)) / (e - b) + a) c = !c; } return c; };
let jump = 0, hard = 0, spin = 0, near = 1e9, top = 0, was = null; const hits = [];
for (let t = -60; t < R.cycle + 60; t += .1) { const a = R.at(t), b = R.at(t + R.apart); top = Math.max(top, a.v); near = Math.min(near, Math.hypot(a.x - b.x, a.y - b.y));
  if (was) { const d = Math.hypot(a.x - was.x, a.y - was.y); jump = Math.max(jump, Math.abs(d - (a.v + was.v) / 2 * .1)); hard = Math.max(hard, Math.abs(a.v - was.v) / .1); spin = Math.max(spin, Math.abs(Math.asin(a.u[0] * was.u[1] - a.u[1] * was.u[0])) / .1); }
  was = a; if (a.y > -1100) for (const f of [-14.6, -7, 0, 7, 14.6]) for (const l of [-3.63, 0, 3.63]) { const x = a.x + a.u[0] * f - a.u[1] * l, y = a.y + a.u[1] * f + a.u[0] * l; for (const [name, p] of LAND) if (inside(p, x, y) && !hits.some((h) => h[0] === name)) hits.push([name, Math.round(a.s), +t.toFixed(0), [x, y].map(Math.round)]); } }
console.log(`round ${(R.cycle / 60).toFixed(1)} min, ${R.length} m, a boat every ${(R.apart / 60).toFixed(1)} min; fastest ${top.toFixed(1)} m/s, jumps ${(jump * 100).toFixed(1)} cm, ${hard.toFixed(2)} m/s2, turns ${(spin * 57.3).toFixed(1)} degrees a second; boats at least ${near.toFixed(0)} m apart`); console.log('touches:', JSON.stringify(hits));
assert(jump < .06 && hard < .3 && spin * 57.3 < 4 && near > 30); const h = R.at(100); assert.equal(h.at, 'Cais do Sodré'); assert.equal(h.doors, 1); assert(Math.hypot(h.x - BERTH.at[0], h.y - BERTH.at[1]) < .01); assert.equal(hits.length, 0);
for (let t = 0; t < 900; t += .5) { const w = sway(t, 0, 5); assert(Math.abs(w.roll) < .03 && Math.abs(w.z + 10) < .12); } console.log('ok');
