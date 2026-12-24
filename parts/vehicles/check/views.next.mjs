// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/check/views.next.mjs : writes views.next.json, the views of train, ferry and buses for view.mjs --next, from their own lines
import { readFileSync, writeFileSync } from 'node:fs'; import { timetable, rail } from '../rail.js'; import { track } from '../run.js';
const read = (f) => JSON.parse(readFileSync(new URL('../' + f, import.meta.url))), p = timetable(read('rail.json')), D = read('traffic.json').lines, V = {};
const beside = (at, f, l, z) => { const [x, y] = at(f), a = at(f + 1), b = at(f - 1), k = Math.hypot(a[0] - b[0], a[1] - b[1]), u = [(a[0] - b[0]) / k, (a[1] - b[1]) / k]; return [x - u[1] * l, y + u[0] * l, z].filter((q) => q !== undefined).map((q) => +q.toFixed(2)); }; // metres along, to the left, true height
const out = p.legs[0], T = (s) => out.T.at(s), W = (at) => `wind(0, (t) => t.trains.some((o) => o.q.leg.way === 'out' && o.q.at === '${at}' && o.q.doors === 1))`, H = (s) => rail({ leg: out, s }, 0);
V.train_sodre = { pos: beside(T, 78, 4.6, H(78) + 2.6), look: beside(T, 50, 0, H(50) + 1.8), mm: 26, do: W('Cais do Sodré'), wait: 3 };
V.train_santos = { pos: beside(T, 885, 5.2, H(885) + 2.6), look: beside(T, 853, 0, H(853) + 1.9), mm: 28, do: W('Santos'), wait: 3 }; // the platform there is on the left, to the south
V.train_side = { pos: beside(T, 861, 6, H(861) + 2.6), look: beside(T, 865, 0, H(861) + 1.9), mm: 24, do: W('Santos'), wait: 3 };
V.train_far = { pos: beside(T, 1043, 9, H(1043) + 2.6), look: beside(T, 883, 0, H(883) + 2), mm: 35, do: W('Santos'), wait: 3 };
const F = `wind(1, (f) => f.boats.some((o) => o.q.at === 'Cais do Sodré' && o.q.doors === 1))`;
V.ferry_dock = { pos: [-838, -816.5, -7.15], look: [-858, -823, -6.8], mm: 24, do: F, wait: 4 };
V.ferry_quay = { pos: [-905, -775, -5], look: [-857, -823, -6], mm: 35, do: F, wait: 3 };
V.ferry_sails = { pos: [-838, -816.5, -7.15], look: [-940, -900, -6.5], mm: 35, do: 'wind(1, (f) => f.boats.some((o) => o.q.s > 110 && o.q.s < 130))', wait: 2 };
for (const [n, line, s, f, right, look, v, wait] of [['bus_rossio', '736', 1654, 13, 4.2, 2, 0, 2], ['bus_avenida', '736', 2300, 16, 4, 0, 3, 1.2], ['bus_long', '728', 883, 17, 4.6, 0, 0, 2], ['bus_long_side', '728', 1181.5, 1, -9, 0, 0, 2], ['bus_behind', '759', 1023, -14, -4, 0, 0, 2]]) {
  const B = track(D[line], true), at = (q) => B.at(s + q); V[n] = { pos: beside(at, f, -right), look: beside(at, look, 0), mm: 26, do: `put('${line}', ${s}, ${v})${v ? '' : '.stands = 3'}`, wait };
}
writeFileSync(new URL('views.next.json', import.meta.url), JSON.stringify(V, null, 1)); console.log(Object.keys(V).length, 'views');
