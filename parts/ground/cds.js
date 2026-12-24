// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The raised stone table between the station and the river terminal, the red lane along the station's kerb, covers and mended asphalt (photos cais-do-sodre 24, 27, 197). feet: the loaded floor.glb. Check: node parts/ground/areas.check.mjs
// Estimated: the red lane beyond x -722 (the photo ends there), where the covers and mended pieces lie.
import { dashes, parallel, round } from './strew.js';
const ROAD = /_asphalt$/, FLOOR = /_(asphalt|calcada)$/, NORTH = [[-764, -715.12], [-756, -717.96], [-748, -720.92], [-741, -723.52], [-733, -726.88], [-730.8, -727.8]], SOUTH = [[-767, -729.65], [-756, -733.64], [-748, -736.56], [-741, -738.2], [-735.9, -739.25]], EAST = [[-730.6, -727.9], [-720.4, -732.2], [-671, -746.05]];
const TABLE = [[-726.9, -718.3], [-741.6, -754.3]], LANE = 3.4, white = { wear: .5, step: 1 };      // TABLE: its east edge, from the station's wall over the island's tip to the terminal's corner
export function cds(ground, feet) {
  const off = m => parallel(EAST, -m), a = off(.04), b = off(LANE), at = (s, m) => { const [p, q] = off(m).slice(1), l = Math.hypot(q[0] - p[0], q[1] - p[1]); return [p[0] + (q[0] - p[0]) * s / l, p[1] + (q[1] - p[1]) * s / l]; };
  b[0] = [-731.9, -730.9]; const line = m => { const p = off(m); p[0] = [-730.6 - .39 * m - .1, -727.8 - .92 * m]; return p; };      // the lane begins at the table's slanting edge
  const stone = area => ({ area, of: feet, only: FLOOR, turn: -.38 }), cover = ([x, y], r = .36) => ({ area: round(x, y, r), of: feet, only: FLOOR, lift: .012 }), mend = (s, m, long, wide, t) => ({ area: [at(s, m), at(s + long, m), at(s + long, m + wide), at(s, m + wide)], of: feet, only: ROAD, tone: [t, t, t] }), red = i => ({ area: [a[i], a[i + 1], b[i + 1], b[i]], of: feet, only: ROAD, tone: [.98, .33, .43], turn: -.27 });
  return {
    square: [stone([[-770, -712.2], [-763.9, -712.8], [-754.6, -715.3], [-754.6, -753.4], [-770, -751.8]]), stone([[-754.6, -715.3], [-752.4, -709.6], ...TABLE, [-754.6, -753.4]])],
    kerb: [{ path: parallel(NORTH, .2), width: .3, step: .5, lift: .012 }, { path: parallel(SOUTH, -.18), width: .24, step: .5, lift: .012 }, { path: [[-730.8, -728], [-735.7, -739]], width: .25, lift: .012, tone: [.8, .74, .66] }],
    asphalt: [red(0), red(1), mend(4, 6.2, 3.4, 1.4, .62), mend(13, 5.4, 1.6, 2.2, 1.35), mend(19, 7.3, 6.5, .7, .7), mend(31, 5.6, 2.2, 1.8, .6), mend(40, 6.8, 4, 1.1, 1.3)],
    paint: [{ path: line(LANE + .1), width: .13, ...white }, { path: line(LANE + 1.15), width: .13, ...white }, ...dashes(line(LANE + .62), 1.3, 2.4, 1).map(path => ({ path, width: .4, ...white }))],
    rail: [cover([-744.5, -734.2]), cover([-738.9, -736.4]), cover([-752.5, -743.6], .42), cover([-747.8, -725.4]), cover(at(9, 6.9)), cover(at(28, 7)), cover([-745, -716.5])],
  };
}
