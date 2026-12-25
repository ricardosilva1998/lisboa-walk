// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// near.js for the test page's pictures with the walk's own viewing distance (app/game.js: 60 km; view.html stops at 1.5 km and shows a grey band in place of the far sea): view.mjs --near look.js
import { addCoast as add } from './near.js';
export async function addCoast(scene, kit) { scene.onBeforeRender = (r, s, c) => { if (c.far < 60000) { c.far = 60000; c.updateProjectionMatrix(); } }; return add(scene, kit); }
