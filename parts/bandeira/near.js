// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Sá da Bandeira in Praça Dom Luís I. addBandeira(scene, { x, y, z, turn }) -> { group, update(camera.position) }, as addEca in parts/eca/near.js.
import { addStatue } from '/parts/eca/near.js';
export const addBandeira = (scene, o = {}) => addStatue(scene, '/parts/bandeira/', { x: -839.2, y: -509.6, z: -6.15, turn: -18.8, ...o });
