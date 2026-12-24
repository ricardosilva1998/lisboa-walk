// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua Nova do Almada in the real walk: parts/maat/walkview.mjs (its usage) with our ways and neighbours. Cameras: cams_street.json, true heights.
// (CHROME is read there, so tools/slot.py may send this to the MacBook.) Three jobs, in this order, <site> = the trial package's folder that has app/ and parts/:
// for m in bare walk pics; do MODE=$m SLOT_LIMIT=360 python3 tools/slot.py --pics node parts/nova_do_almada/walkview.mjs --root <site>; done
//   cold / coldbare: the one long walk that counts (turn6.sh), with and without the street
//   bare: the ways without our place (only its longest pause counts), walk: with it, and the verdict, pics: six pictures -> shots/
// DRY=1 node ... --root <site>: no browser, only says whether it still fits maat's script and the package
import { existsSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const mode = process.env.MODE ?? 'walk', r = process.argv.indexOf('--root'), root = resolve(new URL('../..', import.meta.url).pathname, r < 0 ? '.' : process.argv[r + 1]), bare = mode.endsWith('bare'), cold = mode.startsWith('cold');
// cold walk, running: from Rua do Comércio (over 300 m off, so the street loads on the way) past the Praça do Município and up the whole street
const APPROACH = [[215, -662], [195, -656], [175, -650], [150, -646], [100, -644], [99, -590], [90, -585], [26, -585], [-60, -585.5], [-112, -585.5], [-151, -582], [-150, -541], [-128, -539], [-119.5, -531], [-119, -506], [-119.2, -498], [-117.5, -462], [-117.4, -418], [-120.9, -367], [-121.6, -347], [-120.7, -322]];
const listed = JSON.parse(readFileSync(`${root}/app/places.json`)), there = (n) => existsSync(`${root}/parts/${n}/place.json`);
if (!bare && !there('nova_do_almada')) throw new Error('no parts/nova_do_almada in ' + root);
const wanted = ['chiado', 'crucifixo', 'conceicao_west', 'municipio', 'sao_carlos', ...(bare ? [] : ['nova_do_almada'])];
console.log('neighbours not in the package:', wanted.filter((n) => !there(n)).join() || 'none');
const places = wanted.filter((n) => there(n) && !listed.includes(n)).join();      // ?places= only adds: a listed one would stand twice

const way = (x, y, u, v) => { const l = Math.hypot(u - x, v - y); return [x, y, u, v, l / 4 + .2, l - 2]; };      // at running pace, 4 m/s
// the carriageway's middle (floor.py MID) at these y, the pavements beside it
const Y = [-540, -498, -462, -418, -367, -347, -322], X = [-120.2, -119.2, -117.5, -117.4, -120.9, -121.6, -120.7];
const lane = (name, dx, back) => { const p = Y.map((y, i) => [+(X[i] + dx(y)).toFixed(1), y]); if (back) p.reverse(); return p.slice(1).map((b, i) => [`${name} ${p[i][1]} to ${b[1]}`, way(...p[i], ...b)]); };
const routes = Object.fromEntries([
  ...lane('carriageway', () => 0), ...lane('west pavement', (y) => y <= -498 ? -5 : -4.2, true), ...lane('east pavement', (y) => y <= -498 ? 5.2 : y === -347 ? 3.8 : 4.3),
  ...Object.entries({
    'out west to Sao Juliao': [-120.2, -540.4, -135, -540.4], 'in from the west': [-135, -540.4, -120.2, -540.4], 'out east to Sao Juliao': [-120.2, -540.6, -107, -540.8], 'in from the east': [-107, -540.8, -120.2, -540.6], 'out to Chiado': [-120.5, -328, -120.6, -310], 'in from Chiado': [-120.6, -310, -120.5, -328],
    'Calcada Nova stairs, west': [-122, -366.7, -134, -366.4], 'Calcada Nova stairs, back': [-129, -366.5, -118, -366.8], 'into Sao Nicolau': [-117, -418, -102, -418.2], 'out of Sao Nicolau': [-104, -418.2, -119, -418],
    'steps to Crucifixo': [-120, -347, -106, -346.9], 'steps from Crucifixo': [-106, -346.9, -120, -347], 'into Conceicao': [-118, -499.2, -100, -499.4], 'out of Conceicao': [-101, -499.4, -119, -499],
  }).map(([n, p]) => [n, way(...p)])]);

if (process.env.ONLY) for (const n of Object.keys(routes)) if (!process.env.ONLY.split(',').includes(n)) delete routes[n];      // a short run of the named ways only
const bareFile = new URL('cache/pause-bare.txt', import.meta.url), without = existsSync(bareFile) ? +readFileSync(bareFile, 'utf8') : NaN;
const end = mode === 'bare' ? `writeFileSync(new URL('cache/pause-bare.txt', import.meta.url), String(longest)); console.log('without the place: ways walked', good, 'of', good + bad, ', longest pause', longest, 'ms');`
  : `console.log('ways ok', good, 'of', good + bad, '| longest pause', longest, 'ms with the place, ${without} ms without | limit +250 ms:', longest <= ${without} + 250 ? 'ok' : 'NOT MET', '| page errors', errors.length); if (bad) errors.push(bad + ' routes blocked');`;
const swaps = [
  ['const PLACES = {', `const born = Date.now(); let good = 0, longest = 0;\nconst PLACES = {\n  nova_do_almada: ${JSON.stringify({ turn: 0, at: [0, 0], approach: APPROACH, arrive: [[-117.4, -440, 1.6], [-119, -400, 5]], routes })},`],
  ["default: 'maat'", "default: 'nova_do_almada'"], ["json('views.json')", "json('cams_street.json')"], ["?places=${o.bare ? '' : o.place}", `?places=${places}`], ["bare: { type: 'boolean' }", `bare: { type: 'boolean', default: ${bare} }`],      // --bare also takes us out of the package's list
  ["p.folder === '${o.place}')?.full", `p.folder === '${bare ? 'crucifixo' : 'nova_do_almada'}')?.full`],
  ["out: { type: 'string' }", `out: { type: 'string', default: '${cold ? '' : 'parts/nova_do_almada/shots'}' }`], ["walk: { type: 'boolean' }", `walk: { type: 'boolean', default: ${mode !== 'pics'} }`], ["pause: { type: 'boolean' }", `pause: { type: 'boolean', default: ${cold} }`],
  ['of list) {', "of list) {\n      if (Date.now() - born > 320000) { console.log('NOT WALKED', name); bad++; continue; }"],      // before slot.py's 360 s ends it without a word
  ['?.z ?? null`);', '?.z ?? city.square.town.under(${x}, ${y}, 90)?.z ?? null`);'],      // without the place: the simple city's ground
  ['b = await run(`(async () => { await city.walk', "b = await run(`(async () => { city.keys.add('run'); await city.walk"],
  ['if (!(d >= far && d <= most)) bad++;', 'if (d >= far) good++; else bad++; longest = Math.max(longest, g[1]);'],
  ['if (bad) throw new Error(`${bad} routes blocked`);', end], ['await see(pos, look, mm); await sleep(9000);', 'await see(pos, look, mm); await sleep(6000);'],
];
let s = readFileSync(new URL('../maat/walkview.mjs', import.meta.url), 'utf8');
for (const [a, b] of swaps) { if (s.split(a).length !== 2) throw new Error('maat/walkview.mjs has changed: ' + a); s = s.replace(a, () => b); }
if (process.env.DRY) { console.log('fits:', mode, Object.keys(routes).length, 'ways, places', places); process.exit(0); }
const run = new URL(`./walkview.run${process.pid}.mjs`, import.meta.url); process.on('exit', () => rmSync(run, { force: true })); writeFileSync(run, s); await import(run.href);
