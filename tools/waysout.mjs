// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// WALK=<site folder> node tools/waysout.mjs <place>      every way out of a place, walked both ways on its middle line and 0.5 m to each side, with the page's own step and all neighbours loaded; no browser, about a minute.
// Stricter than the page walk (tools/zonecheck.mjs), which goes round obstacles by up to 1.5 m and so missed the shut steps of Calçada da Bica Pequena (23 December 2026).
// The ways: every street that crosses the outline in the place's place.json, and parts/<place>/waysout.json if it exists: [{"name": "door of the station", "path": [[x, y], ...]}] for doors, steps, terraces and corners the map does not know. They start on the highest floor there, or on the one nearest to z with [x, y, z] as first (and last) point.
// Exit code 1, with the coordinates: BAD = shut on the middle line, or a place beside the way did not load, so nothing is proved. "side" = shut only beside the middle line (a pole, a wall), or on the viaduct above a free street: look, but no fault. Where two floors lie above each other, a street is walked on the lowest.
// Without WALK: this folder as it is. PLACES=a,b also opens places that are not in app/places.json yet; <place> itself is opened if the site has it, otherwise only the streets are walked, through the simple city.
import { spawnSync } from 'node:child_process'; import { existsSync, mkdirSync, readFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { crossings } from './zonecheck-rules.js';
// Three at once on this Mac: 23 December 20 sessions started it together and the memory alarm went off. The system holds the slot (lockf) and frees it when the holder ends, however it ends. shortcut: only for this tool, move into slot.py when other Node checks crowd too.
if (!process.env.WAYSOUT_SLOT) {
  mkdirSync('/tmp/waysout-slots', { recursive: true });
  for (let told = false; ; told = true) {
    for (const n of [1, 2, 3]) { const r = spawnSync('/usr/bin/lockf', ['-kst', '0', '/tmp/waysout-slots/lock' + n, process.execPath, ...process.execArgv, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, WAYSOUT_SLOT: n } }); if (r.error) throw r.error; if (r.status !== 75) process.exit(r.status ?? 1); } // 75: somebody else has it
    if (!told) console.error('waysout: three are running, waiting for a place'); await new Promise(r => setTimeout(r, 1000 + Math.random() * 1000));
  }
}
const place = process.argv[2], ROOT = new URL('..', import.meta.url).pathname, site = resolve(process.env.WALK ?? ROOT) + '/', read = f => JSON.parse(readFileSync(f)), own = `parts/${place}/place.json`, there = existsSync(site + own);
if (!place || !there && !existsSync(ROOT + own)) { console.error('WALK=<site folder> node tools/waysout.mjs <place>: no such place'); process.exit(2); }
process.env.WALK = site; globalThis.walk = { covered: true }; globalThis.location = { search: '?places=' + [...process.env.PLACES?.split(',') ?? [], ...there ? [place] : []].join() };
const { T } = await import('../drive/route.mjs'), { away } = await import('/app/places.js'), { Vector3 } = await import('three'), extra = `${ROOT}parts/${place}/waysout.json`, no = () => false;
const own_ = existsSync(extra) ? read(extra) : []; // { path: [[x, y], …], name } = one more way; { closed: [x, y], why } = shut in real life too, x y as this tool prints them; { path, name, instead: [x, y] } = walked in place of the map's way there, which would start on the wrong floor
const swaps = own_.filter(e => e.path && e.instead).map(e => ({ e, of: [] }));
const ways = [...crossings(read(ROOT + 'far/cache/ways.json'), read((there ? site : ROOT) + own).outline).filter(w => { const s = swaps.find(({ e }) => Math.hypot(e.instead[0] - w.at[0], e.instead[1] - w.at[1]) < 2); s?.of.push(`${w.name || w.kind} ${w.at.map(v => v.toFixed(1))}`); return !s; }), ...own_.filter(w => w.path).map(w => ({ ...w, listed: true, of: swaps.find(s => s.e === w)?.of, at: w.path[w.path.length >> 1] }))].filter(w => { const c = own_.find(c => c.closed && Math.hypot(c.closed[0] - w.at[0], c.closed[1] - w.at[1]) < 2); if (c) console.log('closed', w.name || w.kind || '', w.at.map(v => v.toFixed(1)).join(), c.why); return !c; });
console.log(`${place}: ${ways.length} ways, ${site}${there ? '' : ' (the place is not in it: simple city)'}`);
// every floor at a point, the highest first; closer than 2 m under another nobody stands, as in far/main.js
const floors = (x, y) => { const all = []; for (let s = T.under(x, y); s; s = T.under(x, y, s.z - 2)) all.push(s.z); return all; };
function go(path, z) { // z: the floor it starts from
  let [x, y] = path[0];
  for (const [u, v] of path.slice(1)) for (let i = 0, still = 0; ; i++) {
    const d = Math.hypot(u - x, v - y); if (d < .3) break;
    const s = Math.min(.1, d), was = [x, y], to = T.step(x, y, (u - x) / d * s, (v - y) / d * s, z, no); if (to) [x, y, z] = to;
    still = Math.hypot(x - was[0], y - was[1]) < s / 10 ? still + 1 : 0; if (still > 40 || i > 900) return 'stuck at ' + [x, y].map(v => v.toFixed(2));
  }
}
let bad = 0, side = 0;
for (const { name, kind, listed, of, at: [x, y], path } of ways) {
  const near = T.spots.all.filter(p => away(p.outline, x, y) < 15), eye = new Vector3(x, 5, -y), t0 = performance.now();
  let gone = 1; // tiles of the simple city still on their way
  for (let i = 0; i < 3 || (gone || T.spots.busy || near.some(p => !p.up && p.tries < 2)) && performance.now() - t0 < 15000; i++) { gone = T.far.follow(eye, eye); T.spots.follow(eye, .1, t0 + i * 300, null); await new Promise(r => setTimeout(r, 10)); }
  const lost = [...near.filter(p => !p.up).map(p => p.folder), ...gone ? [gone + ' tiles of the simple city'] : []], a = path[0], b = path.at(-1), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n = [(a[1] - b[1]) / l, (b[0] - a[0]) / l], shut = { middle: [], side: [], note: of ? ['instead of ' + (of.join(' and ') || 'NOTHING: no way of the map within 2 m of its "instead"')] : [] };
  for (const k of [0, .5, -.5]) for (const back of [false, true]) { 
    const p = path.map(q => [q[0] + n[0] * k, q[1] + n[1] * k, q[2]]); if (back) p.reverse();
    const all = floors(p[0][0], p[0][1]), from = !listed ? all.at(-1) : p[0][2] === undefined ? all[0] : all.toSorted((a, b) => Math.abs(a - p[0][2]) - Math.abs(b - p[0][2]))[0]; // a street is the lowest floor (above it a viaduct), a listed way the one its entry means
    const tell = (z, to) => { const why = z === undefined ? 'no floor at the start ' + [p[0][0], p[0][1]].map(v => v.toFixed(2)) : go(p, z); if (why) shut[to].push(`${k ? (k > 0 ? 'left ' : 'right ') : 'MIDDLE '}${back ? 'out' : 'in'} ${all.length > 1 ? `from ${z.toFixed(1)} m ` : ''}${why}`); };
    tell(from, k ? 'side' : 'middle'); if (!listed) for (const z of all.slice(0, -1)) tell(z, 'side');
    if (listed && !k && all.length > 1 && p[0][2] === undefined) shut.note.push(`starts ${back ? 'out' : 'in'} on ${from.toFixed(1)} m, there is also a floor at ${all.slice(1).map(z => z.toFixed(1))} m`);
  }
  const wrong = lost.length || shut.middle.length; if (wrong) bad++; else if (shut.side.length) side++;
  console.log(wrong ? 'BAD ' : shut.side.length ? 'side' : 'ok  ', (name || kind || '').padEnd(34), [x, y].map(v => v.toFixed(1)).join(), 'with', near.filter(p => p.up).map(p => p.folder).join() || 'the simple city', [...lost.length ? ['NOT LOADED ' + lost] : [], ...shut.middle, ...shut.side, ...shut.note].join(' | '));
}
console.log(ways.length ? `${place}: ${ways.length} ways, ${bad} bad, ${side} shut only to the side` : 'no way out found: nothing proved'); process.exit(bad || !ways.length ? 1 : 0);
