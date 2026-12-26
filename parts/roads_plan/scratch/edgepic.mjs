// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures at eye level: node tools/slot.py --pics node parts/roads_plan/scratch/edgepic.mjs <site> <places> <out folder> name:x,y,h:x,y,h[:mm] ...   (eye, look; h above the ground there; CHROME: tools/walkpage.mjs)
import { walkPage } from 'tools/walkpage.mjs';
const [site, places, out, ...c] = process.argv.slice(2), w = await walkPage(places, { site, width: 1280, height: 853, say: t => console.log(t) });
try { for (const q of c) { const [name, a, b, mm = 24] = q.split(':'), [p, l] = [a, b].map(s => s.split(',').map(Number));
  const z = await w.run(`(async () => { const { open, stand } = await import('/tools/seams.js'), A = await open('${places.split(',')[0]}'); await stand(A, ${p[0]}, ${p[1]}); return [A.T.ground(${p[0]}, ${p[1]}), A.T.ground(${l[0]}, ${l[1]})]; })()`);
  await w.shot(`${out}/${name}.jpg`, [p[0], p[1], z[0] + p[2]], [l[0], l[1], z[1] + l[2]], +mm); console.log(name, z); } } finally { await w.close(); }
process.exit(0);
