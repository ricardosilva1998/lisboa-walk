// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Where the two ferries to Cacilhas are: a plain function of the clock, no drawing (like rail.js). Check: node parts/vehicles/sail.check.mjs
// A closed round, anticlockwise: from the dock to the south-west, over the river, a wide turn at Cacilhas, back in from the south-east. So no boat ever turns on the spot or sails backwards.
import { track } from './run.js';
export const BERTH = { at: [-855.33, -823.97], bow: [-.99579, .09168] }, OPPOSITE = [-1000, -2690]; // middle of the boat beside the face of dock 3 (parts/cais_ferry), its bow to the west; the pier at Cacilhas: estimate, the far bank is not built
export const STAY = 270, DOORS = 6; // seconds at the pier, doors opening
const FAST = 5.1, PULL = .055, BRAKE = .05, SIDE = .12, WATER = -10; // m/s (10 knots), m/s2, sideways in a bend

// [place, course in degrees (0 east, 90 north), strength of the curve]: joined by smooth curves
const deg = Math.PI / 180, DOCK = Math.atan2(BERTH.bow[1], BERTH.bow[0]) / deg; // the hull lies along the pontoon, it leaves and comes at an angle: LEAVE, COME
const LEAVE = 32, COME = -16, TURN = 45; // degrees, degrees, metres over which the hull turns from the pontoon's line to its course
const WAY = [[BERTH.at, DOCK + LEAVE], [[-985, -935], 248], [[-1100, -2480], 268], [OPPOSITE, 360], [[-890, -2480], 452], [[-735, -1000], 456], [BERTH.at, DOCK + 360 + COME]];
function round() {
  const p = []; let pier = 0;
  for (let k = 1; k < WAY.length; k++) { const [[x, y], a] = WAY[k - 1], [[X, Y], b] = WAY[k], l = Math.hypot(X - x, Y - y) * 1.1, n = Math.ceil(l / 2); if (WAY[k - 1][0] === OPPOSITE) pier = p.length;
    for (let i = 0; i < n; i++) { const t = i / n, u = 1 - t, h = [u * u * (1 + 2 * t), t * u * u * l, t * t * (3 - 2 * t), -t * t * u * l]; p.push([h[0] * x + h[1] * Math.cos(a * deg) + h[2] * X + h[3] * Math.cos(b * deg), h[0] * y + h[1] * Math.sin(a * deg) + h[2] * Y + h[3] * Math.sin(b * deg)]); } }
  p.push([...BERTH.at]); return { points: p, pier };
}
export function timetable() {
  const { points, pier } = round(), T = track({ points, stops: [], kind: 28 }, true), L = Math.floor(T.length); let halt = 0; for (let i = 0, d = 0; i <= pier; i++) { if (i) d += Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]); halt = Math.round(d); }
  const most = new Float64Array(L + 1); for (let i = 0; i <= L; i++) { const [a, b, c] = [T.at(i - 6), T.at(i), T.at(i + 6)], u = [b[0] - a[0], b[1] - a[1]], v = [c[0] - b[0], c[1] - b[1]], k = Math.abs(Math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])) / 6; most[i] = Math.min(FAST, Math.sqrt(SIDE / Math.max(k, 1e-6))); }
  most[0] = most[L] = most[halt] = 0; for (let i = 1; i <= L; i++) most[i] = Math.min(most[i], Math.sqrt(most[i - 1] ** 2 + 2 * PULL)); for (let i = L - 1; i >= 0; i--) most[i] = Math.min(most[i], Math.sqrt(most[i + 1] ** 2 + 2 * BRAKE));
  const time = new Float64Array(L + 1); let t = STAY; time[0] = t; for (let i = 1; i <= L; i++) { t += 2 / Math.max(most[i] + most[i - 1], 1e-3); time[i] = t; if (i === halt) t += STAY; }
  const cycle = t, leaves = time[halt] + STAY; // seconds; at 0 a boat arrives at our dock
  function at(q) {
    q = ((q % cycle) + cycle) % cycle; let s, v = 0, doors = 0, pierAt = null;
    const open = (w) => Math.max(0, Math.min(1, (w - 8) / DOORS, (STAY - 12 - w) / DOORS));
    if (q < STAY) { s = 0; doors = open(q); pierAt = 'Cais do Sodré'; } else if (q >= time[halt] && q < leaves) { s = halt; doors = open(q - time[halt]); pierAt = 'Cacilhas'; } else {
      let a = 0, b = L; const T_ = (i) => time[i] + (i === halt && q >= leaves ? STAY : 0); while (b - a > 1) { const m = (a + b) >> 1; (m > halt || m < halt ? time[m] : q >= leaves ? leaves : time[m]) <= q ? (a = m) : (b = m); }
      const w = Math.min(1, (q - T_(a)) / Math.max(1e-6, time[b] - T_(a))), va = most[a], vb = most[b], k = va + vb > 0 ? w * (va + (vb - va) * w / 1) / Math.max(1e-6, va + (vb - va)) : w; s = a + (vb > 0 && va === 0 ? w * w : va > 0 && vb === 0 ? 1 - (1 - w) ** 2 : Math.min(1, k * 0 + w)); v = va + (vb - va) * w; }
    const on = (d) => T.at(Math.max(0, Math.min(1, d / L)) * (T.length - 1e-6)), [x, y] = on(s), f = on(s + 4), g = on(s - 4), // L is whole metres, the round is not: stretched, or the boat jumps when it arrives
      ease = (d) => { const w = Math.max(0, 1 - d / TURN); return w * w * (3 - 2 * w); };
    const way = Math.atan2(f[1] - g[1], f[0] - g[0]), off = DOCK * deg - way, a = way + Math.atan2(Math.sin(off), Math.cos(off)) * ease(Math.min(s, L - s)); // at the pontoon exactly along it
    return { x, y, u: [Math.cos(a), Math.sin(a)], s, v, doors, at: pierAt };
  }
  return { T, cycle, halt, length: L, at, boats: 2, apart: cycle / 2 };
}
// how the hull moves on the water: up, roll, pitch (metres, radians). Each boat has its own beat; under way it leans out a little and moves more
export function sway(t, i, v) { const a = t + i * 41, k = .32 + Math.min(1, v / FAST) * 1.1; return { z: WATER + k * (.035 * Math.sin(a * .9) + .025 * Math.sin(a * 1.43 + 1)), roll: k * (.008 * Math.sin(a * .74) + .005 * Math.sin(a * 1.17 + 2)), pitch: k * (.0025 * Math.sin(a * .61 + .5) + .0015 * Math.sin(a * 1.01)) + .004 * Math.min(1, v / FAST) }; }
