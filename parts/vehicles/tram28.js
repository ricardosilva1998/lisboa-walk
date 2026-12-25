// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What a small tram (lines 12, 25 and 28) sounds like while it drives: motor with gears, wheels on the rail, the singing in a tight bend, and the bell when it leaves. By code, no recording. Heard by nobody yet (25 December 2026), only measured (tram28.check.mjs).
// Three loops, made as at full speed; a slower tram plays them slower, so the pitch follows the speed. near.js calls step() in every picture. ears: the game's one audio context (menu/sounds.js), which also keeps it silent in the menu, with the page hidden and with Sounds off.
export const RATE = 24000, HEAR = 70, MOST = 3, AGAIN = 8;      // samples a second; metres to where one is still played; trams at once; seconds before the same tram rings again
const FAST = 5.6, LOOP = 3, TURNS = 8;      // m/s the loops are made for (run.js); seconds; turns of a wheel in a loop (.67 m across)
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

// how it drives -> loudness of motor, wheels, bend, and how fast the loops run. pull: does it speed up; bend: 1 / radius in metres
export function mix(v, pull, bend) {
  const f = clamp(v / FAST, 0, 1.2);
  return { motor: v < .05 ? 0 : (pull ? .5 : .26) * (.35 + .65 * f), wheels: .75 * f ** .8, sing: .2 * clamp((bend - 1 / 40) * 25, 0, 1) * clamp(v / 2, 0, 1), rate: clamp(f, .12, 1.2) };
}

export const pace = (k, rate) => k === 'motor' ? rate : k === 'wheels' ? .35 + .65 * rate : .85 + .15 * rate;      // the motor turns with the wheels; noise played too slowly crackles, and a bend sings at nearly one pitch
function band(f, q) { const w = 2 * Math.PI * f / RATE, a = Math.sin(w) / (2 * q), n = 1 + a, b0 = a / n, a1 = -2 * Math.cos(w) / n, a2 = (1 - a) / n; let x1 = 0, x2 = 0, y1 = 0, y2 = 0; return x => { const y = b0 * (x - x2) - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; return y1 = y; }; }      // as in menu/sounds.js, which does not hand it out
// the loops, without a seam: whole numbers of waves, and filters that have run once round. A generator, so that the picture never waits for it
export function* loops() {
  const n = LOOP * RATE, motor = new Float32Array(n), wheels = new Float32Array(n), sing = new Float32Array(n), w = new Float32Array(n), wave = (k, i, p = 0) => Math.sin(2 * Math.PI * k * i / n + p); let seed = 28;
  for (let i = 0; i < n; i++) w[i] = (seed = seed * 16807 % 2147483647) / 1073741823.5 - 1; yield;
  const low = band(95, .7), mid = band(420, .8), high = band(1700, .7), rub = band(2350, 9);
  for (let i = 0; i < 2 * n; i++) {
    const j = i % n, x = w[j], rumble = low(x), hiss = mid(x), grit = high(x), scrape = rub(x);
    if (i >= n) {
      const turn = wave(TURNS, j), other = wave(TURNS, j, 2.1);      // two axles, neither quite round
      motor[j] = .34 * ((1 + .22 * turn) * (wave(930, j) + .5 * wave(1860, j, 1) + .3 * wave(2790, j, 2) + .1 * wave(4650, j)) / 1.9 + (1 + .22 * other) * (wave(941, j) + .5 * wave(1882, j, 2) + .3 * wave(2823, j)) / 2.4 + .5 * wave(186, j));      // the teeth of two gears, 310 and 314 a second, and the motor under them
      wheels[j] = (1 + .3 * turn + .2 * other) * (1.9 * rumble + .85 * hiss + .3 * grit);
      sing[j] = 1.3 * scrape * (1 + .5 * wave(37, j)) + .16 * wave(7050, j, 2 * turn) * (1 + .6 * wave(23, j));
    }
    if (i % 4000 === 3999) yield;
  }
  return { motor, wheels, sing };
}

// strike: bell(rate) of menu/sounds.js
export function tramSound(ears, strike) {
  let made = null, making = false, last = 0, gong = null; const rang = new WeakMap(), voices = new Map(), KINDS = ['motor', 'wheels', 'sing'];
  async function make(A) { making = true; const g = loops(); let q; while (!(q = g.next()).done) await new Promise(f => setTimeout(f)); made = Object.fromEntries(KINDS.map(k => { const b = A.createBuffer(1, q.value[k].length, RATE); b.copyToChannel(q.value[k], 0); return [k, b]; })); }
  function voice(A) {
    const place = ears.place(4), parts = Object.fromEntries(KINDS.map(k => { const s = A.createBufferSource(), g = A.createGain(); s.buffer = made[k]; s.loop = true; g.gain.value = 0; s.connect(g).connect(place.in); s.start(0, Math.random() * LOOP); return [k, { s, g }]; }));
    return { place, parts, v: Infinity };      // Infinity: one that is already driving as it comes near does not ring
  }
  function ring(A, o, V, now) {
    if (!strike || now - (rang.get(o) ?? -1e9) < AGAIN * 1000) return; rang.set(o, now);
    if (!gong) { const d = strike(RATE); gong = A.createBuffer(1, d.length, RATE); gong.copyToChannel(d, 0); }
    const s = A.createBufferSource(), g = A.createGain(); s.buffer = gong; g.gain.value = .6; s.connect(g).connect(V.place.in); s.start();
  }
  const quiet = (A, o) => { for (const { s, g } of Object.values(voices.get(o).parts)) { g.gain.setTargetAtTime(0, A.currentTime, .1); s.stop(A.currentTime + .6); } voices.delete(o); };
  return {
    get playing() { return voices.size; },
    // all: the vehicles of near.js { n, t: { s, v }, T(): its line, z }; eye: three.js, y up
    step(all, eye, now = performance.now()) {
      if (now - last < 40) return; const dt = (now - last) / 1000; last = now;
      const near = []; for (const o of all) if (o.n === '28') { const p = o.T().at(o.t.s), d = Math.hypot(p[0] - eye.x, p[1] + eye.z); if (d < HEAR) near.push({ o, p, d }); }
      if (!near.length && !voices.size) return; const A = ears.open()?.A; if (A?.state !== 'running') return;      // asleep: what plays stands still with it
      if (!made) { if (!making) make(A).catch(e => console.error('no sound of the trams', e)); return; }
      near.sort((a, b) => a.d - b.d).length = Math.min(near.length, MOST); for (const o of voices.keys()) if (!near.some(q => q.o === o)) quiet(A, o);
      for (const { o, p } of near) {
        if (!voices.has(o)) voices.set(o, voice(A)); const V = voices.get(o), { s, v } = o.t, T = o.T(), a = T.at(s + 3), b = T.at(s - 3), u = [a[0] - p[0], a[1] - p[1]], w = [p[0] - b[0], p[1] - b[1]], bend = Math.abs(Math.atan2(w[0] * u[1] - w[1] * u[0], w[0] * u[0] + w[1] * u[1])) / 3, m = mix(v, v > V.v + .1 * dt, bend);
        V.place.move(p[0], p[1], (o.z ?? eye.y - 1.6) + .5); if (V.v < .05 && v >= .05) ring(A, o, V, now); V.v = v; for (const k of KINDS) { V.parts[k].g.gain.setTargetAtTime(m[k], A.currentTime, .12); V.parts[k].s.playbackRate.setTargetAtTime(pace(k, m.rate), A.currentTime, .08); }
      }
    },
    dispose() { const A = voices.size && ears.open()?.A; for (const o of [...voices.keys()]) quiet(A, o); },
  };
}
