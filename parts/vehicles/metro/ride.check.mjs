// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/metro/ride.check.mjs: can one walk to every door, never through pole or cab, and is everybody inside before a door moves?
import assert from 'node:assert'; import { doorsIn, room, stroll, BELL, STEP_IN } from './ride.js'; import { trip } from './run.js';
for (const from of doorsIn) for (const to of doorsIn) { const at = [from + .3, .6]; for (let i = 0; i < 4000 && Math.abs(at[0] - to) > .25; i++) stroll(at, Math.sign(to - at[0]) * .02, 0); assert(Math.abs(at[0] - to) <= .26, `stuck at ${at} on the way from ${from} to ${to}`); }
const at = [doorsIn[0] + .3, .6]; let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647; let a = 0;
for (let i = 0; i < 2e5; i++) { if (i % 60 === 0) a = rnd() * 7; stroll(at, Math.cos(a) * .043, Math.sin(a) * .043); assert(room(...at), 'outside the room at ' + at); assert(doorsIn.every(d => Math.hypot(at[0] - d, at[1]) > .17), 'in the pole at ' + at); }
for (let t = 0; t < 60; t += .01) { const p = trip(t); if (p?.open === 1 && p.s <= BELL) assert(trip(t + STEP_IN).open === 1, 'a door could shut on somebody'); }
console.log('ride fine, doors at', doorsIn.map(d => d.toFixed(1)).join(' '));
