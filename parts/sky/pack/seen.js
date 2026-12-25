// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// EXTRA for drive/cache/pcset/drive.mjs: four times a second while driving, where the car is and which places are loaded (up, real) and shown in full. Read by ahead.py out of R.extra
{ const t0 = performance.now(), L = window.__extra = []; let was = '';
  setInterval(() => { const w = window.walk, c = w?.car; if (!c?.inside) return; const a = window.city?.square?.town?.spots?.all; if (!a) return; const { car } = c, l = k => a.filter(p => p[k]).map(p => p.folder).sort().join(' '), s = [l('up'), l('real'), l('full'), a.find(p => p.turning)?.folder ?? ''];
    L.push([Math.round(performance.now() - t0), +car.p[0].toFixed(1), +car.p[1].toFixed(1), +car.heading().toFixed(2), +(car.speed * 3.6).toFixed(0), ...(s.join('|') === was ? [] : s)]); was = s.join('|'); }, 250); }
