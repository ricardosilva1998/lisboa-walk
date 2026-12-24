// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The sound worked out without a loudspeaker and measured as a waveform. In a page: node drive/look.mjs --page=/layout.json --ready=true --do "return (await import('/drive/listen.js')).default()"
// Every line that starts with "!!" is outside its limits; then it ends with an error.
import { createCar } from './car.js';
import { carSound } from './sound.js';

const RATE = 48000,
  FPS = 60,
  { sin, cos, PI, max, min, abs, sqrt, hypot, log10, round } = Math;

// each(i): what sound.update gets in picture i, or nothing. Gives the samples of one ear
async function render(seconds, each, more = () => {}) {
  const A = new OfflineAudioContext(1, seconds * RATE, RATE),
    was = window.AudioContext;
  Object.defineProperty(A, 'state', { value: 'running' });
  A.suspend = ((real) => (t) => (t === undefined ? Promise.resolve() : real.call(A, t)))(A.suspend);
  Object.defineProperty(navigator, 'userActivation', { value: { hasBeenActive: true }, configurable: true });
  window.AudioContext = function () {
    return A;
  };
  const sound = carSound(),
    resume = OfflineAudioContext.prototype.resume;
  sound.start();
  window.AudioContext = was;
  for (let i = 0; i < seconds * FPS; i++)
    A.suspend(i / FPS).then(() => {
      const a = each(i);
      if (a) sound.update(...a);
      more(i, sound);
      resume.call(A);
    });
  return (await A.startRendering()).getChannelData(0);
}
const cut = (d, a, b) => d.subarray(round(a * RATE), round(b * RATE)),
  db = (v) => 20 * log10(max(v, 1e-7)),
  loud = (d) => {
    const m = d.reduce((s, v) => s + v, 0) / d.length;
    return db(sqrt(d.reduce((s, v) => s + (v - m) ** 2, 0) / d.length));
  },
  at = (d, hz) => {
    // strength of one frequency (Hann window)
    let re = 0,
      im = 0;
    for (let i = 0; i < d.length; i++) {
      const w = (1 - cos((2 * PI * i) / d.length)) * d[i],
        p = (2 * PI * hz * i) / RATE;
      re += w * cos(p);
      im -= w * sin(p);
    }
    return (2 * hypot(re, im)) / d.length;
  },
  peak = (d, lo, hi, step) => {
    let best = [0, 0];
    for (let f = lo; f <= hi; f += step) best = [[at(d, f), f], best].sort((a, b) => b[0] - a[0])[0];
    return best[1];
  },
  jump = (d) => d.reduce((m, v, i) => (i ? max(m, abs(v - d[i - 1])) : 0), 0),
  top = (d) => d.reduce((m, v) => max(m, abs(v)), 0),
  // a car that only makes the sounds asked for: revs 0 is a silent engine, no load on the wheels no tyre noise
  still = (o = {}) => ({ view: { rpm: 0 }, speed: 0, throttle: 0, scrape: 0, hit: 0, thump: 0, ...o, wheels: [0, 1, 2, 3].map(() => ({ load: 0, kind: 'asphalt', slide: 0, slip: 0, ...o.wheel })) }),
  real = (ground, v, x = 0) => {
    const c = createCar({ ground });
    c.place(x, 0, 0);
    c.v = [v / 3.6, 0, 0];
    c.holding = !v;
    for (const w of c.wheels) w.spin = v / 3.6 / c.data.roll;
    c.gear = v < 25 ? 1 : v < 45 ? 2 : v < 80 ? 4 : 6;
    return c;
  },
  flat = (kind) => () => ({ z: 0, sx: 0, sy: 0, kind });

