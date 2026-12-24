// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Eduardo Coelho with the newsboy. addCoelho(scene, { x, y, z, turn }) as addStatue in parts/eca/near.js; z = garden ground.
import { addStatue } from '../eca/near.js';
export const addCoelho = (scene, o = {}) => addStatue(scene, '/parts/coelho/', { x: -365, y: 244, turn: 0, ...o });
