// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The way down into a street and back up: legs with a short stop between them. Numbers only, no page and no three.js, so check.mjs can test it alone.
// A pose is { x, y, g, h, yaw, pitch, fov }: our metres, ground height g, height h above it, yaw 0 = towards the theatre, turning left; radians, fov in degrees.
export const DOWN = -Math.PI / 2, STOPS = [900, 300, 95], LENS = 32;      // heights of the stops in metres; the narrow lens keeps houses upright from above
const smooth = t => t * t * t * (t * (6 * t - 15) + 10), clamp = t => Math.max(0, Math.min(1, t));
const hard = t => t >= 1 ? 1 : 1 + .018 * Math.sin(Math.PI * clamp((t - .6) / .4)) - (1 - clamp(t / .6)) ** 3;      // away at once, a hair too far, back
const turn = (a, b) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a));      // b, reached from a the short way round
const mix = (a, b, e, p = e) => ({ x: a.x + (b.x - a.x) * e, y: a.y + (b.y - a.y) * e, g: b.g, h: Math.exp(Math.log(a.h + a.g - b.g) + Math.log(b.h / (a.h + a.g - b.g)) * e), yaw: a.yaw + (b.yaw - a.yaw) * p, pitch: Math.max(DOWN, a.pitch + (b.pitch - a.pitch) * p), fov: a.fov + (b.fov - a.fov) * p });
const EASE = { glide: t => [smooth(t)], step: t => [hard(t)], land: t => [smooth(t) * .7 + (1 - (1 - t) ** 3) * .3, smooth(clamp((t - .12) / .73))], leave: t => [smooth(t), smooth(clamp(t / .8))] };

export function down(from, to) {      // from the view above to somebody standing at `to`. A leg waits at its start until the detail level `needs` is there
  // Over the middle of the street all the way, already turned along it at the last stop: the camera only looks up when it is below the roofs
  const slant = from.pitch > DOWN + .1, north = slant ? to.yaw : from.yaw, yaw = turn(north, to.yaw), far = slant ? .8 : Math.hypot(to.x - from.x, to.y - from.y) / from.h, high = slant ? STOPS[0] : Math.min(from.h, STOPS[0]), steps = STOPS.filter(h => h < high * .85), part = (yaw - north) / (steps.length + 1), top = { ...from, pitch: DOWN, fov: LENS, yaw: (slant ? turn(from.yaw, north) : north) + part, x: to.x, y: to.y, h: high }, legs = [{ to: top, ms: 480 + 500 * Math.min(1, far), hold: 170, ease: 'glide' }];
  steps.forEach((h, i, all) => legs.push({ to: { ...top, h, yaw: top.yaw + part * (i + 1) }, ms: 430, hold: 230, ease: 'step', needs: all.length - i })); legs.push({ to: { ...to, yaw: top.yaw + part * steps.length }, ms: 1200, ease: 'land', needs: 0 }); return legs;
}
export function up(from, to) {
  const yaw = turn(from.yaw, to.yaw), stops = STOPS.filter(h => h < to.h * .85).reverse(), legs = []; stops.forEach((h, i) => legs.push({ to: { ...from, h, pitch: DOWN, fov: to.fov, yaw: from.yaw + (yaw - from.yaw) * (i + 1) / (stops.length + 1) }, ms: i ? 400 : 850, hold: i ? 170 : 120, ease: i ? 'step' : 'leave' })); legs.push({ to: { ...to, yaw }, ms: 900, ease: 'glide' }); return legs;
}
export function across(from, to) {      // from one street to another that is loaded: up, over the roofs, down. 2.5 s below 400 m, under 4 s for any distance
  const d = Math.hypot(to.x - from.x, to.y - from.y), near = d < 400, top = Math.max(from.g, to.g) + Math.min(near ? 300 : 900, Math.max(130, d * 1.2)), yaw = turn(from.yaw, to.yaw), above = { pitch: DOWN, fov: LENS }, low = { ...to, ...above, yaw, h: STOPS[2] };
  return [{ to: { ...from, ...above, h: top - from.g, yaw: from.yaw + (yaw - from.yaw) / 3 }, ms: near ? 700 : 850, hold: near ? 40 : 90, ease: 'leave' }, ...(near ? [{ to: low, ms: 750, hold: 60, ease: 'glide' }] : [{ to: { ...low, h: STOPS[1] }, ms: 1000, hold: 90, ease: 'glide', needs: 2 }, { to: low, ms: 430, hold: 130, ease: 'step', needs: 1 }]), { to: { ...to, yaw }, ms: near ? 950 : 1150, ease: 'land', needs: 0 }];
}
// Plays legs. Call the result once per frame with the time: { pose, waiting, leg, rush, done }. rush: 1 at the start of a hard step, 0 when it stands. ready(needs) says whether the next leg may start; until then the camera
// climbs a little and circles slowly over the target. That drift has a weight w that swings to 1 and, when the way is free, back to 0 while the next leg already runs, so speed never jumps.
const drift = (p, w, s) => { const r = .17 * p.h * w; return { ...p, x: p.x + r * Math.sin(.26 * s), y: p.y - r * Math.cos(.26 * s), h: p.h * (1 + .75 * w), yaw: p.yaw + .35 * w * Math.sin(.26 * s), pitch: p.pitch + .22 * w }; };      // at most 16 m aside at the last stop: city/main.js forgets houses by the camera's distance
export function play(from, legs, ready = () => true) {
  let i = -1, t0 = 0, a = from, held = 0, free = false, w = 0, v = 0, was = 0;
  const swing = (now, to, k) => { const dt = Math.min(.1, (now - was) / 1000), x = w - to, j = (v + k * x) * dt, e = Math.exp(-k * dt); w = to + (x + j) * e; v = (v - k * j) * e; was = now; };      // a spring without overshoot, the same at any frame rate
  return now => {
    if (i < 0) { i = 0; t0 = now; }
    while (now - t0 >= legs[i].ms + (legs[i].hold ?? 0)) {
      const end = legs[i].to; if (i === legs.length - 1) return { pose: end, leg: i, done: true };
      if (!ready(legs[i + 1].needs)) { if (!held) { held = was = now; w = v = 0; } swing(now, 1, 1.6); free = true; return { pose: drift(end, w, (now - held) / 1000), leg: i, waiting: true }; }
      if (held && free) { t0 = now; free = false; } else { t0 += legs[i].ms + (legs[i].hold ?? 0); held = 0; } a = end; i++;
    }
    const t = clamp((now - t0) / legs[i].ms); if (held) { swing(now, 0, 4.5); return { pose: drift(mix(a, legs[i].to, smooth(t), smooth(clamp((t - .12) / .73))), w * (1 - smooth(t)), (now - held) / 1000), leg: i, rush: 0 }; }      // after a wait every leg starts softly
    return { pose: mix(a, legs[i].to, ...EASE[legs[i].ease](t)), leg: i, rush: legs[i].ease === 'step' ? clamp(1 - t / .6) : 0 };
  };
}
