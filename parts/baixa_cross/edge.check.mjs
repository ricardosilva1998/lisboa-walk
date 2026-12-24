// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Our whole border in the page's own floors: every 25 cm the floor 5 cm inside and 5 cm outside, against the simple city and the places of WALK. Only where a visitor can stand 45 cm away on both sides. No browser.
// WALK=<site folder> node parts/baixa_cross/edge.check.mjs [place ...]      steps over 5 cm and points without floor; exit 1 over 10 cm or without floor
const mine = process.argv.length > 2 ? process.argv.slice(2) : ['cross_justa', 'cross_vitoria', 'cross_assuncao', 'cross_assuncao_east', 'duque'];
globalThis.walk = { covered: true }; globalThis.location = { search: '?places=' + [...mine, 'aurea_south', 'sapateiros_south', 'sao_roque', 'restauradores'].join() };
const { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'); let bad = 0;
for (const name of mine) {
  const spot = T.spots.all.find(p => p.folder === name), O = spot.outline, found = [], who = {}; let seen = 0;
  for (let i = 0; i < O.length; i++) { const [a, b] = O[i], [c, d] = O[(i + 1) % O.length], l = Math.hypot(c - a, d - b) || 1, n = [-(d - b) / l, (c - a) / l];
    for (let s = .125; s < l; s += .25) { const x = a + (c - a) * s / l, y = b + (d - b) * s / l, eye = new Vector3(x, 5, -y);
      if (s === .125) { const t0 = performance.now(); for (let k = 0; k < 2 || (T.far.follow(eye, eye) || T.spots.busy || !spot.up) && performance.now() - t0 < 30000; k++) { T.spots.follow(eye, .1, performance.now(), null); await new Promise(r => setTimeout(r, 4)); } }
      const P = [1, -1].map(k => [x + n[0] * .05 * k, y + n[1] * .05 * k]), G = P.map(p => T.under(...p)), Q = [1, -1].map(k => [x + n[0] * .45 * k, y + n[1] * .45 * k]), F = Q.map(p => T.under(...p)); if (Q.some((p, k) => !F[k] || T.shut(...p, F[k].z) || T.far.indoors?.(...p, F[k].z))) continue; seen++;
      const other = P.map(p => T.spots.all.find(q => q !== spot && q.up && q.up.ground?.(...p))?.folder).find(Boolean) ?? 'simple city'; who[other] = (who[other] ?? 0) + 1;
      if (!G[0] || !G[1]) found.push([99, x, y, other, 'no floor']); else if (Math.abs(G[0].z - G[1].z) > .05) found.push([Math.abs(G[0].z - G[1].z), x, y, other, Math.round(100 * Math.abs(G[0].z - G[1].z)) + ' cm']); } }
  const worse = found.filter(f => f[0] > .1); bad += worse.length; console.log(name, seen, 'open points', JSON.stringify(who), '| 5 to 10 cm:', found.length - worse.length, '| worse:', worse.length); for (const f of found.sort((p, q) => q[0] - p[0]).slice(0, +(process.env.ALL ?? 10))) console.log('  ', f[4], 'at', f[1].toFixed(1), f[2].toFixed(1), 'to', f[3]);
}
process.exit(bad ? 1 : 0);
