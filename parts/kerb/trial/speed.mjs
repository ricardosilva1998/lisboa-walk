// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Speed with a hundred parked cars: python3 tools/slot.py --web node parts/kerb/trial/speed.mjs <site> x y lookx looky      on this Mac, nothing else running; milliseconds a picture with and without the cars, three times by turns
import { walkPage } from '../../../tools/walkpage.mjs';
const [site, x, y, X, Y] = process.argv.slice(2), w = await walkPage('comercio,kerb_trial', { width: 1920, height: 1080, site, say: t => /kerb/.test(t) && console.log(t) });
try { const h = await w.run(`(city.square.town.spots.ground(${x}, ${y}) ?? city.square.town.ground(${x}, ${y}))?.z ?? 0`); await w.go([+x, +y, h + 1.65], [+X, +Y, h + 1], 24); await w.run(`new Promise(r => { let i = 0; const f = () => window.kerbRow?.root || i++ > 300 ? setTimeout(r, 3000) : setTimeout(f, 100); f(); })`); await w.go([+x, +y, h + 1.65], [+X, +Y, h + 1], 24);
  console.log('cars', await w.run('kerbRow.boxes.length'), 'within 100 m', await w.run(`kerbRow.boxes.filter(b => Math.hypot(b.x - ${x}, b.y - ${y}) < 100).length`), 'kerb draws', await w.run('(() => { let n = 0; kerbRow.root.traverse(o => { if (o.isMesh && o.visible && o.count) n++; }); return n; })()'));
  for (let i = 0; i < 3; i++) for (const on of [false, true]) { await w.run(`kerbRow.root.visible = ${on}; city.square.shadow?.(); 0`); const { msPerFrame, triangles, calls } = await w.run('city.bench(150)'); console.log(on ? 'with   ' : 'without', msPerFrame.toFixed(2), 'ms', triangles, calls); }
  await w.shot('parts/kerb/cache/speed.jpg'); console.log('errors', w.errors.slice(0, 5));
} finally { await w.close(); } process.exit(0);
