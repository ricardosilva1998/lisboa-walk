// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The station's doors in a finished package, with our two near.js on top of it (Assembly, 23 December 21:48): platforms held back, then near and far, page errors after every picture.
// SITE=<package>/.public/site SLOT_LIMIT=200 python3 tools/slot.py --pics node parts/cais_do_sodre/final.mjs   (CHROME: set by slot.py)
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
const t0 = Date.now(), out = 'parts/cais_do_sodre/cache/final', src = readFileSync('tools/walkpage.mjs', 'utf8'), cut = "'tools/serve.py', port", copy = new URL(`./cache/walkpage.run${process.pid}.mjs`, import.meta.url);
if (src.split(cut).length !== 2) throw new Error('tools/walkpage.mjs has changed'); process.env.OVER ??= 'parts/cais_do_sodre/near.js,parts/cais_platforms/near.js';
writeFileSync(copy, src.replace(cut, "'parts/cais_do_sodre/cache/overlay.py', port").replace("new URL('..', import.meta.url)", "new URL('../../..', import.meta.url)")); process.on('exit', () => rmSync(copy, { force: true })); mkdirSync(out, { recursive: true });
const { walkPage } = await import(copy), D = [-667.5, -692.2], at = (m, side = 0) => [[D[0] + .901 * m - .434 * side, D[1] + .434 * m + .901 * side, -5.05], [D[0], D[1], -4.3], 24], say = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(0) + ' s', ...a);
const w = await walkPage('cais_do_sodre', { width: 1280, height: 800 }); say('page open', new Date().toTimeString().slice(0, 8), process.env.SITE);
try {
  say('files', await w.run(`Promise.all(['cais_do_sodre', 'cais_platforms'].map(async n => n + ' ' + [...new Uint8Array(await crypto.subtle.digest('SHA-1', await (await fetch('/parts/' + n + '/near.js')).arrayBuffer()))].map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 8))).then(l => l.join(', '))`));
  await w.run(`(() => { const real = window.fetch; window.gate = new Promise(r => { window.openGate = r; }); window.fetch = async (q, o) => { if (/cais_platforms\\/(?!place|room)/.test(q.url ?? String(q))) await window.gate; return real(q, o); }; })()`);
  const shot = async (name, ...cam) => { await w.shot(`${out}/${name}.jpg`, ...cam); say(name, await w.run(`JSON.stringify(city.square.town.spots.all.filter(p => /cais/.test(p.folder)).map(p => [p.folder, p.up ? p.full ? 'full' : p.real ? 'rests' : 'light' : 'closed']))`), 'errors', JSON.stringify(w.errors)); };
  await shot('held_15m', ...at(15)); await w.run('window.openGate()'); await shot('near_15m', ...at(15)); await shot('near_35m', ...at(35)); await shot('far_45m', ...at(45)); await shot('far_60m', ...at(60, 6)); await shot('far_100m', ...at(100)); await shot('near_again', ...at(15)); say('DONE');
} finally { await w.close(); }
process.exit(0);
