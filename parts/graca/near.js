// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Miradouro da Graça: terrace with stone pines on the yellow wall, church front, entrance with bell tower, garden with pond and two stairs. Built by parts/arte_antiga/stand.py + site.py, trees by ../monte/kit_trees.py.
import { withThings } from '../arte_antiga/things.js';
import { wearModel } from '../walls/wear.js';
export async function addGraca(scene, { ...kit }) {
  const load = kit.load; kit.load = (f, how) => load(f, f === 'graca/floor.glb' ? { ...how, dress: g => { how?.dress?.(g); wearModel(g, o => o.material?.name === 'riv_plaster' && { kind: 'plaster', much: 1.1, ground: -99, calm: .35 }); } } : how);      // rain runs on the yellow wall; ground -99: its foot lies between 64 and 70 m
  return withThings(scene, kit, 'graca', { trees: 'graca/trees.glb', instead: ['pine', 'celtis', 'zbush'], tiles: ['a85f48', '96503a'] });
}
