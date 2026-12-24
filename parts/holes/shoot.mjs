// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A fault as the visitor sees it: pictures in the real walk with all online places, from world positions.
//   python3 tools/slot.py --pics node parts/holes/shoot.mjs <cams.json> --place <place> --out <folder> [--only a,b]      cams.json: { "name": [[eye x, y, z], [look x, y, z], mm] }
// The page is driven by parts/maat/walkview.mjs. CHROME (which browser draws) is read there; tools/slot.py looks for that word here before it gives us the MacBook
import { readFileSync, rmSync, writeFileSync } from 'node:fs'; import { resolve } from 'node:path';
const file = resolve(process.argv.splice(2, 1)[0]), place = process.argv[process.argv.indexOf('--place') + 1], [first] = Object.values(JSON.parse(readFileSync(file))), run = new URL(`./shoot.run${process.pid}.mjs`, import.meta.url); let src = readFileSync(new URL('../maat/walkview.mjs', import.meta.url), 'utf8');
for (const [a, b] of [['const PLACES = {', `const PLACES = { ${place}: ${JSON.stringify({ turn: 0, at: [0, 0], arrive: first.slice(0, 2), routes: {} })} }, others = {`], ["json('views.json')", `JSON.parse(readFileSync(${JSON.stringify(file)}))`], ["/city/?places=${o.bare ? '' : o.place}", '/city/']]) { if (src.split(a).length !== 2) throw new Error('maat/walkview.mjs has changed: look for ' + a); src = src.replace(a, () => b); }
writeFileSync(run, src); process.on('exit', () => rmSync(run, { force: true })); await import(run);
