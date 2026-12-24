// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node menu/laid.mjs     writes the yellow "Detailed" outlines into places.json, from the data of what the release really holds. check.mjs fails when they no longer agree: run this again then.
// New places of the shared scene (app/places.json): the outline their team gives in parts/<part>/place.json. Rossio: its four rows of house fronts (layout.json). Streets: those publish/build.py packs, between their house fronts (city/data/<street>.json).
import { readFileSync, writeFileSync } from 'node:fs'; import assert from 'node:assert'; import { fileURLToPath } from 'node:url';
const root = new URL('..', import.meta.url), read = f => readFileSync(new URL(f, root), 'utf8'), json = f => JSON.parse(read(f)), round = o => o.map(p => p.map(v => Math.round(v * 10) / 10));
// A piece without a card (cross streets, platforms): its outline goes to the nearest card that has one, as `also`; the map only draws it.
export function outlines(places) {
  const now = laid(), rest = Object.entries(now).filter(([name]) => !places.some(p => p.name === name)), out = Object.fromEntries(places.map(p => [p.name, now[p.name] ? { laid: now[p.name] } : {}])), cards = places.filter(p => now[p.name]), mid = o => [0, 1].map(i => o.reduce((s, q) => s + q[i], 0) / o.length);
  for (const [, o] of rest) { const [x, y] = mid(o), far = p => Math.hypot(p.at[0] - x, p.at[1] - y); (out[cards.reduce((a, b) => far(b) < far(a) ? b : a).name].also ??= []).push(o); }
  return out;
}
export function laid() {
  const L = json('layout.json'), parts = json('app/walk.json').join(' '), out = {}; for (const side of ['north', 'buildings']) assert(parts.includes(side), `Rossio without its ${side}: the outline has to become smaller`);
  const west = L.west_facade.x, north = L.north_facade.y, [N, S] = ['N', 'S'].map(id => L.east_facade.units.find(u => u.id === id).wall), south = L.south_facade.units.find(u => u.id === 'S1').wall_y; out.Rossio = round([[west, north], [N[0][0], north], N[0], S[1], [S[1][0], south], [west, south]]);
  for (const [, file] of read('publish/build.py').matchAll(/'(city\/data\/rua-[\w-]+\.json)'/g)) { const { name, axis: [[x0, y0], [x1, y1]], half, houses } = json(file), ys = houses.flatMap(h => h.y), x = y => x0 + (x1 - x0) * (y - y0) / (y1 - y0), a = Math.max(...ys), b = Math.min(...ys); out[name] = round([[x(a) - half, a], [x(a) + half, a], [x(b) + half, b], [x(b) - half, b]]); }
  const now = json('app/places.json').filter(p => p !== 'vehicles');      // the trams go through every place and are none
  for (const part of now) { const { name, outline } = json(`parts/${part}/place.json`); out[name in out ? `${name}: ${part}` : name] = round(outline); }      // two parts of one street (aurea, aurea_south) carry the same name
  return out;
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const places = json('menu/places.json'), now = outlines(places); for (const p of places) { delete p.laid; delete p.also; Object.assign(p, now[p.name]); } writeFileSync(new URL('menu/places.json', root), `[\n${places.map(p => JSON.stringify(p)).join(',\n')}\n]\n`); console.log(Object.entries(now).filter(([, o]) => o.laid).map(([name, o]) => name + (o.also ? ` (+${o.also.length})` : '')).join(', '));
}
