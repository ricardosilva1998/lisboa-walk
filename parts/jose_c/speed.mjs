// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// frames a second at the cameras of cams.json with the place's neighbour, on the cut site, at 1920x1080: python3 tools/slot.py --web env WALK=$PWD/parts/sky/cache/cutsites/site-jose_c node parts/jose_c/speed.mjs      (run it alone; city.bench draws without waiting for the screen)
import { readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const cams = Object.entries(JSON.parse(readFileSync(new URL('./cams.json', import.meta.url)))), w = await walkPage(process.argv[2] ?? 'jose_c,avenida', { site: process.env.WALK, width: 1920, height: 1080 }); let worst = 1e9;
try { for (const [name, [pos, look, mm]] of cams) { await w.go(pos, look, mm); await new Promise(r => setTimeout(r, 2500)); const b = await w.run('city.bench(90)'), fps = 1000 / b.msPerFrame; worst = Math.min(worst, fps); console.log(name.padEnd(12), fps.toFixed(0), 'fps', (b.triangles / 1e6).toFixed(2), 'M triangles', b.calls, 'draws, whole picture'); }
  console.log('worst', worst.toFixed(0), 'fps'); if (w.errors.length) console.log('errors', w.errors.slice(0, 5)); } finally { await w.close(); }
process.exit(worst < 60 ? 1 : 0);
