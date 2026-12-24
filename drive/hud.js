// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The instruments on the picture, in the style of menu/: night, white, tram yellow, condensed capitals.
const CSS = `:host { all: initial; --night: #101315; --panel: #101315d9; --white: #f5f4ef; --dim: #c3c6c4; --tram: #f8b90f; --red: #ff5a3c;
  font: 600 18px/1.35 "Avenir Next Condensed", "Roboto Condensed", Bahnschrift, "HelveticaNeue-CondensedBold", "Arial Narrow", sans-serif-condensed, sans-serif; color: var(--white); -webkit-font-smoothing: antialiased }
*, ::before { box-sizing: border-box } [hidden] { display: none !important }
.dash { position: fixed; right: 28px; bottom: 44px; width: 324px; background: var(--panel); padding: 10px 18px 14px; z-index: 9; pointer-events: none; text-transform: uppercase }
.top { display: flex; align-items: flex-end; justify-content: space-between; line-height: .86 }
.speed { font-size: 92px; font-weight: 800; letter-spacing: -.02em; font-variant-numeric: tabular-nums } .speed small { font-size: 21px; font-weight: 600; letter-spacing: 0; color: var(--dim); margin-left: 8px }
.gear { font-size: 50px; font-weight: 800; min-width: 52px; text-align: center; background: var(--tram); color: var(--night); padding: 9px 8px 5px } .gear.hand { background: var(--white) }
.revs { position: relative; height: 12px; margin-top: 12px; background: linear-gradient(90deg, #f5f4ef40 0 88.5%, #ff5a3c80 88.5%) } .revs i { position: absolute; inset: 0; background: linear-gradient(90deg, var(--tram) 0 88.5%, var(--red) 88.5%); clip-path: inset(0 100% 0 0) }
.revs::before { content: ""; position: absolute; inset: 0; z-index: 1; background: repeating-linear-gradient(90deg, #0000 0 calc(100% / 7 - 2px), var(--night) calc(100% / 7 - 2px) calc(100% / 7)) }
.lamps { display: flex; gap: 6px; margin-top: 9px; font-size: 15px; line-height: 1 } .lamps span { padding: 4px 7px 2px; background: #f5f4ef1c; color: #f5f4ef66 } .lamps .on { background: var(--tram); color: var(--night) } .lamps .hot { background: var(--red); color: var(--night) }
.street { position: fixed; left: 28px; bottom: 44px; z-index: 9; font-size: clamp(30px, 3.2vw, 52px); font-weight: 700; font-style: italic; line-height: 1; text-transform: uppercase; text-shadow: 0 2px 0 var(--night), 0 0 12px #000a; pointer-events: none; opacity: 0 }
.street.on { animation: here 4.5s both } @keyframes here { 0% { opacity: 0 } 10%, 75% { opacity: 1 } 100% { opacity: 0 } }
.say { position: fixed; left: 50%; bottom: 12%; translate: -50%; z-index: 9; background: var(--panel); padding: 10px 18px; font-size: 22px; pointer-events: none; transition: opacity .2s; opacity: 0 } .say.on { opacity: 1 } .say.high { bottom: auto; top: 120px }
kbd { font: inherit; font-weight: 700; display: inline-block; padding: 0 .5em; background: var(--white); color: var(--night); border-radius: 2px; margin-right: 6px }
.keys { position: fixed; left: 50%; top: 24px; translate: -50%; z-index: 9; background: var(--panel); padding: 7px 14px; display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 16px; pointer-events: none; font-weight: 500; max-width: 92vw; transition: opacity .6s } .keys.off { opacity: 0 }
.cover { position: fixed; inset: 0; z-index: 8; background: #000; opacity: 0; pointer-events: none } .cover.on { animation: cover .7s ease-out } @keyframes cover { 0% { opacity: 1 } 40% { opacity: 1 } 100% { opacity: 0 } }
@media (max-width: 640px) { .dash { right: 10px; bottom: 72px; zoom: .62 } .street { left: 12px; bottom: 150px; font-size: 26px } .say { bottom: 176px; font-size: 18px; white-space: nowrap }
  .keys { top: 10px; font-size: 14px; padding: 5px 8px; gap: 4px 10px; width: max-content } .keys .more { display: none } }
@media (prefers-reduced-motion: reduce) { .say, .keys { transition: none } }`;
const FIRST = /^(W S|A D|C|R|E)$/; // all there is room for on a narrow screen
const KEYS = [['W S', 'drive, brake, reverse'], ['A D', 'steer'], ['Space', 'handbrake'], ['C', 'camera'], ['H', 'horn'], ['L', 'lights'], ['Z X', 'gears'], ['Q F B', 'look left, right, back'], [', .', 'indicators'], ['T', 'stability'], ['R', 'back on the road'], ['E', 'get out']];

