// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/baixa_cross/lamp.mjs      the shared wall lantern (city/pieces.py lamp()) as plain points, for look.py -> cache/lamp.json
import { readFileSync, writeFileSync } from 'node:fs'; import { loadPieces } from '../../city/build.js';
const root = new URL('../..', import.meta.url).pathname, P = await loadPieces(async (u, as) => as === 'json' ? JSON.parse(readFileSync(root + u)) : new Blob([readFileSync(root + u)])), { pos, idx } = P.lamp[0].solid;
writeFileSync(new URL('cache/lamp.json', import.meta.url), JSON.stringify({ pos: [...pos].map(v => +v.toFixed(4)), idx: [...idx] })); console.log(idx.length / 3, 'triangles');
