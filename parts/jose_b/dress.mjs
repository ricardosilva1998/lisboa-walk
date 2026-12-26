// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The first floor of the yellow fronts 131-147 has round-headed windows (photo jose-07); the kit's are square: a stone filler between the arch and the square opening. After parts/nova_do_almada/dress.mjs.
const W = 1.25, H = 2.75, RISE = .5, DEEP = -.1, FACE = .075;
function piece(quads, col, kind) {      // quads: corners counterclockwise from outside, [o, y, z]
  const pos = [], nor = [], idx = [];
  for (const q of quads) { const n = pos.length / 3, [u, v] = [1, 2].map(i => q[i].map((x, k) => x - q[0][k])), c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...c) || 1; for (const p of q) { pos.push(...p); nor.push(...c.map(x => x / l)); } idx.push(n, n + 1, n + 2, n, n + 2, n + 3); }
  const n = pos.length / 3, all = v => Uint8Array.from({ length: 4 * n }, (_, i) => v[i % 4]), solid = { pos: new Float32Array(pos), nor: new Float32Array(nor), col: all(col), kind: all(kind), uv: new Uint16Array(2 * n), idx: Uint32Array.from(idx) };
  return [{ solid }, { solid }];
}
function arch() {
  const p = Array.from({ length: 13 }, (_, i) => { const t = 2 * i / 12 - 1; return [t * W / 2, H - RISE + RISE * Math.sqrt(1 - t * t)]; }), q = [];
  for (let i = 0; i + 1 < p.length; i++) { const [[a, s], [b, t]] = [p[i], p[i + 1]]; q.push([[FACE, a, s], [FACE, b, t], [FACE, b, H + .01], [FACE, a, H + .01]], [[DEEP, a, s], [DEEP, b, t], [FACE, b, t], [FACE, a, s]]); }
  return q;
}
// The strip of wall under every sill takes the plaster's colour in the kit; here the stone of the plinth. From parts/bairro_alto/near.js, not exported there.
function stoneFoot(h) {
  for (const g of [h.full, h.light]) {
    const { uv, position: p, acol, akind } = g.attributes, is = (i, x) => Math.abs(p.getX(i) - x) < .0005; let n = p.count; while (n >= 8 && is(n - 8, .102) && is(n - 3, .102) && is(n - 2, -.05)) n -= 8;
    let from = -1, lit = -1; for (let i = 0; i < n; i++) if (Math.abs(p.getX(i) - .1) < .001 && p.getZ(i) < 1.2 && acol.getW(i) > lit) { from = i; lit = acol.getW(i); } if (from < 0) continue;
    for (let i = n; i < p.count; i++) { uv.setY(i, .8 / h.wall.y); for (const a of [acol, akind]) for (let k = 0; k < a.itemSize; k++) a.array[a.itemSize * i + k] = a.array[a.itemSize * from + k]; }
  }
}
export function dress(h, P) {
  stoneFoot(h);
  if (!/^jose_W[12]$/.test(h.id)) return;
  P.jose_arch ??= piece(arch(), [...[.60, .56, .49].map(v => 255 * Math.sqrt(v)), 255], [1, 166, 0, 0]);
  const low = Math.min(...h.list.filter(q => q.name === 'fr').map(q => q.at.y));
  for (const q of [...h.list]) if (q.name === 'fr' && q.at.y < low + 1) h.list.push({ ...q, name: 'jose_arch' });
}
