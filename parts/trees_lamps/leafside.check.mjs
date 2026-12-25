// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The shader line of leafside.py, worked out on paper: for a card seen from any side, drawn either way round, the lit side is the one its normal points to; for a card drawn the right way round the answer equals gl_FrontFacing.   node parts/trees_lamps/leafside.check.mjs
import assert from 'node:assert/strict';
const r = () => Math.random() * 2 - 1, V = () => [r(), r(), r()], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], sub = (a, b) => a.map((v, i) => v - b[i]); let same = 0, turned = 0;
for (let i = 0; i < 20000; i++) {
  const p = [r(), r(), -3 + r()], e = V(), f = V(), g = cross(e, f), N = V(), view = p.map(v => -v);      // camera at 0: vViewPosition = -p. The derivatives are two vectors in the card's plane, of either handedness: card = +-g
  if (Math.abs(dot(g, view)) < 1e-3 || Math.abs(dot(g, N)) < 1e-3) continue;
  const front = dot(g, view) > 0, right = dot(g, N) > 0;
  for (const card of [g, g.map(v => -v)]) { const face = dot(card, view) * dot(card, N) < 0 ? -1 : 1, seen = N.map(v => v * face), out = dot(g, view) > 0 ? g : g.map(v => -v);
    assert(dot(seen, out) > 0, 'the normal used looks away from the camera'); if (right) { assert.equal(face, front ? 1 : -1); same++; } else { assert.equal(face, front ? -1 : 1); turned++; } }
}
console.log('OK', same, 'as before,', turned, 'turned cards put right');
