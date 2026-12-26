// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Draws and triangles of the walk with this place, every 15 m at eye height, both ways, and who draws them (rows also holds the Avenida's when it is in sight), in CHROME:  python3 tools/slot.py --pics timeout 230 node parts/jose_b/count.mjs [places]
import { readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const way = JSON.parse(readFileSync(new URL('data/way.json', import.meta.url))), w = await walkPage(process.argv[2] ?? 'jose_b', { width: 1280, height: 720 });
try {
  await w.run(`window.ours = async () => { const S = city.square.town.scene, n = {}, seen = []; const root = o => { while (o.parent && o.parent !== S) o = o.parent; return o; };
    S.traverse(o => { if (!o.isMesh) return; const f = o.onBeforeRender; seen.push([o, f]); o.onBeforeRender = function (r, s, c, g, m, gr) { const t = (gr ? gr.count : Math.min(g.drawRange.count, g.index ? g.index.count : g.attributes.position.count)) / 3 * (this.isInstancedMesh ? this.count : 1), k = root(this).name === 'rows' ? 'rows' : root(this).name === 'kerb' ? 'kerb' : /^jose_/.test(m.name) ? 'ground and things' : 'the rest', e = n[k] ??= [0, 0]; e[0]++; e[1] += Math.round(t); f?.apply(this, arguments); }; });
    city.square.town.redraw?.(); await new Promise(requestAnimationFrame); await new Promise(requestAnimationFrame); for (const [o, f] of seen) o.onBeforeRender = f; return JSON.stringify(n); }`);
  let most = [0, 0];
  for (const [i, [pos, look]] of way.entries()) {
    await w.go(pos, look, 24);
    const read = () => w.run(`(async () => { city.square.town.redraw?.(); for (let i = 0; i < 6; i++) await new Promise(requestAnimationFrame); const s = city.stats(); return [s.calls, s.triangles, '', await window.ours()]; })()`), all = await read();
    console.log(i, pos.slice(0, 2).join(), 'all', all[0], (all[1] / 1e6).toFixed(2) + ' M', all[3]);
    most = most.map((v, k) => Math.max(v, all[k]));
  }
  console.log('heaviest', most.join(' '), w.errors.join('\n') || 'no errors');
} finally { await w.close(); }