export function instruments(shared = () => false) {
  // shared(): the page draws all hints itself (walk.hint of the menu), then line and row of keys stay hidden here and `said` is asked for instead
  const host = document.createElement('div'),
    r = host.attachShadow({ mode: 'open' });
  r.innerHTML = `<style>${CSS}</style><div class="cover"></div>
    <div class="dash" hidden><div class="top"><div class="speed"><b>0</b><small>km/h</small></div><div class="gear">1</div></div><div class="revs"><i></i></div>
    <div class="lamps"><span>ABS</span><span>ESC</span><span>Lights</span><span>Hold</span><span>◀</span><span>▶</span></div></div>
    <p class="street" style="margin:0"></p><p class="say" style="margin:0" role="status"></p>
    <div class="keys off">${KEYS.map(([k, t]) => `<span${FIRST.test(k) ? '' : ' class="more"'}><kbd>${k}</kbd>${t}</span>`).join('')}</div>`;
  document.body.append(host);
  const $ = (s) => r.querySelector(s),
    dash = $('.dash'),
    num = $('.speed b'),
    gear = $('.gear'),
    bar = $('.revs i'),
    [abs, esc, lit, held, left, right] = r.querySelectorAll('.lamps span'),
    say = $('.say'),
    keys = $('.keys'),
    street = $('.street');
  let shown = '',
    timer,
    said = null,
    hint = false;
  const set = (el, k, v) => el[k] !== v && (el[k] = v);
  return {
    show(on) {
      dash.hidden = !on;
      street.hidden = !on || !!document.querySelector('#lisboa-menu'); // in the walk the menu tells the street
      say.classList.remove('on', 'high');
      hint = false;
      said = null;
      shown = '';
      keys.classList.toggle('off', !on || shared());
      clearTimeout(keys.t);
      if (on) keys.t = setTimeout(() => keys.classList.add('off'), 9000);
    },
    veil(on) {
      host.style.display = on ? 'none' : '';
    },
    inCar(on) {
      dash.style.visibility = on ? 'hidden' : ''; // the car's own dials show it
      say.classList.toggle('high', on); // not over the steering wheel
    },
    near(on) {
      if (on === hint) return;
      hint = on;
      if (on) say.innerHTML = '<kbd>E</kbd>Drive';
      say.classList.toggle('on', on);
    },
    get said() {
      return said;
    },
    say(text, key) {
      said = { key, text };
      say.innerHTML = key ? `<kbd>${key}</kbd>${text}` : text;
      say.classList.toggle('on', !shared());
      clearTimeout(timer);
      timer = setTimeout(() => ((said = null), hint || say.classList.remove('on')), key ? 400 : 1800); // a key's line is said anew in every picture, as long as it holds
    },
    fade() {
      $('.cover').classList.remove('on');
      void host.offsetWidth;
      $('.cover').classList.add('on');
    },
    draw(s) {
      set(num, 'textContent', String(Math.round(s.speed)));
      set(gear, 'textContent', s.gear);
      set(gear, 'className', s.manual ? 'gear hand' : 'gear');
      bar.style.clipPath = `inset(0 ${(100 - Math.min(100, s.rpm / 70)).toFixed(1)}% 0 0)`;
      set(abs, 'className', s.abs ? 'on' : '');
      set(esc, 'textContent', s.off ? 'ESC off' : 'ESC');
      set(esc, 'className', s.off ? 'hot' : s.esc ? 'on' : '');
      set(lit, 'className', s.lit ? 'on' : '');
      set(held, 'className', s.held ? 'on' : '');
      set(left, 'className', s.left ? 'on' : '');
      set(right, 'className', s.right ? 'on' : '');
      if (s.street && s.street !== shown) {
        shown = street.textContent = s.street;
        street.classList.remove('on');
        void street.offsetWidth;
        street.classList.add('on');
      }
    },
  };
}

