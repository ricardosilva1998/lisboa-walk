// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Draws a hand-made front without a browser, seen straight on, to lay beside a photo: node parts/sao_roque/flat.mjs church:museum 0 out.png [light]    (file:function, number of the front in its list)
import { writeFileSync, mkdtempSync } from 'node:fs'; import { execFileSync } from 'node:child_process'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
const [what = 'church', which = '0', out = 'parts/sao_roque/cache/flat.png'] = process.argv.slice(2), here = new URL('.', import.meta.url);
const list = (await import(new URL(what.split(':')[0] + '.js', here)))[what.split(':').at(-1)](process.argv[5] === 'light'), f = list[+which], back = f.M.clone().invert(), rows = [], names = [...f.parts.keys()];
for (const [mat, gs] of f.parts) for (const g of gs) { const p = g.attributes.position.clone().applyMatrix4(back); for (let i = 0; i < p.count; i += 3) rows.push([names.indexOf(mat), ...[0, 1, 2].flatMap((k) => [p.getX(i + k), p.getY(i + k), p.getZ(i + k)])]); }
const file = join(mkdtempSync(join(tmpdir(), 'flat-')), 't.json'); writeFileSync(file, JSON.stringify({ names, rows })); console.log(rows.length, 'triangles');
console.log(execFileSync('uv', ['run', '-q', '--with', 'numpy', '--with', 'pillow', 'python', new URL('flat.py', here).pathname, file, out], { encoding: 'utf8' }));
