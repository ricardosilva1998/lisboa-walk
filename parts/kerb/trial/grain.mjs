// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// CHROME: what makes the dark metallic paint grainy? One change at a time on the same picture. python3 tools/slot.py --pics node parts/kerb/trial/grain.mjs <site> <out>
import { mkdirSync } from 'node:fs'; import { walkPage } from '../../../tools/walkpage.mjs';
const [site, out] = process.argv.slice(2); mkdirSync(out, { recursive: true }); const w = await walkPage('principe_real,kerb_trial', { width: 1280, height: 800, site });
try { const g = (a, b) => w.run(`(city.square.town.spots.ground(${a}, ${b}) ?? city.square.town.ground(${a}, ${b}))?.z ?? 0`); await w.go([-655, 456.6, 67 + 1.6], [-672, 449, 67.9], 24); await w.run(`new Promise(r => { let i = 0; const f = () => window.kerbRow?.root || i++ > 150 ? setTimeout(r, 1500) : setTimeout(f, 100); f(); })`);
  const z = await g(-655, 456.6), Z = await g(-672, 449), at = [[-655, 456.6, z + 1.6], [-672, 449, Z + .9], 24];
  console.log(JSON.stringify(await w.run(`(() => { window.P = new Set(); kerbRow.root.traverse(o => { if (o.material?.name === 'paint') P.add(o.material); }); return [...P].map(m => [m.uuid.slice(0, 4), m.type, m.normalScale?.toArray(), m.normalMap?.repeat.toArray(), m.normalMap?.anisotropy, m.normalMap?.minFilter, m.roughness, m.metalness, m.clearcoat]); })()`)));
  const tries = { same: '', flat: 'm.normalScale.set(0, 0)', noshadow: 'm.normalScale.set(0, 0); kerbRow.root.traverse(o => { o.receiveShadow = false; }); m.needsUpdate = true', nocoat: 'm.clearcoat = 0; m.needsUpdate = true', plain: 'm.metalness = 0; m.needsUpdate = true' };
  for (const [n, js] of Object.entries(tries)) { await w.run(`(() => { for (const m of P) { ${js} } })()`); await w.shot(`${out}/${n}.jpg`, ...at); console.log(n); }
  console.log('errors', w.errors.slice(0, 5)); } finally { await w.close(); } process.exit(0);
