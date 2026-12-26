// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What you hear in the street: your own steps, the two fountains of the Rossio, pigeons and a church bell, made in the browser from noise and tones: no file, no recording. menu.js loads it when you stand in the street.
// ears is the one audio context of the game, for every other sound too: metro, trams, car. It is silent and asleep in the menu, with the page hidden and with "Sounds" off, so nobody else has to look after that.
//   ears.open()            { A: the AudioContext, out: where to connect } or null, as long as the browser allows no sound (before the first key or click)
//   ears.place(size)       { in: connect here, move(x, y, z), far(): metres to the listener } : a sound at its place, in the city's metres, z up. size: metres round it in which it is at its loudest
//   ears.noise()           three seconds of white noise, one buffer for all
let A = null, out = null, white = null, loud = 1, awake = false, nap = 0; const ear = [0, 0, 0];
const to = (p, v, s = .06) => p.setTargetAtTime(v, A.currentTime, s);
export const ears = {
  open() {
    if (A) return { A, out }; if (!navigator.userActivation?.hasBeenActive) return null; A = new (window.AudioContext ?? window.webkitAudioContext)();
    const stop = A.createDynamicsCompressor(); stop.threshold.value = -8; stop.knee.value = 6; out = A.createGain(); out.gain.value = 0; out.connect(stop).connect(A.destination); return { A, out };      // stop: only for the loudest, as in drive/sound.js
  },
  noise() { if (!white) { white = A.createBuffer(1, A.sampleRate * 3, A.sampleRate); const d = white.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } return white; },
  place(size) {
    const p = A.createPanner(); p.panningModel = 'equalpower'; p.distanceModel = 'inverse'; p.refDistance = size; p.rolloffFactor = 1.6; p.connect(out); let at = [0, 0, 0];
    return { in: p, move(x, y, z) { at = [x, y, z]; p.positionX.value = x; p.positionY.value = z; p.positionZ.value = -y; }, far: () => Math.hypot(at[0] - ear[0], at[1] - ear[1], at[2] - ear[2]) };
  },
  level(v) { loud = v; if (awake) v ? to(out.gain, v, .1) : ears.sleep(); },
  wake() { if (awake || !loud || document.hidden || !ears.open()) return awake; awake = true; clearTimeout(nap); A.resume(); to(out.gain, loud, .15); return true; },
  sleep() { if (!awake) return; awake = false; to(out.gain, 0, .05); nap = setTimeout(() => A.suspend(), 400); },
  listen({ x, y, z, dx, dy }) { const l = A.listener; ear.splice(0, 3, x, y, z); if (l.positionX) { l.positionX.value = x; l.positionY.value = z; l.positionZ.value = -y; l.forwardX.value = dx; l.forwardY.value = 0; l.forwardZ.value = -dy; } else { l.setPosition(x, z, -y); l.setOrientation(dx, 0, -dy, 0, 1, 0); } },
};

// ---------- the sounds themselves, plain arithmetic, so that sounds.check.mjs can measure and draw them without a browser
const dice = seed => () => (seed = seed * 16807 % 2147483647) / 2147483647;
function band(f, q, rate) { const w = 2 * Math.PI * f / rate, a = Math.sin(w) / (2 * q), n = 1 + a, b0 = a / n, a1 = -2 * Math.cos(w) / n, a2 = (1 - a) / n; let x1 = 0, x2 = 0, y1 = 0, y2 = 0; return x => { const y = b0 * (x - x2) - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; return y1 = y; }; }      // a band-pass filter
const fall = (t, at, up, down) => t < at ? 0 : t < at + up ? (t - at) / up : Math.exp(-(t - at - up) / down);      // rises in "up" seconds, then dies away
// everything between two pitches, falling off gently on both sides, so without a tone of its own
function wide(low, high, rate) { const a = 1 - Math.exp(-2 * Math.PI * high / rate), b = 1 - Math.exp(-2 * Math.PI * low / rate); let p = 0, q = 0, s = 0; return x => { p += a * (x - p); q += a * (p - q); s += b * (q - s); return q - s; }; }
const swell = (t, at, up, down) => t < at ? 0 : t < at + up ? .5 - .5 * Math.cos(Math.PI * (t - at) / up) : Math.exp(-(t - at - up) / down);      // a soft edge instead of a knock

