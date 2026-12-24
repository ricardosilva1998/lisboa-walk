// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/trees_lamps/grass.check.mjs : the grass kit's scatter, without a browser
import { register } from 'node:module'; import assert from 'node:assert';
register('data:text/javascript,' + encodeURIComponent(`export const resolve = (s, c, next) => s === 'three' ? { url: ${JSON.stringify(new URL('../../node_modules/three/build/three.module.js', import.meta.url).href)}, shortCircuit: true } : next(s, c);`));
const { grass, outline, sower, turf, tuft, KINDS } = await import('./grass.js'), { Vector3 } = await import('three');
const lawn = outline([[0, 0], [20, 0], [20, 10], [0, 10]], 3), sown = sower(lawn, 'mown'), all = [...sown.cells.keys()].map(sown.at).flatMap(l => Array.from({ length: l.length / 5 }, (_, i) => l.slice(5 * i, 5 * i + 5)));
assert(all.length > 200 * KINDS.mown.per, all.length);      // the area and the border
assert(all.every(([x, y, z]) => x > .1 && x < 19.9 && z < -.1 && z > -9.9 && Math.abs(y - 3) < 1e-6), 'no tuft nearer the border than it reaches');
assert(all.some(([x]) => x < .15), 'a row stands along the edge');
{ const flat = outline([[0, 0], [4, 0], [4, 4]], 0); flat.material.side = 2; flat.material.polygonOffset = true; grass(flat); assert(flat.material.side === 2 && flat.material.polygonOffset, 'the lawn keeps its side and offset'); }
const g = grass(lawn, { kind: 'mown' }); assert(lawn.material.name === 'kit_mown', 'the lawn must wear the kit ground'); g.userData.update(new Vector3(10, 4.6, -5)); assert(g.count > 2500 && g.count <= 9000, g.count);
const near = g.count;
const wanted = Math.PI * 5.5 ** 2 * KINDS.mown.per; assert(near > wanted * .8 && near < 9000, ['the cap must not cut blades that have not faded', near, wanted]);
const round = grass(outline([[0, 0], [20, 0], [20, 10], [0, 10]], 3), { kind: 'mown', posts: [[10, 5, .2]] }); round.userData.update(new Vector3(10, 4.6, -5)); assert(round.count > near, 'grass round a post');
const t = turf(64, 200); let sum = 0; for (let i = 2; i < t.length; i += 4) sum += t[i]; assert(Math.abs(sum / 4096 - 128) < 6, 'the picture keeps the lawn colour on average'); g.userData.update(new Vector3(200, 4.6, -5)); assert(g.count === 0 && !g.visible);
assert.deepEqual(sower(lawn, 'mown').at('2,-3'), sown.at('2,-3'), 'a forgotten cell comes back the same');
const park = outline([[0, 0], [600, 0], [600, 100], [0, 100]], 0), big = grass(park, { kind: 'dry' });      // 60,000 m2: sown only round the visitor
big.userData.update(new Vector3(300, 1.6, -50)); assert(big.count > 2500, big.count);
console.log('OK', all.length, 'tufts on 200 m2,', near, 'drawn at once,', near * tuft().attributes.position.count / 3, 'triangles');
