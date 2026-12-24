// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Shop openings of the simple corner houses lie on farMesh()'s dark openings: node parts/baixa_cross/shopfaces.check.mjs
import { readFileSync } from 'node:fs'; import * as THREE from 'three'; import { addRows } from '../chiado/rows.js'; import { shopfaces } from './cross.js';
for (const z of ['cross_justa', 'cross_vitoria']) { const rows = addRows(new THREE.Scene(), JSON.parse(readFileSync(new URL(`../${z}/data/houses.json`, import.meta.url))), { street: 9, windows: 9 }), m = shopfaces(rows, {}), P = m.geometry.attributes.position; let bad = 0; for (const v of P.array) if (!Number.isFinite(v)) bad++; if (bad || P.count < 100) throw new Error(z + ' bad corners'); console.log(z, rows.list.reduce((n, f) => n + f.shops.length, 0), 'openings', P.count / 3, 'triangles, normals', rows.list.map((f, i) => i).length); }
process.exit(0);
