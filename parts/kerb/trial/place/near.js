// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Trial only, never in a package: rows of parked cars on the finished floor of another place. rows.json: { open, lines }
import { kerb } from '../kerb/kerb.js';
export async function addKerbTrial(scene, kit) {
  const { lines, open, names } = await (await fetch(new URL('./rows.json', import.meta.url))).json(); let row = null;
  return { ground: () => null, walls: [], posts: [],
    async full(eye) { const spots = city.square.town.spots; for (let i = 0; i < 200 && !spots.ground(...lines[0].line[0]); i++) await new Promise(r => setTimeout(r, 100));
      const t = performance.now(); row = kerb((x, y, top) => spots.ground(x, y, top) ?? kit.ground(x, y, top), lines, { open, names }); const t1 = performance.now(); await row.load(kit); console.log(`kerb: ${row.things.length} things, ${row.boxes.length} on wheels, placed in ${(t1 - t).toFixed(1)} ms, loaded in ${(performance.now() - t1).toFixed(0)} ms`); scene.add(row.root); row.update(eye); window.kerbRow = row; },
    light() { row?.drop(kit); row = null; }, update: eye => row?.update(eye) ?? false, dispose() { this.light(); } };
}
