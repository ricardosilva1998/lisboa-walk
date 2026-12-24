// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// steps over the whole land edge of both quays as the page itself has them (all places standing): node parts/quay/steps.mjs <site folder>
process.env.WALK = process.argv[2]; globalThis.walk = { covered: true }; globalThis.location = { search: '' };
const { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'), { readFileSync } = await import('node:fs');
for (const [n, A, B] of [['quay', [357.9, -871.4], [689.58, -898.45]], ['quay_east', [688.73, -895.57], [1695.78, -348.53]]]) {
  const o = JSON.parse(readFileSync(`parts/${n}/place.json`)).outline, i0 = o.findIndex(p => p[0] === A[0] && p[1] === A[1]), i1 = o.findIndex(p => p[0] === B[0] && p[1] === B[1]), area = o.reduce((s, [x, y], i) => { const q = o[(i + 1) % o.length]; return s + x * q[1] - q[0] * y; }, 0) > 0 ? 1 : -1; let last, k = 0, none = 0; const bad = [];
  for (let i = i0; i < i1; i++) { const [a, b] = [o[i], o[i + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = (b[1] - a[1]) / l * area, v = (a[0] - b[0]) / l * area;
    for (let s = .25; s < l; s += .5) { const x = a[0] + (b[0] - a[0]) * s / l, y = a[1] + (b[1] - a[1]) * s / l;
      if (!last || Math.hypot(x - last[0], y - last[1]) > 40) { last = [x, y]; const eye = new Vector3(x, 5, -y); let gone = 1; for (let q = 0; q < 600 && (gone || T.spots.busy || q < 60); q++) { gone = T.far.follow(eye, eye); T.spots.follow(eye, .1, q * 300, null); await new Promise(r => setTimeout(r, 5)); } for (let q = 0; q < 6; q++) for (const p of T.spots.all) p.up?.update?.(eye, 1.1); }
      const m = T.under(x - u * .05, y - v * .05)?.z, c = T.under(x + u * .05, y + v * .05)?.z; if (m == null) continue; k++; if (c == null) { none++; continue; } if (Math.abs(c - m) > .05) bad.push([x, y, c - m]); } }
  console.log(n, k, 'points, nothing beyond at', none, '| steps over 5 cm', bad.length, '| largest', bad.sort((p, q) => Math.abs(q[2]) - Math.abs(p[2])).slice(0, 10).map(p => `${p[2].toFixed(2)}@(${p[0].toFixed(1)},${p[1].toFixed(1)})`).join(' ')); }
process.exit(0);
