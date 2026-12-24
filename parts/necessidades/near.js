// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Palácio das Necessidades: palace, chapel, square with the obelisk fountain. Built by parts/arte_antiga/stand.py + site.py.
import { withThings } from '../arte_antiga/things.js';
import { necessidades } from '../windows/zones.js';
export const addNecessidades = (scene, kit) => withThings(scene, kit, 'necessidades', { trees: 'trees_lamps/trees_necessidades.glb', instead: ['plane', 'pine', 'jacaranda', 'nettle', 'olive', 'young', 'palm'], hide: /^riv_(carved|standin)$/, windows: necessidades, tiles: ['c8765a', 'b86c56'] });
