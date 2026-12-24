// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node menu/release.mjs <site folder of a packed release>     makes places.json for that release: the castle detailed when it is in, outlines from the release's own list and place.json files. Writes into a temporary folder (it prints the path), never into menu/.
import { mkdirSync, mkdtempSync, symlinkSync, existsSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs'; import { resolve, join } from 'node:path'; import { tmpdir } from 'node:os'; import { pathToFileURL } from 'node:url';
const repo = resolve(import.meta.dirname, '..'), site = resolve(process.argv[2]), root = mkdtempSync(join(tmpdir(), 'places-')) + '/';
for (const d of ['app', 'menu']) mkdirSync(root + d, { recursive: true });
const link = (to, at) => existsSync(root + at) || symlinkSync(to, root + at);
link(`${repo}/layout.json`, 'layout.json'); link(`${repo}/city`, 'city'); link(`${repo}/publish`, 'publish'); link(`${site}/parts`, 'parts');
copyFileSync(`${site}/app/places.json`, root + 'app/places.json'); copyFileSync(`${existsSync(site + '/app/walk.json') ? site : repo}/app/walk.json`, root + 'app/walk.json'); copyFileSync(`${repo}/menu/laid.mjs`, root + 'menu/laid.mjs');
const list = JSON.parse(readFileSync(root + 'app/places.json')), places = JSON.parse(readFileSync(`${repo}/menu/places.json`)), castle = places.find(p => p.name === 'Castelo de São Jorge');
castle.state = list.includes('castle') ? 'detailed' : 'plain';
const { outlines } = await import(pathToFileURL(root + 'menu/laid.mjs')), now = outlines(places);
for (const p of places) { delete p.laid; delete p.also; Object.assign(p, now[p.name]); if ((p.state === 'detailed') !== !!p.laid) console.log('card and release differ:', p.name, p.state, !!p.laid); }
writeFileSync(root + 'menu/places.json', `[\n${places.map(p => JSON.stringify(p)).join(',\n')}\n]\n`);
console.log(root + 'menu/places.json'); console.log(places.filter(p => p.laid).map(p => p.name + (p.also ? ` (+${p.also.length})` : '')).join(', '));
const seen = new Set(places.map(p => p.name)); for (const part of list) if (part !== 'vehicles') { const { name } = JSON.parse(readFileSync(`${site}/parts/${part}/place.json`)); if (!seen.has(name)) console.log('no card:', part, '=', name); }
