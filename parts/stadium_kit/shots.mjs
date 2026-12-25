// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures of the stadiums in the real page (CHROME: tools/walkpage.mjs).   SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/stadium_kit/shots.mjs luz,alvalade [view,view]      -> parts/<place>/cache/page/<view>.jpg, one line with triangles and draws
import { mkdirSync, readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs'; import { U, VIEW } from './views.mjs';
const both = process.argv[2].split(','), only = process.argv[3]?.split(','), ROOT = new URL('../', import.meta.url).pathname;
const w = await walkPage(both.join(','), { width: 1280, height: 720 });
try {
  for (const p of both) {
    const S = JSON.parse(readFileSync(`${ROOT}${p}/data/seats.json`)), [a, b] = U[p], W = ([x, y, z]) => [S.mid[0] + x * b + y * a, S.mid[1] - x * a + y * b, S.mid[2] + z]; mkdirSync(`${ROOT}${p}/cache/page`, { recursive: true }); let first = true;
    for (const [n, v] of Object.entries(VIEW)) {
      if (only && !only.includes(n)) continue; if (!Array.isArray(v) && !v[p]) continue; const [e, t, mm] = v[p] ?? v;
      const floor = `city.square.town.spots.ground(${W(e)[0]}, ${W(e)[1]}, ${W(e)[2]} + .6)?.z`;
      if (first) { await w.go(W([0, 0, 1.6]), W([0, 50, 10]), 24); for (let i = 0; i < 120 && !(await w.run(`city.square.town.spots.all.some(q => q.folder === '${p}' && q.full)`)); i++) await new Promise(r => setTimeout(r, 400)); first = false; await w.run(`city.renderer ?? 0, (() => { const s = city.square.town.scene; s.traverse(o => { if (/land beyond the map/.test(o.name) && !o.userData.low) { o.userData.low = true; o.position.y -= 9; } }); })()`);          /* the coarse country runs through the bowl until the stadium has its own small city */ console.log(p, 'loaded', await w.run(`JSON.stringify(city.square.town.spots.all.filter(q => q.up || q.full).map(q => q.folder + (q.full ? '*' : '')))`)); }
      const z = await w.run(/out|near|gate|hill|front|foot|south|west|court|block|shops|north|halls/.test(n) ? floor.replace('+ .6', '+ 6') : floor), pos = W(e); if (n !== 'air' && z > 0) pos[2] = z + 1.62;      // eye level on whatever carries the walker there
      await w.shot(`${ROOT}${p}/cache/page/${n}.jpg`, pos, W(t), mm); console.log(p, n, 'floor', z?.toFixed?.(2), JSON.stringify(await w.run(`(() => { const r = (city.renderer ?? city.square?.renderer)?.info?.render; return r && [r.triangles, r.calls]; })()`)));
      if (n === 'board') console.log('   ', await w.run(`(() => { const S = city.square.town.scene, all = {}; S.traverseVisible(o => { if (!o.isMesh && !o.isPoints) return; let q = o; while (q.parent && q.parent !== S) q = q.parent; const g = o.geometry, k = (o.name || q.name || o.material?.name || q.type).slice(0, 34), t = Math.min(g.drawRange.count, (g.index ?? g.attributes.position).count) / 3 * (o.isInstancedMesh ? o.count : 1); const e = all[k] ??= [0, 0]; e[0] += Math.round(t); e[1]++; }); return JSON.stringify(Object.entries(all).sort((a, b) => b[1][0] - a[1][0]).slice(0, 14)); })()`));
    }
  }
  console.log('page errors:', w.errors.length, w.errors.slice(0, 8).join('\n'));
} finally { await w.close(); }
