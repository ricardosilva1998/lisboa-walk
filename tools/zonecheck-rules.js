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
export function test(assert) {
  const square = [[0, 0], [20, 0], [20, 20], [0, 20]], line = (x0, x1, y) => Array.from({ length: x1 - x0 + 1 }, (_, i) => [x0 + i, y]);
  const c = crossings([[1, 'residential', 'Rua', false, line(-10, 30, 10)], [2, 'primary', 'over', true, line(-10, 30, 5)], [3, 'service', 'outside', false, line(30, 40, 5)]], square);
  assert.equal(c.length, 2, 'in at one side and out at the other; bridges and streets outside do not count');
  for (const k of c) { assert(!inside(square, ...k.path[0]), 'starts outside'); assert(inside(square, ...k.path.at(-1)), 'ends inside'); }
}
