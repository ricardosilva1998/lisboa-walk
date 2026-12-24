// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Shop bays that rows.js itself turns into a shallow `display` window (a room there would come out of another front): [[front, number of the bay], ...].   node parts/fanqueiros/flat.mjs < houses.json
import { readFileSync } from 'node:fs'; import { prepare } from '../chiado/rows.js';
const H = JSON.parse(readFileSync(0)), L = prepare(structuredClone(H)); console.log(JSON.stringify(H.flatMap((h, i) => h.shops.flatMap((s, k) => L[i].shops[k][3] === 'display' && s[3] !== 'display' ? [[h.id, k]] : []))));