// shortcut: steps made by code never convinced the owner (25 December 2026, third time), so they are only soft and in the background; put a real recording in as soon as there is one.
// one step of a rubber sole on small limestone paving. The owner chose it by ear (25 December 2026) after a leather sole had sounded like wood: nothing rings, only wide noise with soft edges and single grains. No two are alike; an odd seed is the left foot
// all: makes the two about equally loud, TREAD does the rest. heel, sole, scrape, grit, toe (the push-off; walking, the next heel covers it): how loud. knock: seconds the heel takes to land. roll: seconds from heel to sole. soft: seconds the sole takes to come down. high: up to which pitch heel and sole sound. grains: how many bits of sand under one step
const SHOES = {
  walk: { all: 1, heel: .75, sole: .6, scrape: .38, grit: .1, toe: 0, knock: .012, roll: .1, soft: .034, high: [900, 1600], grains: 12 },      // soft trainers, clean stone
  run: { all: .42, heel: .8, sole: 1.1, scrape: .65, grit: .3, toe: .25, knock: .009, roll: .034, soft: .022, high: [1350, 2100], grains: 26 },      // lands almost flat, pushes off hard
};
export function step(seed, run, rate) {
  const r = dice(seed * 7919 + 13), v = s => 1 + s * (2 * r() - 1), k = SHOES[run ? 'run' : 'walk'], left = seed % 2, n = Math.round(rate * (run ? .34 : .36)), d = new Float32Array(n), roll = k.roll * v(.28) * (left ? 1.1 : .92), length = v(.35), off = .19 * v(.12);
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
// falling water, a loop without a seam: every filter has run once round before it counts, and drops that start at the end go on at the beginning. A generator, so that it can be made piece by piece without holding up the picture
export function* water(seed, seconds, rate) {
  const r = dice(seed), n = Math.round(seconds * rate), d = new Float32Array(n), w = new Float32Array(n); for (let i = 0; i < n; i++) w[i] = r() * 2 - 1; yield;
  const parts = [[band(420, .5, rate), .55], [band(1500, .45, rate), .8], [band(4300, .5, rate), .5]], turns = [2, 5, 11].map(k => [k, r() * 7]);
  for (let i = 0; i < 2 * n; i++) { const j = i % n, x = w[j], y = parts.reduce((s, [f, g]) => s + g * f(x), 0); if (i >= n) d[j] = .34 * y * (1 + .1 * turns.reduce((s, [k, p]) => s + Math.sin(2 * Math.PI * k * j / n + p), 0)); if (i % 6000 === 5999) yield; }
  for (let k = 0; k < 150 * seconds; k++) {      // single drops: short tones that rise as the bubble closes
    const at = r() * n | 0, f = 500 + 2100 * r(), long = .006 + .02 * r(), a = .13 * r() ** 3, m = Math.min(n, long * 6 * rate | 0); let turn = 0; for (let i = 0; i < m; i++) { const t = i / rate; turn += 2 * Math.PI * f * (1 + 6 * t) / rate; d[(at + i) % n] += a * Math.min(1, t / .001) * Math.exp(-t / long) * Math.sin(turn); } if (k % 30 === 29) yield;
  }
  return d;
}

// dying tones of a bell, added up by recursion instead of sines, or a long one holds up the picture
function tones(n, list, low, loud, rate) { const d = new Float32Array(n); for (const [f, g, down] of list) { const w = 2 * Math.PI * low * f / rate, k = Math.exp(-1 / (down * rate)), c = 2 * k * Math.cos(w); let a = 0, b = loud * g * k * Math.sin(w); for (let i = 1; i < n; i++) { d[i] += b; const x = c * b - k * k * a; a = b; b = x; } } return d; }
// the bell of tram 28: a small bronze gong under the floor, struck with the foot, twice. A gong has no clean overtones; the high ones die first, and two that lie close together make it shimmer. For parts/vehicles: ears' context makes a buffer of it
const GONG = [[1, 1, .5], [1.006, .5, .45], [2.09, .7, .3], [2.76, .8, .22], [2.79, .4, .2], [4.1, .4, .12], [5.43, .35, .08], [7.2, .2, .045]];      // pitch against the lowest, loudness, seconds to die away
export function bell(rate, strokes = [0, .27], low = 830) {
  const n = Math.round(rate * (strokes.at(-1) + 1.9)), d = new Float32Array(n), one = tones(n, GONG, low, .2, rate), r = dice(77), hit = band(3600, .8, rate); for (let i = 0; i < n; i++) one[i] = (one[i] + .5 * hit((r() * 2 - 1) * fall(i / rate, 0, .0005, .003))) * Math.min(1, i / rate / .0008);
  for (const [k, at] of strokes.entries()) for (let a = Math.round(at * rate), i = a; i < n; i++) d[i] += (k % 2 ? .8 : 1) * one[i - a] * Math.min(1, (n - i) / (.05 * rate)); return d;
}
// one pigeon cooing: a low, breathy "oo-roo-coo": three swells, the middle one rolled
export function coo(seed, rate) {
  const r = dice(seed * 104729 + 7), v = () => .93 + .14 * r(), base = 285 * v(), parts = [[0, .24, 1, .55, 0], [.27, .62 * v(), 1.16, 1, 1], [.98, .34, .96, .6, 0]], n = Math.round(rate * 1.45), d = new Float32Array(n), air = band(base * 1.3, 2.5, rate); let turn = 0;
  for (let i = 0; i < n; i++) { const t = i / rate; let a = 0, f = 1; for (const [at, long, high, loud, roll] of parts) if (t >= at && t < at + long) { const u = (t - at) / long; a = loud * Math.sin(Math.PI * u) ** .8 * (roll ? 1 - .45 * (.5 + .5 * Math.sin(2 * Math.PI * 19 * t)) : 1); f = high * (1 + .07 * Math.sin(Math.PI * u)); } turn += 2 * Math.PI * base * f / rate; d[i] = .3 * a * (Math.sin(turn) + .16 * Math.sin(2 * turn) + .05 * Math.sin(3 * turn)) + .5 * air((r() * 2 - 1) * a * .12); }
  return d;
}
// a pigeon taking off: hard claps of the wings, close together, then ever fainter as it gets away; behind each clap the rush of the air
export function wings(seed, rate) {
  const r = dice(seed * 7001 + 3), n = Math.round(rate * 2.3), d = new Float32Array(n), clap = band(1500, .8, rate), snap = band(3800, .7, rate), rush = band(620, .7, rate), beats = []; for (let t = .02, k = 0; k < 15; k++, t += .105 + .02 * r() + .002 * k) beats.push([t, (k < 5 ? 1 : Math.exp(-(k - 4) / 3.6)) * (.8 + .4 * r())]);
  let k = 0; for (let i = 0; i < n; i++) { const t = i / rate, w = r() * 2 - 1; while (k + 1 < beats.length && t >= beats[k + 1][0]) k++; const [at, g] = beats[k]; d[i] = g * Math.min(1, (n - i) / (.1 * rate)) * (.9 * clap(w * fall(t, at, .002, .011)) + .45 * snap(w * fall(t, at, .001, .005)) + .55 * rush(w * fall(t, at, .02, .04))); }
  return d;
}
// one stroke of a church bell. Unlike the gong it is tuned: hum, prime, minor third, fifth and octave; the hum stays longest. Each tone is a pair a hair apart, so it swells slowly.
const TOWER = [[.5, .55, 3.2], [1, .75, 2.1], [1.19, .8, 1.7], [1.5, .3, 1.1], [2, 1, 1.2], [2.52, .3, .6], [3.01, .4, .5], [4.17, .25, .28], [5.4, .15, .15]];      // as in GONG
export function toll(rate, low = 370, seconds = 8) {
  const n = rate * seconds, d = tones(n, TOWER.flatMap(([f, g, down]) => [[f, g, down], [f * 1.0016, g, down]]), low, .1, rate), r = dice(41), hit = band(2100, .8, rate);
  for (let i = 0; i < n; i++) { const t = i / rate; d[i] = Math.min(1, t / .002, (n - i) / (.5 * rate)) * (d[i] + .5 * hit((r() * 2 - 1) * fall(t, 0, .001, .006))); }
  return d;
}

export const FOUNTAINS = [[.1, -50.5], [.1, 47.6]];      // layout.json, fountain_south and fountain_north
export const BIRDS = [[-19.2, -41.2, 7], [-36.7, -43, 7], [-41, -63.4, 7], [46, -20, 17], [0, 80, 18]], TOWERS = [88, 80, 24];      // trees and roof edges, for no pigeon is to be seen yet; Igreja de São Domingos (places.json)
const HEAR = 55, RUN = 3.5, STRIDE = [.92, 2];      // metres to where a fountain is still played; m/s from which one runs (the walk goes 2, with Shift 6); metres a step, so 2.2 and 3 steps a second
export const POOL = { size: 8, roll: 2, loud: .17 };      // a fountain: loudest up to 8 m from its middle (as close as one can stand), 1 / distance squared from there on. The owner found it too loud twice
export const TREAD = [.15, .255];      // how loud, walking and running: felt more than heard, half of what it was up to version 11.5
// shortcut: every ground sounds like stone, and houses do not muffle the water; when the sounds go beyond the Rossio, choose by walk.ground(x, y).kind and by walls
export function makeSounds() {
  let last = null, before = 0, moved = 0, pace = 0, went = .6, count = 0, pools = null, making = false, perches = null, tower = null, chirp = 0, strike = 0; const doves = [], sung = { coo: 0, wings: 0, toll: 0 }, steps = [[[], []], [[], []]], buffer = d => { const b = A.createBuffer(1, d.length, 24000); b.copyToChannel(d, 0); return b; };
  async function pour() {      // two loops of different length each, so that nobody hears them come round
    making = true; const loops = []; for (const [seed, s] of [[11, 5.3], [29, 3.7]]) { const g = water(seed, s, 24000); let q; while (!(q = g.next()).done) await new Promise(f => setTimeout(f)); loops.push(buffer(q.value)); }
    pools = FOUNTAINS.map(([x, y], i) => { const place = ears.place(POOL.size); place.in.distanceModel = 'exponential'; place.in.rolloffFactor = POOL.roll; place.move(x, y, 1.4); return { place, loops, rate: i ? .94 : 1, on: null }; });
  }
  const flow = (p, on) => { if (on === !!p.on) return; if (!on) { p.on.forEach(s => s.stop(A.currentTime + .1)); p.on = null; return; } const swell = A.createGain(); swell.gain.value = 0; to(swell.gain, POOL.loud, .6); swell.connect(p.place.in); p.on = p.loops.map(b => { const s = A.createBufferSource(); s.buffer = b; s.loop = true; s.playbackRate.value = p.rate; s.connect(swell); s.start(0, Math.random() * b.duration); return s; }); };
  const play = (b, to, g, when = 0, rate = 1) => { const s = A.createBufferSource(), v = A.createGain(); s.buffer = b; s.playbackRate.value = rate; v.gain.value = g; s.connect(v).connect(to); s.start(when); };
  // now and then a pigeon, one at a time, from one of the places near by; one time in six it flies off. The clock is the sound's own: it stands still in the menu
  function pigeon(t) {
    if (t < chirp) return; perches ??= BIRDS.map(p => { const e = ears.place(5); e.move(...p); return e; }); if (doves.length < 5) { const k = doves.length; doves.push(buffer(k < 3 ? coo(k + 1, 24000) : wings(k, 24000))); chirp = t + .4; return; }      // one sound made per picture
    const near = perches.filter(p => p.far() < 60); chirp = t + 3 + 7 * Math.random(); if (!near.length) return; const p = near[Math.random() * near.length | 0], fly = Math.random() < 1 / 6; sung[fly ? 'wings' : 'coo']++; play(doves[fly ? 3 + (Math.random() * 2 | 0) : Math.random() * 3 | 0], p.in, fly ? .7 : .9, 0, .95 + .1 * Math.random()); if (!fly && Math.random() < .5) play(doves[Math.random() * 3 | 0], p.in, .8, t + 1.6);
  }
  // five strokes, for the sun stands as at five in the afternoon: first after half a minute, then every six minutes
  function church(t) {
    if (!strike) strike = t + 30; if (t < strike) return; if (!tower) { tower = { place: ears.place(60), stroke: buffer(toll(24000)) }; tower.place.move(...TOWERS); return; } strike = t + 360; if (tower.place.far() > 260) return; sung.toll++; for (let k = 0; k < 5; k++) play(tower.stroke, tower.place.in, .8, t + .1 + 2.7 * k);
  }
  function tread(run) {
    const right = ++count % 2, all = steps[+run][right], i = all.length < 6 ? all.push(buffer(step((run ? 11402 : 9702) + 2 * all.length + 1 - right, run, 24000))) - 1 : Math.random() * 6 | 0, s = A.createBufferSource(), g = A.createGain(), side = A.createStereoPanner(); s.buffer = all[i]; s.playbackRate.value = .91 + .18 * Math.random(); g.gain.value = TREAD[+run] * (.65 + .7 * Math.random()); side.pan.value = right ? .12 : -.12; s.connect(g).connect(side).connect(out); s.start();
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) ears.sleep(); });
  return {
    level: ears.level, rest() { ears.sleep(); last = null; }, get steps() { return count; }, get sung() { return { ...sung }; }, get playing() { return awake ? pools?.filter(p => p.on).length ?? 0 : -1; },
    // every picture in the street. w: walk.where(); mode: 'foot', or what you sit in
    frame(now, w, mode) {
      if (!ears.wake()) return; ears.listen(w); if (!making) pour().catch(e => console.error('no water', e)); if (pools) for (const p of pools) flow(p, p.place.far() < HEAR); if (pools) { pigeon(A.currentTime); church(A.currentTime); }
      const dt = (now - before) / 1000, d = last && mode === 'foot' ? Math.hypot(w.x - last.x, w.y - last.y) : 0; before = now; if (d < 2) pace += (d / Math.max(dt, .001) - pace) * (1 - Math.exp(-dt * 8)); last = w; if (!d || d > 2) { if (d || now - moved > 250) went = .6; return; }      // standing (one picture without a move is not that yet), or set down somewhere else: the next walk begins with a step soon
      moved = now; const run = pace > RUN; went += d / STRIDE[+run]; if (went > 1) { went = went % 1 + .16 * (Math.random() - .5); tread(run); }      // nobody walks like a clock
    },
  };
}
