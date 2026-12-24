// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/sao_carlos/pack.mjs      last step of every build: <name>.glb -> <name>_public.glb, with the packer of parts/restauradores (form: parts/lavra/pack.mjs).
// shortcut: that file knows only its own folder, so a copy pointed at ours runs from cache/; drop this once it takes a folder
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import assert from 'node:assert';
const here = new URL('.', import.meta.url).pathname, text = readFileSync(here + '../restauradores/pack.mjs', 'utf8'), old = "HERE = new URL('.', import.meta.url).pathname";
assert(text.includes(old), 'parts/restauradores/pack.mjs has changed');
writeFileSync(here + 'cache/pack_here.mjs', text.replace(old, 'HERE = ' + JSON.stringify(here)));
execFileSync('node', [here + 'cache/pack_here.mjs', ...process.argv.slice(2)], { stdio: 'inherit' });
