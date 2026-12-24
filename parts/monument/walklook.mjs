// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The column in the walk itself (needs CHROME): SLOT_LIMIT=300 python3 parts/monument/one.py --pics node parts/monument/walklook.mjs   -> cache/walk/*.jpg
import { mkdirSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const out = 'parts/monument/cache/walk/'; mkdirSync(out, { recursive: true });
const w = await walkPage('', { width: 1280, height: 853 });
for (const [n, pos, look, mm] of [['square', [22, -40, 1.8], [0, 0, 12], 24], ['south', [1, -15, 1.8], [0, 0, 4], 24], ['northeast', [9, 10, 1.8], [2.4, 2.4, 3.4], 35], ['southwest', [-9, -10, 1.8], [-2.4, -2.4, 3.4], 35], ['north', [-8, 45, 1.8], [0, 0, 12], 24], ['east', [15, .2, 1.8], [0, 0, 3.6], 28]]) await w.shot(`${out}${n}.jpg`, pos, look, mm);
console.log('walls hold:', await w.run(`(async () => { city.setCamera({ pos: [0, -9, 1.8], look: [0, 0, 1.8] }); const r = await city.walk('f', 6); return JSON.stringify(r); })()`));
console.log(w.errors.length ? 'ERRORS ' + w.errors.join('\n') : 'OK no errors'); await w.close();
