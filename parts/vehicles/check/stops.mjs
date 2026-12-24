// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/check/stops.mjs : every stop where a visitor can get on (ride.js, RIDES), for the menu's map: ../ride_stops.json. at: where the vehicle stops; stand: a free spot beside its door, from the last run of rides.mjs over that line (cache/ride/stops_<line>*.json). A stop without a name takes the one of the nearest named stop within 80 m
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
const V = new URL('../', import.meta.url), json = (f) => JSON.parse(readFileSync(new URL(f, V))), { traffic } = await import('../run.js'), { RIDES, title } = await import('../ride.js'), run = traffic(json('traffic.json')), out = []; let old = '';
for (const [line, Q] of Object.entries(run.tracks)) {
  if (!RIDES[Q.kind]) continue; const seen = readdirSync(new URL('cache/ride/', V)).filter((f) => f.startsWith(`stops_${line}`) && f.endsWith('.json')).flatMap((f) => json('cache/ride/' + f));
  Q.stops.forEach((s, i) => { const [x, y] = Q.at(s), k = seen.find((q) => Math.abs(q.s - s) <= 1 && q.spot && !q.bad && Math.hypot(q.at[0] - x, q.at[1] - y) < 2); if (!k) old += ` ${line}:${Math.round(s)}`; out.push({ line: line.split('_')[0], to: title(line, s).replace(/^\d+ /, ''), stop: Q.names[i] || null, at: [+x.toFixed(1), +y.toFixed(1)], stand: k?.spot.slice(0, 2) ?? null }); });
}
for (const q of out.filter((q) => !q.stop)) { const far = (o) => Math.hypot(o.at[0] - q.at[0], o.at[1] - q.at[1]), n = out.filter((o) => o.stop && !o.guess && far(o) < 80).sort((a, b) => far(a) - far(b))[0]; if (n) Object.assign(q, { stop: n.stop, guess: true }); }
for (const q of out) delete q.guess;
writeFileSync(new URL('ride_stops.json', V), '[\n' + out.map((q) => JSON.stringify(q)).join(',\n') + '\n]\n');
console.log(out.length, 'stops;', Object.entries(Object.groupBy(out, (q) => q.line)).map(([l, q]) => `${l}: ${q.length}`).join(', '), '; without a name:', out.filter((q) => !q.stop).length, '; no spot known:', old || 'none');
