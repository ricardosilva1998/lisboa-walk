// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// python3 tools/slot.py --pics node parts/arte_antiga/pictures.mjs <place> [name ...]     pictures of the place in the real page (needs CHROME) -> <place>/cache/page/<name>.jpg; views: <place>/data/views.json {name: [eye, look, mm]}, true heights
import { mkdirSync, readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const [place, ...only] = process.argv.slice(2), here = new URL(`../${place}/`, import.meta.url).pathname, views = JSON.parse(readFileSync(here + 'data/views.json')); mkdirSync(here + 'cache/page', { recursive: true });
const w = await walkPage(place);
for (const [n, [eye, look, mm]] of Object.entries(views)) if (!only.length || only.includes(n)) { await w.shot(`${here}cache/page/${n}.jpg`, eye, look, mm); console.log(n, await w.run('(() => { const i = city.renderer?.info?.render ?? city.square?.renderer?.info?.render; return i ? `${i.triangles} triangles, ${i.calls} draws` : "" })()').catch(() => '')); }
console.log('errors:', w.errors.length ? w.errors.join('\n') : 'none'); await w.close(); process.exit(0);
