// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// tools/slot.py sets CHROME and draws on the MacBook: Playwright cannot talk to that browser by pipe, so by its debugging port (as sky/usability/s5lib.mjs does).
import { chromium } from '../sky/usability/lib.mjs'; import { spawn } from 'child_process';
if (process.env.CHROME) chromium.launch = async () => {
  const kid = spawn(process.env.CHROME, ['--headless=new', '--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--no-first-run', '--window-size=1920,1200', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const url = await new Promise((ok, no) => { let t = ''; kid.stderr.on('data', d => { t += d; const m = t.match(/ws:\/\/\S+/); if (m) ok(m[0]); }); kid.on('exit', () => no(new Error(t.slice(-300)))); setTimeout(() => no(new Error('no browser ' + t.slice(-300))), 120000); });
  const b = await chromium.connectOverCDP(url), close = b.close.bind(b); b.close = async () => { await close(); kid.kill(); }; console.log('drawing on the MacBook'); return b;
};
