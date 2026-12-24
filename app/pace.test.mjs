// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import assert from 'assert'; import { pace } from './pace.js';
const run = (p, secs, ms) => { let t = 0, moves = 0; while (t < secs * 1000) { const d = ms(p.share, t); t += d; moves += p.tick(d); } return moves; };
let p = pace(); run(p, 120, () => 16.7); assert.equal(p.share, 1);      // a quick computer keeps the full picture
p = pace(); run(p, 60, s => Math.max(16.7, 45 * s * s)); assert(45 * p.share ** 2 <= 21.1 && p.share > .5, 'slow card ' + p.share);      // the card is the brake: down until it runs
const moves = run(p, 600, s => Math.max(16.7, 45 * s * s)); assert(moves < 14, 'restless ' + moves); assert(45 * p.share ** 2 < 25);      // and it does not swing
p = pace(); run(p, 58, () => 33.3); assert.equal(p.share, 1, 'the size is not what costs');      // the processor is the brake, or a screen with 30 pictures a second
p = pace(); run(p, 60, (s, t) => t % 1000 < 17 ? 700 : 16.7); assert.equal(p.share, 1, 'pauses only');
p = pace(.6); run(p, 200, () => 16.7); assert.equal(p.share, 1, 'up again');
p = pace(); run(p, 200, s => 90 * s * s); assert.equal(p.share, .5);
let n = 7; const noise = () => .75 + .5 * ((n = n * 16807 % 2147483647) / 2147483647); p = pace(); run(p, 60, s => Math.max(16.7, 60 * s * s * noise())); assert(p.share < .75, 'noise ' + p.share);      // a machine that does other things as well
p = pace(); run(p, 100, () => 60); assert.equal(p.share, 1, 'processor, very slow'); console.log('pace ok');
