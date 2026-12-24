// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Ground floors of stone that one can tell from the plaster above, for house lists whose stone is all one pale tone (Rua do Crucifixo, Sapateiros south; photos baixa-grid 450, 472, 565). No data to build again:
//   import { stony } from '../walls/stony.js';   addRows(scene, stony(houses), { street: 8, wear: 1 })
const STONE = ['cfc6b4', 'bfb6a5', 'aaa396', 'cbb894'], PLASTER_FOOT = 3;      // pale, grey, dark grey, ochre limestone; one of three houses plastered down to the pavement stays so
const bright = h => [0, 2, 4].reduce((s, i, k) => s + parseInt(h.slice(i, i + 2), 16) * [.3, .59, .11][k], 0), number = s => [...s].reduce((a, c) => Math.imul(a, 31) + c.charCodeAt(0) | 0, 7) >>> 0;
export const stony = houses => houses.map(f => {
  if (f.stone || f.ground === 'granite') return f; const k = number(f.id.replace(/_.*/, '')), far = STONE.filter(s => Math.abs(bright(s) - bright(f.plaster)) > 15);      // one number for all fronts of a house
  return { ...f, stone: far[k % far.length] ?? STONE[2], ground: f.ground === 'plaster' && k % PLASTER_FOOT ? '' : f.ground };
});
