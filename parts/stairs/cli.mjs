// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// For stairs.py: reads [["flight", { ... }], ...] and writes the joined shapes. ground and foot may be a number or a grid { x0, y0, step, z: [[row at y0], ...] }
import * as S from './shapes.js';
let text = ''; for await (const c of process.stdin) text += c;
const net = g => typeof g !== 'object' || !g ? g : (x, y) => { const w = g.z[0].length - 1, h = g.z.length - 1, u = Math.min(w - 1e-6, Math.max(0, (x - g.x0) / g.step)), v = Math.min(h - 1e-6, Math.max(0, (y - g.y0) / g.step)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; return (g.z[j][i] * (1 - a) + g.z[j][i + 1] * a) * (1 - b) + (g.z[j + 1][i] * (1 - a) + g.z[j + 1][i + 1] * a) * b; };
const out = S.join(JSON.parse(text).map(([kind, o]) => { if (o.ground !== undefined) o.ground = net(o.ground); if (o.foot !== undefined && !Array.isArray(o.foot)) o.foot = net(o.foot); if (o.lane) o.stations = S.along(o.lane, o.width, o.ground, o); if (!['flight', 'terrace', 'railing'].includes(kind)) throw new Error(`stairs: no '${kind}'`); return S[kind](o); }));
process.stdout.write(JSON.stringify(S.written(out)));
