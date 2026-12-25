// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/metro/run.check.mjs
import assert from 'node:assert/strict'; import { where, trip, next, LENGTH, MIDDLE, FROM, TO } from './run.js';
for (const track of [0, 1]) {
  let last = null, open = 0, seen = 0, stands = 0;
  for (let t = 0; t < 380; t += .02) {
    const p = where(track, t); if (!p) { if (last) assert(Math.abs(last.x - MIDDLE) > (TO - FROM + LENGTH) / 2 - .4, 'vanishes in sight'); last = null; continue; }
    if (!last) { seen++; assert(Math.abs(p.x - MIDDLE) > (TO - FROM + LENGTH) / 2 - .4, 'appears in sight'); }
    else { const v = (p.x - last.x) / .02 * p.way; assert(v > -1e-6 && v < 16, 'speed ' + v); if (p.open > 0) assert(Math.abs(p.x - MIDDLE) < 1e-9 && v < 1e-6, 'door open while it moves'); assert(Math.abs(p.open - last.open) < .03, 'door jumps'); }
    if (p.open === 1) stands += .02; open = Math.max(open, p.open); last = p;
  }
  assert.equal(open, 1); assert(seen >= 3); assert(stands / seen > 14, 'too short to get on'); 
}
assert.equal(trip(-1), null); for (const track of [0, 1]) for (let t = 0; t < 900; t += 3.7) for (const wait of next(track, t)) { assert(wait > 0 && wait < 240, 'board shows ' + wait); const p = where(track, t + wait + .01); assert(p && p.x === MIDDLE && p.s < .1, 'the board says a train comes, but none stands there'); }
let both = 0; for (let t = 0; t < 1200; t += .5) if (where(0, t)?.open && where(1, t)?.open) both++; assert(both < 600, 'the two tracks run in step'); console.log('timetable and boards fine');
