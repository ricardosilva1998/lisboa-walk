// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// For a place that builds itself from several long pieces: await rest() between two of them, and pictures are drawn in between. Costs nothing while the piece so far is short.
// One clock for all places, so two that open together do not add up to one long stop
let from = 0;
export async function rest() { if (from && performance.now() - from < (globalThis.walk?.covered ? 40 : 4)) return; await new Promise(f => setTimeout(f)); from = performance.now(); }
