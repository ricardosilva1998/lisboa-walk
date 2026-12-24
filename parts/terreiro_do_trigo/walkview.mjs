// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Our cameras (cams.json) in the real walk; CHROME of its own.   python3 tools/slot.py --pics node parts/terreiro_do_trigo/walkview.mjs [camera ...]   -> cache/w-<camera>.jpg
import { readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const here = new URL('.', import.meta.url).pathname, cams = JSON.parse(readFileSync(here + 'cams.json')), names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(cams).filter(n => n !== 'above');
const w = await walkPage('terreiro_do_trigo', { width: 1200, height: 800 });
try { for (const n of names) { const { pos, look, mm } = cams[n]; await w.shot(`${here}cache/w-${n}.jpg`, pos, look, mm); console.log(n, JSON.stringify(await w.run('({ ...city.renderer.info.render })'))); } }
finally { console.log('errors', w.errors.length, w.errors.slice(0, 5).join('\n')); await w.close(); }
