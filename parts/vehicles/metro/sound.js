// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What a metro train sounds like, made in the browser from noise and tones: no file, no recording. Heard by nobody yet (24 December), only measured.
// play(list): per train { d: metres to its nearest point, v: m/s, s: seconds since it stopped (minus: until), upstairs } or null; call it with every picture
import { STAND } from './run.js';
export function metroSound() {
  let A = null, master, noise, trains = [], heard = 0, dead = false;
  const level = () => { try { const s = JSON.parse(localStorage.getItem('lisboa')) ?? {}; return s.sounds ?? (s.music === false ? 0 : 1); } catch { return 1; } };      // the menu's "Sounds"; before it came, "Music" was the one switch
  let loud = level(), quiet = !loud; const watch = setInterval(() => { loud = level(); quiet = !loud; if (A && (quiet || window.walk?.paused || document.hidden || performance.now() - heard > 400)) master.gain.setTargetAtTime(0, A.currentTime, .08); }, 250);      // nobody calls play() any more: the visitor went up
  function start() {
    A = new AudioContext(); master = A.createGain(); master.gain.value = 0; const press = A.createDynamicsCompressor(); master.connect(press).connect(A.destination);
    noise = A.createBuffer(1, A.sampleRate * 3, A.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }
  const looped = () => { const n = A.createBufferSource(); n.buffer = noise; n.loop = true; n.start(0, Math.random() * 3); return n; };
  function voice() {
    const all = A.createGain(), wall = A.createBiquadFilter(); wall.type = 'lowpass'; wall.frequency.value = 9000; all.gain.value = 0; all.connect(wall).connect(master);
    const part = (source, type, f, q) => { const b = A.createBiquadFilter(), g = A.createGain(); b.type = type; b.frequency.value = f; b.Q.value = q; g.gain.value = 0; source.connect(b).connect(g).connect(all); return { f: b.frequency, g: g.gain }; }, tone = (type, f) => { const o = A.createOscillator(); o.type = type; o.frequency.value = f; o.start(); return o; };
    const motor = tone('sawtooth', 60); return { all, wall, roll: part(looped(), 'lowpass', 200, .5), brake: part(looped(), 'bandpass', 2300, 14), motor: part(motor, 'lowpass', 700, .7), pitch: motor.frequency, hum: part(tone('triangle', 100), 'lowpass', 400, .5), fan: part(looped(), 'bandpass', 480, .8), last: null };
  }
  const burst = (v, len, f, loud) => { const n = looped(), b = A.createBiquadFilter(), g = A.createGain(), t = A.currentTime; b.type = 'highpass'; b.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(loud, t + .04); g.gain.exponentialRampToValueAtTime(.001, t + len); n.connect(b).connect(g).connect(v.all); n.stop(t + len); };
  const bell = (v, f, at) => { const o = A.createOscillator(), g = A.createGain(), t = A.currentTime + at; o.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.16, t + .02); g.gain.exponentialRampToValueAtTime(.001, t + .38); o.connect(g).connect(v.all); o.start(t); o.stop(t + .4); };
  return {
    get master() { return master; }, get context() { return A; },
    play(list) {
      heard = performance.now(); if (dead || quiet || window.walk?.paused || !navigator.userActivation?.hasBeenActive) return;      // browsers allow no sound before the first key
      if (!A) start(); if (A.state === 'suspended') A.resume(); const t = A.currentTime, to = (p, x, s = .06) => p.setTargetAtTime(x, t, s); to(master.gain, .75 * loud, .15);
      list.forEach((q, i) => {
        const v = trains[i] ??= voice(); if (!q) { to(v.all.gain, 0); v.last = null; return; }
        const f = Math.min(1, q.v / 14), braking = q.s < 0; to(v.all.gain, (q.upstairs ? .3 : 1) / (1 + (q.d / 9) ** 1.4)); to(v.wall.frequency, q.upstairs ? 500 : 9000 / (1 + q.d / 25));
        to(v.roll.g, .9 * f ** .8); to(v.roll.f, 90 + 620 * f); to(v.brake.g, braking && q.v > .15 ? .22 * Math.exp(-(((q.v - 2.2) / 1.6) ** 2)) : 0); to(v.brake.f, 1900 + 260 * Math.min(4, q.v)); to(v.motor.g, q.v > .05 ? .07 * (1 - .5 * f) * (braking ? .7 : 1) : 0); to(v.pitch, 55 + 42 * q.v); to(v.hum.g, .025 * (1 - f)); to(v.fan.g, .025 * (1 - .6 * f));
        const past = at => v.last !== null && v.last < at && q.s >= at && q.s < at + 1; if (past(.7)) burst(v, .5, 2600, .16); if (past(2.4)) burst(v, .12, 300, .3); if (past(STAND - 4.4)) [0, .42, .84].forEach((at, k) => bell(v, k % 2 ? 740 : 932, at)); if (past(STAND - 2.8)) burst(v, .6, 2600, .13); if (past(STAND - 1.2)) burst(v, .14, 250, .4); v.last = q.s;
      });
    },
    dispose() { dead = true; clearInterval(watch); A?.close(); A = null; trains = []; },
  };
}
