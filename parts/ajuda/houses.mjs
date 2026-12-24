// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/ajuda/houses.mjs      cache/houses.json: where the simple city's houses stand round us, 0.5 m cells, as the page's walker feels them. Before near.check.mjs; again after a new simple city
import { writeFileSync } from 'node:fs';
process.env.WALK ??= new URL('../../', import.meta.url).pathname; globalThis.walk = { covered: true }; globalThis.location = { search: '?places=ajuda' };
const { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'), P = T.spots.all.find((p) => p.folder === 'ajuda'), out = []; let clock = 0;
for (let X = -5488; X < -4845; X += 80) for (let Y = 767; Y < 1098; Y += 80) {
  const eye = new Vector3(X + 40, 5, -Y - 40), t0 = performance.now(); let gone = 1; for (let i = 0; i < 3 || ((gone || T.spots.busy || !P.up) && performance.now() - t0 < 15000); i++) { gone = T.far.follow(eye, eye); T.spots.follow(eye, 0.1, (clock += 300), null); await new Promise((r) => setTimeout(r, 5)); }
  if (gone || !P.up) throw new Error(`not loaded at ${X}, ${Y}`);
  for (let x = X; x < X + 80; x += 0.5) for (let y = Y; y < Y + 80; y += 0.5) { const z = T.under(x, y)?.z; if (z !== undefined && T.far.indoors(x, y, z)) out.push(Math.round(x * 2) + 20000 * Math.round(y * 2)); }
}
writeFileSync(new URL('./cache/houses.json', import.meta.url), JSON.stringify(out)); console.log(out.length / 4, 'm2 of houses'); process.exit();
