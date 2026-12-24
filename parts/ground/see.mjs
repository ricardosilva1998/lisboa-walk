// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// First look at strips and old age in the real walk: shader errors, pictures, cost of age() (CHROME: tools/walkpage.mjs).   python3 tools/slot.py --pics node parts/ground/see.mjs port santos mouraria
import { mkdirSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const V = {
  port: ['rocha,alcantara,junqueira', { station: [[-2262, -628, -4.6], [-2273, -664, -5]], quay: [[-1830, -560, -4.6], [-1900, -578, -7]], shed: [[-1700, -500, -4.6], [-1690, -522, -6.4]], alcstation: [[-3372, -565, -4.6], [-3400, -582, -5.6]], bank: [[-4500, -501.3, -5.1], [-4530, -508.7, -9]], cycle: [[-4300, -514, -5.1], [-4340, -506, -6.5]] }],
  santos: ['santos', { square: [[-1180, -560, -4.6], [-1150, -565, -6.8]] }],
  mouraria: ['mouraria', {}],
};
for (const which of process.argv.slice(2)) {
const [places, views] = V[which], out = 'parts/ground/cache/see'; mkdirSync(out, { recursive: true });
const w = await walkPage(places, { width: 1280, height: 853 }), say = t => console.log(`${which}: ${t}`);
const faults = `(() => { const r = city.renderer, bad = (r.info.programs ?? []).filter(p => p.diagnostics && !p.diagnostics.runnable).map(p => p.name + ': ' + (p.diagnostics.fragmentShader.log || p.diagnostics.vertexShader.log || p.diagnostics.programLog).slice(0, 300)); const aged = new Set(); for (const p of city.square.town.spots.all) for (const g of p.mine ?? []) g.traverse(o => { for (const m of [o.material].flat()) if (m?.userData.aged) aged.add(m.name); }); return { programs: r.info.programs?.length, bad, aged: [...aged] }; })()`;
try {
  for (const [n, [pos, look]] of Object.entries(views)) { const z = await w.run(`city.square.town.spots.ground(${pos[0]}, ${pos[1]}, 90)?.z ?? null`), k = await w.run(`city.square.town.spots.ground(${look[0]}, ${look[1]}, 90)?.z ?? null`); await w.shot(`${out}/${which}-${n}.jpg`, [pos[0], pos[1], z === null ? pos[2] : z + 1.65], [look[0], look[1], k ?? look[2]], 26); say(`${n} ground ${z?.toFixed(2)}`); }
  say(JSON.stringify(await w.run(faults).catch(e => 'faults: ' + e.message)));
  say(w.errors.length ? 'page errors: ' + [...new Set(w.errors)].slice(0, 8).join('\n') : 'no page errors');
} finally { await w.close(); }
}
process.exit();
