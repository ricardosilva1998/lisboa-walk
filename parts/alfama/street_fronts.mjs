// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/alfama/street_fronts.mjs      what the house tool makes of our plain fronts -> data/street.json, read by street.py (Blender has no JavaScript). Run after rows.py
import { readFileSync, writeFileSync } from 'node:fs';
import { prepare, bender } from '../chiado/rows.js';
import { hex } from '../../city/build.js';
const here = new URL(`../${process.argv[2] ?? 'alfama'}/`, import.meta.url), json = p => JSON.parse(readFileSync(new URL(p, here))), near = json('data/street_near.json'), r = v => Array.isArray(v) ? v.map(r) : typeof v === 'number' ? Math.round(v * 1000) / 1000 : v;
const out = prepare(json('data/houses.json')).filter(f => f.id in near).map(f => ({ id: f.id, s: near[f.id].s ?? near[f.id], part: near[f.id].part, a: f.a, b: f.b, L: f.L, z: f.z, base: f.base, band: f.band, eave: f.eave, knots: bender(f).knots, shops: f.shops.map(s => s.slice(0, 4)), bays: f.bays, floors: f.floors, strings: f.strings ?? [], wear: f.wear, pipe: f.pipe, lane: !!f.lane, ground: f.ground, tiles: f.tiles ?? null, no: f.no, plaster: hex(f.plaster, .76), corner: f.corner ?? [false, false] }));
if (out.length < 30) throw new Error(`only ${out.length} fronts: run rows.py first`);
writeFileSync(new URL('data/street.json', here), JSON.stringify(r(out))); console.log(out.length, 'fronts,', out.reduce((n, f) => n + f.shops.length, 0), 'openings');
