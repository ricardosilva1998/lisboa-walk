// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The station's open doors from the square, with the files as they go online: first while parts/cais_platforms is still held back (our dark room must close the view), then with the hall. Then what the hall costs from the square, shown or not, in turns.
// python3 tools/slot.py --pics node parts/cais_do_sodre/front.mjs   (CHROME: set by slot.py)
import { mkdirSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { walkPage } from '../../tools/walkpage.mjs';
export async function front(out = 'parts/cais_do_sodre/cache/front') {
  mkdirSync(out, { recursive: true }); const w = await walkPage('cais_do_sodre,cais_platforms,cais_ferry,comercio', { width: +(process.env.W ?? 1920), height: +(process.env.H ?? 1080) }), D = [-667.5, -692.2], at = (m, side = 0) => [[D[0] + .901 * m - .434 * side, D[1] + .434 * m + .901 * side, -5.05], [D[0], D[1], -4.3], 24];
  try {
    await w.run(`(() => { const real = window.fetch, PUBLIC = /(cais_do_sodre\\/part|cais_platforms\\/halls|cais_ferry\\/part)\\.glb/; window.swapped = []; window.gate = new Promise(r => { window.openGate = r; }); window.fetch = async (q, o) => { let u = q.url ?? String(q); if (/cais_platforms\\/(?!place|room)/.test(u)) await window.gate; if (PUBLIC.test(u)) { u = u.replace('.glb', '_public.glb'); window.swapped.push(u.split('/parts/')[1]); return real(u); } return real(q, o); }; })()`);
    const say = async n => console.log('  front', n, await w.run(`JSON.stringify({ places: city.square.town.spots.all.filter(p => /cais/.test(p.folder)).map(p => [p.folder, !!p.up, !!p.full]), rooms: city.square.town.scene.children.filter(o => o.name === 'cais_platforms room').map(o => o.visible), ms: +(await city.bench(60)).msPerFrame.toFixed(1), calls: city.stats().calls })`.replace(/^/, '(async () => ').replace(/$/, ')()')));
    await w.shot(`${out}/before_hall.jpg`, ...at(15)); await say('before the hall');
    await w.shot(`${out}/before_hall_side.jpg`, ...at(18, 13)); await w.shot(`${out}/before_hall_60m.jpg`, ...at(60, 6)); await w.go(...at(15));
    // after every picture the page draws: how many dark rooms and halls stand there. Never none, never two
    await w.run(`(() => { const S = city.square.town.scene, hall = o => { let y = false; o.traverse(q => { y ||= [].concat(q.material ?? []).some(m => m.name === 'cds_pv_marble'); }); return y; }; let last = '', known = new Map(); window.seen = []; window.halls = () => S.children.filter(o => { if (!known.has(o)) known.set(o, hall(o)); return known.get(o); }); const c = new MessageChannel(); c.port1.onmessage = () => { const now = 'rooms ' + S.children.filter(o => o.name === 'cais_platforms room' && o.visible).length + ' halls ' + window.halls().filter(o => o.visible).length; if (now !== last) window.seen.push([last = now, Math.round(performance.now())]); }; const f = () => { c.port2.postMessage(0); requestAnimationFrame(f); }; f(); })()`);
    const move = w.run('window.openGate()'); for (let i = 0; i < 8; i++) { await w.shot(`${out}/change${i}.jpg`); await new Promise(r => setTimeout(r, 400)); } await move; await w.shot(`${out}/15m.jpg`, ...at(15)); await say('15 m'); await w.shot(`${out}/60m.jpg`, ...at(60, 6)); await say('60 m');
    console.log('  states while the hall came', JSON.stringify(await w.run('window.seen')));
    for (const [m, side] of [[45, 0], [60, 6], [80, 0], [100, 0], [125, 0]]) { await w.go(...at(m, side)); console.log('  cost at', m, 'm', JSON.stringify(await w.run(`(async () => { const h = window.halls(), A = [], B = []; let ca, cb, was = h.map(o => o.visible); for (let i = 0; i < 8; i++) for (const on of i % 2 ? [true, false] : [false, true]) { h.forEach(o => { o.visible = on; }); await city.bench(10); const r = await city.bench(60); (on ? A : B).push(r.msPerFrame); if (on) ca = r.calls; else cb = r.calls; } h.forEach((o, i) => { o.visible = was[i]; }); const mid = l => +l.sort((a, b) => a - b)[l.length >> 1].toFixed(2); return { halls: h.length, shown: was, with: mid(A), without: mid(B), calls: [ca, cb] }; })()`))); }
    await w.go([-590, -655, -4.6], [-667, -692, -2], 24); console.log('  middle of the square', JSON.stringify(await w.run('city.bench(90)'))); await w.shot(`${out}/square.jpg`);
    console.log('  front public files', await w.run('window.swapped.join()'), 'page errors', JSON.stringify(w.errors));
  } finally { await w.close(); }
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) { await front(); process.exit(0); }
