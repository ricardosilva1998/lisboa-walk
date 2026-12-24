// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The test page runs these calls with ?next. g: a loaded model, f: its file
import { glaze } from './glass.js'; import { stained, skylight } from './leadlight.js'; import { gallery } from './gallery.js'; import { ajuda, arteAntiga, belem, congressos, museum, necessidades, saoBento } from './zones.js'; export * from './zones.js';
/** For places that build their panes in the page: after everything stands */
export function later(scene, place) { if (place !== 'sao_bento') return; const g = scene.getObjectByName('sb palace'); console.warn('windows next', place, saoBento(g)); }
export function next(g, f) {
  if (f === 'congressos/floor.glb') return congressos(g);
  if (f === 'necessidades/part.glb' || f === 'arte_antiga/part.glb') { g.traverse(o => { if (o.isMesh && /standin/.test(o.material.name)) o.visible = false; }); return 0; }
  if (f === 'necessidades/floor.glb') { g.traverse(o => { if (o.isMesh && /standin/.test(o.material.name)) o.visible = false; }); const all = necessidades(g); glaze(g, { across: 60, match: /^riv_glass$/, frame: 'white', stone: .12 }); g.add(all); return all.children.map(m => m.count).join(); }
  if (f === 'ajuda/palace.glb') return ajuda(g);
  if (f === 'belem_palace/near.glb') return belem(g) + museum(g);
  if (f === 'arte_antiga/floor.glb') { g.traverse(o => { if (o.isMesh && /standin/.test(o.material.name)) o.visible = false; }); const all = arteAntiga(g); glaze(g, { across: 60, match: /^riv_glass$/, frame: 'white', stone: .12 }); g.add(all); return all.children.map(m => m.count).join(); }
  if (f === 'santo_antao/inside.glb') return stained(g, { match: /^sa_pane(_red)?$/ });      // stand-in: their panes of today, bars and all
  if (f === 'santo_antao/outside.glb') return skylight(g);
  if (f === 'sao_carlos/big.glb') { g.traverse(o => { if (o.isMesh && o.material.name === 'sc_leafgreen') o.visible = false; }); g.add(gallery()); return 1; }      // their old bars still stand in the gate and before the shutters
  return glaze(g, { across: 60, match: /^riv_glass$/, frame: 'wine', sash: 'white', grid: [4, 6], stone: .12 });      // small panes, on Rocha's houses
}
