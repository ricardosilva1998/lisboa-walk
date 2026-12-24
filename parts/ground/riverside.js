// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What the ground team lays on the port's floors (rocha, alcantara, junqueira, congressos), for spread() in strew.js, and how old those floors are, for age(). Used by parts/alcantara/stretch.js. Photos: reference/refs/riverside 200, 564, 806, 1176, 1252
import { dashes, parallel, zebra } from './strew.js';
const A = -5.05 * Math.PI / 180, U = [Math.cos(A), Math.sin(A)], V = [-Math.sin(A), Math.cos(A)], from = ([x, y]) => (a, b) => [x + a * U[0] + b * V[0], y + a * U[1] + b * V[1]];      // the port's own directions: along the quay, away from the river
const coast = x => -463 - .0884 * (x + 4990), bank = parallel([[-4985, coast(-4985)], [-3875, coast(-3875)]], 0), along = off => parallel(bank, off), white = { tone: [1, 1, 1], wear: .3 }, studs = off => dashes(along(off), .12, 1.4).map(path => ({ path, width: .12, tone: [1.1, 1.1, 1.1] }));
const rocha = from([-2274.05, -663.94]), alcantara = from([-3396.47, -584.02]), dock = parallel([[-1974.8, -576.3], [-1859, -587.1]], 8.3);      // the middle of each station's front
const bays = (y, x0, x1) => { const at = (a, b) => ({ path: [a, b], width: .12, ...white, step: 2.5 }), out = [5, 0, -5].map(o => at([x0, y + o], [x1, y + o])); for (let x = x0; x <= x1 + .01; x += 2.5) out.push(at([x, y + 5], [x, y]), at([x, y], [x, y - 5])); return out; };      // two rows of a car park back to back, 2.5 x 5 m each
export const LISTS = {
  rocha: {
    paint: [...zebra(rocha(0, 6), rocha(0, 22), { ...white, wide: 4, bar: .5, gap: .6 }), { path: [rocha(6.5, 5), rocha(6.5, 28)], width: .35, ...white }, { path: [rocha(-24, 5.2), rocha(-4, 5.2)], width: .15, ...white },
      ...[0, 1, 2, 3, 4, 5, 6, 7].map(i => ({ path: [[-1668 - 5 * i, -518], [-1668 - 5 * i, -513]], width: .12, wear: .8 }))],      // rubbed-out bays before the painted warehouse
    rail: [0, 5.5].flatMap(o => [-.05, .05].map(e => ({ path: parallel(dock, o + e), width: .04, step: 4 }))),      // old crane rails sunk in the quay, two irons with the groove between them
  },
  alcantara: {
    worn: [{ path: [alcantara(-42, 21), alcantara(44, 21)], width: 22, tone: [1.25, 1.22, 1.15], step: 4 }],
    paint: [...zebra(alcantara(0, 11), alcantara(0, 30), { ...white, wide: 4, top: 0 }), { path: [alcantara(-22, 16), alcantara(-6, 16)], width: .12, tone: [1.1, .72, .12], wear: .5 }],
  },
  junqueira: {
    pale: [{ path: along(6.2), width: 3.2, step: 3 }],
    kerb: [{ path: along(3.75), width: .85, tone: [1.05, 1.02, .95], step: 3 }, { path: along(11.2), width: .3, step: 3 }],
    asphalt: [{ path: along(9.52), width: 3.05, tone: [.42, .42, .44], step: 3 }],
    paint: [...studs(8.3), ...studs(10.75)],
  },
  congressos: { paint: [-362, -378, -394, -410].flatMap(y => bays(y, -4128, -4055.5)) },      // photo congressos-9: rows east to west, a line at both ends and in the middle
};
export const AGE = { rocha: [{ only: /^riv_floor_yard$/, turn: -5, tar: .8, puddles: .6, oil: .5, sunk: .5 }], alcantara: [{ only: /^riv_floor_yard$/, turn: -5, tar: .35, oil: .6, sunk: .5 }], junqueira: [{ only: /^riv_floor_bank$/, tide: -9.6, moss: .5, sunk: .3 }], congressos: [{ only: /^riv_floor_concrete$/, sunk: .5, puddles: .4, oil: .5, moss: .3 }] };
