// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/walls/stony.check.mjs
import assert from 'node:assert'; import fs from 'node:fs'; import { stony } from './stony.js';
for (const p of ['crucifixo', 'sapateiros_south']) { const was = JSON.parse(fs.readFileSync(new URL(`../${p}/data/houses.json`, import.meta.url))), copy = JSON.stringify(was), now = stony(was), by = new Map(), n = {}; assert.equal(JSON.stringify(was), copy, 'the list itself is changed');
  for (const f of now) { const id = f.id.replace(/_.*/, ''); if (f.ground !== 'granite') { assert(/^[0-9a-f]{6}$/.test(f.stone)); n[f.stone] = (n[f.stone] ?? 0) + 1; } const same = by.get(id); if (same && same.plaster === f.plaster) assert.equal(same.stone, f.stone, `two stones on house ${id}`); by.set(id, f); } assert(Object.keys(n).length > 1);
  console.log('ok', p, n, 'plaster to the pavement', was.filter(f => f.ground === 'plaster').length, '->', now.filter(f => f.ground === 'plaster').length); }
