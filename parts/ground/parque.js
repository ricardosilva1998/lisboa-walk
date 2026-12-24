// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The thin dark lines along the two wide walks of Parque Eduardo VII (photo parque-332): pairs of 12 cm, along the outer edge of `plan.json` r9226142. Where exactly each pair lies is read from one photo.   node parts/ground/strew.check.mjs parts/parque/floor.glb '^parque_floor_' parts/ground/parque.js
import { parallel } from './strew.js';
const EAST = [[-470.5, 1633.13], [-506.72, 1757.89], [-535.93, 1857.08], [-564.37, 1955.86], [-593.79, 2056.04], [-629.62, 2178.39]], WEST = [[-572.17, 1616.37], [-606.08, 1732.59], [-634.08, 1829.14], [-661.22, 1922.43], [-689.06, 2017.78], [-727.33, 2149.59]];
const pairs = (edge, side) => [4, 4.5, 14, 14.5].map(off => ({ path: parallel(edge, side * off), width: .12, tone: [1.9, 1.85, 1.75], step: 2 }));
export default { basalt: [...pairs(EAST, 1), ...pairs(WEST, -1)] };
