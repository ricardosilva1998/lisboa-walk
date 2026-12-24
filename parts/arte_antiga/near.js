// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Museu de Arte Antiga, Jardim 9 de Abril, Largo with the fountain, the public stairs down to the avenue. Built by stand.py + site.py.
import { withThings } from '../arte_antiga/things.js';
import { fittings } from '../windows/fittings.js';
import { arteAntiga } from '../stairs/orders.js';
// the yellow street front, 24 windows a row, 1.5 m wide above and 1.6 m below; the two in the carved portals are 1.35 m and stay bare (arteAntiga() in windows/zones.js ends at x -2092, the front goes on to -2057)
const front = g => fittings(g, { match: /^riv_glass$/, depth: 0, wear: w => w.w > 1.45 && w.h > 2 && w.out[1] > .95 && w.x > -2153 && w.x < -2055 && Math.abs((w.x + 2152) * w.out[0] + (w.y + 342) * w.out[1]) < 3 ? w.z > 17 ? { frame: .22, hood: 'straight', balcony: true } : { frame: .22, lattice: true } : null });
export const addArteAntiga = (scene, kit) => withThings(scene, kit, 'arte_antiga', { trees: 'trees_lamps/trees_arte_antiga.glb', instead: ['plane', 'pine', 'jacaranda', 'nettle', 'olive', 'young', 'palm'], files: ['trees_lamps/pergola_arte_antiga.glb'], hide: /^riv_(pergola|carved|standin)$/, windows: front, iron: arteAntiga, tiles: ['c8765a', 'b86c56'] });
