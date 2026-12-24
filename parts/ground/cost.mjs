// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What age() costs in milliseconds a frame, on and off in turns in one page (CHROME: tools/walkpage.mjs). Alone on the machine:   python3 tools/slot.py --web node parts/ground/cost.mjs
import { walkPage } from '../../tools/walkpage.mjs';
const VIEWS = [[[-1180, -560, -4.6], [-1150, -565, -6.8]], [[-1180, -560, -4.6], [-1176, -561, -7]]];      // Santos: across the square, and down at the stones, the worst case
const w = await walkPage('santos', { width: 1920, height: 1080 }), mid = l => l.sort((a, b) => a - b)[l.length >> 1];
try {
  for (const [pos, look] of VIEWS) { const z = await w.run(`city.square.town.spots.ground(${pos[0]}, ${pos[1]}, 90)?.z ?? null`), g = z ?? pos[2] - 1.65; await w.go([pos[0], pos[1], g + 1.65], [look[0], look[1], g], 24);
    const n = await w.run(`(() => { const all = window.aged = new Set(); for (const s of city.scenes) s.traverse(o => { for (const m of [o.material].flat()) if (m?.userData?.aged) all.add(m); }); for (const m of all) { if (m.userData.plain) continue; const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.userData.plain = v => { m.onBeforeCompile = (s, r) => { make.call(m, s, r); if (v) s.fragmentShader = s.fragmentShader.replace(/#define age(Relaid|Sunk|Puddles|Oil|Moss|Tar|Tide) 1/g, '#define age$1 0'); }; m.customProgramCacheKey = () => (v ? 'plain ' : '') + key; m.needsUpdate = true; }; } return all.size; })()`);
    if (!n) throw new Error('no aged floor here'); const took = { on: [], off: [] };
    for (let k = 0; k < 8; k++) for (const v of k % 2 ? ['on', 'off'] : ['off', 'on']) took[v].push(await w.run(`(async () => { for (const m of window.aged) m.userData.plain(${v === 'off'}); await city.bench(20); const l = []; for (let i = 0; i < 60; i++) l.push((await city.bench(1)).msPerFrame); return l.sort((a, b) => a - b)[30]; })()`));
    console.log(`view to ${look}: ground ${z}, ${n} aged materials, with ${mid(took.on).toFixed(2)} ms, without ${mid(took.off).toFixed(2)} ms, costs ${(mid(took.on.map((t, i) => t - took.off[i]))).toFixed(2)} ms; pairs ${took.on.map((t, i) => (t - took.off[i]).toFixed(2)).join(' ')}`); }
  console.log(w.errors.length ? 'page errors: ' + [...new Set(w.errors)].slice(0, 4).join('\n') : 'no page errors');
} finally { await w.close(); }
process.exit();
