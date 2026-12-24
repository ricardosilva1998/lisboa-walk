// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/run.check.mjs [jam] [traffic.json: with the buses] : three hours of trams without a browser: none touches another, none stands for ever, none runs over somebody who stands on the rails. sooner: somebody waits at a stop every minute, and the next tram comes nearer (ride.js). jam: long blocks at many places (a minute more)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { track, traffic } from './run.js';
const DATA = JSON.parse(readFileSync(new URL(process.argv.find((a) => a.endsWith('.json')) ?? 'lines.json', import.meta.url))), DT = 1 / 20, T = {};
for (const n in DATA.lines) T[n] = track(DATA.lines[n], DATA.lines[n].next === n);
// a box on two holds on the rails, `from` to `to` metres from the first towards the second
const on = (t, first, second, from, to) => { const a = T[t.line].at(t.s + first), b = T[t.line].at(t.s + second), l = Math.hypot(a[0] - b[0], a[1] - b[1]), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], m = (from + to) / 2; return { m: [a[0] + u[0] * m, a[1] + u[1] * m], u, h: (to - from) / 2 }; };
const BUS = { b12: (t) => [on(t, 3.3, -2.6, -2.7, 9.3)], b18: (t) => [on(t, 6.3, .4, -2.7, 7.4), on(t, -1.2, -5.6, .1, 7.8)] };
const boxes = (t) => (BUS[DATA.lines[t.line].kind] ? BUS[DATA.lines[t.line].kind](t).map((b) => ({ ...b, w: 1.275 })) : DATA.lines[t.line].kind === 28 ? [on(t, -.99, .99, -3.21, 5.19)] : [on(t, 0, 1, -1.8, 1.8), on(t, 2.07, 9.28, .27, 9.9), on(t, -2.07, -9.28, .27, 9.9)]);
const apart = (p, q) => { // gap between two boxes along the best separating direction; below 0 they overlap
  let best = -Infinity;
  for (const [ux, uy] of [p.u, [-p.u[1], p.u[0]], q.u, [-q.u[1], q.u[0]]]) {
    const r = (k) => Math.abs(k.u[0] * ux + k.u[1] * uy) * k.h + Math.abs(-k.u[1] * ux + k.u[0] * uy) * (k.w ?? 1.19);
    best = Math.max(best, Math.abs((p.m[0] - q.m[0]) * ux + (p.m[1] - q.m[1]) * uy) - r(p) - r(q));
  }
  return best;
};
const place = (t) => `line ${t.line} at ${t.s.toFixed(1)} (${T[t.line].at(t.s).map(Math.round)})`;
if (process.argv[2] !== 'jam') {
  const SOON = process.argv.includes('sooner'); let seed = 5, moved = 0; const pick = (l) => l[(seed = (seed * 16807) % 2147483647) % l.length];
  const run = traffic(DATA), { trams } = run, last = trams.map(() => ({ went: 0, at: 0 }));
  let closest = [9], still = 0, turns = 0, top = 0, spent = 0;
  for (let i = 0; i < (3 * 3600) / DT; i++) {
    const before = trams.map((t) => t.line), t0 = performance.now(); if (SOON && i % (60 / DT) === 0) { const n = pick(['28_west', '28_east', '12', '25']), s = pick(T[n].stops), was = trams.map((t) => t.s); if (run.sooner(n, s, T[n].at(s))) moved++; trams.forEach((t, k) => { if (Math.abs(t.s - was[k]) > 1) last[k] = { went: t.went, at: i }; }); } run.step(DT); spent += performance.now() - t0;
    trams.forEach((t, k) => {
      top = Math.max(top, t.v); if (t.line !== before[k]) turns++;
      if (t.went - last[k].went > 1) last[k] = { went: t.went, at: i };
      still = Math.max(still, (i - last[k].at) * DT);
      if (still > 600) { console.log(run.taken.map((c, z) => c.length && `${JSON.stringify(DATA.shared[z])} <- ${c.map(({ t: o }) => `${place(o)} v ${o.v.toFixed(1)}`)}`).filter(Boolean).join('\n')); throw new Error(`stands for ten minutes: ${place(t)}`); }
    });
    if (i % 8) continue;
    const all = trams.map(boxes);
    for (let a = 0; a < all.length; a++) for (let b = a + 1; b < all.length; b++) {
      if (Math.hypot(all[a][0].m[0] - all[b][0].m[0], all[a][0].m[1] - all[b][0].m[1]) > 26) continue;
      const g = Math.min(...all[a].flatMap((p) => all[b].map((q) => apart(p, q)))); if (g < closest[0]) closest = [g, `${place(trams[a])} and ${place(trams[b])} after ${(i * DT).toFixed(0)} s`];
    }
  }
  const mean = Object.keys(DATA.lines).map((n) => { const l = trams.filter((t) => t.line === n); return `${n}: ${l.length} trams, ${(l.reduce((s, t) => s + t.went, 0) / l.length / 3000).toFixed(1)} km/h`; });
  console.log(trams.length, 'trams and buses, 3 h;', mean.join('; '), `\n${turns} changes of line, longest standing ${still.toFixed(0)} s, fastest ${(top * 3.6).toFixed(1)} km/h, one step ${(spent / (3 * 3600 / DT)).toFixed(3)} ms, closest ${closest[0].toFixed(2)} m: ${closest[1]}`);
  if (SOON) console.log(moved, 'trams came sooner');
  assert(closest[0] > 0, 'two trams touch');
  for (const [line, from] of [['28_west', 3590], ['12', 1750], ['25', 300], ['15_west', 1000], ['736', 2900], ['728', 1500]].filter(([n]) => DATA.lines[n])) { // somebody stands on the rails, then goes
    const one = traffic(DATA), t = one.trams.find((q) => q.line === line), { front } = T[line].size, set = () => { Object.assign(t, { s: from, v: 5, stands: 0, hold: 0, stop: T[line].stops.findIndex((s) => s > from + 100) }); }; one.trams.splice(0, 99, t); set();
    const you = T[line].at(from + 60 + front); for (let i = 0; i < 60 / DT; i++) one.step(DT, you);
    const gap = 60 - (t.s - from); assert(t.v === 0 && gap > 1.5 && gap < 11, `line ${line} stops ${gap.toFixed(1)} m off, ${t.v}`);
    const s = t.s; for (let i = 0; i < 1.5 / DT; i++) one.step(DT); assert.equal(t.s, s, 'waits two seconds'); for (let i = 0; i < 30 / DT; i++) one.step(DT); assert(t.s > s + 5, 'goes on');
    set(); const near = T[line].at(from + front + 8); for (let i = 0; i < 10 / DT; i++) one.step(DT, near); const slip = 8 - (t.s - from); assert(slip > 0, `ran over a visitor 8 m ahead by ${-slip} m`);
    for (let q = 0; q <= 8; q++) { set(); const me = T[line].at(from + front + q); for (let i = 0; i < 60 / DT; i++) one.step(DT, me); const nose = t.s - from; assert(nose < q + .01 || t.v > 0 || t.stands > 0 || nose > q + 8, `line ${line}: locked with somebody ${q} m ahead`); }
    console.log(`line ${line} stands ${gap.toFixed(1)} m in front of a visitor; from full speed ${slip.toFixed(1)} m of 8 left`);
  }
} else { // somebody blocks the rails for twenty minutes: afterwards everything runs again
  const D = 1 / 8; let n = 0;
  for (const line in T) for (let k = 0; k < 4; k++, n++) {
    const all = traffic(DATA), you = T[line].at(((k + .5) / 4) * T[line].length); for (let i = 0; i < 1200 / D; i++) all.step(D, you);
    const last = all.trams.map((t) => [t.went, 0]); for (let i = 0; i < 1080 / D; i++) { all.step(D); all.trams.forEach((t, q) => { if (t.went - last[q][0] > 1) last[q] = [t.went, i]; }); }
    const stuck = all.trams.filter((t, q) => (1080 / D - last[q][1]) * D > 500); assert.equal(stuck.length, 0, `stand for ever after a block at ${you.map(Math.round)}: ${stuck.map(place).join(', ')}`);
  }
  console.log(`${n} blocks of 20 minutes, everything runs again`);
}
