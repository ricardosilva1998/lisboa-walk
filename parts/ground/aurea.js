// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua Áurea south of Santa Justa: six worn zebra crossings at the ends of our stretches, each with its chequered row on the side away from the cross street, and the broken line in the middle (photos baixa-grid 248, 251)
//   node parts/ground/strew.check.mjs parts/aurea_south/floor.glb '^aurea_south_floor_' parts/ground/aurea.js
import { dashes, zebra } from './strew.js';
const west = y => -40.72 + (y + 198) * .0195, WIDE = 6.45, grey = { tone: [.66, .66, .67], wear: .45 };      // the asphalt's west edge, measured on floor.glb; paint driven grey
const STRETCH = [[-198.3, -253.4], [-262.8, -306.9], [-361.6, -395.9]];      // north and south end of each stretch that is aurea_south's own ground
const crossing = (y, k) => { const c = y + k * 1.95, q = y + k * 4.75, x = west(c), n = Math.floor((WIDE - .2) / .5); return [...zebra([x + .15, c], [x + WIDE - .15, c], { wide: 3.3, bar: .5, gap: .55, ...grey }), ...Array.from({ length: n }, (_, i) => { const X = west(q) + .1 + i * .5, Y = q + (i % 2 ? .2 : -.2); return { path: [[X, Y], [X + .5, Y]], width: .4, step: .5, ...grey }; })]; };
export default { paint: STRETCH.flatMap(([n, s]) => [...crossing(n, -1), ...crossing(s, 1), ...dashes([[west(n - 6) + WIDE / 2, n - 6], [west(s + 6) + WIDE / 2, s + 6]], 1, 1.2).map(path => ({ path, width: .13, ...grey }))]) };
