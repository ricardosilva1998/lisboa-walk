// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Mégane from Rossio to the river in one package, on the MacBook: ROOT=<site> python3 tools/slot.py --pics node parts/sky/pack/drive-run.mjs <name>      (CHROME)   = tools/pc/drive.mjs, results in tools/pc/results/<name>*
import { URL0 } from '../usability/lib.mjs'; import { spawn } from 'node:child_process';
const k = spawn('node', [new URL('../../../tools/pc/drive.mjs', import.meta.url).pathname, 'drive', process.argv[2], URL0], { stdio: 'inherit', env: { ...process.env, HEADLESS: '1' } }); k.on('exit', c => process.exit(c ?? 1));
