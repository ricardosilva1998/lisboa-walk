// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// one place of the queue, four pages: ours (ROOT, with the pictures), ROOT2, ROOT2, ours; each runs AFTER, to compare what it measures. The word CHROME sends it to the MacBook (tools/slot.py); shot.mjs opens the Chrome
import { spawnSync } from 'node:child_process';
const args = process.argv.slice(2), shot = new URL('shot.mjs', import.meta.url).pathname, { ROOT, ROOT2 } = process.env, cut = new Set(['--cams', '--shot', '--js'].flatMap((k) => { const i = args.indexOf(k); return i < 0 ? [] : [i, i + 1]; })), bare = [...args.filter((_, n) => !cut.has(n)), '--cams', ','];
let bad = 0; for (const [i, root] of [ROOT, ROOT2, ROOT2, ROOT].entries()) { console.log('set:', root, new Date().toTimeString().slice(0, 8)); bad ||= spawnSync('node', [shot, ...i ? bare : args], { env: { ...process.env, ROOT: root }, stdio: 'inherit' }).status; }
process.exit(bad);
