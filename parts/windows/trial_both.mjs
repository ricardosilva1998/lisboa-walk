// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// CHROME: the test page with and without the new windows, in one place of the queue. trial_both.mjs <folder> [--glaze names] ... as parts/chiado/view.mjs
import { spawnSync } from 'node:child_process'; const [out, ...rest] = process.argv.slice(2), plain = rest.filter((a, i) => a !== '--glaze' && rest[i - 1] !== '--glaze'); let bad = 0;
for (const [n, more] of [['new', ['--windows', ...rest]], ['old', plain]]) { console.log('==', n); bad ||= spawnSync('node', ['parts/windows/trial_view.mjs', '--out', `${out}/${n}`, ...more], { stdio: 'inherit' }).status; } process.exit(bad);
