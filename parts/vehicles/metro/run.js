// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Timetable of the metro trains in a station: no drawing, no three.js. Metres and seconds; along = x in the station.
// Track A runs towards +x, B towards -x (left-hand running, as in the photos of Olaias). Both stop with their middle at x 103.
export const LENGTH = 97.2, MIDDLE = 103, FROM = 41, TO = 165;      // the station's tunnel ends at 41 and 165
const BRAKE = 1.1, PULL = 1.0, MOVE = 1.6, WAY = (TO - FROM + LENGTH) / 2;      // m/s2, m/s2, s for a door, m from hidden to the stop
export const STAND = 22; const EVERY = [100, 118], FIRST = [6, 31];      // s at the platform; between two trains on a track, a different rhythm on each; until the first
const IN = Math.sqrt(2 * WAY / BRAKE), OUT = Math.sqrt(2 * WAY / PULL);
// where the train is t seconds after it comes into sight: { off: metres from the stop (minus: not there yet), open: 0..1, s: seconds since it stopped (minus: until it stops) } or null
export function trip(t) {
  if (t < 0 || t > IN + STAND + OUT) return null;
  if (t < IN) return { off: -.5 * BRAKE * (IN - t) ** 2, open: 0, s: t - IN };
  const s = t - IN; if (s > STAND) return { off: .5 * PULL * (s - STAND) ** 2, open: 0, s };
  const a = Math.max(0, Math.min(1, (s - .9) / MOVE, (STAND - 1.2 - s) / MOVE)); return { off: 0, open: a * a * (3 - 2 * a), s };
}
// track 0 = A, 1 = B; clock in seconds since you came down
export function where(track, clock) { const t = clock - FIRST[track], p = t < 0 ? null : trip(t % EVERY[track]), way = track ? -1 : 1; return p && { x: MIDDLE + way * p.off, way, open: p.open, s: p.s, v: p.s < 0 ? -BRAKE * p.s : Math.max(0, p.s - STAND) * PULL }; }
// seconds until the next two trains stop, for the departure boards
export function next(track, clock) { const t = clock - FIRST[track] - IN, k = Math.max(0, Math.floor(t / EVERY[track]) + 1); return [k * EVERY[track] - t, (k + 1) * EVERY[track] - t]; }
