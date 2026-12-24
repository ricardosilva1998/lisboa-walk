// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Import first: ends this script when it holds more than MAXGB (default 4). node's --max-old-space-size does not count typed arrays, and ps hides what was swapped out; `external` counts them.
// shortcut: looks once a second and only while the script waits for something; a long loop without `await` calls check() itself.
const most = +(process.env.MAXGB ?? 4); export const held = () => { const m = process.memoryUsage(); return (m.rss + m.external) / 1e9; };
let top = 0; export const check = () => { const g = held(); top = Math.max(top, g); if (g > most) { console.log(`STOPPED: ${g.toFixed(1)} GB held, limit ${most} GB. Result not complete.`); process.exit(3); } };
setInterval(check, 1000).unref(); process.on('exit', () => console.log(`   memory: at most ${Math.max(top, held()).toFixed(1)} GB`));
