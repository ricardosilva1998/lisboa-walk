// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Balcony railings of the shared house pieces (city/shared/pieces.bin.gz) that keep their bars from every side. Pure, no three.js.
// Before: from the second level on every bar was a flat strip parallel to the wall, so along the street one saw it edge-on: nothing; and the two ends of a balcony had no bars.
//   bars(P)          once after loadPieces(): bars of the second level as wedges (4 triangles each, as before), bars at the ends, matte iron
//   sides(veil, y)   third level, the sheet with holes: a sheet at both ends too
//   leaning(material, what)   the sheets close up at a flat angle as the wedges do, to 55 % at most, so that some wall shows through
const RAIL = /^(run|bal|bow)_/, WIDE = { bars: .022, lace: .028, turned: .035, wide: .028 }, GAP = .115, DEEP = .010;      // DEEP: less than a real rod, whose row closes to solid black along the street (Avenida, 23 December)
const parts = d => { const up = Array.from({ length: d.pos.length / 3 }, (_, i) => i), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, out = new Map(); for (let t = 0; t < d.idx.length; t += 3) { const a = root(d.idx[t]); up[root(d.idx[t + 1])] = a; up[root(d.idx[t + 2])] = a; } for (let t = 0; t < d.idx.length; t += 3) { const r = root(d.idx[t]); out.has(r) ? out.get(r).push(t) : out.set(r, [t]); } return [...out.values()]; };
const box = (d, L) => { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const t of L) for (let k = 0; k < 3; k++) for (let c = 0; c < 3; c++) { const v = d.pos[3 * d.idx[t + k] + c]; lo[c] = Math.min(lo[c], v); hi[c] = Math.max(hi[c], v); } return [lo, hi]; };
const grown = (a, more) => { const out = new a.constructor(a.length + more.length); out.set(a); out.set(more, a.length); return out; };

export function bars(P) {
  for (const name of Object.keys(P)) if (RAIL.test(name) && Array.isArray(P[name]) && P[name][1]) {
    const d = P[name][1].solid, w = WIDE[name.split('_')[1]] ?? WIDE.bars, keep = [], rods = new Map();
    for (const L of parts(d)) { const [lo, hi] = box(d, L), thin = hi[0] - lo[0] < .002 && hi[1] - lo[1] < .06 && hi[2] - lo[2] > .8; if (!thin) { for (const t of L) keep.push(d.idx[t], d.idx[t + 1], d.idx[t + 2]); continue; }
      const y = (lo[1] + hi[1]) / 2, key = Math.round(y * 200), i = d.idx[L[0]]; if (!rods.has(key)) rods.set(key, { x: hi[0], y, z0: lo[2], z1: hi[2], i }); }
    if (!rods.size) throw new Error(`stairs: no bars found in the piece "${name}" (city/shared/pieces.json)`);
    const s = { pos: [], nor: [], col: [], kind: [], uv: [] }, n0 = d.pos.length / 3, rod = (x, y, nx, ny, { z0, z1, i }) => { for (const e of [-1, 1]) {      // a wedge: its edge towards (nx, ny), two faces, DEEP deep
      const foot = [x - nx * DEEP - ny * e * w / 2, y - ny * DEEP + nx * e * w / 2], n = [e * -ny * DEEP + nx * w / 2, e * nx * DEEP + ny * w / 2], l = Math.hypot(...n), [a, b] = e < 0 ? [foot, [x, y]] : [[x, y], foot], q = n0 + s.pos.length / 3;
      s.pos.push(...a, z0, ...b, z0, ...b, z1, ...a, z1); for (let k = 0; k < 4; k++) { s.nor.push(n[0] / l, n[1] / l, 0); s.col.push(...d.col.slice(4 * i, 4 * i + 4)); s.kind.push(...d.kind.slice(4 * i, 4 * i + 4)); s.uv.push(0, 0); } keep.push(q, q + 1, q + 2, q, q + 2, q + 3); } };
    let all = [...rods.values()].sort((a, b) => a.y - b.y); if (name.endsWith('turned')) all = all.flatMap((r, i) => i ? [{ ...r, x: (r.x + all[i - 1].x) / 2, y: (r.y + all[i - 1].y) / 2 }, r] : [r]);      // only every second turned bar was there
    for (const r of all) rod(r.x, r.y, 1, 0, r);
    if (!name.startsWith('run_')) for (const [r, ny] of [[all[0], -1], [all.at(-1), 1]]) for (let x = r.x - GAP; x > .06; x -= GAP) rod(x, r.y, 0, ny, r);      // a run has its ends as pieces of their own
    P[name][1] = { ...P[name][1], solid: { ...d, ...Object.fromEntries(Object.entries(s).map(([k, v]) => [k, grown(d[k], v)])), idx: Uint32Array.from(keep) } };
    for (const l of P[name]) for (let k = l.solid?.kind, i = 0; i < k?.length; i += 4) if (k[i + 3]) k[i + 1] = Math.max(k[i + 1], 200);      // smooth iron mirrored the sky at a flat angle: pale before a wall, blue before the sky
  }
  return P;
}
export function sides(veil, name) {
  if (!name.startsWith('bal_')) return veil; const p = veil.pos, x = p[0], out = { ...veil }, n = p.length / 3, s = { pos: [], nor: [], col: [], kind: [], uv: [] }, idx = [...veil.idx];
  for (const [y, e] of [[p[1], -1], [p[4], 1]]) { const q = n + s.pos.length / 3, [a, b] = e < 0 ? [.02, x] : [x, .02]; s.pos.push(a, y, 0, b, y, 0, b, y, 1, a, y, 1); for (let k = 0; k < 4; k++) { s.nor.push(0, e, 0); s.col.push(...veil.col.slice(0, 4)); s.kind.push(...veil.kind.slice(0, 4)); s.uv.push(0, 0); } idx.push(q, q + 1, q + 2, q, q + 2, q + 3); }
  for (const k in s) out[k] = grown(veil[k], s[k]); out.idx = Uint32Array.from(idx); return out;
}
export const lean = (a, most = .55) => `max(${a}, min(${most}, ${a} * (.5 + .45 * sqrt(1. / pow(max(.08, abs(dot(normalize(vViewPosition), normalize(vNormal)))), 2.) - 1.))))`;
const WHERE = { veil: ['> vCol.a) discard;', `> ${lean('vCol.a')}) discard;`], picture: ['#include <map_fragment>', `#include <map_fragment>\n diffuseColor.a = ${lean('diffuseColor.a')};`] };
export function leaning(m, what) {
  const [a, b] = WHERE[what], was = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => key + 'lean';
  m.onBeforeCompile = (s, r) => { was.call(m, s, r); const t = s.fragmentShader.replace(a, b); if (t === s.fragmentShader) throw new Error(`stairs: shader of the far railing changed (${what})`); s.fragmentShader = t; }; return m;
}
