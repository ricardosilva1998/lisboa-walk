// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The timetable of the Cascais trains, without any drawing: where a train is at a time. A plain function of the clock: the trains never meet, because all run the same round, `apart` seconds one after the other. Track and stops: rail.json (track.py). train.js draws them; rail.check.mjs tests.
// A train always looks east, towards the buffers of Cais do Sodré: driving west it backs, as the real one does (it has a cab at both ends).
import { track } from './run.js';
const FAST = 22, PULL = .7, BRAKE = .75, SIDE = .7;      // m/s (80 km/h), m/s2, m/s2, sideways push in bends
const STOP = 28, TURN = { out: 90, back: 240 };      // seconds: at a station; before it leaves Algés, before it leaves Cais do Sodré
export const LENGTH = 78.06, TRAINS = 3;
const DOORS = { open: 1.5, wide: 4, shut: 5 };      // seconds after the stop, until open, before leaving

export function timetable(data) {
  const legs = ['out', 'back'].map((way) => {
    const T = track({ points: data[way], stops: [] }, false), n = Math.floor(T.length), v = new Float64Array(n + 1), time = new Float64Array(n + 1), halts = data.stops[way].map(([s, name]) => [Math.round(s), name]), [first, last] = [halts[0][0], halts.at(-1)[0]];
    for (let i = 0; i <= n; i++) { const [a, b, c] = [T.at(Math.max(0, i - 12)), T.at(i), T.at(Math.min(T.length, i + 12))], p = [b[0] - a[0], b[1] - a[1]], q = [c[0] - b[0], c[1] - b[1]]; v[i] = Math.min(FAST, Math.sqrt(SIDE * 12 / Math.max(1e-4, Math.abs(Math.atan2(p[0] * q[1] - p[1] * q[0], p[0] * q[0] + p[1] * q[1]))))); }
    const slow = v.map((_, i) => Math.min(...v.subarray(Math.max(0, i - 39), Math.min(n, i + 39) + 1)));      // the whole train is in the bend, not only its middle
    for (const [s] of halts) slow[s] = 0;
    for (let i = first + 1; i <= last; i++) slow[i] = Math.min(slow[i], Math.sqrt(slow[i - 1] ** 2 + 2 * PULL));
    for (let i = last - 1; i >= first; i--) slow[i] = Math.min(slow[i], Math.sqrt(slow[i + 1] ** 2 + 2 * BRAKE));
    let t = 0; const calls = [];
    for (let i = first; i <= last; i++) { if (i > first) t += 2 / (slow[i] + slow[i - 1]); time[i] = t; const h = halts.find(([s]) => s === i); if (h && i > first && i < last) { calls.push({ s: i, name: h[1], from: t, to: t + STOP }); t += STOP; } }
    return { way, T, v: slow, time, first, last, takes: t, calls, name: halts[0][1], z: data.z[way] };
  });
  const cycle = legs.reduce((sum, l) => sum + l.takes, 0) + TURN.out + TURN.back, apart = cycle / TRAINS;
  // seconds since the round began, at the stop of Cais do Sodré: stands TURN.back, runs out, stands TURN.out, runs back
  function at(t) {
    t = ((t % cycle) + cycle) % cycle;
    const [out, back] = legs, wait = (leg, q, whole, l) => ({ leg, s: l, v: 0, at: leg.way === 'out' ? out.name : back.name, doors: doors(q, whole) });
    if (t < TURN.back) return wait(out, t, TURN.back, out.first);
    t -= TURN.back; if (t < out.takes) return run(out, t);
    t -= out.takes; if (t < TURN.out) return wait(back, t, TURN.out, back.first);
    return run(back, t - TURN.out);
  }
  const doors = (q, whole) => Math.max(0, Math.min(1, (q - DOORS.open) / (DOORS.wide - DOORS.open), (whole - 1 - q) / (DOORS.shut - 1)));
  function run(leg, t) {
    for (const c of leg.calls) if (t >= c.from && t < c.to) return { leg, s: c.s, v: 0, at: c.name, doors: doors(t - c.from, STOP) };
    let a = leg.first, b = leg.last; while (b - a > 1) { const m = (a + b) >> 1; leg.time[m] <= t ? (a = m) : (b = m); }
    const stood = leg.calls.some((c) => c.s === a) ? STOP : 0, q = t - leg.time[a] - stood, pull = (leg.v[b] ** 2 - leg.v[a] ** 2) / 2;
    return { leg, s: Math.min(b, a + leg.v[a] * q + pull * q * q / 2), v: Math.max(0, leg.v[a] + pull * q), at: null, doors: 0 };
  }
  return { legs, cycle, apart, at, trains: (clock) => Array.from({ length: TRAINS }, (_, i) => at(clock + i * apart)) };
}
// the point of the track d metres in front of the middle of the train (towards its first car, east), and the rail there
export const place = ({ leg, s }, d) => { const q = leg.way === 'out' ? s - d : s + d; return leg.T.at(Math.max(-60, q)); };
export const rail = ({ leg, s }, d) => { const q = Math.max(0, Math.min(leg.z.length - 1.001, (leg.way === 'out' ? s - d : s + d) / 20)), i = Math.floor(q); return leg.z[i] + (leg.z[i + 1] - leg.z[i]) * (q - i); };
