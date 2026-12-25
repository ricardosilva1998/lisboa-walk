// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The metro's sounds as files for the listening page. They exist only as live sound (parts/vehicles/metro/sound.js), so a browser has to play them, faster than they last and without a loudspeaker.
// In any page of the project's server: (await import('/parts/sounds/metro.js')).send('http://127.0.0.1:<port>') posts the .wav files to parts/sounds/listen.py
import { metroSound } from '/parts/vehicles/metro/sound.js'; import { LENGTH, STAND, trip } from '/parts/vehicles/metro/run.js';
const RATE = 24000, BEAT = 768;      // samples a second; samples between two pictures (31 a second)
async function play(seconds, at) {      // at(t): what sound.js gets for the one train
  const A = new OfflineAudioContext(1, seconds * RATE, RATE), real = window.AudioContext, said = Object.getOwnPropertyDescriptor(Navigator.prototype, 'userActivation'); Object.defineProperty(A, 'resume', { value() {} });
  Object.defineProperty(navigator, 'userActivation', { configurable: true, value: { hasBeenActive: true } }); window.AudioContext = function () { return A; };
  try { const sound = metroSound(); sound.play([at(0)]); assert(sound.context === A, 'the music switch is off, so the metro is silent'); for (let i = 1; i * BEAT < seconds * RATE; i++) A.suspend(i * BEAT / RATE).then(() => { sound.play([at(i * BEAT / RATE)]); OfflineAudioContext.prototype.resume.call(A); }); return (await A.startRendering()).getChannelData(0); }
  finally { window.AudioContext = real; delete navigator.userActivation; }
}
const assert = (ok, what) => { if (!ok) throw new Error(what); };
export async function render() {
  let stop = 0; while (trip(stop).s < 0) stop += .01; const rate = RATE, cut = (d, a, b) => { const q = d.slice(a * rate, b * rate), m = .15 * rate; for (let i = 0; i < m; i++) { q[i] *= i / m; q[q.length - 1 - i] *= i / m; } return q; };
  const on = await play(Math.ceil(stop + STAND + 14), t => { const p = trip(t); return p && { d: Math.hypot(Math.max(0, Math.abs(p.off) - LENGTH / 2), 4.5), v: p.s < 0 ? -1.1 * p.s : Math.max(0, p.s - STAND), s: p.s }; });      // on the platform, beside the middle of the train
  const ride = await play(26, t => ({ d: 3, v: Math.min(14, t, Math.max(0, 25 - t) * 1.1), s: 99 }));      // on board, from one stop to the next
  return { 'metro-comes-in': cut(on, 0, stop + .5), 'metro-doors-open': cut(on, stop + .4, stop + 6), 'metro-signal-and-doors-close': cut(on, stop + STAND - 5.5, stop + STAND - .1), 'metro-pulls-away': cut(on, stop + STAND - .2, stop + STAND + 13.5), 'metro-on-board': cut(ride, 0, 26) };
}
export async function send(to) { const all = await render(), told = {}; for (const [name, d] of Object.entries(all)) { told[name] = [d.length / RATE, d.reduce((m, x) => Math.max(m, Math.abs(x)), 0)]; await fetch(`${to}/${name}`, { method: 'POST', mode: 'no-cors', body: d.slice().buffer }); } return told; }
