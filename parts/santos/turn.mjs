// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The cold walk of parts/douradores/way.mjs (public page, real menu, 4 m/s; its text is read, never changed) on our way "turn" of ways.json: from Cais do Sodré along the quay to Rocha, 1.2 km. ROOT=<site> node parts/santos/turn.mjs      reads CHROME, so --pics may run it on the MacBook
import { readFileSync, rmSync, writeFileSync } from 'node:fs';
const read = f => readFileSync(new URL(f, import.meta.url), 'utf8'), way = JSON.parse(read('ways.json')).turn, W = { from: way[0], to: way[1], path: way.slice(1) };
const run = new URL(`./turn.run${process.pid}.mjs`, import.meta.url); process.on('exit', () => rmSync(run, { force: true }));
writeFileSync(run, [['const WALKS={', `const WALKS={santos:${JSON.stringify(W)},`], ["const want=process.argv.length>2?process.argv.slice(2):['lift'];", "const want=['santos'];"], ['const slow=r.frames', "console.log('  in full at the end:', (await p.evaluate(()=>city.square.town.spots.all.filter(q=>q.full).map(q=>q.folder))).join()); const slow=r.frames"]]
  .reduce((s, [a, b]) => { if (s.split(a).length !== 2) throw new Error('douradores/way.mjs has changed: ' + a); return s.replace(a, () => b); }, read('../douradores/way.mjs')));
await import(run.href);
