// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Fewer triangles without cracks: reads cache/lean_in.bin [n vertices, n triangles][xyz f32][rgb f32][index u32], writes cache/lean_out.bin (indices). Edges between two colours stay where they are.
// node lean.mjs <share of triangles to keep> <largest error in metres> [prune]     called by build.py
import { readFileSync, writeFileSync } from 'node:fs';
import { MeshoptSimplifier as S } from 'meshoptimizer';
await S.ready; S.useExperimentalFeatures = true;
const b = readFileSync(new URL('cache/lean_in.bin', import.meta.url)), a = b.buffer.slice(b.byteOffset, b.byteOffset + b.length), [n, t] = new Uint32Array(a, 0, 2);
const P = new Float32Array(a, 8, n * 3), C = new Float32Array(a, 8 + n * 12, n * 3), I = new Uint32Array(a, 8 + n * 24, t * 3), [, , share, err, prune] = process.argv;
const [out, e] = S.simplifyWithAttributes(I, P, 3, C, 3, [1, 1, 1], null, Math.floor(t * share) * 3, +err, ['ErrorAbsolute', ...(prune ? ['Prune'] : [])]);
writeFileSync(new URL('cache/lean_out.bin', import.meta.url), new Uint8Array(out.buffer, out.byteOffset, out.byteLength)); console.log(`   lean: ${t} -> ${out.length / 3} triangles, error ${e.toFixed(3)} m`);
