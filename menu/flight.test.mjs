// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node menu/flight.test.mjs     the way down and up as numbers: right start and end, no jumps, waits where it must, about 3 to 4 seconds
import assert from 'node:assert'; import { across, down, up, play, DOWN, LENS } from './flight.js';
const above = { x: 0, y: -300, g: 4, h: 2600, yaw: -.316, pitch: DOWN, fov: LENS }, slant = { x: 500, y: -1450, g: 0, h: 330, yaw: .3, pitch: -.3, fov: 34 }, stand = { x: 420, y: -610, g: 4, h: 1.65, yaw: 2.9, pitch: -.02, fov: 55 };
function fly(from, legs, ready) { const f = play(from, legs, ready), out = []; for (let t = 1000; ; t += 1000 / 60) { const r = f(t); out.push({ t: t - 1000, ...r }); if (r.done) return out; assert(t < 60000, 'never ends'); } }
for (const [name, from, legs, to] of [['down', above, down(above, stand), stand], ['up', stand, up(stand, above), above], ['from the start', slant, down(slant, stand), stand], ['to the start', stand, up(stand, slant), slant], ['down from low', { ...above, h: 300 }, down({ ...above, h: 300 }, stand), stand]]) {
  const all = fly(from, legs), ms = all.at(-1).t; assert(ms > 1800 && ms < 4200, `${name} takes ${ms} ms`); for (const k of ['x', 'y', 'h', 'pitch', 'fov']) { assert(Math.abs(all[0].pose[k] - from[k]) < 1e-6, `${name} starts at ${k}`); assert(Math.abs(all.at(-1).pose[k] - to[k]) < 1e-6, `${name} ends at ${k}`); } assert(Math.abs(Math.cos(all.at(-1).pose.yaw - to.yaw) - 1) < 1e-9);
  for (let i = 1; i < all.length; i++) { const a = all[i - 1].pose, b = all[i].pose; assert(Math.abs(Math.log(b.h / a.h)) < .24 && Math.abs(b.yaw - a.yaw) < .35 && Math.abs(b.pitch - a.pitch) < .08, `${name} jumps at ${all[i].t.toFixed()} ms`); assert(b.h > 1.6, 'never under the ground'); if (name !== 'up' && name !== 'to the start' && b.h < 90) assert(Math.hypot(b.x - to.x, b.y - to.y) < .01, 'straight down between the houses'); if (/^down|^from/.test(name) && b.h > 20) assert(b.pitch < DOWN + .35 || b.h > 200, `${name} looks up too early, at ${b.h.toFixed()} m`); }
  console.log(name, (ms / 1000).toFixed(2), 's, legs', legs.map(l => `${Math.round(l.to.h)} m`).join(', '));
}
// from street to street: in time, no jump in height even between valley and castle hill, never under either ground, straight down at the end, and an eye that ends exactly where you stand
for (const [d, z0, z1] of [[15, 4, 4], [120, 4, 12], [390, 4, 95], [390, 95, 4], [410, 4, 95], [900, 95, 4], [6500, 4, 40]]) {
  const from = { ...stand, g: z0 }, to = { ...stand, x: stand.x - d, g: z1, yaw: -1 }, all = fly(from, across(from, to)), ms = all.at(-1).t, high = p => p.g + p.h, end = all.at(-1).pose; assert(ms < (d < 400 ? 2550 : 4000), `${d} m takes ${ms} ms`); assert(Math.abs(high(all[0].pose) - high(from)) < 1e-6 && Math.abs(high(end) - high(to)) < 1e-6 && end.x === to.x && Math.abs(Math.cos(end.yaw - to.yaw) - 1) < 1e-9);
  for (let i = 1; i < all.length; i++) { const a = all[i - 1].pose, b = all[i].pose, low = Math.min(high(a) - a.g, high(b) - b.g); assert(high(b) > 1.6 && Number.isFinite(b.h) && Math.abs(high(b) - high(a)) < Math.max(.6, .3 * low + (a.g === b.g ? 0 : .3 * low)), `${d} m jumps from ${high(a)} to ${high(b)} at ${all[i].t.toFixed()} ms`); if (all[i].leg && b.h < 90) assert(Math.abs(b.x - to.x) < .01, 'straight down between the houses'); }
  console.log('across', d, 'm', (ms / 1000).toFixed(2), 's');
}
// a level that comes late: the camera glides at the stop before it, never stands still, and goes on without a jump in place or speed, however long it took and at any frame rate
for (const [need, h] of [[2, 900], [1, 300], [0, 95]]) for (const late of [60, 700, 3000, 10000, 25000]) for (const dt of [1000 / 60, 1000 / 24]) {
  let since = 0, went = 0, last, before; const f = play(above, down(above, stand), n => n !== need || since && now - since >= late); let now = 0; const name = `${late} ms at ${h} m`;
  for (;; now += dt) {
    const r = f(now), p = r.pose; if (r.waiting) { since ||= now; assert(!went, 'waits once'); } else if (since) went ||= now; const speed = last && ['x', 'y', 'yaw', 'pitch'].map(k => (p[k] - last[k]) / dt * (k.length > 1 ? 1 : 1 / p.h)).concat(Math.log(p.h / last.h) / dt);      // per ms, as shares of the height, so what the eye sees
    if (since && before && now < went + 400 || r.waiting && before) speed.forEach((s, i) => assert(Math.abs(s - before[i]) < .0011 * dt / 16.7, `${name}: speed jumps`)); if (r.waiting && now - since > 600) assert(Math.hypot(p.x - last.x, p.y - last.y) / dt * 1000 > .01 * h, `${name}: stands still`);
    if (r.waiting) assert(p.h > h * .99 && p.h < h * 1.8 && Math.hypot(p.x - stand.x, p.y - stand.y) < .171 * h, `${name}: stays over the place`); if (since && p.h < 12) assert(Math.hypot(p.x - stand.x, p.y - stand.y) < 1, `${name}: straight down between the houses`);
    before = speed; last = p; if (r.done) { assert(went - since >= late - 1 && now - went < 2600, `${name}: down ${now - went} ms after it is there`); for (const k of ['x', 'y', 'h', 'pitch']) assert(Math.abs(p[k] - stand[k]) < 1e-9); break; } assert(now < 60000, 'never ends');
  }
}
console.log('OK');
