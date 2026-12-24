// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// After mouths.mjs, in a fresh page: the kerb of Praça do Comércio again (its near.js of 23 December 16:40), and the house front in Rua do Alecrim where mouths.mjs found a gap of 37 cm: pictures, and walks against and along the front.
// SLOT_FIRST=1 SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/cais_do_sodre/after.mjs
import { readFileSync } from 'node:fs';
import { walkPage } from '../../tools/walkpage.mjs';
const out = 'parts/cais_do_sodre/cache/mouths', cams = JSON.parse(readFileSync('parts/cais_do_sodre/cams.json')), w = await walkPage('cais_do_sodre,comercio', { width: 1280, height: 800, say: () => {} });
console.log('starts', new Date().toTimeString().slice(0, 5));
try {
  await w.shot(`${out}/alecrim_front.jpg`, [-538.5, -536.5, 4.7], [-532.6, -545.5, 2.7]); await w.shot(`${out}/alecrim_down.jpg`, [-530.6, -543.7, 4.25], [-533, -545.9, 2.7]);
  console.log(await w.run(`(async () => {
    const d = y => city.square.town.drop(y), wait = s => new Promise(r => setTimeout(r, s * 1000)), out = [], front = (x, y) => (x + 537.4) * .643 + (y + 542) * .766;      // metres before the house front, below 0 is inside the house
    for (const [x, y, u, v] of [[-531, -544.1, -.75, -.66], [-532.6, -542.8, -.75, -.66], [-535.6, -541.6, .766, -.643], [-540.5, -536.5, .4, -.9]]) {
      city.setCamera({ pos: [x, y, city.square.town.ground(x, y) + 1.62 - d(y)], look: [x + 9 * u, y + 9 * v, 4.3 - d(y + 9 * v)] }); await wait(.4);
      const e = await city.walk('f', 6), z = e.z + d(e.y), g = city.square.town.ground(e.x, e.y), f = front(e.x, e.y);
      out.push('  from ' + x + ', ' + y + ' to ' + e.x.toFixed(2) + ', ' + e.y.toFixed(2) + ': eye ' + z.toFixed(2) + ', ground ' + (g ?? NaN).toFixed(2) + ', before the front ' + f.toFixed(2) + ' m' + (f < 0 && e.x > -537.4 ? ' INSIDE THE HOUSE' : ''));
    }
    return 'Rua do Alecrim, house front:\\n' + out.join('\\n');
  })()`));
  await w.shot(`${out}/gangway.jpg`, [-551.3, -812, -5.3], [-551.2, -824, -7.5]);
  console.log(await w.run(`(async () => {      // the gangway at the water: down it over our border, off it sideways to both sides behind the border, and back up again from where that ends
    const d = y => city.square.town.drop(y), wait = s => new Promise(r => setTimeout(r, s * 1000)), out = [], tell = (n, e) => out.push('  ' + n + ': ends at ' + e.x.toFixed(1) + ', ' + e.y.toFixed(1) + ', eye ' + (e.z + d(e.y)).toFixed(2));
    const put = async (x, y, X, Y, z) => { city.setCamera({ pos: [x, y, z - d(y)], look: [X, Y, z - d(Y)] }); await wait(.4); };
    await put(-551.3, -815, -551.3, -835, -5.7); tell('down the gangway', await city.walk('f', 9));
    for (const [n, X] of [['east', -540], ['west', -563]]) {
      await put(-551.3, -823.2, X, -823.2, -5.8); const e = await city.walk('f', 4); tell('off it to the ' + n, e);
      await put(e.x, e.y, -551.3, -812, e.z + d(e.y)); tell('  and back to land', await city.walk('f', 9));
    }
    return 'gangway:\\n' + out.join('\\n');
  })()`));
  console.log(await w.run(readFileSync('parts/cais_do_sodre/kerb.city.js', 'utf8')));
  for (const n of ['join_road', 'join_east']) await w.shot(`${out}/${n}_new.jpg`, ...cams[n]);
  console.log('page errors', JSON.stringify(w.errors), 'AFTER DONE');
} finally { await w.close(); }
process.exit(0);
