// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// parts/maat/walkview.mjs (--pause [--bare], --speed) with our cameras and one long walk; the neighbours of r34 stand in both runs. Started by speed.sh. (CHROME)
import { readFileSync, rmSync, writeFileSync } from 'node:fs';
const NB = process.env.NB ?? 'cebolas,alfama_core,quay,quay_east';      // NB= (empty) for a finished package, its own list has them all
const mine = { turn: 0, at: [0, 0], arrive: [[726, -745.7, -5], [791, -719.7, -3.9]], routes: {},
  approach: [[1429, -453], [1344, -504], [1308, -490], [1292, -473], [1303, -500], [1300, -530], [1250, -546], [1187, -579], [1121, -598], [1092, -605], [1003, -623], [955, -640], [885, -653], [832, -675], [752, -711], [691, -737], [641, -752], [604, -740], [556, -733]] };      // from the square before the station, over 400 m away, along the river road to Campo das Cebolas
const src = readFileSync(new URL('../maat/walkview.mjs', import.meta.url), 'utf8'), swaps = [['const PLACES = {', `const PLACES = {\n  terreiro_do_trigo: ${JSON.stringify(mine)},`], ["default: 'maat'", "default: 'terreiro_do_trigo'"], ["json('views.json')", "json('cams.json')"], ['const [e, l, mm] = c.length === 1 ? photo(c[0]) : c;', 'const { pos: e, look: l, mm } = c;'],
  ["/city/?places=${o.bare ? '' : o.place}`", `/city/?places=\${o.bare ? '' : o.place + ','}${NB}\``], ['/city/?x`', `/city/?places=${NB}\``]];
const run = new URL('./speedview.run.mjs', import.meta.url); process.on('exit', () => rmSync(run, { force: true }));
writeFileSync(run, swaps.reduce((s, [a, b]) => { if (s.split(a).length !== 2) throw new Error('maat/walkview.mjs has changed: ' + a); return s.replace(a, () => b); }, src)); await import(run.href);
