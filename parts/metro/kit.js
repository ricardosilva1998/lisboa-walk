// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Metro station kit: plain code, no Blender, no live lights. Metres: x along the platforms, y left, z up; platform A is the one you stand on.
// Everything is first noted as flat faces; then each corner gets its light once: the lamps, how shut in the corner is, and the darkness of the pit.
import * as THREE from 'three';

const canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const speck = (g, n, w, h, a) => { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(${rnd() < .5 ? '0,0,0' : '255,255,255'},${rnd() * a})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); } };
const blots = (g, n, w, h, a, r) => { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(30,24,18,${rnd() * a})`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 1 + rnd() * r, 1 + rnd() * r / 2, rnd() * 3, 0, 7); g.fill(); } };
const tiles = (n, colours, grout, wear = 0, uneven = .045) => canvas(512, 512, g => { const s = 512 / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = colours[rnd() * colours.length | 0]; g.fillRect(i * s, j * s, s, s); g.fillStyle = `rgba(${rnd() < .5 ? '40,30,20' : '255,250,240'},${rnd() * uneven})`; g.fillRect(i * s, j * s, s, s); } speck(g, 5000, 512, 512, .07); blots(g, wear, 512, 512, .2, 5); g.strokeStyle = grout; g.lineWidth = 1.5; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, 512); g.moveTo(0, i * s); g.lineTo(512, i * s); g.stroke(); } });
const marble = (base, vein, seams, fine = 1) => canvas(512, 512, g => { g.fillStyle = base; g.fillRect(0, 0, 512, 512); g.strokeStyle = vein; for (let i = 0; i < 38 * fine; i++) { let x = rnd() * 512, y = rnd() * 512; g.globalAlpha = (.1 + rnd() * .35) / Math.sqrt(fine); g.lineWidth = (.5 + rnd() * 2) / Math.sqrt(fine); g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 14; k++) { x += (rnd() - .3) * 36 / fine; y += (rnd() - .5) * 30 / fine; g.lineTo(x, y); } g.stroke(); } g.globalAlpha = 1; speck(g, 5000, 512, 512, .1); g.strokeStyle = 'rgba(40,35,30,.45)'; g.lineWidth = 1.5; for (let i = 0; i < seams; i++) { g.beginPath(); g.moveTo(i * 512 / seams, 0); g.lineTo(i * 512 / seams, 512); g.stroke(); } g.beginPath(); g.moveTo(0, 1); g.lineTo(512, 1); g.stroke(); });
const brushed = () => canvas(256, 256, g => { g.fillStyle = '#a9aeb1'; g.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y++) { g.fillStyle = `rgba(${rnd() < .5 ? '40,45,50' : '255,255,255'},${rnd() * .12})`; g.fillRect(0, y, 256, 1); } });
const ribs = () => canvas(128, 128, g => { g.fillStyle = '#9fa196'; g.fillRect(0, 0, 128, 128); for (let i = 0; i < 128; i += 16) { g.fillStyle = '#85898a'; g.fillRect(i, 0, 3, 128); g.fillStyle = '#b4b6ac'; g.fillRect(i + 3, 0, 2, 128); } speck(g, 500, 128, 128, .06); });
const font = (px, w = 600) => `${w} ${px}px 'Avenir Next', 'Segoe UI', sans-serif`;
const write = (g, text, x, y, px, colour = '#fff', w = 600, max) => { g.fillStyle = colour; g.font = font(px, w); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, x, y, max); };
const words = (text, w) => canvas(w, 128, g => { g.fillStyle = '#122247'; g.fillRect(0, 0, w, 128); g.fillStyle = '#f2b705'; g.fillRect(0, 118, w, 10); write(g, text, w / 2, 62, 66, '#fff', 600, w - 40); });
// our own posters: no brand, no artist
const poster = i => canvas(256, 384, g => {
  const [sky, ink, top, bottom] = [['#2b6c9e', '#f3c23c', 'ELÉTRICO 28', 'suba a colina'], ['#8c2f2a', '#f1e3c8', 'FADO', 'esta noite, em Alfama'], ['#e9dcc0', '#8a4b1f', 'PASTÉIS', 'ainda quentes'], ['#1d3f55', '#f08a4b', 'O RIO', 'atravesse de barco']][i];
  g.fillStyle = sky; g.fillRect(0, 0, 256, 384); g.fillStyle = ink;
  if (i === 0) { g.fillRect(50, 150, 156, 110); g.fillStyle = sky; for (let x = 62; x < 190; x += 34) g.fillRect(x, 165, 26, 42); g.fillStyle = '#222'; for (const x of [85, 171]) { g.beginPath(); g.arc(x, 264, 14, 0, 7); g.fill(); } g.fillRect(126, 120, 3, 30); }
  if (i === 1) { g.beginPath(); g.ellipse(128, 236, 52, 62, 0, 0, 7); g.fill(); g.fillRect(120, 90, 16, 100); g.fillStyle = sky; g.beginPath(); g.arc(128, 228, 17, 0, 7); g.fill(); }
  if (i === 2) { for (const [r, c] of [[78, '#b9792f'], [62, '#f0c04a'], [34, '#c8822c']]) { g.fillStyle = c; g.beginPath(); g.arc(128, 205, r, 0, 7); g.fill(); } blots(g, 14, 256, 120, .3, 8); }
  if (i === 3) { g.beginPath(); g.arc(128, 170, 46, 3.14, 6.29); g.fill(); g.strokeStyle = '#cfe4ea'; g.lineWidth = 6; for (let y = 190; y < 290; y += 22) { g.beginPath(); for (let x = 20; x <= 236; x += 8) g.lineTo(x, y + Math.sin(x / 14) * 4); g.stroke(); } }
  write(g, top, 128, 56, 40, i === 2 ? '#5a2d10' : '#fff', 800, 230); write(g, bottom, 128, 336, 24, i === 2 ? '#5a2d10' : '#fff', 500, 230); speck(g, 900, 256, 384, .08);
});
const lineMap = here => canvas(1024, 512, g => {
  g.fillStyle = '#f4f2ec'; g.fillRect(0, 0, 1024, 512); g.fillStyle = '#122247'; g.fillRect(0, 0, 1024, 80); write(g, 'Linha verde', 512, 42, 46);
  const stops = ['Telheiras', 'Campo Grande', 'Alvalade', 'Roma', 'Areeiro', 'Alameda', 'Arroios', 'Anjos', 'Intendente', 'Martim Moniz', 'Rossio', 'Baixa-Chiado', 'Cais do Sodré'];
  g.fillStyle = '#00877a'; g.fillRect(60, 318, 904, 18);
  stops.forEach((s, i) => { const x = 60 + i * 75.3, me = s === here; g.fillStyle = me ? '#f2b705' : '#fff'; g.strokeStyle = '#00877a'; g.lineWidth = 7; g.beginPath(); g.arc(x, 327, me ? 19 : 12, 0, 7); g.fill(); g.stroke(); g.save(); g.translate(x + 6, 298); g.rotate(-.9); g.textAlign = 'left'; g.fillStyle = '#1b1d20'; g.font = font(me ? 30 : 25, me ? 800 : 500); g.fillText(s, 0, 0); g.restore(); if (me) write(g, 'está aqui', x, 376, 26, '#b4231f', 700); });
});

// async: working out the light takes 200 ms (Windows more), so it rests every 12 ms and the picture goes on
export async function makeStation(scene, X, name, ends) {
  seed = 7;
  const floorTiles = ['#cfc7b4', '#d6cfbd', '#cbc3b0'];
  const T = {
    floor: tiles(8, floorTiles, '#aaa292', 90), band: tiles(8, ['#8b9594', '#8e9897'], '#737c7c', 90, .025), yellow: tiles(8, ['#c9ad66', '#c1a45e'], '#8d7a45', 620),
    wall: marble('#d3ccbc', '#948b7e', 4, 4), pink: marble('#c9a58c', '#7a4f40', 2), brown: marble('#968674', '#4a3e32', 2), black: marble('#2e302f', '#6a6d6a', 1), skirt: marble('#4a4640', '#22201d', 6),
    patch: tiles(12, ['#2f6f5e', '#3c7a86', '#55804a', '#7d9a6a', '#2e5a7a', '#a39b52', '#b9c2a8'], '#1f3a33'), ceil: ribs(), track: tiles(4, ['#3a352f', '#45403a', '#332f2a'], '#2a2622', 200), steel: brushed(),
  };
  const flats = {}, flatc = c => (flats[c] ??= new THREE.MeshBasicMaterial({ color: c }));
  const glowing = map => new THREE.MeshBasicMaterial({ map });
  const faces = [], lamps = [], floors = [], walls = [], posts = [], loose = [];
  const face = (mat, o, u, v, n, tile = 2, glow = false) => faces.push({ mat, o, u, v, n, tile, glow });
  const flat = (mat, x0, x1, y0, y1, z, up = 1, tile = 3.2, glow) => face(mat, [x0, y0, z], [x1 - x0, 0, 0], [0, y1 - y0, 0], [0, 0, up], tile, glow);
  const up = (mat, ax, ay, bx, by, z0, z1, tile = 2.4, glow) => { const l = Math.hypot(bx - ax, by - ay); face(mat, [bx, by, z0], [ax - bx, ay - by, 0], [0, 0, z1 - z0], [-(by - ay) / l, (bx - ax) / l, 0], tile, glow); };   // seen from the left of a to b, lettering reads from there
  const box = (mat, x0, x1, y0, y1, z0, z1, tile = 2, glow) => { up(mat, x0, y0, x0, y1, z0, z1, tile, glow); up(mat, x0, y1, x1, y1, z0, z1, tile, glow); up(mat, x1, y1, x1, y0, z0, z1, tile, glow); up(mat, x1, y0, x0, y0, z0, z1, tile, glow); flat(mat, x0, x1, y0, y1, z1, 1, tile, glow); flat(mat, x0, x1, y0, y1, z0, -1, tile, glow); };
  const stop = (ax, ay, bx, by, z0, z1) => walls.push({ ax: X + ax, ay, bx: X + bx, by, z0, z1 });   // you stand on the left of a to b
  const solid = (x0, x1, y0, y1, z0, z1) => { stop(x0, y0, x0, y1, z0, z1); stop(x0, y1, x1, y1, z0, z1); stop(x1, y1, x1, y0, z0, z1); stop(x1, y0, x0, y0, z0, z1); };
  const skirt = (ax, ay, bx, by, z) => { const l = Math.hypot(bx - ax, by - ay), dx = -(by - ay) / l * .015, dy = (bx - ax) / l * .015; up(T.skirt, ax + dx, ay + dy, bx + dx, by + dy, z, z + .14, 1.2); };
  // a wall stops you .35 m before it: the camera's near plane would cut a nearer wall open and show what lies behind the station
  const keep = (ax, ay, bx, by, z0, z1) => { const l = Math.hypot(bx - ax, by - ay), ux = (bx - ax) / l * .25, uy = (by - ay) / l * .25; stop(ax - ux - uy, ay - uy + ux, bx + ux - uy, by + uy + ux, z0, z1); };
  const room = (mat, ax, ay, bx, by, z0, z1, tile) => { up(mat, ax, ay, bx, by, z0, z1, tile); keep(ax, ay, bx, by, z0, z1); skirt(ax, ay, bx, by, z0); };
  const add = o => { scene.add(o); loose.push(o); return o; }, at = (o, x, y, z) => (o.position.set(X + x, z, -y), o);
  // a round bar from a to b, shone from above: rails, legs, posts
  const tube = (a, b, r, colour = 0xd6dadd) => {
    const A = new THREE.Vector3(X + a[0], a[2], -a[1]), B = new THREE.Vector3(X + b[0], b[2], -b[1]), d = B.clone().sub(A), g = new THREE.CylinderGeometry(r, r, d.length(), 10);
    g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()));
    const n = g.getAttribute('normal'), c = []; for (let i = 0; i < n.count; i++) { const s = .32 + .75 * Math.max(0, n.getY(i)) ** 2 + .18 * Math.abs(n.getZ(i)); c.push(s, s, s); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); const o = add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: colour, vertexColors: true }))); o.position.copy(A).add(B).multiplyScalar(.5);
  };

  // lamps: short tubes with a gap between, so the light rises and falls along the way
  const places = [];
  for (let x = 14.5; x < 43; x += 5.6) for (const y of [-5.5, 0, 5.5]) places.push([x, x + 2.2, y, -1, .95, -4]);
  for (let x = 55; x < 151; x += 5) for (const y of [-2.7, -11.3]) places.push([x, x + 4.3, y, -4.34, 1.45, -8]);   // nearly one long line above each edge, as in the photos
  for (const [x0, x1, y, z, i] of places) for (let x = x0 + .3; x < x1; x += 1) lamps.push([x, y, z - .15, i, 3.2]);
  for (const q of [[1.5, 0, 2.3], [7, 0, .5], [49, 0, -2.4]]) lamps.push([...q, 2, 4]);
  lamps.push([-4.4, 0, 4.4, 2.6, 5]);      // daylight down the stair from the street
  const white = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.6, 1.5) }), dark = flatc(0x07080a), day = new THREE.MeshBasicMaterial({ color: new THREE.Color(.34, .66, 1.25) });
  for (const [x0, x1, y, z] of places) { box(white, x0, x1, y - .07, y + .07, z - .07, z - .02, 0, true); box(T.steel, x0 - .08, x1 + .08, y - .14, y + .14, z - .02, z, 1); }
  // the floors are a little polished: the lamps again, soft, under a floor that lets a tenth through
  const soft = canvas(128, 64, g => { g.fillStyle = '#000'; g.fillRect(0, 0, 128, 64); const r = g.createRadialGradient(64, 32, 2, 64, 32, 32); r.addColorStop(0, '#fff'); r.addColorStop(.35, '#999'); r.addColorStop(1, '#000'); g.setTransform(2, 0, 0, 1, -64, 0); g.fillStyle = r; g.fillRect(0, 0, 128, 64); });
  const sheen = new THREE.MeshBasicMaterial({ map: soft, color: new THREE.Color(2.4, 2.35, 2.2) });
  for (const [x0, x1, y, z, , floor] of places) face(sheen, [x0 - .9, y - .7, 2 * floor - z], [x1 - x0 + 1.8, 0, 0], [0, 1.4, 0], [0, 0, 1], 0, true);
  flat(dark, 11, 45, -9, 9, -7.6, 1, 0, true); flat(dark, 53, 153, -17, 3, -12.6, 1, 0, true);
  for (const m of [T.floor, T.band, T.yellow]) m.userData.polished = true;

  // stair from the street: daylight at the top
  floors.push([0, 3, -1.5, 1.5, 0]);
  flat(T.black, 0, 3, -1.5, 1.5, 0, 1, 1.5);
  const nosing = flatc(0xa98a3a);
  const stair = (x, z) => {
    for (let i = 0; i < 25; i++) { const a = x + i * .32, h = z - (i + 1) * .16; floors.push([a, a + .32, -1.5, 1.5, h]); flat(T.black, a, a + .32, -1.5, 1.5, h, 1, 1.5); up(T.wall, a, 1.5, a, -1.5, h, h + .16, 2); flat(nosing, a + .28, a + .32, -1.5, 1.5, h + .002, 1, 1); }
    for (const y of [-1.38, 1.38]) { tube([x - .25, y, z + .95], [x, y, z + .95], .028); tube([x, y, z + .95], [x + 8, y, z - 3.05], .028); tube([x + 8, y, z - 3.05], [x + 8.3, y, z - 3.05], .028); for (let i = 0; i < 6; i++) { const a = x + .4 + i * 1.44, h = z - (a - x) / 2 + .95; tube([a, y, h - .04], [a, y + Math.sign(y) * .12, h - .1], .012, 0x8a9094); } }
  };
  stair(3, 0);
  room(T.wall, 11, 1.5, 0, 1.5, -4, 2.6); room(T.wall, 0, -1.5, 11, -1.5, -4, 2.6); keep(0, 1.5, 0, -1.5, 0, 2.6);
  // to look at only (keep above stops you): the stair goes on up, 16 steps to the open sky. E takes you there
  for (let i = 1; i <= 16; i++) { const a = -i * .32, h = i * .16; flat(T.black, a, a + .32, -1.5, 1.5, h, 1, 1.5); up(T.wall, a + .32, 1.5, a + .32, -1.5, h - .16, h, 2); flat(nosing, a + .28, a + .32, -1.5, 1.5, h + .002, 1, 1); }
  up(T.wall, 0, 1.5, -5.12, 1.5, 0, 5.2); up(T.wall, -5.12, -1.5, 0, -1.5, 0, 5.2); face(T.ceil, [0, -1.5, 2.6], [-5.12, 0, 2.56], [0, 3, 0], [-.447, 0, -.894], 1); up(day, -5.12, 1.5, -5.12, -1.5, 2.56, 5.2, 0, true);
  for (const y of [-1.38, 1.38]) { tube([.25, y, .95], [0, y, .95], .028); tube([0, y, .95], [-5.12, y, 3.51], .028); for (const a of [.4, 1.84, 3.28, 4.72]) tube([-a, y, a / 2 + .91], [-a, y + Math.sign(y) * .12, a / 2 + .85], .012, 0x8a9094); }
  flat(T.ceil, 0, 3, -1.5, 1.5, 2.6, -1, 1); face(T.ceil, [3, -1.5, 2.6], [8, 0, -3.6], [0, 3, 0], [-.41, 0, -.91], 1);

  // ticket hall
  floors.push([11, 45, -9, 9, -4]);
  flat(T.floor, 11, 45, -9, -2.6, -4); flat(T.band, 11, 45, -2.6, -1.2, -4, 1, 2); flat(T.floor, 11, 45, -1.2, 9, -4);
  flat(T.ceil, 11, 45, -9, 9, -1, -1, 1.2);
  room(T.patch, 11, -9, 45, -9, -4, -1, 2.4); room(T.wall, 45, 9, 11, 9, -4, -1);
  for (const [ax, ay, bx, by] of [[11, 9, 11, 1.5], [11, -1.5, 11, -9], [45, -9, 45, -1.5], [45, 1.5, 45, 9]]) room(T.wall, ax, ay, bx, by, -4, -1);
  for (const x of [18, 24, 39]) for (const y of [-4, 4]) { box(T.pink, x - .35, x + .35, y - .35, y + .35, -4, -1, 1.5); box(T.skirt, x - .37, x + .37, y - .37, y + .37, -4, -3.86, 1); solid(x - .55, x + .55, y - .55, y + .55, -4, -1); }

  // the gates: thin brushed cabinets, a card reader and a screen on each, dark glass doors that draw back as you come
  const glass = new THREE.MeshBasicMaterial({ color: 0x1c2b33, transparent: true, opacity: .55, side: THREE.DoubleSide, depthWrite: false }), edge = flatc(0x9aa1a5), doors = [];
  const ys = []; for (let y = -7.995; y < 8.1; y += 1.23) ys.push(y);
  for (const y of ys) {
    box(T.steel, 29.9, 31.4, y - .08, y + .08, -4, -3.05, 1); box(flatc(0x2a2d31), 29.86, 31.44, y - .1, y + .1, -3.05, -3.01, 0); box(T.skirt, 29.88, 31.42, y - .1, y + .1, -4, -3.92, 1);
    box(flatc(0x2a2d31), 29.95, 30.22, y - .09, y + .09, -3.01, -2.93, 0); box(flatc(0x3fb4e8), 30.01, 30.15, y - .045, y + .045, -2.93, -2.925, 0, true);
    box(dark, 30.35, 30.62, y - .075, y + .075, -3.01, -2.99, 0, true); box(flatc(0x2fa34a), 29.85, 29.86, y - .035, y + .035, -3.2, -3.13, 0, true);
    solid(29.9, 31.4, y - .09, y + .09, -4, -2.9);
  }
  for (let k = 0; k + 1 < ys.length; k++) for (const [from, s] of [[ys[k] + .08, 1], [ys[k + 1] - .08, -1]]) {   // two half doors in each gap, hinged on their cabinets
    const g = new THREE.Group(), pane = new THREE.Mesh(new THREE.BoxGeometry(.03, .75, .5), glass), rim = new THREE.Mesh(new THREE.BoxGeometry(.045, .03, .5), edge);
    pane.position.set(0, 0, -s * .25); rim.position.set(0, .39, -s * .25); g.add(pane, rim); at(g, 30.75, from, -3.38); add(g); doors.push({ g, y: from + s * .5, open: 0 });
  }
  for (const [a, b] of [[-9, -8.1], [8.1, 9]]) { box(T.steel, 29.9, 31.4, a, b, -4, -3.0, 1); solid(29.9, 31.4, a, b, -4, -2.9); }
  for (const x of [15, 16.3, 17.6]) { box(flatc(0x1c4f9c), x, x + 1, 8.45, 9, -4, -2.15, 0); box(T.steel, x + .1, x + .9, 8.43, 8.45, -2.95, -2.3, 1); box(flatc(0x6fc3ee), x + .2, x + .8, 8.41, 8.43, -2.85, -2.4, 0, true); box(dark, x + .3, x + .7, 8.41, 8.43, -3.2, -3.08, 0, true); solid(x, x + 1, 8.45, 9, -4, -2.15); }

  const word = (text, w) => glowing(words(text, Math.round(w * 280)));
  const sign = (text, w, x, y, z) => { const m = word(text, w), z1 = z + w * 128 / Math.round(w * 280); up(m, x, y - w / 2, x, y + w / 2, z, z1, 0, true); up(m, x + .03, y + w / 2, x + .03, y - w / 2, z, z1, 0, true); for (const d of [-w / 2 + .2, w / 2 - .2]) tube([x + .015, y + d, z1], [x + .015, y + d, z1 + .3], .012, 0x6a7074); };
  sign(`${ends[0]}  ·  ${ends[1]}`, 5.4, 28.5, 0, -1.72);
  up(word(name.toUpperCase(), 4), 24, 8.97, 20, 8.97, -2.2, -1.75, 0, true);

  // framed things on a wall. wall: its y, side: 1 the wall is on the left of x, -1 on the right
  const framed = (mat, x, wall, side, z, w, h) => { const near = wall - side * .06, a = side > 0 ? x + w : x, b = side > 0 ? x : x + w; box(T.steel, x - .06, x + w + .06, Math.min(wall, near), Math.max(wall, near), z - .06, z + h + .06, 1); up(mat, a, near - side * .004, b, near - side * .004, z, z + h, 0, true); };
  const map = glowing(lineMap(name)), posters = [0, 1, 2, 3].map(i => glowing(poster(i)));
  framed(map, 33, 9, 1, -3.0, 2.6, 1.3);
  const clock = canvas(256, 256, g => { g.fillStyle = '#f4f2ec'; g.beginPath(); g.arc(128, 128, 126, 0, 7); g.fill(); g.strokeStyle = '#16181b'; g.lineWidth = 8; g.stroke(); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.lineWidth = i % 3 ? 5 : 10; g.beginPath(); g.moveTo(128 + Math.sin(a) * 96, 128 - Math.cos(a) * 96); g.lineTo(128 + Math.sin(a) * 114, 128 - Math.cos(a) * 114); g.stroke(); } for (const [a, r, w] of [[-1.0, 62, 11], [1.05, 94, 7]]) { g.lineWidth = w; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.sin(a) * r, 128 - Math.cos(a) * r); g.stroke(); } });
  const clockAt = (x, y) => { for (const s of [-1, 1]) { const o = add(new THREE.Mesh(new THREE.CircleGeometry(.3, 32), glowing(clock))); at(o, x + s * .067, y, -4.6); o.rotation.y = s * Math.PI / 2; } tube([x - .06, y, -4.6], [x + .06, y, -4.6], .32, 0x3a3e42); tube([x, y, -4.3], [x, y, -3.8], .025, 0x6a7074); };
  const bin = (x, y, z) => { tube([x, y, z + .06], [x, y, z + .82], .2, 0x4a5258); tube([x, y, z + .82], [x, y, z + .87], .23, 0xb8bec2); tube([x, y, z + .871], [x, y, z + .875], .15, 0x111214); posts.push({ x: X + x, y, r: .25, z0: z, z1: z + .9 }); };
  bin(27, 8.4, -4); bin(64, 2.6, -8); bin(112, 2.6, -8);

  // stair down to the platforms
  stair(45, -4); flat(nosing, 44.9, 45, -1.5, 1.5, -3.995, 1, 0, true);   // the stair down to the platforms shows from the hall
  room(T.wall, 53, 1.5, 45, 1.5, -8, -1); room(T.wall, 45, -1.5, 53, -1.5, -8, -1);
  face(T.ceil, [45, -1.5, -1], [8, 0, -2.8], [0, 3, 0], [-.33, 0, -.94], 1);

  // platforms, two tracks between them
  floors.push([53, 153, -3, 3, -8]);
  flat(T.floor, 53, 153, -.9, 3, -8); flat(T.band, 53, 153, -1.9, -.9, -8, 1, 2); flat(T.floor, 53, 153, -2.6, -1.9, -8); flat(T.yellow, 53, 153, -3, -2.6, -8, 1, 1.6);
  flat(T.floor, 53, 153, -17, -11.4, -8); flat(T.yellow, 53, 153, -11.4, -11, -8, 1, 1.6);
  for (const y of [-3, -11]) up(T.black, y === -3 ? 153 : 53, y, y === -3 ? 53 : 153, y, -9.1, -8, 2);
  flat(T.track, 41, 165, -11, -3, -9.1, 1, 2);
  for (const c of [-4.5, -9.5]) { for (const d of [-.72, .72]) box(T.steel, 41, 165, c + d - .035, c + d + .035, -8.98, -8.86, 1.5); for (let x = 53.4; x < 153; x += .65) box(T.brown, x, x + .25, c - 1.2, c + 1.2, -9.1, -8.98, 1); }
  flat(T.ceil, 53, 153, -17, 3, -3.8, -1, 1.2);
  // above each platform edge the lamps hang in one line, and over it stand the flat arches with their thin steel trusses
  const steelLine = flatc(0xaab0b3), back = flatc(0x3b4042), bar = (ax, az, bx, bz, y, w, mat = steelLine) => { const l = Math.hypot(bx - ax, bz - az), px = -(bz - az) / l * w, pz = (bx - ax) / l * w; face(mat, [ax, y, az], [bx - ax, 0, bz - az], [px, 0, pz], [0, 1, 0], 0, true); };
  const arch = (p, t) => [p + 5 * t, -4.33 + .5 * Math.sin(Math.PI * t)];
  for (let p = 58.35; p < 148; p += 5) for (const [y, side] of [[-2.7, 1], [-11.3, -1]]) {
    for (let j = 0; j < 12; j++) { const a = arch(p, j / 12), b = arch(p, (j + 1) / 12); face(back, [a[0], y - side * .04, -4.33], [b[0] - a[0], 0, 0], [0, 0, (a[1] + b[1]) / 2 + 4.33], [0, side, 0], 0, true); bar(a[0], a[1], b[0], b[1], y, .05); }
    bar(p, -4.33, p + 5, -4.33, y, .045);
    for (let j = 0; j < 8; j++) { const a = arch(p, j / 8), b = arch(p, (j + 1) / 8), m = arch(p, (j + .5) / 8); bar(a[0], -4.33, m[0], m[1], y, .022); bar(m[0], m[1], b[0], -4.33, y, .022); bar(m[0] - .011, -4.33, m[0] - .011, m[1], y, .022); }
  }
  room(T.wall, 153, 3, 53, 3, -8, -3.8); room(T.wall, 53, 3, 53, 1.5, -8, -3.8); room(T.wall, 53, -1.5, 53, -3, -8, -3.8); room(T.wall, 153, -3, 153, 3, -8, -3.8); stop(53, -3, 153, -3, -8, -5);
  up(T.wall, 53, -17, 153, -17, -8, -3.8); up(T.wall, 53, -11, 53, -17, -8, -3.8); up(T.wall, 153, -17, 153, -11, -8, -3.8); skirt(53, -17, 153, -17, -8);
  for (const [x, d] of [[53, -1], [153, 1]]) {   // tunnel mouths
    up(T.black, x, d < 0 ? -11 : -3, x, d < 0 ? -3 : -11, -4.6, -3.8);
    for (const y of [-3, -11]) up(dark, x, y, x + d * 12, y, -9.1, -4.6, 0, true);
    flat(dark, Math.min(x, x + d * 12), Math.max(x, x + d * 12), -11, -3, -4.6, -1, 0, true); up(dark, x + d * 12, -11, x + d * 12, -3, -9.1, -4.6, 0, true);
  }
  for (let x = 58; x < 151; x += 5) { box(T.brown, x, x + .7, -7.3, -6.7, -9.1, -3.8, 1.5); box(dark, x + .28, x + .42, -6.7, -6.69, -8.4, -4.6, 0, true); box(T.ceil, x + .15, x + .55, -17, 3, -4.02, -3.8, 1); }
  const seats = [flatc(0xd8861f), flatc(0xd8861f)];
  for (const [wall, side] of [[3, 1], [-17, -1]]) {   // side walls: name band, posters, the line map, benches, a fire hose
    const near = wall - side * .03, run = (mat, x0, x1, z0, z1, off, tile = 0, glow) => up(mat, side > 0 ? x1 : x0, wall - side * off, side > 0 ? x0 : x1, wall - side * off, z0, z1, tile, glow);
    run(flatc(0x122247), 53, 153, -5.75, -5.25, .03);
    for (let x = 62; x < 150; x += 18) run(word(name.toUpperCase(), 3), x, x + 3, -5.74, -5.29, .05, 0, true);
    let i = side > 0 ? 0 : 2; for (let x = 68; x < 146; x += 12) framed(posters[i++ % 4], x, wall, side, -7.45, 1.1, 1.62);
    framed(map, 58, wall, side, -7.2, 2.4, 1.2);
    for (let x = 71.5; x < 148; x += 12) {
      const y0 = Math.min(near - side * .12, near - side * .55), y1 = Math.max(near - side * .12, near - side * .55);
      for (let k = 0; k < 4; k++) { const a = x + k * .56; box(seats[0], a, a + .48, y0, y1, -7.57, -7.52, 0); box(seats[1], a, a + .48, near - side * .1 - .025, near - side * .1 + .025, -7.45, -7.05, 0); }
      const mid = (y0 + y1) / 2; tube([x, mid, -7.62], [x + 2.16, mid, -7.62], .035, 0x9aa0a4); for (const a of [x + .25, x + 1.9]) tube([a, mid, -8], [a, mid, -7.62], .03, 0x9aa0a4);
      if (side > 0) solid(x, x + 2.16, y0, y1, -8, -7.4);
    }
  }
  const hose = glowing(canvas(256, 256, g => { g.fillStyle = '#b4231f'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#fff'; g.lineWidth = 9; for (const r of [26, 48, 70]) { g.beginPath(); g.arc(128, 108, r, 0, 7); g.stroke(); } g.beginPath(); g.moveTo(198, 108); g.lineTo(198, 186); g.stroke(); write(g, 'BOCA DE', 128, 204, 30); write(g, 'INCÊNDIO', 128, 236, 30); }));
  for (const x of [64.8, 120.5]) framed(hose, x, 3, 1, -7.25, .8, .8);
  for (const x of [66, 102, 138]) { for (const d of [-2.6, -.4]) tube([x, d, -4.3], [x, d, -3.8], .012, 0x6a7074); const m = word(`Sentido ${ends[0]}`, 3.2); up(m, x - .03, -3, x - .03, 0, -4.75, -4.3, 0, true); up(m, x + .03, 0, x + .03, -3, -4.75, -4.3, 0, true); }
  clockAt(78, -1.2); clockAt(126, -1.2);
  // the departure boards, amber on black
  const board = glowing(canvas(512, 128, g => { g.fillStyle = '#0b0b0c'; g.fillRect(0, 0, 512, 128); write(g, `${ends[0]}`.toUpperCase(), 190, 44, 40, '#ffab2e', 700, 340); write(g, '02:40', 440, 44, 40, '#ffab2e', 700); write(g, `${ends[0]}`.toUpperCase(), 190, 94, 40, '#ffab2e', 700, 340); write(g, '08:15', 440, 94, 40, '#ffab2e', 700); }));
  for (const x of [72, 121]) { box(flatc(0x141517), x - .06, x + .06, -1.95, -.05, -5.0, -4.48, 0); up(board, x - .065, -1.9, x - .065, -.1, -4.96, -4.52, 0, true); up(board, x + .065, -.1, x + .065, -1.9, -4.96, -4.52, 0, true); for (const d of [-1.7, -.3]) tube([x, d, -4.48], [x, d, -3.8], .015, 0x6a7074); }

  // ---------- light
  // what is solid, in 0.2 m cells just behind every face
  let due = 0; const breathe = async () => { if (performance.now() < due) return; await new Promise(f => setTimeout(f)); due = performance.now() + 12; }; await breathe();
  const C = .2, NX = 840, NY = 145, NZ = 70, full = new Uint8Array(NX * NY * NZ);
  const cell = (x, y, z) => { const i = Math.floor((x + 2) / C), j = Math.floor((y + 18) / C), k = Math.floor((z + 10) / C); return i < 0 || j < 0 || k < 0 || i >= NX || j >= NY || k >= NZ ? -1 : (i * NY + j) * NZ + k; };
  for (const f of faces) if (!f.glow) { await breathe(); const nu = Math.ceil(Math.hypot(...f.u) / .15), nv = Math.ceil(Math.hypot(...f.v) / .15); for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { const c = cell(...[0, 1, 2].map(k => f.o[k] + f.u[k] * i / nu + f.v[k] * j / nv - f.n[k] * .03)); if (c >= 0) full[c] = 1; } }
  const shut = (p, n) => {   // 1 = open, less = in a corner
    const a = Math.abs(n[2]) < .9 ? [-n[1], n[0], 0] : [1, 0, 0], b = [n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]], q = [0, 1, 2].map(k => p[k] + n[k] * .23);
    let hit = 0;
    for (let s = 0; s < 8; s++) { const c = Math.cos(s * Math.PI / 4), d = Math.sin(s * Math.PI / 4), dir = [0, 1, 2].map(k => (a[k] * c + b[k] * d) * .88 + n[k] * .47);
      for (const [r, w] of [[.12, 1], [.34, .75], [.7, .45], [1.2, .2]]) { const i = cell(q[0] + dir[0] * r, q[1] + dir[1] * r, q[2] + dir[2] * r); if (i >= 0 && full[i]) { hit += w; break; } } }
    return 1 - .075 * hit;
  };
  const pit = p => { if (!(p[1] > -11.05 && p[1] < -2.95 && p[2] < -3.9 && p[0] > 40)) return 1; const mouth = Math.max(0, p[0] - 148, 58 - p[0]); return (p[2] < -8.02 ? .4 : p[2] < -7.4 ? .7 : 1) * Math.max(.1, 1 - mouth / 6); };   // the track bed and the way into the tunnels
  const light = (p, n) => {
    let s = 0; for (const [x, y, z, i, r2] of lamps) { const dx = x - p[0], dy = y - p[1], dz = z - p[2], d2 = dx * dx + dy * dy + dz * dz; if (d2 > 80) continue; const f = (n[0] * dx + n[1] * dy + n[2] * dz) / Math.sqrt(d2 + .01); s += i * (.06 + .94 * Math.max(0, f)) / (1 + d2 / r2) ** 1.7; }
    const dim = (n[2] < -.3 ? .4 : 1) * (p[2] < -4 && (p[1] < -16.9 || p[0] > 152.9) ? .42 : 1);   // ceilings and the far walls stay dark
    return Math.max(.025, Math.min(1.15, (.105 + .8 * s / (1 + .25 * s)) * dim * shut(p, n) * pit(p)));
  };
  const cuts = l => { if (l <= .4) return [0, l]; if (l <= 1.6) return [0, .12, l / 2, l - .12, l]; const out = [0, .12, .35], n = Math.ceil((l - 1.4) / .85); for (let i = 0; i <= n; i++) out.push(.7 + (l - 1.4) * i / n); return [...out, l - .35, l - .12, l]; };
  const parts = new Map();
  for (const f of faces) {
    const lu = Math.hypot(...f.u), lv = Math.hypot(...f.v), us = f.glow ? [0, lu] : cuts(lu), vs = f.glow ? [0, lv] : cuts(lv), nu = us.length - 1, nv = vs.length - 1;
    if (!parts.has(f.mat)) parts.set(f.mat, { p: [], t: [], c: [], i: [] }); const m = parts.get(f.mat), base = m.p.length / 3;
    for (const b of vs) { await breathe(); for (const a of us) { const q = [0, 1, 2].map(k => f.o[k] + f.u[k] * a / lu + f.v[k] * b / lv), c = f.glow ? 1 : light(q, f.n); m.p.push(X + q[0], q[2], -q[1]); m.t.push(f.tile ? a / f.tile : a / lu, f.tile ? b / f.tile : b / lv); m.c.push(c, c * .985, c * .95); } }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = base + j * (nu + 1) + i, b = a + 1, d = a + nu + 1, e = d + 1; m.i.push(a, b, e, a, e, d); }
  }
  for (const [mat, m] of parts) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(m.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(m.t, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(m.c, 3)); g.setIndex(m.i);
    const material = mat.isTexture ? new THREE.MeshBasicMaterial({ map: mat, vertexColors: true, side: THREE.DoubleSide, ...(mat.userData.polished && { transparent: true, opacity: .9 }) }) : (mat.side = THREE.DoubleSide, mat.vertexColors = true, mat);
    add(new THREE.Mesh(g, material));
  }

  const ground = (x, y, top = Infinity) => { let z = null; for (const [x0, x1, y0, y1, h] of floors) if (x - X >= x0 && x - X <= x1 && y >= y0 && y <= y1 && h <= top && (z === null || h > z)) z = h; return z === null ? null : { z, sx: 0, sy: 0, kind: 'calcada' }; };
  const update = (eye, dt) => {   // the doors cast no shadow, so nothing is returned
    for (const d of doors) { const want = Math.abs(eye.x - (X + 30.7)) < 1.9 && Math.abs(-eye.z - d.y) < .9 && eye.y < -1 && eye.y > -4 ? 1 : 0; if (d.open === want) continue; d.open = want > d.open ? Math.min(1, d.open + dt * 4) : Math.max(0, d.open - dt * 3); d.g.scale.z = 1 - .93 * d.open; }
  };
  return { ground, walls, posts, update, light() {}, dispose() { for (const o of loose) { scene.remove(o); o.traverse(m => { m.geometry?.dispose(); m.material?.map?.dispose(); m.material?.dispose(); }); } } };
}
