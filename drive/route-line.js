// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The first public drive as a line, one point every 10 cm, and a driver who follows it: for route.mjs (Node) and route-page.js (browser).
import * as THREE from 'three';
const { hypot, atan2, abs, min, max, PI, cos, sin, round } = Math;

// ---------- the route in the real one-way directions (OpenStreetMap, city/data/osm.json and far/cache/osm-*.json), in the middle of the lane; rounded between the points
const ROUTE = [
  ['Rossio west', [[-27.9, 40], [-27.9, 0], [-27.9, -40], [-27.4, -60]]],
  ['Rossio south', [[-26.2, -66], [-24.6, -71.5], [-22.2, -75.2], [-18.5, -77.6], [-13, -78.7], [0, -79], [12, -79], [18, -78.2], [23.5, -75]]],
  ['Rossio east', [[26.9, -70], [28.2, -63], [28.6, -50], [28.8, 0], [29, 40], [29.1, 58]]],
  ['Rossio north', [[28.2, 65], [25.2, 71], [20, 75.2], [13, 77.2], [3, 77.5], [-10, 76], [-18, 73.5], [-23.5, 69.5], [-26.5, 63]]],
  ['Rossio west', [[-27.7, 55], [-27.9, 0], [-27.9, -45]]],
  ['Rua Áurea', [[-28.2, -57], [-29.2, -66], [-30.4, -75.5], [-31.3, -79.5], [-33, -85], [-34.4, -90.5], [-35.4, -97], [-35.6, -110], [-37, -177.5], [-38.5, -252], [-40.2, -338.5], [-41.8, -419], [-43.2, -492.4], [-44.1, -535.6], [-44.9, -577.6], [-45.1, -586.4], [-45.7, -619], [-46, -634]]],
  ['Praça do Comércio', [[-45.9, -639], [-44.5, -645], [-40.5, -649.2], [-34, -650.6], [-20, -650.8], [30, -651], [80, -651.4], [89, -651], [94.5, -648.5], [97.4, -643.5]]],
  ['Rua da Prata', [[98.3, -636], [98.8, -620.6], [99.2, -599.7], [100.3, -588.7], [100.7, -564.7], [101.3, -544.1], [101.9, -503], [103.5, -421.3], [105.1, -340.8], [106.6, -260.4], [108.2, -179.8], [109.6, -108]]],
  ['Praça da Figueira', [[109.6, -101], [108.6, -96], [105.5, -91.3], [101, -88.8], [96, -87.5], [90.5, -88.3], [83.2, -92.8], [76, -96]]],
  ['Rua da Betesga', [[68, -97.3], [47, -97], [41, -95.3], [35.5, -91.5], [31, -86], [28.7, -78], [28.2, -66]]],
  ['Rossio east', [[28.6, -50], [28.7, -30]]],
];
export const STEP = 0.1;
const corners = ROUTE.flatMap(([name, p]) => p.map(([x, y]) => [x, y, name])),
  curve = new THREE.CatmullRomCurve3(corners.map(([x, y]) => new THREE.Vector3(x, y, 0)), false, 'centripetal');
curve.arcLengthDivisions = 40 * corners.length;
const fine = curve.getPoints(200 * corners.length);
export const line = [];
for (let i = 1, rest = 0; i < fine.length; i++) {
  const a = fine[i - 1], b = fine[i], l = a.distanceTo(b), name = corners[round(((i / fine.length) * (corners.length - 1)))][2];
  for (; rest < l; rest += STEP) line.push({ x: a.x + ((b.x - a.x) * rest) / l, y: a.y + ((b.y - a.y) * rest) / l, h: atan2(b.y - a.y, b.x - a.x), name });
  rest -= l;
}

// What the driver does at point i of the line: the car's own input, at most `top` km/h
export function pilot(car, i, top) {
  const [x, y] = car.p, v = car.speed,
    ahead = line[min(line.length - 1, i + round((3.2 + abs(v) * 0.45) / STEP))],
    e = atan2(ahead.y - y, ahead.x - x) - car.heading(), err = atan2(sin(e), cos(e)),
    far = hypot(ahead.x - x, ahead.y - y),
    wheel = Math.atan((2 * 2.669 * sin(err)) / far),
    range = min(0.592, Math.atan((2.669 * 9.6) / max(v * v, 1)) + 0.05);
  // slower before a bend: no more than 0.3 g sideways, braking with 0.25 g
  let want = top / 3.6;
  for (let s = 0; s < 260; s += 10) {
    const a = line[min(line.length - 1, i + s)], b = line[min(line.length - 1, i + s + 20)], t = abs(atan2(sin(b.h - a.h), cos(b.h - a.h))) / 2;
    if (t > 1e-3) want = min(want, Math.sqrt(3 / t + 2 * 2.5 * s * STEP));
  }
  return { throttle: max(0, min(0.8, (want - v) * 0.4)), brake: v > want + 0.6 ? min(0.6, (v - want) * 0.25) : 0, steer: max(-1, min(1, wheel / range)), analog: true };
}
