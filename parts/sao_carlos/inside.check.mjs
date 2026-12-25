// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// WALK=<site folder> node tools/waysout.mjs <place>      every way out of a place, walked both ways on its middle line and 0.5 m to each side, with the page's own step and all neighbours loaded; no browser, about a minute.
// Stricter than the page walk (tools/zonecheck.mjs), which goes round obstacles by up to 1.5 m and so missed the shut steps of Calçada da Bica Pequena (23 December 2026).
// The ways: every street that crosses the outline in the place's place.json, and parts/<place>/waysout.json if it exists: [{"name": "door of the station", "path": [[x, y], ...]}] for doors, steps, terraces and corners the map does not know. They start on the highest floor there, or on the one nearest to z with [x, y, z] as first (and last) point.
// Exit code 1, with the coordinates: BAD = shut on the middle line, or a place beside the way did not load, so nothing is proved. "side" = shut only beside the middle line (a pole, a wall), or on the viaduct above a free street: look, but no fault. Where two floors lie above each other, a street is walked on the lowest.
// Without WALK: this folder as it is. PLACES=a,b also opens places that are not in app/places.json yet; <place> itself is opened if the site has it, otherwise only the streets are walked, through the simple city.
import { spawnSync } from 'node:child_process'; import { existsSync, mkdirSync, readFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { crossings } from 'tools/zonecheck-rules.js';
// Three at once on this Mac: 23 December 20 sessions started it together and the memory alarm went off. The system holds the slot (lockf) and frees it when the holder ends, however it ends. shortcut: only for this tool, move into slot.py when other Node checks crowd too.
if (!process.env.WAYSOUT_SLOT) {
  mkdirSync('/tmp/waysout-slots', { recursive: true });
  for (let told = false; ; told = true) {
    for (const n of [1, 2, 3]) { const r = spawnSync('/usr/bin/lockf', ['-kst', '0', '/tmp/waysout-slots/lock' + n, process.execPath, ...process.execArgv, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, WAYSOUT_SLOT: n } }); if (r.error) throw r.error; if (r.status !== 75) process.exit(r.status ?? 1); } // 75: somebody else has it
    if (!told) console.error('waysout: three are running, waiting for a place'); await new Promise(r => setTimeout(r, 1000 + Math.random() * 1000));
  }
}
const place = process.argv[2], ROOT = '', site = resolve(process.env.WALK ?? ROOT) + '/', read = f => JSON.parse(readFileSync(f)), own = `parts/${place}/place.json`, there = existsSync(site + own);
if (!place || !there && !existsSync(ROOT + own)) { console.error('WALK=<site folder> node tools/waysout.mjs <place>: no such place'); process.exit(2); }
process.env.WALK = site; globalThis.walk = { covered: true }; globalThis.location = { search: '?places=' + [...process.env.PLACES?.split(',') ?? [], ...there ? [place] : []].join() };
const { T } = await import('drive/route.mjs'), { away } = await import('/app/places.js'), { Vector3 } = await import('three'), extra = `parts/sky/cache/w/r34w8t/.public/site/parts/sao_carlos/waysout.json`, no = () => false;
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

// Can a visitor get into the closed house at (-365,-325)? Seeds: every floor on a 0.25 m grid up to 12 m round it; from each, 16 directions, steps of 0.1 m as the walk makes them. Whoever comes in goes on from there.
const H = [[-351.7,-322.3],[-359.2,-320.2],[-358.7,-318.3],[-369,-315.4],[-369.6,-317.5],[-377.6,-315.2],[-386.6,-336],[-387.1,-339.4],[-358.6,-347.5]];
const seg = (x, y) => Math.min(...H.map((a, i) => { const b = H[(i + 1) % H.length], dx = b[0]-a[0], dy = b[1]-a[1], t = Math.max(0, Math.min(1, ((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy))); return Math.hypot(x-a[0]-t*dx, y-a[1]-t*dy); }));
const within = (x, y) => { let c = false; for (let i = 0, j = H.length-1; i < H.length; j = i++) { const [a, b] = H[i], [u, v] = H[j]; if ((b > y) !== (v > y) && x < (u-a)*(y-b)/(v-b)+a) c = !c; } return c; };
const eye = new Vector3(-368, 30, 331), t0 = performance.now(); let gone = 1; for (let i = 0; i < 3 || (gone || T.spots.busy) && performance.now()-t0 < 30000; i++) { gone = T.far.follow(eye, eye); T.spots.follow(eye, .1, t0+i*300, null); await new Promise(r => setTimeout(r, 10)); }
console.log('loaded round it:', T.spots.all.filter(p => p.up && away(p.outline, -368, -331) < 40).map(p => p.folder).join(), 'tiles missing', gone);

let n = 0, floor = 0, setdown = 0, out = 0; const kinds = {}, ex = [];
for (let x = -387; x <= -351; x++) for (let y = -347; y <= -315; y++) { if (!within(x, y) || seg(x, y) < .6) continue; n++; const s = T.under(x, y); if (!s) continue; floor++; kinds[`${s.kind} ${Math.round(s.z)}`] = (kinds[`${s.kind} ${Math.round(s.z)}`] ?? 0) + 1;
  const ok = T.detailed?.(x, y) ? 'detailed' : !['pool','block','rail','ballast','tram_up','stone'].includes(s.kind) && !T.shut(x, y, s.z) && !T.house(x, y); if (!ok) continue; setdown++; ex.length < 3 && ex.push([x, y, +s.z.toFixed(1), ok]);
  let free = false; for (let a = 0; a < 16 && !free; a++) { let p = x, q = y, z = s.z; for (let k = 0; k < 500; k++) { const r = T.step(p, q, Math.cos(a*Math.PI/8)*.1, Math.sin(a*Math.PI/8)*.1, z, no); if (!r) break; [p, q, z] = r; if (!within(p, q) && seg(p, q) > .5) { free = true; break; } } } if (free) out++; }
let street = 0, may = 0; for (let x = -395; x <= -343; x++) for (let y = -355; y <= -307; y++) { if (within(x, y) || seg(x, y) < 1.5) continue; const s = T.under(x, y); if (!s) continue; street++; if (T.detailed?.(x, y) || !T.shut(x, y, s.z) && !T.house(x, y)) may++; } console.log('control outside', street, 'floors,', may, 'where the map may set you down');
// For a house that is shut: setdown must be 0 (the map puts nobody inside), or out = setdown (all get out again). WALK=<site> node parts/sao_carlos/inside.check.mjs sao_carlos
console.log('SPOTS', JSON.stringify({ n, floor, setdown, out, kinds, ex })); process.exit(0);
