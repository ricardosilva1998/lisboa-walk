// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Is there floor all the way over our border in the side lanes, with the page's own floors? WALK=<site folder> node parts/duque/gap.check.mjs      (no browser)
globalThis.walk = { covered: true }; globalThis.location = { search: '?places=duque,sao_roque,restauradores,carmo_streets' };
const { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'); let bad = 0;
for (const [name, x0, y0, x1, y1] of [['Oliveira ao Carmo', -259.3, 14, -258.7, 18], ['Condessa', -235.4, 19.5, -235.4, 22.5], ['Rua do Duque', -204.6, 15, -204.2, 19]]) {
  const eye = new Vector3(x0, 5, -y0), t0 = performance.now(); for (let gone = 1; (gone || T.spots.busy || !T.spots.all.find(p => p.folder === 'duque').up) && performance.now() - t0 < 40000;) { gone = T.far.follow(eye, eye); T.spots.follow(eye, .1, performance.now(), null); await new Promise(r => setTimeout(r, 10)); }
  const l = Math.hypot(x1 - x0, y1 - y0), none = [], far = []; for (let s = 0; s <= l; s += .01) { const x = x0 + (x1 - x0) * s / l, y = y0 + (y1 - y0) * s / l; if (!T.under(x, y)) none.push([x.toFixed(2), y.toFixed(2)]); if (!T.spots.ground(x, y, 90)) far.push(y); }
  if (none.length) bad++; console.log(none.length ? 'GAP' : 'ok ', name, none.length, 'cm', none[0]?.join() ?? '', none.at(-1)?.join() ?? '', '| no place has floor from', far[0]?.toFixed(2), 'to', far.at(-1)?.toFixed(2));
}
process.exit(bad ? 1 : 0);
