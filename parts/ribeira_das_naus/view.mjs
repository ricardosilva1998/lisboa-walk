// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The place in the walk, with Praça do Comércio and without Cais do Sodré, in one job: pictures into shots/, triangles and draw calls, the border, then the walks of walk.city.js (Chrome: CHROME, set by slot.py). From the project folder:
// SLOT_LIMIT=600 python3 tools/slot.py --pics node parts/ribeira_das_naus/view.mjs <nn> [name,name | all | none]      names from cams.json; the file is shots/<nn>-<name>.jpg. JOBS=pics,seams,walk: only these
// SITE=<folder>: a package instead of this folder, with our place on top (site.py). WITHOUT=1: the same walk without our place, for the longest pause (limit: 250 ms more than without)
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
let tool = '../../tools/walkpage.mjs';
if (process.env.SITE) {      // the shared helper always serves this folder: a copy of it with another one
  const src = readFileSync('tools/walkpage.mjs', 'utf8'), cut = "['tools/serve.py', port]", copy = `./cache/walkpage.run${process.pid}.mjs`; if (src.split(cut).length !== 2) throw new Error('tools/walkpage.mjs has changed');
  mkdirSync('parts/ribeira_das_naus/cache', { recursive: true }); writeFileSync(new URL(copy, import.meta.url), src.replace(cut, "['tools/serve.py', port, process.env.SITE]").replace("new URL('..', import.meta.url)", "new URL('../../..', import.meta.url)")); process.on('exit', () => rmSync(new URL(copy, import.meta.url), { force: true })); tool = copy;
}
const { walkPage } = await import(tool);
const t0 = Date.now(), P = 'parts/ribeira_das_naus', [nn = '00', names = 'all'] = process.argv.slice(2), jobs = (process.env.JOBS ?? 'pics,seams,walk').split(','), cams = JSON.parse(readFileSync(`${P}/cams.json`)), list = names === 'all' ? Object.keys(cams) : names === 'none' ? [] : names.split(',');
console.log('starts', new Date().toTimeString().slice(0, 8)); const w = await walkPage(process.env.PLACES ?? (process.env.WITHOUT ? 'comercio' : 'ribeira_das_naus,comercio'), { width: 1280, height: 800, say: t => { if (t.startsWith('walk: ')) console.log('  ' + t.slice(6)); } }), say = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(0) + ' s', ...a);
const OURS = `(() => { let n = 0, t = 0; const own = ['cds_', 'ribeira']; city.square.town.scene.traverseVisible(o => { if (!o.isMesh || !(/^(poplar|nettle|jacaranda|tipuana|washingtonia)_/.test(o.name) || [].concat(o.material).some(m => m.name?.startsWith('cds_')))) return; const k = o.isInstancedMesh ? o.count : 1; if (!k) return; n++; t += k * (o.geometry.index ?? o.geometry.attributes.position).count / 3; }); return 'ours, all round: ' + n + ' draws, ' + Math.round(t) + ' triangles'; })()`;
// ?places= only adds to app/places.json, and Cais do Sodré, which still holds our half, is on it: its places are sent far away, then the page closes them by itself. OLD=1 keeps them
const ALONE = `(async () => { for (const p of city.square.town.spots.all) if (/^cais_/.test(p.folder)) { p.outline = [[9e4, 9e4], [9e4 + 1, 9e4], [9e4, 9e4 + 1]]; p.areas = []; p.e = undefined; } for (let i = 0; i < 400 && city.square.town.spots.all.some(p => /^cais_/.test(p.folder) && p.up); i++) await new Promise(r => setTimeout(r, 100)); return 'without Cais do Sodré: ' + !city.square.town.spots.all.some(p => /^cais_/.test(p.folder) && p.up); })()`;
const pause = async when => say(`longest pause ${when}: ${Math.round(await w.run('{ const p = window.worst; window.worst = 0; p; }'))} ms`);
try {
  await w.run(`window.worst = 0; { let last = performance.now(); (function f() { const n = performance.now(); worst = Math.max(worst, n - last); last = n; requestAnimationFrame(f); })(); }`);
  if (!process.env.OLD) say(await w.run(ALONE));
  if (jobs.includes('pics')) for (const n of list) { const [pos, look, mm] = cams[n]; await w.shot(`${P}/shots/${nn}-${n}.jpg`, pos, look, mm); const s = await w.run('city.stats()'); say(n, `whole page ${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls, ${s.fps?.toFixed(0)} fps (busy machine, no measurement);`, await w.run(OURS)); }
  say(await w.run(`JSON.stringify(city.square.town.spots.all.map(p => [p.folder, !!p.full, p.tries ?? 0]))`), 'page errors', JSON.stringify(w.errors), 'PICTURES DONE'); await pause('while opening and in the pictures');
  if (jobs.includes('seams')) { await w.go([-79, -812, -5.6], [-79, -825, -7]); const r = await w.run(`import('/tools/seams.js').then(m => m.measure('ribeira_das_naus', () => {}, [-79, -815, 34], 0))`); writeFileSync(`${P}/cache/seams.json`, JSON.stringify(r)); say('border', JSON.stringify(r.neighbours), ...r.found.map(f => `\n  ${f.bad ? 'BAD ' : 'look'} ${f.kind} ${(f.value * 100).toFixed(0)} cm to ${f.next}, ${f.metres?.toFixed(1)} m, worst at ${f.x?.toFixed(1)}, ${f.y?.toFixed(1)}`), '\nBORDER DONE'); }
  if (jobs.includes('walk')) { const left = 560 - (Date.now() - t0) / 1000; say('WALKS\n' + await w.run(readFileSync(`${P}/walk.city.js`, 'utf8').replace('300000', Math.max(20, left - 60) * 1000)), '\nWALKS DONE'); await pause('on the ways, jumps between them included'); }
  say('page errors', JSON.stringify(w.errors), 'VIEW DONE');
} finally { await w.close(); }
process.exit(0);
