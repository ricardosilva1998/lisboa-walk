// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What ran in the longest frames of the pause walk (PROFILE=1 in walkview.mjs; method of parts/sky/cache/w/stop.mjs): own time and time with callees per function, in ms
export function longest(P, F, mark, n = 8) {
  const N = new Map(P.nodes.map(q => [q.id, q])), up = new Map(P.nodes.flatMap(q => (q.children ?? []).map(c => [c, q.id])));
  let t = P.startTime; const S = P.samples.map((id, i) => [(t += P.timeDeltas[i]) / 1000, id, P.timeDeltas[i] / 1000]), at = S.find(([, id]) => N.get(id).callFrame.functionName.includes('markSpin')); if (!at) throw new Error('no mark in the profile');
  const off = at[0] - mark, name = f => `${f.functionName || '?'} ${f.url.split('/').slice(-2).join('/')}:${f.lineNumber + 1}`, top = (m, k) => [...m].sort((a, b) => b[1] - a[1]).slice(0, k).map(([f, ms]) => `${Math.round(ms)} ${f}`).join(' | ');
  return F.filter(f => f[0] > 150).sort((a, b) => b[0] - a[0]).slice(0, n).map(([dt, x, y, end, shaders, pictures], _, all) => { const self = new Map(), way = new Map(), before = F[F.findIndex(f => f[3] === end) - 1] ?? [];
    for (const [s, id, ms] of S) { if (s - off < end - dt || s - off > end) continue; const f = name(N.get(id).callFrame); self.set(f, (self.get(f) ?? 0) + ms); const seen = new Set(); for (let i = id; i; i = up.get(i)) { const g = name(N.get(i).callFrame); if (!seen.has(g)) { seen.add(g); way.set(g, (way.get(g) ?? 0) + ms); } } }
    return `PROFILE ${Math.round(dt)} ms at ${Math.round(x)},${Math.round(y)} | shaders ${before[4]}>${shaders}, pictures ${before[5]}>${pictures}\n   own: ${top(self, 12)}\n   with callees: ${top(way, 30)}`; });
}
if (process.argv[1] === new URL(import.meta.url).pathname) {      // self-check: 100 samples of 10 ms, work() runs from 500 to 800
  const f = functionName => ({ functionName, url: 'a/b.js', lineNumber: 0 }), P = { startTime: 0, nodes: [{ id: 1, callFrame: f('(root)'), children: [2, 3] }, { id: 2, callFrame: f('window.markSpin') }, { id: 3, callFrame: f('work') }], samples: [], timeDeltas: [] };
  for (let i = 1; i <= 100; i++) { P.samples.push(i <= 5 ? 2 : i > 50 && i <= 80 ? 3 : 1); P.timeDeltas.push(10000); }
  const [r] = longest(P, [[16, 0, 0, 1490, 1, 1], [300, 5, 6, 1800, 3, 1]], 1010); if (!/300 ms at 5,6 \| shaders 1>3/.test(r) || !/own: (290|300) work/.test(r)) throw new Error(r); console.log('ok');
}
