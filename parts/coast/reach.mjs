// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Everything one reaches on foot from the sand, with the page's own step, in metres, up to 6.3 m above the sea (beach, promenade, piers, underpasses): where one would stand under water, on rock or off the ground, and what is cut off. Picture of it: reach.pgm (bright = higher).
// python3 tools/slot.py --pics node parts/coast/reach.mjs [out folder]      (CHROME: see tools/walkpage.mjs)
import { mkdirSync, writeFileSync } from 'node:fs'; import { join } from 'node:path'; import { walkPage } from '../../tools/walkpage.mjs';
const out = process.argv[2] ?? 'parts/coast/cache/reach'; mkdirSync(out, { recursive: true }); const w = await walkPage('coast', { say: t => console.log(t) });
try {
  await w.go([-21881, 5880, -5.6], [-21876, 5893, -5.6]);
  const r = await w.run(`(async () => { const T = city.square.town, S = 1, x0 = -22360, y0 = 5540, W = 1020, H = 500, h = new Float32Array(W * H).fill(NaN), todo = [], at = k => [x0 + (k % W) * S, y0 + Math.floor(k / W) * S];
    for (let i = 0; !(p => p?.up && p.full)(T.spots.all.find(p => p.folder === 'coast')) && i < 300; i++) await new Promise(r => setTimeout(r, 100));
    const k0 = Math.round((5880 - y0) / S) * W + Math.round((-21881 - x0) / S); h[k0] = T.ground(...at(k0)); todo.push(k0); let n = 0, low = [], drop = [];
    for (let i = 0; i < todo.length; i++) { const k = todo[i], [x, y] = at(k); n++; if (h[k] < -10.75) low.push([x, y, +(h[k] + 10.3).toFixed(2)]); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const m = k + a + b * W, c = k % W + a; if (c < 0 || c >= W || m < 0 || m >= W * H || h[m] === h[m]) continue; let to = [x, y, h[k]]; for (let q = 0; q < 7 && to; q++) to = T.step(to[0], to[1], a * S / 7, b * S / 7, to[2], () => false);      /* as small as the page's steps, or one jumps over a wall */ if (!to || Math.hypot(to[0] - x - a * S, to[1] - y - b * S) > .02) continue; if (Math.abs(to[2] - h[k]) > .45) drop.push([x, y, +(h[k] + 10.3).toFixed(2), +(to[2] + 10.3).toFixed(2)]); h[m] = to[2]; if (to[2] < -4) todo.push(m); } if (i > 150000) { low.push(['stopped: everything is reached']); break; } if (i % 5000 === 0) console.log(i, todo.length, Math.round(performance.now() / 1000)); if (i % 1000 === 0) await new Promise(r => setTimeout(r, 0)); }
    const some = l => l.filter((_, i) => i % Math.ceil(l.length / 25) === 0), px = Array.from(h, v => v === v ? Math.max(40, Math.min(255, Math.round(60 + (v + 11) * 14))) : 0); let s = ''; for (let j = H - 1; j >= 0; j--) for (let i = 0; i < W; i++) s += String.fromCharCode(px[j * W + i]);
    return { area: n * S * S, low: low.length, lows: some(low), drops: drop.length, drop: some(drop), px: btoa(s) }; })()`);
  writeFileSync(join(out, 'reach.pgm'), Buffer.concat([Buffer.from('P5 1020 500 255\n'), Buffer.from(r.px, 'base64')])); delete r.px; writeFileSync(join(out, 'reach.json'), JSON.stringify(r)); console.log(JSON.stringify(r)); console.log('errors:', w.errors.join(' | ').slice(0, 600) || 'none');
} catch (e) { console.log('FAILED', e.message); } finally { await w.close(); }
process.exit(0);
