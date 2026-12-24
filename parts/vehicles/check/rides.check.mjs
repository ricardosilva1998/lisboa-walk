// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/check/rides.check.mjs : riding without a page: how long does somebody wait at each stop, are the shown minutes right, does nothing touch when a tram comes sooner; and a ride from stop to stop: eye and tram stay together, doors open at the end of the line
import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import { traffic } from '../run.js';
const D = JSON.parse(readFileSync(new URL('../traffic.json', import.meta.url))), DT = .05, run = traffic(D); let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, rows = {};
const go = (sec) => { for (let i = 0; i < sec / DT; i++) run.step(DT); }; go(1800);
for (const line of ['28_west', '28_east', '12', '25']) for (const plain of [true, false]) {
  const T = run.tracks[line], wait = [], off = []; let moved = 0;
  for (const s of T.loop ? T.stops : [T.size.front + .1, ...T.stops]) { go(30 + 60 * rnd()); const at = T.at(s), said = []; let t = 0;
    const there = () => run.trams.some((q) => q.line === line && Math.abs(q.s - s) < .2 && q.doors > .9);
    for (; t < 1500 && !there(); t += DT) { if (!plain && Math.round(t / DT) % 20 === 0 && run.sooner(line, s, at)) moved++; if (Math.round(t / DT) % 200 === 0) said.push([t, run.eta(line, s)]); run.step(DT); }
    wait.push(t); if (!plain && t > 130) console.log('  long:', line, s.toFixed(0), T.names[T.stops.indexOf(s)] ?? T.first, t.toFixed(0), 's'); if (said.length) off.push(...said.slice(plain ? 0 : 1).map(([a, b]) => b - (t - a))); }
  wait.sort((a, b) => a - b); off.sort((a, b) => a - b); rows[line + (plain ? '' : ' sooner')] = wait; const q = (l, k) => l[Math.floor((l.length - 1) * k)]?.toFixed(0);
  console.log(line.padEnd(8), plain ? 'as it is' : 'sooner  ', `wait: middle ${q(wait, .5)} s, 90 % ${q(wait, .9)}, longest ${q(wait, 1)}; shown minus real: ${q(off, .1)} to ${q(off, .9)} s, middle ${q(off, .5)}; ${moved} came sooner`);
}
const all = Object.entries(rows).filter(([n]) => / sooner/.test(n)).flatMap(([, l]) => l); console.log(`with that: ${all.filter((t) => t > 130).length} of ${all.length} waits over 130 s`); assert(all.filter((t) => t > 130).length / all.length < .12);
{ // a ride: get on, ask, doors open at the next stop; to the end of the line without asking; the vehicle stays there until who rides is out
  const { riding, RIDES } = await import('../ride.js'), THREE = await import('three'), R = traffic(D), all = R.trams.map((t) => ({ t, n: String(R.tracks[t.line].kind), car: { group: Object.assign(new THREE.Group(), { visible: true }) }, z: 0 }));
  const pose = (o) => { const T = R.tracks[o.t.line], a = T.at(o.t.s + .99), b = T.at(o.t.s - .99), l = Math.hypot(a[0] - b[0], a[1] - b[1]); o.u = [(a[0] - b[0]) / l, (a[1] - b[1]) / l]; o.p = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; o.car.group.position.set(o.p[0], 0, -o.p[1]); o.car.group.rotation.set(0, Math.atan2(-o.u[0], o.u[1]), 0); return true; };
  const ride = riding({ all, run: R, tick: () => R.step(DT), pose, ready: () => true }), pass = (sec, stop) => { let t = 0; for (; t < sec && !stop(); t += DT) ride.on ? ride.step() : (R.step(DT), all.forEach(pose)); return t; };
  for (const line of ['28_west', '28_east']) {
    const o = all.find((q) => q.t.line === line), T = R.tracks[line]; pass(900, () => o.t.line === line && o.t.doors > .9 && o.t.stop > 0); const door = [o.p[0] - o.u[0] * 3.25 + o.u[1] * 2, o.p[1] - o.u[1] * 3.25 - o.u[0] * 2];
    assert.equal(ride.open(...door, o.z ?? 0, () => ({ z: o.z ?? 0, kind: 'pavement' }))?.o, o, 'nothing to get on beside an open door'); ride.get(o); pass(60, () => o.t.v > 2); const next = ride.next(), at = T.stops[o.t.stop]; let far = 0;
    ride.ask(); pass(900, () => { far = Math.max(far, Math.hypot(ride.step().eye.x - o.p[0], -ride.step().eye.z - o.p[1])); return ride.due; }); assert(Math.abs(o.t.s - at) < .1 && ride.due, 'doors do not open at the stop asked for'); assert(far < Math.hypot(RIDES[o.n].seat[0], RIDES[o.n].seat[2]) + .02, `the eye leaves the tram: ${far}`);
    ride.ask(); const t = pass(6000, () => ride.due); assert(ride.due && o.t.line === line && T.length - o.t.s < .1, `${line}: no way out at the end`); console.log(`${line}: got off at "${next}", then ${(t / 60).toFixed(0)} min to the end "${T.last}"`); pass(60, () => false); assert.equal(o.t.line, line, 'it drives off with somebody inside'); ride.leave(); pass(60, () => o.t.line !== line); assert(o.t.line !== line, 'it does not change over afterwards');
  }
}
console.log('ok');
