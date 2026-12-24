// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Paved cross streets of the Baixa: flat pale stones and a dark band along each side, iron drains in the middle (photo baixa-grid 962), for spread() in strew.js
import { parallel } from './strew.js';
export function street(north, south, drains = []) {      // the two house lines, both from west to east; drains: metres from the west end
  const side = (line, k) => ({ kerb: { path: parallel(line, k * 1.6), width: .36, tone: [1.05, 1, .92] }, basalt: { path: parallel(line, k * 1.97), width: .36, tone: [.9, .9, .9] } }), [n, s] = [side(north, -1), side(south, 1)], mid = north.map((p, i) => [(p[0] + south[i][0]) / 2, (p[1] + south[i][1]) / 2]), l = Math.hypot(mid[1][0] - mid[0][0], mid[1][1] - mid[0][1]), u = [(mid[1][0] - mid[0][0]) / l, (mid[1][1] - mid[0][1]) / l];
  return { kerb: [n.kerb, s.kerb], basalt: [n.basalt, s.basalt], rail: drains.flatMap(d => Array.from({ length: 12 }, (_, i) => { const t = d + (i - 5.5) * .075, p = [mid[0][0] + u[0] * t, mid[0][1] + u[1] * t]; return { path: [[p[0] + u[1] * .2, p[1] - u[0] * .2], [p[0] - u[1] * .2, p[1] + u[0] * .2]], width: .045, tone: [.6, .6, .6] }; })) };
}
const join = (...all) => all.reduce((a, b) => { for (const k in b) (a[k] ??= []).push(...b[k]); return a; }, {});
export const LISTS = {
  cross_justa: join(street([[-30.3, -172.9], [-8.1, -173.1]], [[-30.3, -182.25], [-8.1, -182.55]], [5, 16]), street([[8.1, -173.3], [12.2, -173.4]], [[8.1, -182.8], [12.2, -182.85]])),
  cross_assuncao: join(street([[-34.5, -253.9], [-4.2, -254.1]], [[-32, -263.1], [-4.2, -263.3]], [6, 20]), street([[2.2, -254.2], [11.8, -254.3]], [[2.2, -263.3], [11.8, -263.4]])),
};
