// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures a second along the street and up Rua do Carrião, both ways, 1920x1080, at 3 m/s:   python3 tools/slot.py --web node parts/jose_a/speed.mjs [places]
// First pass warms up (pages loading, shaders), the second counts.
import { readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const plan = JSON.parse(readFileSync(new URL('./data/floor.json', import.meta.url))), z = ([x, y]) => 10.62 + (y - 723.9) / 88 * 2.3, street = plan.line.slice(1, -1), lane = plan.lane, w = await walkPage(process.argv[2] ?? 'jose_a', { width: 1920, height: 1080 });
try {
  for (const [name, line, up] of [['street north', street, 0], ['street south', [...street].reverse(), 0], ['lane up', lane, 1.8], ['lane down', [...lane].reverse(), 1.8]]) {
    const p = line.map((q) => [...q, z(q) + 1.65 + up / 2]); await w.go(p[0], p[1], 24);
    for (const pass of [1, 2]) { const r = await w.run(`(async () => { const P = ${JSON.stringify(p)}, t = city.square.town, S = [0], d = []; for (let i = 1; i < P.length; i++) S.push(S[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const at = s => { let i = 1; while (i < P.length - 1 && S[i] < s) i++; const k = (s - S[i - 1]) / (S[i] - S[i - 1]); return P[i].map((v, c) => P[i - 1][c] + (v - P[i - 1][c]) * k); }; const start = performance.now(); let last = start;
      await new Promise(done => { const step = now => { d.push(now - last); last = now; const s = (now - start) / 1000 * 3; if (s >= S.at(-1)) return done(); const a = at(s), b = at(s + 6), low = q => [q[0], q[1], q[2] - t.drop(a[1])]; city.setCamera({ pos: low(a), look: low(b), mm: 24 }); requestAnimationFrame(step); }; requestAnimationFrame(step); });
      d.splice(0, 2); const o = [...d].sort((a, b) => a - b), i = (city.renderer ?? city.square.renderer)?.info?.render; return { n: d.length, fps: +(1000 * d.length / d.reduce((a, b) => a + b, 0)).toFixed(1), p95: +o[Math.floor(o.length * .95)].toFixed(1), longest: +o.at(-1).toFixed(1), over20: d.filter(v => v > 20).length, full: t.spots.all.filter(s => s.full).map(s => s.folder).join() }; })()`); if (pass === 2) console.log(name, JSON.stringify(r)); }
  }
  if (w.errors.length) console.log('errors', [...new Set(w.errors)].slice(0, 5));
} finally { await w.close(); }
