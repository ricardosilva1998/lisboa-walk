// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// One of the three river buildings: the shared stretch of the riverside plus small things near by.   withThings(scene, kit, place, { files, hide, tiles, windows, iron, ...options of addStretch })
// <place>/data/things.json (from site.py): { piece of trees_lamps/kit_garden.glb: [[x, y, foot z, turn in degrees, length factor], ...] }. files: models that stand in place already. hide: our own simple shapes with these materials go while the real pieces are there. tiles: colours of the roof tiles (parts/roofs). windows: a call of parts/windows/zones.js; what it hangs on the front is there near by only. iron: call of parts/stairs/orders.js, gets data/railing.json; its railing stands near by only, its walls always.
// Only our own floor.glb is touched: the scene is shared, and the neighbours use the same material names.
import * as THREE from 'three';
import { addStretch } from '../alcantara/stretch.js';
import { retile } from '../roofs/roofs.js';
import { addStairs, join } from '../stairs/stairs.js';
export async function withThings(scene, kit, place, { files = [], hide, tiles, windows, iron, ...stretch } = {}) {
  let own, hung = [], rail; const load = async (f, how) => { const g = await kit.load(f, how); if (f === `${place}/floor.glb`) { own = g; if (tiles && !retile(g, /^riv_tiles$/, { colour: tiles, defines: kit.defines })) throw new Error(`${place}: no riv_tiles`); if (windows) { const w = windows(g, kit.defines); if (w?.isGroup) { hung = [...w.children]; hung.forEach(m => { m.visible = false; }); g.add(w); } } } return g; };
  const p = await addStretch(scene, { ...kit, load }, place, stretch);
  const read = async f => (await fetch(`/parts/${place}/data/${f}.json`)).json(), rows = await read('things'), pieces = iron && iron(await read('railing')).pieces; let mine = null, job = 0;
  const swap = near => { hung.forEach(m => { m.visible = near; }); if (hide) own.traverse(o => { if (hide.test(o.material?.name)) o.visible = !near; }); };
  const light = () => { job++; mine?.forEach(g => kit.drop(g)); mine = null; rail?.dispose(); rail = null; swap(false); p.light(); };
  const garden = async () => {
    const g = await kit.load('trees_lamps/kit_garden.glb'), sets = []; g.updateMatrixWorld(true);
    for (const [name, list] of Object.entries(rows)) { const o = g.getObjectByName(name), m = new THREE.InstancedMesh(o.geometry, o.material, list.length), T = new THREE.Object3D(); m.name = name; list.forEach(([x, y, z, turn, long = 1], i) => { T.position.set(x, z, -y); T.rotation.y = turn * Math.PI / 180; T.scale.x = long; T.updateMatrix(); m.setMatrixAt(i, T.matrix.clone().multiply(o.matrixWorld)); }); m.computeBoundingSphere(); sets.push(m); }
    g.clear(); g.add(...sets); return g; };
  return { ...p, light, walls: pieces ? [...p.walls, ...join(pieces).walls] : p.walls,
    async full(eye) { const my = ++job, [got] = await Promise.all([Promise.all([...(Object.keys(rows).length ? [garden()] : []), ...files.map(f => kit.load(f))]), p.full(eye)]); if (my !== job) return got.forEach(g => kit.drop(g)); mine = got; for (const g of got) { g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); scene.add(g); } if (pieces) rail ??= addStairs(scene, kit, pieces); swap(true); },
    dispose() { job++; mine?.forEach(g => kit.drop(g)); mine = null; rail?.dispose(); rail = null; p.dispose(); } };
}
