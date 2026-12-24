// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Bare party walls that zones asked for by house number: parts/holes/side.js makes shape and dirt, here stand the walls themselves.
//   import { blank } from '../walls/blank.js';   const wall = blank('100546805'); scene.add(wall);   and wall.removeFromParent() in dispose()
import { sideWalls } from '../holes/side.js';
const cable = (at, z, top) => ({ a: [at[0] + .03, at[1] + .025], b: [at[0] - .03, at[1] + .024], z, top, paint: '6f6c66', wear: 1.2, windows: 0, roof: false, pipe: false });      // 6 cm wide, 2.5 cm before the wall
const WALLS = {
  // Rua dos Douradores, above the low yellow house on the corner of Santa Justa (photos baixa-grid 503, 504): dull cream, no window, a pipe and two cables. Outline of the plain wall in douradores_north, 4 cm before it; the foot stands inside the low roof; at the street as high as the eave of the front (18.9), or a dark gap shows behind the front
  100546805: [{ a: [141.06, -203.40], b: [130.80, -203.14], z: 7.6, top: [[0, 18.9], [3.7, 18.9], [8.41, 21.49], [10.26, 20.53]], paint: 'd6d0c0', wear: 1.2, windows: 0, roof: false, seed: 5 }, cable([138.6, -203.338], 7.6, 18.1), cable([138.2, -203.328], 7.6, 18.3)],
};
export const blank = id => { if (!WALLS[id]) throw new Error(`parts/walls/blank.js knows no wall ${id}`); return sideWalls(WALLS[id]); };
