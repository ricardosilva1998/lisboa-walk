// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What counts as a fault at a border: pure numbers, so node can test it without a browser (node tools/seams.mjs --test).
export const STEP = .25, REACH = 1;      // one profile across the border every 25 cm, 1 m to each side, one height per cm
export const LIMIT = { step: .10, edge: .05, gap: .03, deep: .25, same: .02, feet: .05, light: 1.3, hue: 1.2 };      // metres; light, hue: times
const ROAD = /^(asphalt|sett|loose)$/, median = v => { const s = v.filter(Number.isFinite).sort((a, b) => a - b); return s.length ? s[s.length >> 1] : NaN; };
const mean = list => { const l = list.filter(Boolean); return l.length ? [0, 1, 2].map(c => l.reduce((s, q) => s + q[c], 0) / l.length) : null; }, bright = c => .2126 * c[0] + .7152 * c[1] + .0722 * c[2];

// a, b: height of the place and of everything else at every cm from -1 m (inside) to +1 m (outside), NaN = nothing drawn. walk(t): the floor one walks on. kinds: [inside, outside]
export function judge({ a, b, rgb, walk, kinds, shut = false }) {
  const n = (a.length - 1) / 2, i = t => Math.round(n + t * 100), top = a.map((z, k) => Number.isFinite(z) ? Number.isFinite(b[k]) ? Math.max(z, b[k]) : z : b[k]), mine = a.map((z, k) => Number.isFinite(z) && !(b[k] > z)), part = (v, t0, t1) => v.slice(i(t0), i(t1) + 1), feet = t => walk(t), f = {};
  const wi = feet(-.4), wo = feet(.4), zi = median(part(top, -.5, -.15)), zo = median(part(top, .15, .5)), covered = zi - wi > .3 || zo - wo > .3 || zi - feet(-.2) > .3;      // a table, a hedge, a car: nothing to see of the floor
  if (shut || covered) return { faults: f, covered: covered && !shut };
  if (Number.isNaN(wo)) f.nofloor = { value: 1 };
  // hole: nothing drawn, or something far below both sides
  const low = Math.min(...[zi, zo, wi, wo].filter(Number.isFinite)) - LIMIT.deep; let run = 0, most = 0, end = 0; for (let k = i(-.8); k <= i(.8); k++) { run = Number.isFinite(top[k]) && top[k] > low ? 0 : run + 1; if (run > most) [most, end] = [run, k]; } if (most / 100 >= LIMIT.gap) f.gap = { value: most / 100, off: (end - n) / 100 };
  // step: where one side's floor ends and the other's begins
  let step = 0, where = 0; for (let k = i(-.5); k <= i(.5); k++) if (mine[k] !== mine[k - 1] && Number.isFinite(top[k]) && Number.isFinite(top[k - 1])) { const p = median(top.slice(k - 5, k - 1)), q = median(top.slice(k + 1, k + 5)), h = q - p; if (Math.abs(h) > Math.abs(step)) [step, where] = [h, (k - n) / 100]; }
  const lowRoad = ROAD.test(kinds[step > 0 ? 0 : 1]) && !ROAD.test(kinds[step > 0 ? 1 : 0]), kerb = lowRoad && Math.abs(step) > .04 && Math.abs(step) < .22;
  if (!f.gap && !kerb) { if (Math.abs(step) >= LIMIT.step) f.step = { value: step, off: where }; else if (Math.abs(step) >= LIMIT.edge) f.edge = { value: step, off: where }; }
  // both drawn at the same height: they flicker. The other's floor over ours: we walk in it
  const both = a.map((z, k) => Number.isFinite(z) && Number.isFinite(b[k]) ? b[k] - z : NaN), twice = both.filter(d => Math.abs(d) < LIMIT.same).length / 100, over = part(both, -1, -.1).filter(d => d >= LIMIT.same && d < .5); if (twice >= .1) f.twice = { value: twice }; if (over.length >= 10) f.over = { value: Math.max(...over), wide: over.length / 100 };
  // drawn floor against walked floor, not right beside a kerb
  for (const t of [-.3, .3]) { const near = part(top, t - .08, t + .08); if (Math.max(...near) - Math.min(...near) > .05) continue; const d = median(near) - feet(t); if (Math.abs(d) > LIMIT.feet && !(Math.abs(d) < Math.abs(f.feet?.value ?? 0))) f.feet = { value: d, off: t }; }
  const li = mean(part(rgb, -.6, -.15)), lo = mean(part(rgb, .15, .6)); if (li && lo && !kerb && !f.gap && ROAD.test(kinds[0]) === ROAD.test(kinds[1])) { const l = bright(lo) / bright(li), h = lo[0] / lo[2] / (li[0] / li[2]), big = r => Math.max(r, 1 / r); if (big(l) > LIMIT.light || big(h) > LIMIT.hue) f.colour = { value: l, hue: h }; }
  return { faults: f, covered: false, step: kerb ? NaN : step, kerb };
}
const BAD = new Set(['gap', 'step', 'nofloor']), LONG = { colour: 1, twice: .5, over: .5, feet: .5 };      // LONG: shorter than this many metres is no finding
export function group(points, every) {      // neighbouring points with the same fault make one finding
  const open = new Map(), out = [], size = (kind, v) => kind === 'colour' ? Math.max(v.value, 1 / v.value, v.hue, 1 / v.hue) : Math.abs(v.value);
  for (const q of points) for (const [kind, v] of Object.entries(q.faults)) { const key = kind + q.next, g = open.get(key); if (g && Math.hypot(q.x - g.to[0], q.y - g.to[1]) < 1.1) { g.to = [q.x, q.y]; g.metres += every; if (size(kind, v) > g.size) Object.assign(g, { size: size(kind, v), ...v, x: q.x, y: q.y, out: q.out }); } else { const made = { kind, next: q.next, from: [q.x, q.y], to: [q.x, q.y], metres: every, size: size(kind, v), ...v, x: q.x, y: q.y, out: q.out }; open.set(key, made); out.push(made); } }
  const order = ['nofloor', 'gap', 'step', 'over', 'twice', 'feet', 'edge', 'colour']; return out.filter(g => g.metres >= (LONG[g.kind] ?? 0)).map(g => ({ ...g, bad: BAD.has(g.kind) })).sort((a, b) => order.indexOf(a.kind) - order.indexOf(b.kind) || b.size * b.metres - a.size * a.metres);
}
export function test(assert) {
  const at = (f, g) => { const v = []; for (let k = -100; k <= 100; k++) v.push(k / 100 < 0 ? f(k / 100) : g(k / 100)); return v; }, no = () => NaN, grey = at(() => [.4, .4, .4], () => [.4, .4, .4]), one = (a, b, more = {}) => judge({ a, b, rgb: grey, walk: () => 0, kinds: ['calcada', 'calcada'], ...more }), names = r => Object.keys(r.faults).join();
  assert.equal(names(one(at(() => 0, no), at(no, () => 0))), '', 'level border');
  assert.equal(names(one(at(t => .1 * t, no), at(no, t => .1 * t), { walk: t => .1 * t })), '', 'a slope is no step');
  const s = one(at(() => 0, no), at(no, () => .15), { walk: t => t < 0 ? 0 : .15 }); assert.equal(names(s), 'step'); assert(Math.abs(s.faults.step.value - .15) < 1e-9);
  assert.equal(names(one(at(() => 0, no), at(no, () => .06), { walk: t => t < 0 ? 0 : .06 })), 'edge');
  assert.equal(names(one(at(() => .12, no), at(no, () => 0), { walk: t => t < 0 ? .12 : 0, kinds: ['calcada', 'asphalt'] })), '', 'a kerb is no step');
  const g = one(at(() => 0, no), at(no, t => t < .08 ? NaN : 0)); assert.equal(names(g), 'gap'); assert(Math.abs(g.faults.gap.value - .08) < .011);
  assert.equal(names(one(at(() => 0, no), at(no, t => t < .08 ? -2 : 0))), 'gap', 'water deep below is a hole too');
  assert.equal(names(one(at(() => 0, no), at(no, no), { walk: t => t < 0 ? 0 : NaN })), 'nofloor,gap');
  assert.equal(names(one(at(() => 0, no), at(t => t > -.4 ? .01 : NaN, () => 0))), 'twice'); assert.equal(names(one(at(() => 0, no), at(t => t > -.4 ? .04 : NaN, () => 0))), 'over');
  assert.equal(names(one(at(() => 0, no), at(no, () => 0), { walk: t => t < 0 ? 0 : -.09 })), 'feet'); assert.equal(names(one(at(() => 0, no), at(no, () => 0), { shut: true })), '');
  assert.equal(names(one(at(() => 0, no), at(no, () => 0), { rgb: at(() => [.4, .4, .4], () => [.2, .2, .2]) })), 'colour'); assert.equal(one(at(() => .7, no), at(no, () => 0)).covered, true);
  const p = [0, 1, 2, 3, 20].map(k => ({ x: k * .25, y: 0, out: [0, 1], next: 'n', faults: { gap: { value: .05 + k / 100 } } })), r = group(p, .25); assert.equal(r.length, 2); assert.equal(r[0].metres, 1); assert.equal(r[0].value, .08);
}
