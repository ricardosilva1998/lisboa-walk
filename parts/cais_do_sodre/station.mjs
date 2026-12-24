// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The open station in the real walk: from the square through the middle door, entrance hall and gates to platform 3 and back out, then from the street into the river terminal; pictures and speed. Neighbours: cais_platforms, cais_ferry, comercio.
// SLOT_LIMIT=600 python3 tools/slot.py --pics node parts/cais_do_sodre/station.mjs [folder] [views]
import { mkdirSync, readFileSync } from 'node:fs';
import { walkPage } from '../../tools/walkpage.mjs';
const out = process.argv[2] ?? 'parts/cais_do_sodre/cache/station_page', cams = f => JSON.parse(readFileSync(`parts/${f}/cams.json`)); mkdirSync(out, { recursive: true });
const all = { ...Object.fromEntries(Object.entries(cams('cais_ferry')).map(([k, v]) => ['f_' + k, v])), ...Object.fromEntries(Object.entries(cams('cais_platforms')).map(([k, [p, l, m]]) => { const W = ([s, t, z]) => [-757 - .9425 * s + .334 * t, -662 + .334 * s + .9425 * t, z]; return ['p_' + k, [W(p), W(l), m]]; })), ...cams('cais_do_sodre') };
all.table = [[-722, -735, -5.1], [-752, -731, -6.4], 24]; all.bikes = [[-743, -741, -5.2], [-749, -749.2, -6.5], 24]; all.table_line = [[-738, -745, -5.1], [-733, -722, -6.9], 24];      // the ground team's cream paving, and the line where our paler one begins
all.gap = [[-694, -622, -4.5], [-672, -603, -1], 24]; all.gap_near = [[-679, -609, -4.5], [-668, -601, -1], 24]; all.strip = [[-985, -590, 4], [-991, -598, -7.3], 24]; all.st_back = [[-760, -735, 12], [-690, -685, 0], 40]; all.back_wall = [[-748, -716, -5], [-764, -700, -5.6], 24]; all.sun_quay = [[-240, -770, -2.9], [-440, -777, 2], 24]; all.sun_street = [[-460, -740, -4.2], [-640, -746, 1], 24]; all.sun_square = [[-590, -690, -4.6], [-690, -694, -2], 24];      // toward the sun: the far trees must stay dark
const views = (process.argv[3] ?? 'table,table_line,bikes,st_front,st_doors,p_vest155,p_vestfloor,p_hall47,p_shops,p_gates,p_p3,p_p3far,p_end,p_north,f_front,f_door,f_hall,station,market,twenty4,red,duke,back_wall,p_hall38,st_back,strip').split(',').filter(n => all[n] || console.log('no such view', n));
const route = JSON.parse(readFileSync('parts/cais_do_sodre/data/route.json'));      // route.py: round every wall and post
const w = await walkPage('cais_do_sodre,cais_platforms,cais_ferry,comercio', { width: 1280, height: 800, say: () => {} }); console.log('starts', new Date().toTimeString().slice(0, 5));
try {
  await w.go(...all.st_front); console.log(await w.run(`(async () => { const q = city.square.town, t = performance.now(), names = ['cais_do_sodre', 'cais_platforms', 'cais_ferry'], P = () => names.map(n => q.spots.all.find(p => p.folder === n)); while (!P().every(p => p?.full) && performance.now() - t < 60000) await new Promise(r => setTimeout(r, 200)); return 'full ' + P().map((p, i) => names[i] + ' ' + !!p?.full + (p?.tries ? ' BROKEN' : '')).join(', '); })()`));
  if (process.env.WALK !== '0') console.log(await w.run(`(async () => {
    const T = city.square.town, d = y => T.drop(y), wait = s => new Promise(r => setTimeout(r, s * 1000)), W = (s, t) => [-757 - .9425 * s + .334 * t, -662 + .334 * s + .9425 * t], F = (o, y) => [-667.5 + .901 * o - .43383 * y, -692.2 + .43383 * o + .901 * y], out = []; let stuck = 0;
    for (const [name, z, ...way] of [
      ['front door to platform 3', -6.4, ...${JSON.stringify(route)}], ['back out to the square', -6.3, ...${JSON.stringify([...route].reverse())}],
      ['platform 4', -6.3, W(-5, 0), W(-4, -9), W(20, -9)], ['street into the terminal', -6.8, [-745, -730], [-760, -742], [-760.1, -749], [-760.3, -757]], ['along the station to the terminal', -7, [-700, -740], [-738, -745], [-760.1, -747], [-760.3, -757]]]) {
      let [x, y] = way[0], at = z; at = T.under(x, y, z + 1.2)?.z ?? z; const legs = [];
      for (const [X, Y] of way.slice(1)) {
        const far = Math.hypot(X - x, Y - y); city.setCamera({ pos: [x, y, at + 1.62 - d(y)], look: [X, Y, at + 1.62 - d(Y)] }); await wait(.25);
        const run = far > 12; if (run) city.keys.add('run'); let e = await city.walk('f', far / (run ? 4 : 1.5) + .4); for (let i = 0; i < 3; i++) { const left = (X - e.x) * (X - x) / far + (Y - e.y) * (Y - y) / far; if (left < .8) break; e = await city.walk('f', left / (run ? 4 : 1.5)); }      // a hitch while something loads costs way: go on, a wall still stops it
        const off = Math.hypot(e.x - X, e.y - Y), short = (X - e.x) * (X - x) / far + (Y - e.y) * (Y - y) / far; city.keys.delete('run'); [x, y] = [e.x, e.y]; at = T.under(x, y, e.z + d(y) + .6)?.z ?? e.z + d(y); const ok = short < .8 && off < 3; stuck += !ok; legs.push(X.toFixed(0) + ',' + Y.toFixed(0) + (ok ? ' ok ' : ' MISSED BY ' + off.toFixed(1) + ' m at ' + x.toFixed(1) + ',' + y.toFixed(1) + ' ') + at.toFixed(2)); if (!ok) break;
      }
      out.push('  ' + name + ': ' + legs.join(' | '));
    }
    return 'walks:\\n' + out.join('\\n') + '\\n  missed ' + stuck;
  })()`).catch(e => 'WALKS FAILED ' + e.message));
  for (const n of views) { await w.shot(`${out}/${n}.jpg`, ...all[n]); const q = await w.run('(async () => { const b = await city.bench(60), s = city.stats(); return [b.msPerFrame, s.fps, s.triangles ?? 0, s.calls ?? s.draws ?? 0]; })()'); console.log(`  ${n}: ${q[0].toFixed(1)} ms, ${q[1].toFixed(0)} fps, ${(q[2] / 1e6).toFixed(2)} M triangles, ${q[3]} calls`); }
  console.log('page errors', JSON.stringify(w.errors)); console.log('DONE');
} finally { await w.close(); }
process.exit(0);
