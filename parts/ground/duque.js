// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Calçada do Duque: black bands and a dark framed field on the small white landings, a pale strip along the houses on the dark ones (photos chiado-carmo 1343, 1345, 1356, 1358). flights: parts/duque/data/stairs.json, floor: the loaded floor.glb. Check: node parts/ground/areas.check.mjs
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), far = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
export function duque(flights, floor) {
  const only = /_floor_(calcada|sett)$/, basalt = [], pale = [], kerb = [], worn = [], across = (e, m) => mix(e.l, e.r, m / far(e.l, e.r));      // l: the houses' side; m metres from it
  const top = flights.at(-1).at(-1), way = [-7.2, -2.2], ends = flights.map((f, i) => [f.at(-1), flights[i + 1]?.[0] ?? { l: [top.l[0] + way[0], top.l[1] + way[1]], r: [top.r[0] + way[0], top.r[1] + way[1]] }]);
  ends.forEach(([a, b], i) => {
    const w = [far(a.l, a.r), far(b.l, b.r)], dark = [2, 3, 4].includes(i);      // dark setts above the red wall, before the school and above the wide steps
    if (dark) { if (i < 4) pale.push({ path: [across(a, .62), across(b, .62)], width: 1.2 }); return; }
    for (const m of [0, 1]) basalt.push({ path: [across(a, m ? w[0] - 1.2 : 1.2), across(b, m ? w[1] - 1.2 : 1.2)], width: .3, step: .5 });
    const long = far(mix(a.l, a.r, .5), mix(b.l, b.r, .5)); if (long < 5) return;
    const p = (t, m) => mix(across(a, w[0] / 2 + m), across(b, w[1] / 2 + m), t), e = .7 / long, q = [p(e, -.95), p(1 - e, -.95), p(1 - e, .95), p(e, .95)];
    worn.push({ area: q, of: floor, only, tone: [.55, .56, .6] }); q.forEach((c, k) => kerb.push({ path: [c, q[(k + 1) % 4]], width: .16, step: .5, lift: .012, tone: [1.1, 1.08, 1.04] }));
  });
  return { basalt, pale, kerb, worn };
}
