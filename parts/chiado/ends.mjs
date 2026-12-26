// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/chiado/ends.mjs      writes ends.js: every front of the walk that meets, at an angle, a front of ANOTHER list (the places of app/places.json, Rua Augusta, Rua da Prata), found by position. Run it after houses.json, rua-augusta.json or rua-da-prata.json changed; `rows.check.mjs all` says when it is out of date
import { readFileSync, existsSync, writeFileSync } from 'node:fs'; import { pathToFileURL } from 'node:url';
import { ENDS } from './ends.js'; import { prepare } from './rows.js'; import { fronts } from '../../city/build.js'; import { fitting } from '../windows/show.js';
const here = p => JSON.parse(readFileSync(new URL('../../' + p, import.meta.url))), TURN = 101.4 /* app/town.js: here the two streets begin to fall */;
/** All lists as the page builds them, with the ends known so far: [{ place, list }]. kit: functions and data of another state (rows.check.mjs, KIT=). Not in it: what city/main.js takes away again (bare(), and "fronts" of a place) */
export function lists({ prepare: made = prepare, fronts: street = fronts, fitting: fit = fitting, read = here } = {}) {
  const [S, R] = ['rua-augusta', 'rua-da-prata'].map(n => read(`city/data/${n}.json`)); for (const s of [S, R]) s.houses = s.houses.map(fit); const live = read('app/places.json').filter(p => existsSync(new URL(`../${p}/data/houses.json`, import.meta.url)));
  const gone = new Set(live.flatMap(p => read(`parts/${p}/place.json`).fronts ?? [])), stays = f => !gone.has(f.id) && f.kind !== 'far' && !/\d[we]([ns][12]|end)$/.test(f.id);
  return [...[['rua-augusta', street(S, R.augusta)], ['rua-da-prata', street(R)]].map(([place, { list }]) => ({ place, list: list.filter(stays).map(f => ({ ...f, lower: S.slope * Math.min(0, (f.a[1] + f.b[1]) / 2 + TURN) })).map(f => ({ ...f, top: f.eave + f.lower })) })),
    ...live.map(place => ({ place, list: made(read(`parts/${place}/data/houses.json`).map(fit)).map(f => ({ ...f, top: f.base + f.eave })) }))];
}
/** meets [at a, at b]: there an outer corner with a front of another list, no side wall: it would close the windows round the corner. Up to 2.5 m difference in height the lower roof hides the gap; higher houses keep theirs. shops: what stands within 9 m of the end, for the rooms round the corner. run: its length with the longest front that goes on from it, which closes the house round the corner */
export function ends(all) {
  const L = f => Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), near = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < .3, out = [], r = v => +v.toFixed(2);
  for (const { place, list } of all) for (const f of list) { const touch = [false, false], meets = [false, false], l = L(f);
    for (const q of all) if (q.place !== place) for (const g of q.list) for (const i of [0, 1]) { const [p, o] = i ? [f.b, g.a] : [f.a, g.b]; if (Math.hypot(p[0] - o[0], p[1] - o[1]) > .3) continue;
      const turn = ((f.b[0] - f.a[0]) * (g.b[1] - g.a[1]) - (f.b[1] - f.a[1]) * (g.b[0] - g.a[0])) / l / L(g) * (i ? 1 : -1); if (Math.abs(turn) > .3) touch[i] = true; if (turn > .3 && Math.abs(f.top - g.top) < 2.5) meets[i] = true; }
    if (touch.some(Boolean)) out.push({ id: f.id, a: f.a.map(r), b: f.b.map(r), run: r(l + Math.max(0, ...list.filter(h => h !== f && (touch[0] ? near(h.a, f.b) : near(h.b, f.a))).map(L))), meets, shops: f.shops.filter(s => touch[0] && s[0] < 9 || touch[1] && l - s[0] < 9).map(s => [r(s[0]), r(s[1]), s[2], s[3]]) }); }
  return out;
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) { let was = '', now = ''; for (let i = 0; i < 6; i++) { was = now; const e = ends(lists()); now = JSON.stringify(e); if (now === was) break; ENDS.splice(0, 1e9, ...e); } if (now !== was) throw new Error('the lists do not settle');      // a room that became a show window can stand in the next room
  writeFileSync(new URL('ends.js', import.meta.url), `// written by ends.mjs, not by hand\nexport const ENDS = [\n${ENDS.map(e => JSON.stringify(e)).join(',\n')}\n];\n`); console.log(ENDS.length, 'fronts meet another list,', ENDS.filter(e => e.meets.some(Boolean)).length, 'at a corner'); }
