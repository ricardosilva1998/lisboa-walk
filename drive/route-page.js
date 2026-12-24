// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The first public drive in the real walk, in a browser (route.mjs does the same in Node, without a picture). In the page /menu/?car, through drive/look.mjs:
//   python3 tools/slot.py --pics node drive/look.mjs --page=/menu/ --query="car&nobrands" --ready="!!window.walk?.progress" --do "return (await import('/drive/route-page.js')).default({ top: 50 })"
import { line, pilot } from './route-line.js';

const until = async (what, f, s) => { for (const t = performance.now(); !f(); await wait(0.2)) if (performance.now() - t > s * 1000) throw new Error(`waited ${s} s for: ${what}`); };
// from, to: metres along the line. shots: metres at which a picture is taken; odd ones from the driver's seat
export default async function ({ top = 50, from = 0, to = line.length / 10 - 6, shots = [2, 60, 130, 210, 290, 380, 480, 600, 760, 900, 1010, 1080, 1160, 1300, 1450, 1600, 1720, 1770, 1810, 1860] } = {}) {
  const start = line[from * 10], out = { hits: [], sunk: [], stuck: [], said: [], frames: [] };
  await until('the menu', () => walk.progress() >= 1, 240);
  await until('the whole square', () => window.joined?.filled, 240);
  document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click();
  await until('the street', () => !walk.paused, 200);
  await until('the car', () => walk.car, 200);
  const drive = walk.car, { car } = drive, update = car.update;
  walk.land({ x: start.x + 2.5, y: start.y, look: [start.x, start.y - 20] });
  await until('the start', () => walk.far && city.square.town.near(start.x, start.y, 60), 60);
  await wait(3);
  if (!drive.place(start.x, start.y, start.h)) throw new Error('no room for the car at the start');
  drive.enter();
  let i = from * 10, still = 0, stood = new Set(), next = shots.findIndex((s) => s >= from), last = performance.now();
  // a bus (four walls), another car (a box) or a post in the lane, within the way it takes to stop and 3 m; what moves gets 3.5 m more on every side
  const key = (o) => `${(o.ax ?? o.x).toFixed(2)} ${(o.ay ?? o.y).toFixed(2)}`,
    reach = (o, x, y) => {
      if (o.l) { const dx = x - o.x, dy = y - o.y, c = Math.cos(o.h), s = Math.sin(o.h); return Math.max(Math.abs(dx * c + dy * s) - o.l, Math.abs(dy * c - dx * s) - o.w); }
      if (o.ax === undefined) return Math.hypot(x - o.x, y - o.y) - (o.r ?? 0);
      const u = o.bx - o.ax, v = o.by - o.ay, t = Math.max(0, Math.min(1, ((x - o.ax) * u + (y - o.ay) * v) / (u * u + v * v || 1)));
      return Math.hypot(x - o.ax - t * u, y - o.ay - t * v);
    };
  const inTheWay = () => {
    const v = Math.abs(car.speed), far = Math.round((5 + v * 0.3 + (v * v) / 6) * 10), mid = line[Math.min(line.length - 1, i + (far >> 1))];
    const others = drive.city.solid(mid.x, mid.y, far / 20 + 8).filter((o) => o.z1 > car.p[2] + 0.3 && o.z0 < car.p[2] + 1), before = stood;
    stood = new Set(others.map(key));
    return others.some((o) => { const more = before.has(key(o)) ? 1 : 4.5; for (let k = i + 22; k < Math.min(line.length, i + far); k += 5) if (reach(o, line[k].x, line[k].y) < more) return true; });
  };
  const where = () => ({ m: Math.round(i / 10), at: [car.p[0], car.p[1], car.p[2]].map((v) => +v.toFixed(1)), kmh: Math.round(car.speed * 3.6) });
  car.update = (dt, say) => {
    while (i < line.length - 1 && Math.hypot(line[i + 1].x - car.p[0], line[i + 1].y - car.p[1]) <= Math.hypot(line[i].x - car.p[0], line[i].y - car.p[1])) i++;
    const shut = i / 10 < to && inTheWay();
    if (shut) out.waited = (out.waited ?? 0) + dt;
    update(dt, Object.assign(say, i / 10 >= to ? { throttle: 0, brake: 0.5, steer: 0 } : shut ? { ...pilot(car, i, top), throttle: 0, brake: 0.6 } : pilot(car, i, top)));
    const now = performance.now();
    out.frames.push(now - last);
    last = now;
    if (car.hit > 0.3) out.hits.push({ ...where(), value: +car.hit.toFixed(1) });
    if (car.scrape > 0.05 && !out.sunk.some((s) => Math.abs(s.m - i / 10) < 10)) out.sunk.push({ ...where(), value: +car.scrape.toFixed(2) });
    still = Math.abs(car.speed) < 0.3 ? still + dt : 0;
  };
  for (; i / 10 < to; await wait(0.05)) {
    if (still > 60) { out.stuck.push(where()); break; }
    if (next < 0 || !(i / 10 >= shots[next])) continue;
    drive.view = next % 2 ? 'seat' : 'chase';
    await wait(0.5);
    await shot(`route-${String(Math.round(shots[next])).padStart(4, '0')}-${drive.view}`);
    if (++next >= shots.length) next = -1;
  }
  await wait(4);
  car.update = update;
  const f = out.frames.sort((a, b) => a - b);
  return { ...out, waited: Math.round(out.waited ?? 0), frames: { n: f.length, median: f[f.length >> 1], p99: f[Math.floor(f.length * 0.99)], longest: f.at(-1), over100: f.filter((x) => x > 100).length }, end: where(), whole: i / 10 >= to, places: city.square.town.spots.held };
}
