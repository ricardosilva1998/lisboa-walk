// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pure part of tools/zonecheck.js, so node can test it: where streets cross a zone's outline.   node tools/zonecheck.mjs --test
export const inside = (poly, x, y) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [ax, ay] = poly[i], [bx, by] = poly[j]; if ((ay > y) !== (by > y) && x < (bx - ax) * (y - ay) / (by - ay) + ax) c = !c; } return c; };
// ways: far/cache/ways.json, [id, kind, name, bridge, [a point per metre]]. -> one path per crossing, from about 7 m outside to about 7 m inside
export function crossings(ways, outline, reach = 7) {
  const out = [];
  for (const [, kind, name, bridge, pts] of ways) {
    if (bridge) continue;
    const xy = pts.map(p => [p[0], p[1]]), f = xy.map(p => inside(outline, ...p));
    for (let i = 0; i + 1 < xy.length; i++) {
      if (f[i] === f[i + 1]) continue;
      const path = xy.slice(Math.max(0, i + 1 - reach), i + 1 + reach); if (f[i]) path.reverse();
      const at = xy[i]; if (path.length > 3 && !out.some(c => Math.hypot(c.at[0] - at[0], c.at[1] - at[1]) < 3)) out.push({ name, kind, at, path });
    }
  }
  return out;
}
// Which findings without floor or with a hole run through the inside of mapped houses, half a metre to both sides of the border all along: nobody can stand there. houses: tools/houses.py, a list of rings each.
// A street of far/cache/ways.json within 2 m keeps the finding: a passage through a house needs its floor.
export function inHouse(found, houses, ways) {
  const within = p => houses.some(rings => rings.reduce((c, r) => c !== inside(r, ...p), false)), out = [];
  for (const [i, f] of found.entries()) {
    if (!f.bad || (f.kind !== 'gap' && f.kind !== 'nofloor')) continue;
    const n = Math.max(2, Math.ceil(Math.hypot(f.to[0] - f.from[0], f.to[1] - f.from[1]) / .5)), line = Array.from({ length: n + 1 }, (_, k) => [0, 1].map(c => f.from[c] + (f.to[c] - f.from[c]) * k / n));
    if (line.every(([x, y]) => [-.5, .5].every(s => within([x + f.out[0] * s, y + f.out[1] * s]))) && !ways.some(w => w[4].some(p => line.some(q => Math.hypot(p[0] - q[0], p[1] - q[1]) < 2)))) out.push(i);
  }
  return out;
}
export function test(assert) {
  const square = [[0, 0], [20, 0], [20, 20], [0, 20]], line = (x0, x1, y) => Array.from({ length: x1 - x0 + 1 }, (_, i) => [x0 + i, y]);
  const c = crossings([[1, 'residential', 'Rua', false, line(-10, 30, 10)], [2, 'primary', 'over', true, line(-10, 30, 5)], [3, 'service', 'outside', false, line(30, 40, 5)]], square);
  assert.equal(c.length, 2, 'in at one side and out at the other; bridges and streets outside do not count');
  const f = { bad: true, kind: 'nofloor', from: [5, 10], to: [9, 10], out: [0, 1] }, yard = [[6, 9], [8, 9], [8, 11], [6, 11]], count = (g, h = [[square]], w = []) => inHouse([{ ...f, ...g }], h, w).length;
  assert.equal(count({}), 1, 'both sides inside a house'); assert.equal(count({ from: [5, 0], to: [9, 0] }), 0, 'along the house front: one side is the street'); assert.equal(count({ to: [25, 10] }), 0, 'runs out of the house');
  assert.equal(count({}, [[square, yard]]), 0, 'a yard is not inside'); assert.equal(count({}, [[square]], [[1, 'footway', 'passage', false, line(-5, 25, 11)]]), 0, 'a passage through the house'); assert.equal(count({ kind: 'step' }), 0, 'a step stays'); assert.equal(count({}, []), 0, 'no house');
  for (const k of c) { assert(!inside(square, ...k.path[0]), 'starts outside'); assert(inside(square, ...k.path.at(-1)), 'ends inside'); }
}
