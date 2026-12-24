// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Centro de Congressos de Lisboa: vaulted hall, wavy canopy, glass entrance, car park. Built by parts/arte_antiga/stand.py + site.py.
import { withThings } from '../arte_antiga/things.js';
import { glaze } from '../windows/glass.js';
import { congressos } from '../windows/zones.js';
const windows = (g, defines) => { congressos(g, defines); glaze(g, { across: 200, match: /^riv_shopglass$/, defines, frame: 'white', depth: .03, room: w => w.h > 2 ? 'hall' : '' }); };      // riv_shopglass: office house, light ground floor and the long strip
export const addCongressos = (scene, kit) => withThings(scene, kit, 'congressos', { trees: 'trees_lamps/trees_congressos.glb', instead: ['plane', 'pine', 'jacaranda', 'nettle', 'olive', 'young', 'palm'], windows });