// The car's own instruments: draws speed, revs, gear and lamps over the still picture of material `screen_cluster`. Places as in cluster() of parts/vehicles/tex_megane_inside.py, 1024 x 384 over the glass.
export function dials(material, THREE) {
  const c = Object.assign(document.createElement('canvas'), { width: 1024, height: 384 }),
    g = c.getContext('2d'),
    map = new THREE.CanvasTexture(c);
  Object.assign(map, { colorSpace: THREE.SRGBColorSpace, flipY: false, anisotropy: 8 });
  if (material.emissiveMap) material.emissiveMap = map;
  if (material.map) material.map = map;
  material.needsUpdate = true;
  const text = (x, y, t, size, colour = '#eceef2') => {
      g.font = `italic 600 ${size}px "Avenir Next Condensed", "Roboto Condensed", Bahnschrift, "Arial Narrow", sans-serif`;
      g.fillStyle = colour;
      g.fillText(t, x, y);
    },
    lamp = (x, y, t, on, colour) => on && text(x, y, t, 30, colour);
  let last = '';
  // the car's Sport setting as in photo A36: rev counter with the speed in it, red glow on the horizon, the car on its road, trip and fuel on the left, load and total distance on the right.
  // assumed: fuel, water and total distance (nobody drove this car before), and where the gear of the automatic stands (the photo is of a manual)
  const X = 512,
    Y = 250,
    R = 224,
    red = '#e0281a',
    pale = '#c9ccd4',
    angle = (i) => ((160 + (220 / 7) * i) * Math.PI) / 180, // 0 to 7 thousand from lower left over the top to lower right
    ray = (i, r0, r1, wide, colour) => {
      const a = angle(i);
      line(colour, wide, [X + r0 * Math.cos(a), Y + r0 * Math.sin(a)], [X + r1 * Math.cos(a), Y + r1 * Math.sin(a)]);
    },
    arc = (from, to, r, wide, colour) => {
      g.strokeStyle = colour;
      g.lineWidth = wide;
      g.beginPath();
      g.arc(X, Y, r, angle(from), angle(to));
      g.stroke();
    },
    line = (colour, wide, ...points) => {
      g.strokeStyle = colour;
      g.lineWidth = wide;
      g.beginPath();
      for (const p of points) g.lineTo(...p);
      g.stroke();
    },
    area = (colour, ...points) => {
      g.fillStyle = colour;
      g.beginPath();
      for (const p of points) g.lineTo(...p);
      g.fill();
    },
    box = (colour, x, y, w, h) => ((g.fillStyle = colour), g.fillRect(x, y, w, h)),
    glow = g.createRadialGradient(0, 0, 4, 0, 0, 100);
  glow.addColorStop(0, 'rgba(255,60,30,.95)');
  glow.addColorStop(1, 'rgba(200,10,5,0)');
  const level = (x, full, hot) => {
    line(pale, 2, [x, 352], [x + 170, 352]);
    for (let i = 0; i < 5; i++) line(pale, 2, [x + i * 42.5, 344], [x + i * 42.5, 352]);
    box(red, x + hot * 150, 344, 20, 7);
    box('#eceef2', x + full * 170 - 3, 338, 6, 16);
  };
  // what never changes, drawn once
  const still = Object.assign(document.createElement('canvas'), { width: 1024, height: 384 });
  function scenery() {
    box('#000', 0, 0, 1024, 384);
    g.save();
    g.beginPath();
    g.rect(0, 0, 1024, 208);
    g.clip();
    g.translate(X, 208);
    g.scale(1.45, 0.75);
    g.fillStyle = glow;
    g.fillRect(-110, -110, 220, 110);
    g.restore();
    const beam = g.createLinearGradient(20, 0, 1004, 0);
    for (const [at, a] of [[0, 0.1], [0.5, 1], [1, 0.1]]) beam.addColorStop(at, `rgba(255,60,40,${a})`);
    line(beam, 2, [20, 208], [1004, 208]);
    line('#8a8d94', 2, [X - 18, 226], [X - 150, 350]);
    line('#8a8d94', 2, [X + 18, 226], [X + 150, 350]);
    // the car from behind
    area('#c3271c', [X - 24, 306], [X - 17, 288], [X + 17, 288], [X + 24, 306]);
    area('#1c2026', [X - 19, 305], [X - 14, 292], [X + 14, 292], [X + 19, 305]);
    area('#d92c1f', [X - 32, 312], [X - 25, 305], [X + 25, 305], [X + 32, 312], [X + 32, 336], [X - 32, 336]);
    box('#ff8a70', X - 31, 313, 17, 5);
    box('#ff8a70', X + 14, 313, 17, 5);
    box('#e9ebef', X - 9, 321, 18, 6);
    box('#15171b', X - 29, 336, 11, 7);
    box('#15171b', X + 18, 336, 11, 7);
    // rev counter
    arc(0, 7, R, 3, pale);
    arc(6, 7, R - 9, 15, '#a01c12');
    for (let i = 0; i <= 28; i++) ray(i / 4, R - 1, R - (i % 4 ? 11 : 24), i % 4 ? 2 : 5, i >= 24 ? '#ff5a3c' : '#e1e4eb');
    for (let i = 0; i < 8; i++) text(X + 176 * Math.cos(angle(i)), Y + 176 * Math.sin(angle(i)), String(i), 42, i >= 6 ? '#ff5a3c' : '#eceef2');
    text(X, 104, 'km/h', 24, '#bec2ca');
    // left: the row of pages (car, music, way, settings), the first one chosen
    line(pale, 3, [58, 48], [63, 36], [81, 36], [86, 48], [86, 56], [58, 56], [58, 48], [86, 48]);
    line(pale, 3, [118, 56], [118, 36], [132, 33], [132, 52]);
    line(pale, 3, [164, 56], [174, 33], [184, 56], [174, 50], [164, 56]);
    for (let i = 0; i < 3; i++) line(pale, 3, [220 - 11 * Math.cos(i * 1.05), 45 - 11 * Math.sin(i * 1.05)], [220 + 11 * Math.cos(i * 1.05), 45 + 11 * Math.sin(i * 1.05)]);
    box('#5c6068', 40, 64, 206, 2);
    box(red, 52, 62, 42, 5);
    text(142, 102, 'Trajeto', 32);
    for (const x of [44, 784]) box(red, x, 296, 196, 3);
    text(142, 322, '610 km', 26);
    level(57, 0.78, 0);
    level(797, 0.5, 1);
    // right: the setting, and the load of the engine in per cent of its power and torque
    text(882, 44, 'Sport', 34);
    for (let i = 0; i <= 8; i++) line(pale, 2, [893 - i * 1.2, 92 + i * 22], [(i % 2 ? 900 : 905) - i * 1.2, 92 + i * 22]);
    for (let i = 0; i <= 8; i++) line(pale, 2, [957 + i * 1.2, 92 + i * 22], [(i % 2 ? 950 : 945) + i * 1.2, 92 + i * 22]);
    for (let i = 0; i <= 4; i++) text(925, 92 + i * 44, String(100 - i * 25), 20);
    text(864, 180, 'HP', 22);
    text(990, 180, 'N.m.', 22);
    still.getContext('2d').drawImage(c, 0, 0);
  }
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  scenery();
  let km = 0,
    before = performance.now();
  return (s) => {
    const now = performance.now(),
      rpm = Math.min(7.2, s.rpm / 1000),
      [hp, nm] = [s.power, s.torque].map((v) => Math.round(Math.min(1, Math.max(0, v || 0)) * 44) * 4);
    km += (Math.abs(s.speed) * Math.min(1000, now - before)) / 3.6e6;
    before = now;
    const key = [Math.round(s.speed), Math.round(s.rpm / 40), hp, nm, km.toFixed(1), s.gear, s.manual, s.abs, s.esc, s.off, s.lit, s.held, s.left, s.right].join();
    if (key === last) return;
    last = key;
    g.drawImage(still, 0, 0);
    arc(0, Math.max(0.01, rpm), R - 9, 13, '#d2301c');
    ray(rpm, 186, R + 4, 7, '#ffffff');
    text(X, 164, String(Math.round(Math.abs(s.speed))), 96);
    text(142, 160, km.toFixed(1).replace('.', ','), 50);
    text(142, 200, 'km', 26, '#bec2ca');
    text(800, 164, s.gear === 'R' || s.gear === 'N' ? s.gear : (s.manual ? 'M' : 'D') + s.gear, 72);
    box(red, 880, 268 - hp, 8, hp);
    box(red, 966, 268 - nm, 8, nm);
    text(882, 322, `${24318 + Math.floor(km)} km`, 26);
    lamp(312, 352, 'ABS', s.abs, '#ffb020');
    lamp(712, 352, s.off ? 'ESC off' : 'ESC', s.esc || s.off, '#ffb020');
    lamp(316, 28, 'LUZES', s.lit, '#59d36a');
    lamp(712, 28, '(P)', s.held, '#ff4628');
    if (s.left) text(374, 26, '◀', 36, '#59d36a');
    if (s.right) text(650, 26, '▶', 36, '#59d36a');
    map.needsUpdate = true;
  };
}

