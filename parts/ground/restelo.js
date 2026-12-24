// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// White lines for the climb from the Jerónimos past the stadium (photo 22). Every line looks for the middle or the kerb of the road itself, so it stays right when floor.glb is rebuilt.
//   node parts/ground/strew.check.mjs parts/restelo/floor.glb '^rs_floor_' parts/ground/restelo.js restelo
import { dashes } from './strew.js';
const on = (ground, x, y) => /asphalt/.test(ground(x, y)?.kind ?? '');
function road(ground, x, y) {      // [west kerb, east kerb] of the asphalt round x
  if (!on(ground, x, y)) return null; let a = x, b = x; while (on(ground, a - .1, y) && x - a < 9) a -= .1; while (on(ground, b + .1, y) && b - x < 9) b += .1; return [a, b];
}
const between = (pts, y) => { for (let i = 0; i + 1 < pts.length; i++) { const [p, q] = [pts[i], pts[i + 1]]; if (y >= p[1] && y <= q[1]) return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]); } };
const middle = (ground, pts) => { const out = []; for (let y = pts[0][1]; y <= pts.at(-1)[1]; y += 6) { const r = road(ground, between(pts, y), y); if (r && r[1] - r[0] < 16) out.push([(r[0] + r[1]) / 2, y]); } return out; };
export function restelo(ground) {
  const low = middle(ground, [[-5953.5, 134], [-5965.1, 188], [-5967.2, 240], [-5968.6, 340]]), east = middle(ground, [[-5959, 444], [-5955.9, 474], [-5952.7, 502]]), high = middle(ground, [[-5943.6, 604], [-5937.5, 656], [-5932.1, 708], [-5927.1, 760], [-5923.8, 812]]);
  const paint = [low, east, high].flatMap(p => dashes(p, 3, 5).map(path => ({ path, width: .12, wear: .5 })));
  for (let y = 576; y < 602; y += 1.15) { const r = road(ground, -5947, y); if (r) paint.push({ path: [[r[0] + .25, y], [r[0] + 2.4, y + .5]], width: .45, wear: .4 }); }      // bars along the west kerb
  for (let y = 564.6; y < 569; y += 1.1) { const r = road(ground, -5948, y); if (r) paint.push({ path: [[r[1] - 3.3 + (y - 564.6) * .3, y], [r[1] - .3, y]], width: .3, wear: .8 }); }      // rubbed bars before the tip of the island
  return { paint };
}
