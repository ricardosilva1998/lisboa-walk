// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Window calls of single places, one line each for their near.js. g: the loaded model (Object3D) with the panes; defines: kit.defines. Usage: import { ajuda } from '../windows/zones.js'
import { glaze } from './glass.js'; import { fittings } from './fittings.js';
/** Santos: ground floors of the plain blocks are the only openings 2.1 m wide and 2.6 or 3.1 m high */
/** Arte Antiga: the yellow street front, lattice below, balconies above. Its panes stand on the wall: depth 0. Call before glaze() */
export const arteAntiga = g => fittings(g, { match: /^riv_glass$/, depth: 0, wear: w => w.out[1] > .95 && Math.abs((w.x + 2152) * w.out[0] + (w.y + 342) * w.out[1]) < 3 && w.x > -2153 && w.x < -2092 && w.h > 2 && !(w.z > 17 && [-2097.6, -2125.3].some(x => Math.abs(w.x - x) < 1)) ? w.z > 17 ? { frame: .22, hood: 'straight', balcony: true } : { frame: .22, lattice: true } : null });
/** Coach museum: a drawn bright hall behind the entrance (one pane per bay), real green glass in the annex above the street, whose boxes stand open inside */
export const museum = (g, defines = {}) => glaze(g, { across: 60, match: /^belemp_shopglass_hall$/, defines, room: 'hall' }) + glaze(g, { across: 60, match: /^belemp_shopglass_museum$/, defines, clear: 'green' });
/** Palace of Belem: white sashes in a dark green outer frame */
export const belem = (g, defines = {}) => glaze(g, { across: 60, match: /^belemp_glass_palace$/, defines, frame: 'green' });
/** Ajuda: four panes across, one about 65 cm high, white in a dark red frame, a dark red bar above the fourth row */
export const ajuda = (g, defines = {}) => glaze(g, { across: 60, match: /^ajuda_palace_glass$/, defines, frame: 'wine', sash: 'white', grid: [4, .65], rail: true, depth: .03 });
/** Sao Bento: brown wood all over, black iron lattice before the cellar holes; plain dark metal in the building of 1999 (its windows are 2.3 and 2.6 m wide). g: the group with the mesh of panes */
export const saoBento = (g, defines = {}) => { const all = fittings(g, { match: /^sao_bento_pane$/, depth: .2, wear: w => w.z < 20.8 && w.w < .8 ? { lattice: true } : null }), n = glaze(g, { across: 60, match: /^sao_bento_pane$/, defines, frame: w => w.w > 2.2 ? 'iron' : 'brown', sash: 'same', depth: .03 }); g.add(all); return n; };
/** Congressos: 21 bays of the entrance, thin grey frames, a bright empty hall */
export const congressos = (g, defines = {}) => glaze(g, { across: 200, match: /^riv_hallglass$/, defines, frame: 'iron', sash: 'same', grid: [2, 4], room: 'hall', depth: .03 });
/** Necessidades, pink front: the only panes 3.3 m high with their foot at 22.25; below them 2.5 m high at 18.15. Before glaze() */
export const necessidades = g => fittings(g, { match: /^riv_glass$/, depth: 0, wear: w => w.h > 3.2 && w.h < 3.4 && Math.abs(w.z - 22.25) < .08 ? { frame: .22, hood: 'pointed', balcony: Math.hypot(w.x + 2856, w.y - 83.1) > 2, louvres: .35 } : Math.abs(w.h - 2.5) < .06 && Math.abs(w.z - 18.15) < .08 ? { frame: .22, louvres: .6 } : null });
