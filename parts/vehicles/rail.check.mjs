// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/rail.check.mjs : one whole round of every train, without a browser: no jump, no hard braking, no two trains on one place, right platforms
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { LENGTH, place, rail, timetable } from './rail.js';
const D = JSON.parse(readFileSync(new URL('rail.json', import.meta.url))), R = timetable(D), DT = .25;
console.log(`a round takes ${(R.cycle / 60).toFixed(1)} min, a train every ${(R.apart / 60).toFixed(1)} min; out ${(R.legs[0].takes / 60).toFixed(1)}, back ${(R.legs[1].takes / 60).toFixed(1)}`);
let was = null, top = 0, jump = 0, push = 0, climb = 0, near = 1e9; const calls = {};
for (let t = 0; t < R.cycle; t += DT) {
  const all = R.trains(t), a = all[0], p = place(a, 0), z = rail(a, 0); assert(a.s >= a.leg.first && a.s <= a.leg.last);
  if (was) { const d = Math.hypot(p[0] - was.p[0], p[1] - was.p[1]), same = a.leg === was.a.leg; jump = Math.max(jump, same || a.leg.way === 'back' ? (same ? Math.abs(d - (a.v + was.a.v) / 2 * DT) : 0) : 0); if (same) { push = Math.max(push, Math.abs(a.v - was.a.v) / DT); climb = Math.max(climb, Math.abs(z - was.z)); } else console.log(`changes track at ${was.a.leg.way === 'out' ? 'Algés' : 'Cais do Sodré'}: ${d.toFixed(2)} m`); if (!same && a.leg.way === 'out') assert(d < .6, 'jumps at Cais do Sodré, where everybody sees it'); }
  if (a.at) (calls[a.leg.way + ' ' + a.at] ??= [p, 0])[1] += DT;
  top = Math.max(top, a.v); was = { a, p, z };
  const cars = all.map((q) => [-30, -10, 10, 30].map((d) => place(q, d))); for (let i = 0; i < 3; i++) for (let k = i + 1; k < 3; k++) { const m = Math.min(...cars[i].flatMap((x) => cars[k].map((y) => Math.hypot(x[0] - y[0], x[1] - y[1])))); if (m < near) near = m; }
}
console.log(`fastest ${(top * 3.6).toFixed(0)} km/h, hardest ${push.toFixed(2)} m/s2, jumps ${(jump * 100).toFixed(1)} cm, two trains at least ${near.toFixed(1)} m apart (side by side)`);
for (const [k, [p, s]] of Object.entries(calls)) console.log(`  ${k}: ${p.map(Math.round)} ${s} s`);
assert(jump < .05 && push < 1 && climb < .06 && near > 3.3 && Object.keys(calls).length === 10 - 2 + 0, Object.keys(calls).join());
// track 3 of Cais do Sodré is free again before the next one comes to the points
const [out, back] = R.legs, clear = out.time[Math.min(out.last, out.first + 460)] + 240, comes = R.apart - (back.takes - back.time[back.last - 460]); assert(comes > clear + 60, `track 3 is free after ${clear} s, the next comes after ${comes}`);
const nose = place(R.at(10), LENGTH / 2); assert(Math.hypot(nose[0] + 763.2, nose[1] + 661.6) < 1.2, `nose at ${nose}, agreed (-763.2, -661.6)`); console.log(`nose at the buffers ${nose.map((v) => v.toFixed(1))}\nok`);
