// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A rubber sole on Lisbon's small limestone paving, by code. The step() of menu/next-sounds/sounds.js was a leather sole: one hard click and a thud at 210 Hz, all steps alike; the owner heard wood (25 December 2026).
// Here nothing rings: only wide, soft-edged noise and single grains. The owner picks one of three; the chosen one then takes the place of step().
//   node parts/sounds/steps.mjs <empty folder>      writes steps-a, -b, -c, -run as .wav, about 8 s each; then lame, see SOURCES.md
import { writeFileSync } from 'node:fs';
const dice = seed => () => (seed = seed * 16807 % 2147483647) / 2147483647;
// everything between two pitches, falling off gently on both sides, so without a tone of its own
function wide(low, high, rate) { const a = 1 - Math.exp(-2 * Math.PI * high / rate), b = 1 - Math.exp(-2 * Math.PI * low / rate); let p = 0, q = 0, s = 0; return x => { p += a * (x - p); q += a * (p - q); s += b * (q - s); return q - s; }; }
const swell = (t, at, up, down) => t < at ? 0 : t < at + up ? .5 - .5 * Math.cos(Math.PI * (t - at) / up) : Math.exp(-(t - at - up) / down);      // a soft edge instead of a knock

// all: makes the four equally loud. heel, sole, scrape, grit, toe (the push-off; walking, the next heel covers it): how loud. knock: seconds the heel takes to land. roll: seconds from heel to sole. soft: seconds the sole takes to come down. high: up to which pitch heel and sole sound. grains: how many bits of sand under one step
export const SHOES = {
  a: { all: 1, heel: .75, sole: .6, scrape: .5, grit: .25, toe: 0, knock: .007, roll: .1, soft: .026, high: [1100, 2100], grains: 14 },      // soft trainers, clean stone
  b: { all: .8, heel: .5, sole: .4, scrape: 1, grit: 1.2, toe: 0, knock: .006, roll: .095, soft: .024, high: [1500, 2600], grains: 60 },      // the same shoe, sand in the joints
  c: { all: .4, heel: 1.2, sole: .7, scrape: .4, grit: .5, toe: 0, knock: .003, roll: .065, soft: .012, high: [3000, 3600], grains: 20 },      // a firmer street shoe with a rubber heel, shorter
  run: { all: .42, heel: .8, sole: 1.1, scrape: .9, grit: .7, toe: .35, knock: .005, roll: .03, soft: .014, high: [1700, 2700], grains: 32 },      // lands almost flat, pushes off hard
};
export function step(seed, shoe, rate) {
  const r = dice(seed * 7919 + 13), v = s => 1 + s * (2 * r() - 1), k = SHOES[shoe], run = shoe === 'run', left = seed % 2, n = Math.round(rate * (run ? .34 : .36)), d = new Float32Array(n), roll = k.roll * v(.28) * (left ? 1.1 : .92), length = v(.35), off = .19 * v(.12);
  const heel = wide(170, k.high[0] * v(.25) * (left ? .9 : 1.1), rate), sole = wide(450, k.high[1] * v(.25), rate), scrape = wide(1500 * v(.2), 5200 * v(.2), rate), toe = wide(1200, 4200 * v(.2), rate);
  const stones = [0, .004 + .007 * r(), .012 + .009 * r()].map((at, i) => [at, (i ? .3 + .5 * r() : 1)]), gains = [k.heel * v(.3), k.sole * v(.35), k.scrape * v(.5), k.toe * v(.8)]; let rough = 0;      // the heel comes down on two or three small stones, not on one slab
  for (let i = 0; i < n; i++) {
    const t = i / rate, w = 2 * r() - 1; if (i % 36 === 0) rough += .45 * (r() ** 2 * 2.6 - rough);      // a scrape catches and slips; it never stops between heel and sole, or one hears two knocks
    d[i] = gains[0] * 1.5 * heel(w * stones.reduce((s, [at, g]) => s + g * swell(t, .002 + at, k.knock, .008 * length), 0)) + gains[1] * 1.1 * sole(w * swell(t, roll - k.soft / 2, k.soft, .012 * length + k.soft * .6)) + gains[2] * .55 * scrape(w * rough * (swell(t, roll - .012, .03, .034 * length) + .35 * swell(t, .004, .015, .06))) + gains[3] * .5 * toe(w * rough * swell(t, off, .03, .025));
  }
  // grit: grains of sand crushed one by one, most while the sole comes down. Few are loud, most are hardly there
  for (let g = 0, m = k.grains * v(.4); g < m; g++) {
    const at = r() < .25 ? .002 + .02 * r() : roll - .01 + .1 * length * r() ** 1.5, long = .0004 + .0016 * r(), loud = k.grit * .34 * r() ** 3.5, f = wide(1800 + 1800 * r(), 4500 + 5000 * r(), rate), from = Math.max(0, at * rate | 0), e = Math.min(n, from + 7 * long * rate | 0); for (let i = from; i < e; i++) d[i] += 2.2 * loud * f((2 * r() - 1) * swell((i - from) / rate, 0, .0003, long));
  }
  for (let i = 0, m = .02 * rate; i < m; i++) d[n - 1 - i] *= i / m; for (let i = 0; i < n; i++) d[i] *= k.all;
  return d;
}

if (process.argv[2]) {
  const RATE = 24000, rms = d => Math.sqrt(d.reduce((s, x) => s + x * x, 0) / d.length);
  for (const [shoe, pace] of [['a', .5], ['b', .5], ['c', .5], ['run', .335]]) {      // the walk's own pace: 2 m/s would be 2.2 steps a second; .5 s is easier to judge
    const r = dice(4711), s = [0, 1].map(() => new Float32Array(8 * RATE)); let k = 0;
    for (let t = .15; t < 7.45; t += pace * (1 + .05 * (2 * r() - 1)), k++) { const one = step(k + 1 + 100 * shoe.charCodeAt(0), shoe, RATE), g = .8 + .4 * r(), side = k % 2 ? .12 : -.12, at = t * RATE | 0; for (let i = 0; i < one.length && at + i < s[0].length; i++) { s[0][at + i] += g * (1 - side) * one[i]; s[1][at + i] += g * (1 + side) * one[i]; } }
    for (let q = 1; q < 200; q++) { const d = step(q, shoe, RATE), top = d.reduce((m, x) => Math.max(m, Math.abs(x)), 0); if (!(top > .03 && top < 1) || Math.abs(d[0]) > .01 || Math.abs(d.at(-1)) > .005) throw Error(`${shoe} ${q}: loudest ${top}, or a click at an end`); }
    const loud = Math.min(.05 / rms(s[0]), .8 / s.reduce((m, d) => d.reduce((q, x) => Math.max(q, Math.abs(x)), m), 0)), b = Buffer.alloc(44 + 4 * s[0].length); b.write('RIFF', 0); b.writeUInt32LE(b.length - 8, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(2, 22); b.writeUInt32LE(RATE, 24); b.writeUInt32LE(RATE * 4, 28); b.writeUInt16LE(4, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(b.length - 44, 40);
    for (let i = 0; i < s[0].length; i++) for (const c of [0, 1]) b.writeInt16LE(Math.round(s[c][i] * loud * 32767), 44 + 4 * i + 2 * c);
    writeFileSync(`${process.argv[2]}/steps-${shoe}.wav`, b); console.log(shoe, k, 'steps, gain', loud.toFixed(2));
  }
}
