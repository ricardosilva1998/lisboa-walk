// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/car/held.check.mjs : a tram and somebody in its way do not wait for each other in silence: it counts the seconds, and says whether it is a person or the car
import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import { traffic } from './run.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url))), DT = .05;
for (const [file, line, at] of [['lines.json', '28_west', 700], ['lines.json', '15_east', 1500], ['traffic.json', '736', 1520]]) for (const wide of [undefined, .9]) {
  const run = traffic(read(file)), t = run.trams.find((q) => q.line === line), T = run.tracks[line]; Object.assign(t, { s: at, v: 0, stands: 0, hold: 0 }); t.stop = T.stops.findIndex((s) => s > at);
  for (const q of run.trams) if (q !== t) q.s = 15;
  const you = [...T.at(at + T.size.front + 15), wide]; if (wide === undefined) you.pop(); let n = 0; while (!(t.waits > 4) && n++ < 1200) run.step(DT, [you]);
  assert(t.waits > 4, `${line}: never counts`); assert.equal(t.car, wide !== undefined, `${line}: person or car`); run.step(DT, null); assert.equal(t.waits, 0, `${line}: still counts when the way is free`); for (let i = 0; i < 100; i++) run.step(DT, null); assert(t.v > .5, `${line}: does not go on`);
} console.log('ok');
