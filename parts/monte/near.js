// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Miradouro da Senhora do Monte: terrace with stone pines, chapel, shrine, tile panel, steps down on both sides. Built by parts/arte_antiga/stand.py + site.py, trees by kit_trees.py.
import { withThings } from '../arte_antiga/things.js';
import { wearModel } from '../walls/wear.js';
export async function addMonte(scene, { ...kit }) {
  const load = kit.load; kit.load = (f, how) => load(f, f === 'monte/floor.glb' ? { ...how, dress: g => { how?.dress?.(g); wearModel(g, o => o.material?.name === 'riv_plaster' && { kind: 'plaster', much: 1.1, ground: -99, calm: .35 }); } } : how);      // rain runs on the white walls; ground -99: the foot lies between 76 and 91 m
  const p = await withThings(scene, kit, 'monte', { trees: 'monte/trees.glb', instead: ['pine', 'cypress', 'olive', 'zbush'], tiles: ['a85f48', '96503a'] });
  let hid = null; const hide = () => { const o = hid?.parent === scene ? hid : scene.children.find(q => q.name === 'martim_pines'); if (o) { o.visible = false; hid = o; } };      // Martim Moniz draws these pines too, as solid crowns for its view uphill; it may come after us or anew
  hide();
  return { ...p, full: async eye => { await p.full(eye); hide(); }, light() { p.light(); hide(); }, update(eye) { hide(); return p.update(eye); }, dispose() { if (hid) hid.visible = true; p.dispose(); } };
}
