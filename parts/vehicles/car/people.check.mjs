// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/check/people.check.mjs : somebody on foot and the vehicles, everywhere along the bus lines, without a browser: does it stop before them, does it drive on once they step aside, does it ever wait for somebody beside it or inside it?
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { traffic } from '../run.js';
const D = JSON.parse(readFileSync(new URL('../traffic.json', import.meta.url))), DT = .05, NAMES = ['736', '728', '759'];
for (const line of NAMES) {
  const run = traffic({ lines: { [line]: D.lines[line] }, follow: [], shared: [], clash: undefined }), T = run.tracks[line], { front, back } = T.size, t = run.trams[0]; run.trams.length = 1;      // one vehicle alone: what it does because of the person, not because of a queue
  const at = (s, off) => { const [x, y] = T.at(s), [a, b] = T.at(s + .5), l = Math.hypot(a - x, b - y); return [x - (b - y) / l * off, y + (a - x) / l * off]; };
  const start = (s, v) => { Object.assign(t, { s: ((s % T.length) + T.length) % T.length, v, stands: 0, doors: 0, hold: 0, stop: -1 }); }, went = () => t.went, go = (sec, who) => { for (let i = 0; i < sec / DT; i++) run.step(DT, who); };
  const nose = () => { const h = T.size.hold, a = T.at(t.s + h[0]), b = T.at(t.s + h[1]), l = Math.hypot(a[0] - b[0], a[1] - b[1]), u = [(a[0] - b[0]) / l, (a[1] - b[1]) / l]; return { a: [a[0] + u[0] * (front - h[0]), a[1] + u[1] * (front - h[0])], u }; };
  const hit = (s, [x, y]) => { start(s, 0); for (let i = 0; i < 25 / DT; i++) { run.step(DT, [1e4, 1e4]); let { a, u } = nose(), from = front; const tail = T.size.tail ?? []; for (let k = 0; k <= tail.length; k++) { const l = from - (tail[k]?.[0] ?? -back), f = (x - a[0]) * u[0] + (y - a[1]) * u[1], g = Math.abs((x - a[0]) * u[1] - (y - a[1]) * u[0]); if (f < 0 && f > -l && g < 1.31) return true; if (!tail[k]) break; a = [a[0] - u[0] * l, a[1] - u[1] * l]; from = tail[k][0]; const q = T.at(t.s + tail[k][1]), n = Math.hypot(a[0] - q[0], a[1] - q[1]); u = [(a[0] - q[0]) / n, (a[1] - q[1]) / n]; } } return false; }; // driving on without looking at them, does one of its parts come over them?
  let near = 99, slow = 0, never = 0, tried = 0; const side = {}, inner = { n: 0, stays: 0, long: 0 };
  for (let s = 30; s < T.length - 40; s += 9) {
    // 1. stands in the way of an arriving bus for 30 s, then steps aside
    const who = at(s, 0); start(s - 45, 5); go(30, who); const n = nose(), gap = (who[0] - n.a[0]) * n.u[0] + (who[1] - n.a[1]) * n.u[1]; near = Math.min(near, Math.hypot(who[0] - n.a[0], who[1] - n.a[1])); assert(gap > 0, `${line} ${s}: drove over somebody who stood there`);
    const w0 = went(); let sec = 0; const off = at(s, 3.5); while (went() - w0 < .5 && sec < 30) { go(.5, off); sec += .5; } slow = Math.max(slow, sec); if (sec >= 30) never++; tried++;
    // 2. stands still beside the line the whole time: from which distance does it pass?
    for (const o of [-3, -2.5, -2.1, -1.9, -1.7, 1.7, 1.9, 2.1, 2.5, 3]) { start(s - 25, 5); const w = went(); go(25, at(s, o)); const k = side[o] ??= [0, 0]; k[1]++; if (went() - w < 25 + back) k[0]++; }
    // 3. beside a standing bus, close to its side at five places, and inside it: does it drive off?
    for (const f of [front - .3, front / 2, 0, -back / 2, -back + .3]) for (const l of [0, 1, -1, 1.55, -1.55, 1.8, -1.8, 2.2, -2.2]) { start(s, 0); const a = at(s + f, l), w = went(), h = nose(); if ((a[0] - h.a[0]) * h.u[0] + (a[1] - h.a[1]) * h.u[1] > 0) continue; let sec = 0; while (went() - w < front + back + 2 && sec < 60) { go(.5, a); sec += .5; } inner.n++; if (sec >= 60) { if (hit(s, a)) { inner.right = (inner.right ?? 0) + 1; continue; } inner.stays++; (inner.where ??= {})[`${f.toFixed(1)}/${l}`] = ((inner.where ??= {})[`${f.toFixed(1)}/${l}`] ?? 0) + 1; } else inner.long = Math.max(inner.long, sec); }
  }
  console.log(`${line}: ${tried} places. In front: stops at least ${near.toFixed(1)} m before them; after they step aside it moves within ${slow} s, never in ${never}`);
  console.log('   beside its line, stands still for good (metres from the middle: times of all):', Object.entries(side).sort((a, b) => a[0] - b[0]).map(([o, [a, b]]) => `${o}: ${a}/${b}`).join('  '));
  console.log(`   waits for good for somebody it would drive onto in a bend: ${inner.right ?? 0} of ${inner.n}; for nothing: ${inner.stays}`); assert(never === 0 && inner.stays / inner.n < .001);      // those that stay: somebody at the front corner in a bend, it waits for them; they can always walk away (roads.mjs with PEOPLE=1)
  console.log(`   beside or inside a standing one: ${inner.n} tried, gone after at most ${inner.long} s, still there after 60 s: ${inner.stays}`, JSON.stringify(inner.where ?? {}));
}
