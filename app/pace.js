// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The inner size of the picture follows the computer: slow frames for some seconds make it smaller in small steps, a long calm stretch makes it larger again, never above what the visitor chose in Settings.
// tick(ms): once per drawn frame while walking. share: factor on width and height. The middle of 60 frames counts, not the worst: one long pause (a shader, a place that opens) says nothing about the size
export function pace(start = 1) {
  const LEAST = .5, SLOW = 21, FAST = 17.6, UP = 1.08; let list = [], bad = 0, good = 0, wait = 15, down = null, raised = null, held = 0;      // SLOW: under 48 pictures a second. LEAST: a quarter of the pixels
  const p = { share: Math.max(LEAST, Math.min(1, start)), rest() { list = []; bad = good = 0; },
    tick(ms) {
      list.push(ms); if (list.length < 60) return false; const mid = [...list].sort((a, b) => a - b)[30], secs = list.reduce((a, b) => a + b, 0) / 1000; list = []; held = Math.max(0, held - secs);
      if (raised !== null) { const back = raised; raised = null; if (mid > SLOW) { p.share = back; wait = Math.min(240, wait * 2); return true; } }      // larger and slow again: back, and the next try comes later
      if (down && !down.proven && (mid <= SLOW || p.share <= down.share * .7 || p.share <= LEAST)) { if (mid < down.was * .85) down.proven = true; else { p.share = down.share; down = null; held = 120; bad = 0; return true; } }      // under half the pixels and still as slow: the size is not what costs, so back to the better picture. Only judged there: one step alone drowns in the noise while places load
      if (mid > SLOW) { good = 0; bad += secs; if (bad < 3 || held || p.share <= LEAST) return false; down ??= { share: p.share, was: mid }; p.share = Math.max(LEAST, p.share * Math.max(.8, Math.min(.88, Math.sqrt(16.7 / mid)))); bad = 0; return true; }
      bad = 0; good = mid < FAST ? good + secs : 0; if (good < wait || p.share >= 1) return false; raised = p.share; p.share = Math.min(1, p.share * UP); if (p.share === 1) down = null; good = 0; return true; } };
  return p; }
