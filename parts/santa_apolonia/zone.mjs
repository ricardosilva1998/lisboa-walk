// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// tools/zonecheck.mjs on another copy of the walk: ROOT=parts/santa_apolonia/cache/root (root.py). STEPS=seams,ways runs only these steps. Started by zone.py. (CHROME: slot.py sends it to the MacBook.)
import { existsSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { resolve } from 'node:path';
const root = resolve(process.env.ROOT ?? '.'); if (!existsSync(root + '/far/tiles')) throw new Error('no copy of the walk: ' + root);
const tools = new URL('../../tools/', import.meta.url), here = f => new URL('./' + f, import.meta.url), swap = (s, pairs) => pairs.reduce((s, [a, b]) => { if (s.split(a).length !== 2) throw new Error('tools have changed: ' + a); return s.replace(a, () => b); }, s);
const page = here('zone.page.run.mjs'), check = here('zone.check.run.mjs'); process.on('exit', () => [page, check].forEach(f => rmSync(f, { force: true })));
writeFileSync(page, swap(readFileSync(new URL('walkpage.mjs', tools), 'utf8'), [["cwd: new URL('..', import.meta.url).pathname", `cwd: ${JSON.stringify(root)}`], ['if (i > 600)', 'if (i > 1200)']]));
writeFileSync(check, swap(readFileSync(new URL('zonecheck.mjs', tools), 'utf8'), [["'./walkpage.mjs'", "'./zone.page.run.mjs'"], ["'./zonecheck-rules.js'", "'../../tools/zonecheck-rules.js'"],
  ["const step = async (key, work) => { ", "const step = async (key, work) => { if (process.env.STEPS && !process.env.STEPS.split(',').includes(key)) return; "]])); await import(check.href);