// The screen in the middle: the real streets round the car from menu/map.json, the way it drives up, over the still picture of material `screen` (screen() in parts/vehicles/tex_megane_inside.py). No way is planned, so none is shown.
export function route(material, THREE) {
  const c = Object.assign(document.createElement('canvas'), { width: 1024, height: 1024 }),
    g = c.getContext('2d'),
    image = (material.emissiveMap ?? material.map)?.image,
    still = image && document.createElement('canvas'), // our own copy: the walk gives pictures away once they are on the graphics card
    map = new THREE.CanvasTexture(c),
    [TOP, BOTTOM] = [85, 683], // the part of the picture that is the map
    REACH = 330; // metres round the car that are kept ready
  Object.assign(map, { colorSpace: THREE.SRGBColorSpace, flipY: false, anisotropy: 8 });
  if (still) (Object.assign(still, { width: 1024, height: 1024 }), still.getContext('2d').drawImage(image, 0, 0, 1024, 1024));
  let parts = null,
    near = null,
    asked = false,
    last = '';
  const read = async () => {
    // each layer is one long path in half metres, south down; cut into its pieces, each with its first point
    const M = await fetch('/menu/map.json').then((r) => r.json());
    parts = Object.fromEntries(['block', 'green', 'net', 'tram'].map((k) => [k, M[k].split('M').slice(1).map((d) => [d, ...d.match(/-?\d+/g).slice(0, 2).map((v) => v / 2)])]));
  };
  return (x, y, heading, street) => {
    if (!asked) ((asked = true), read().catch(() => {})); // until it is here the map is empty: the still picture shows a way that nobody planned
    if (!still) return;
    const key = [Math.round(x), Math.round(y), Math.round(heading * 30), street, !!parts].join();
    if (key === last) return;
    last = key;
    if (parts && (!near || Math.hypot(near.x - x, near.y - y) > 80)) {
      near = { x, y };
      for (const k in parts) near[k] = new Path2D(parts[k].filter(([, a, b]) => Math.hypot(a - x, b + y) < REACH + (k === 'net' ? 200 : 80)).map(([d]) => 'M' + d).join(''));
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.drawImage(still, 0, 0);
    g.save();
    g.beginPath();
    g.rect(0, TOP, 1024, BOTTOM - TOP);
    g.clip();
    g.fillStyle = '#181c23';
    g.fillRect(0, TOP, 1024, BOTTOM - TOP);
    // the picture is 1024 dots over 150 mm and over 180 mm
    g.translate(512, 520);
    g.scale(3.1 / 2, (3.1 / 2) * (150 / 180));
    g.rotate(heading - Math.PI / 2);
    g.translate(-2 * x, 2 * y);
    if (near) {
      g.fillStyle = '#2b313c';
      g.fill(near.block, 'evenodd');
      g.fillStyle = '#1e3a2b';
      g.fill(near.green, 'evenodd');
      Object.assign(g, { lineJoin: 'round', lineCap: 'round', strokeStyle: '#59616f', lineWidth: 9 });
      g.stroke(near.net);
      Object.assign(g, { strokeStyle: '#a93528', lineWidth: 2 });
      g.stroke(near.tram);
    }
    g.restore();
    g.fillStyle = '#f5f6fa';
    g.strokeStyle = '#ec4230';
    g.lineWidth = 5;
    g.beginPath();
    for (const [a, b] of [[-30, 30], [0, -38], [30, 30], [0, 14]]) g.lineTo(512 + a, 520 + b);
    g.closePath();
    g.stroke();
    g.fill();
    if (street) {
      g.font = '600 40px "Avenir Next Condensed", "Roboto Condensed", Bahnschrift, "Arial Narrow", sans-serif';
      const w = Math.min(900, g.measureText(street).width);
      g.fillStyle = '#0c0e12e6';
      g.beginPath();
      g.roundRect(30, 104, w + 48, 72, 14);
      g.fill();
      g.fillStyle = '#f5f6fa';
      g.textBaseline = 'middle';
      g.fillText(street, 54, 142, 900);
    }
    if (material.emissiveMap !== map) {
      if (material.emissiveMap) material.emissiveMap = map;
      if (material.map) material.map = map;
      material.needsUpdate = true;
    }
    map.needsUpdate = true;
  };
}
