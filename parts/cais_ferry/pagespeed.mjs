// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Time per picture with the terminal and without it, same views, 1920 x 1080. timeout 300 python3 tools/slot.py --web node parts/cais_ferry/pagespeed.mjs      (CHROME: slot.py looks for this word)
import { readFileSync } from 'node:fs';
import { walkPage } from '../../tools/walkpage.mjs';
const C = JSON.parse(readFileSync('parts/cais_ferry/cams.json')), views = (process.argv[2] ?? 'front,hall,waiting,gallery,back').split(','), out = {};
for (const places of ['cais_ferry,cais_do_sodre', 'cais_do_sodre']) {
  const w = await walkPage(places, { width: 1920, height: 1080 });
  try { for (const n of views) { const [pos, look, mm] = C[n]; await w.go(pos, look, mm ?? 24); await w.run('city.bench(20)'); (out[n] ??= []).push(await w.run('city.bench(90)')); } if (w.errors.length) console.log('errors', JSON.stringify(w.errors)); } finally { await w.close(); }
}
for (const [n, [a, b]] of Object.entries(out)) console.log(n.padEnd(10), `${a.msPerFrame.toFixed(1)} ms = ${(1000 / a.msPerFrame).toFixed(0)} fps with, ${b.msPerFrame.toFixed(1)} ms without | whole page ${(a.triangles / 1e6).toFixed(2)} M, ${a.calls} draws; added ${((a.triangles - b.triangles) / 1e6).toFixed(2)} M, ${a.calls - b.calls} draws`);
process.exit(0);