export default async function () {
  const lines = [];
  let bad = 0;
  const say = (what, value, low, high, unit = '', real = '') => {
    const ok = value >= low && value <= high;
    if (!ok) bad++;
    lines.push(`${ok ? '  ' : '!!'} ${what.padEnd(56)} ${value.toFixed(3).padStart(9)} ${unit.padEnd(5)} ${real || `(${low} to ${high})`}`);
  };

  // ---------- engine: the firing of four cylinders is revs / 30
  {
    const c = real(flat('asphalt'), 0),
      d = await render(4, () => (c.update(1 / FPS, { gear: 'N' }), [c]));
    say('idle: revs', c.rpm, 750, 850, 'rpm');
    say('  loudest tone against revs / 30', peak(cut(d, 2, 4), 14, 60, 0.25) / (c.rpm / 30), 0.98, 1.02, 'x');
  }
  {
    // full throttle from standing: every gear change
    const c = real(flat('asphalt'), 0),
      log = [],
      d = await render(26, () => (c.update(1 / FPS, { throttle: 1 }), log.push([c.gear, c.view.rpm, c.speed]), [c, { inside: true }]));
    let most = 0,
      shifts = 0;
    for (let i = 30; i < log.length - 30; i++) {
      if (log[i][0] !== log[i - 1][0]) {
        shifts++;
        const t = i / FPS,
          usual = max(jump(cut(d, t - 0.4, t - 0.05)), jump(cut(d, t + 0.4, t + 0.75)));
        most = max(most, jump(cut(d, t - 0.05, t + 0.35)) / usual);
        lines.push(`     gear ${log[i - 1][0]} to ${log[i][0]} at ${log[i - 1][1].toFixed(0)} rpm, ${(log[i][2] * 3.6).toFixed(0)} km/h; biggest sample step ${jump(cut(d, t - 0.05, t + 0.35)).toFixed(4)}, before and after ${usual.toFixed(4)}`);
      }
    }
    say('gear changes up at full throttle', shifts, 4, 6);
    say('  sample step there against just before and after', most, 0, 1.25, 'x');
    say('  loudest sample of the whole run', top(d), 0.05, 0.99);
  }
  for (const [g, v] of [[2, 30], [3, 50], [4, 60], [5, 80], [6, 100], [7, 120]]) {
    // steady in one gear: tone against speed, gear ratio, final drive and tyre
    const c = real(flat('asphalt'), v);
    c.gear = g;
    const { gears, finals, roll } = c.data;
    let speed = 0,
      n = 0;
    const d = await render(3, (i) => {
        c.manual = 9;
        c.update(1 / FPS, { throttle: max(0, min(1, 0.1 + (v / 3.6 - c.speed) * 0.4)) });
        if (i >= 1.5 * FPS) ((speed += c.speed), n++);
        return [c, { inside: true }];
      }),
      hz = (((speed / n / roll) * gears[g - 1] * finals[g - 1]) / (2 * PI)) * 2; // turns a second times two
    say(`gear ${g} at ${v} km/h: loudest tone, ${hz.toFixed(1)} Hz expected`, peak(cut(d, 1.5, 3), hz * 0.6, hz * 1.4, 0.5) / hz, 0.98, 1.02, 'x', c.gear === g ? '' : `now gear ${c.gear}`);
  }

  // ---------- wind and tyres, each alone; and against everything else in the cabin
  const alone = {};
  for (const v of [30, 50, 80, 120, 160]) alone[v] = loud(cut(await render(1.5, () => [still({ speed: v / 3.6 }), { inside: true }]), 0.7, 1.5));
  const cabin = {};
  for (const v of [50, 80, 120]) {
    const c = real(flat('asphalt'), v);
    cabin[v] = loud(cut(await render(3, () => (c.update(1 / FPS, { throttle: max(0, min(1, 0.1 + (v / 3.6 - c.speed) * 0.4)) }), [c, { inside: true }])), 1.5, 3));
  }
  lines.push('     wind alone, dB: ' + Object.entries(alone).map(([v, l]) => `${v} km/h ${l.toFixed(1)}`).join(', ') + ' · all of it: ' + Object.entries(cabin).map(([v, l]) => `${v} km/h ${l.toFixed(1)}`).join(', '));
  say('wind at 50 km/h under everything in the cabin', cabin[50] - alone[50], 15, 60, 'dB');
  say('wind at 80 km/h under everything', cabin[80] - alone[80], 4, 14, 'dB');
  say('wind at 120 km/h under everything', cabin[120] - alone[120], 0, 8, 'dB');
  say('wind from 80 to 120 km/h: louder by', alone[120] - alone[80], 5, 12, 'dB');
  const road = {};
  for (const kind of ['asphalt', 'calcada', 'sett', 'loose']) {
    const d = await render(1.5, () => [still({ speed: 50 / 3.6, wheel: { load: 3500, kind } }), { inside: true }]);
    road[kind] = loud(cut(d, 0.7, 1.5));
  }
  lines.push('     tyres at 50 km/h, dB: ' + Object.entries(road).map(([k, l]) => `${k} ${l.toFixed(1)}`).join(', '));
  say('setts louder than asphalt', road.sett - road.asphalt, 4, 12, 'dB');
  say('calçada louder than asphalt', road.calcada - road.asphalt, 2, 8, 'dB');
  say('setts louder than calçada', road.sett - road.calcada, 1, 8, 'dB');

  // ---------- thumps: 12 cm kerb and a rail, against the sett just before
  for (const [what, v, ground, low, high] of [
    ['kerb of 12 cm at 20 km/h', 20, (x) => ({ z: x > 12 ? 0.12 : 0, sx: 0, sy: 0, kind: 'sett' }), 6, 24],
    ['tram rail at 30 km/h', 30, (x) => ({ z: 0, sx: 0, sy: 0, kind: 'sett', rail: max(0, 1 - abs(x - 14) / 0.13) }), 2, 12],
  ]) {
    let hit;
    const ride = (hear) => {
        const c = real(ground, v);
        hit = 0;
        return render(4, (i) => {
          c.hit = c.thump = 0;
          c.update(1 / FPS, { throttle: max(0, min(1, 0.1 + (v / 3.6 - c.speed) * 0.4)) });
          if (!hit && c.p[0] + c.wheels[0].x > (v === 20 ? 12 - 0.27 : 14 - 0.08)) hit = i / FPS;
          return [hear(c), { inside: true }];
        });
      },
      deepest = (d, a) => max(...[40, 60, 80, 110, 150].map((f) => at(cut(d, a, a + 0.06), f))),
      d = await ride((c) => c),
      before = [...Array(20)].map((_, i) => deepest(d, hit - 0.7 + i * 0.03)).reduce((a, b) => a + b) / 20,
      after = max(...[...Array(12)].map((_, i) => deepest(d, hit - 0.02 + i * 0.01)));
    say(`${what}: louder than just before (40 to 150 Hz)`, db(after) - db(before), low, high, 'dB');
    const only = await ride((c) => still({ thump: c.thump })),
      calm = only[round((hit - 0.1) * RATE)], // a silent engine stands still at some value
      loudest = top(cut(only, hit - 0.1, hit + 0.15).map((v) => v - calm));
    say('  thump alone starts after the wheel gets there', (only.findIndex((v, i) => i > (hit - 0.1) * RATE && abs(v - calm) > loudest / 5) / RATE - hit) * 1000, 0, 50, 'ms');
  }

  // ---------- no clicks: getting in, out and in again, a knock, the horn
  {
    const c = real(flat('asphalt'), 0),
      d = await render(3, () => (c.update(1 / FPS, {}), [c, { inside: true }]), (i, s) => (i === 90 && s.stop(), i === 120 && s.start())),
      usual = jump(cut(d, 1, 1.45));
    say('getting in: first 50 ms against idle, sample step', jump(cut(d, 0, 0.05)) / usual, 0, 1.25, 'x');
    say('getting out: silent 0.15 s later', loud(cut(d, 1.7, 1.95)) - loud(cut(d, 1, 1.45)), -200, -40, 'dB');
    say('  biggest sample step at both', jump(cut(d, 1.45, 2.3)) / usual, 0, 1.25, 'x');
  }
  {
    const c = still({ speed: 5, wheel: { load: 3500 } });
    const d = await render(2, (i) => ((c.hit = i === 60 ? 14 : 0), [c]));
    say('knock of 50 km/h: sample step in its first 2 ms', jump(cut(d, 0.999, 1.004)), 0, 0.12);
    say('  loudest sample', top(cut(d, 0.9, 1.4)), 0.2, 0.99);
  }
  {
    // everything at once
    const c = still({ view: { rpm: 6000 }, throttle: 1, speed: 40, scrape: 1, wheel: { load: 3500, slide: 3, slip: 1, kind: 'sett' } });
    const d = await render(2, (i) => ((c.hit = i === 60 ? 20 : 0), [c, { horn: true }]));
    say('all sounds at once: loudest sample', top(d), 0.2, 0.99);
  }
  const all = lines.join('\n');
  if (bad) throw new Error(`${all}\n${bad} outside the limits`);
  return all + '\nOK';
}
