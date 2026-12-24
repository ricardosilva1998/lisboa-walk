// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// python3 tools/slot.py --web node parts/river/check.mjs [--views shore,above] [--shot folder] [--old] [--bench] [--lost] [--sleep] [--zoom x,y,w,h] [--real: on the page of Praça do Comércio] [--walk: in the realistic walk (/city/), with the river line of app/around.js swapped on the way to the browser] [--places comercio,maat: with these places in it] [--js code] [--pre code, before the pictures]
// Opens the test page in its own Chrome, takes the views, fails on any page error. --bench: milliseconds per picture with the old river, the new one, and no water, in turn. --lost: graphics card reset. --sleep: ten seconds asleep.
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import assert from 'node:assert';
import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { views: { type: 'string', default: 'shore,above,steps,air' }, shot: { type: 'string' }, old: { type: 'boolean' }, bench: { type: 'boolean' }, lost: { type: 'boolean' }, sleep: { type: 'boolean' }, real: { type: 'boolean' }, walk: { type: 'boolean' }, still: { type: 'boolean' }, move: { type: 'boolean' }, plain: { type: 'boolean' }, car: { type: 'boolean' }, places: { type: 'string' }, film: { type: 'string' }, js: { type: 'string' }, pre: { type: 'string' } } }),
  port = 41000 + process.pid % 8000,
  dir = mkdtempSync(join(tmpdir(), 'river-')),
  sleep = (ms) => new Promise((r) => setTimeout(r, ms)),
  server = spawn('python3', ['tools/serve.py', port, process.env.SITE ?? '.'], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' }),
  chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', '--window-size=1920,1080', '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
// what app/around.js needs for this water, see NOTES.md, "In the realistic walk"
const IN_WALK = [
  ["import { slimMap }", "import { addRiver } from '/parts/river/water.js';\nimport { slimMap }"],
  [/const river = new THREE\.Mesh\(new THREE\.CircleGeometry.*?scene\.add\(river\);/, 'const river = addRiver(scene, { level: far.index.river, toSun, sky: dome, cull: far.cull });'],
  ['shade(camera); renderer.shadowMap.needsUpdate = false;', 'shade(camera); renderer.shadowMap.needsUpdate = false; slice(camera, camera.near, FAR); river.update(renderer, eye);'],
  ['return { far, scene,', 'return { river, far, scene,'],
];
const IN_CITY = [ // city/main.js: with the river in view, go on drawing and do not average it over time while you stand
  ['!square?.moving) return;', '!square?.moving && !town?.river?.inView) return;'],
  ['const u = taaPass.uniforms;', 'const u = taaPass.uniforms; if (town?.river?.inView) u.moving.value = true;'],
];
// SITE=folder: a package (.public/site) in place of the project; with --walk --plain. All its places open by themselves
// NEXT=1: serve water-next.js in place of water.js, which is frozen for a release. NEXT=path: that file, to compare with an older one
// RED=1: paint the mark mesh red, to see where it draws
const RED = [['vec4(0., 0., 0., 4.)', 'vec4(1., 0., 0., 4.)'], ['blendSrc: THREE.ZeroFactor, blendDst: THREE.OneFactor', 'blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor']];
if (o.shot) mkdirSync(o.shot, { recursive: true });
let ok = false;
const late = setTimeout(() => (console.error('longer than four minutes, stopped'), chrome.kill(), server.kill(), process.exit(1)), process.env.SITE ? 1100000 : o.move || (o.walk && /rossio|metro/.test(o.views)) ? 560000 : 240000); // never hold the queue; all of Rossio is slow to load
try {
  const ws = await new Promise((res, rej) => {
      let s = '';
      chrome.stderr.on('data', (d) => ((s += d), s.match(/ws:\/\/\S+/) && res(s.match(/ws:\/\/\S+/)[0])));
      chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s)));
    }),
    page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find((t) => t.type === 'page'),
    sock = new WebSocket(page.webSocketDebuggerUrl),
    wait = new Map(),
    errors = [];
  await new Promise((r) => (sock.onopen = r));
  let id = 0;
  sock.onmessage = ({ data }) => {
    const m = JSON.parse(data);
    wait.get(m.id)?.(m);
    wait.delete(m.id);
    if (m.method === 'Runtime.consoleAPICalled' && /error|warn/.test(m.params.type)) {
      const t = m.params.args.map((a) => a.value ?? a.description).join(' ');
      if (!/Context Lost|Context Restored/.test(t)) (console.log(`[${m.params.type}]`, t.slice(0, 2500)), errors.push(t.slice(0, 200)));
    }
    if (m.method === 'Fetch.requestPaused') {
      const file = m.params.request.url.match(/(app|far|city|parts\/river)\/\w+\.js/)[0]; // town.js: do not wait for all of Rossio before the places come
      let code = readFileSync(new URL(`../../${process.env.NEXT && file === 'parts/river/water.js' ? (process.env.NEXT === '1' ? 'parts/river/water-next.js' : process.env.NEXT) : `${process.env.SITE ? process.env.SITE + '/' : ''}${file}`}`, import.meta.url), 'utf8');
      for (const [a, b] of file === 'parts/river/water.js' ? (process.env.RED ? RED : []) : file === 'app/town.js' ? [['await filled;', '']] : file === 'city/main.js' ? (code.includes('river?.inView') ? [] : IN_CITY) : code.includes('addRiver') ? [] : file === 'far/main.js' ? [["import * as THREE", "import '/parts/river/water.js';\nimport * as THREE"]] : IN_WALK) (assert(typeof a === 'string' ? code.includes(a) : a.test(code), `${file} changed: ${a}`), (code = code.replace(a, b)));
      if (file === 'parts/river/water.js') console.log('water served:', process.env.NEXT ?? 'its own', code.length, 'characters');
      cmd('Fetch.fulfillRequest', { requestId: m.params.requestId, responseCode: 200, responseHeaders: [{ name: 'content-type', value: 'text/javascript' }], body: Buffer.from(code).toString('base64') });
    }
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
  };
  const cmd = (method, params = {}) => new Promise((r) => (wait.set(++id, r), sock.send(JSON.stringify({ id, method, params })))),
    run = async (e) => {
      const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result;
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description);
      return r.result.value;
    },
    until = async (e) => {
      for (let i = 0; !(await run(e)); i++) {
        if (errors.length || i > (process.env.SITE ? 750 : 250)) throw new Error(`waited in vain for ${e}: ${errors.join('\n')}`);
        await sleep(200);
      }
    },
    picture = async (name) => o.shot && writeFileSync(join(o.shot, `${name}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  // counts the mirror pictures: under the loading screen, seen, and unseen (drawn while mirrorOn is 0)
  if (process.env.SITE) await cmd('Page.addScriptToEvaluateOnNewDocument', { source: `window.MIR = { covered: 0, seen: 0, unseen: 0, pictures: 0 }; { const wait = setInterval(() => { const r = window.city?.renderer; if (!r) return; clearInterval(wait); const was = r.render; r.render = function (s, c) { const u = window.city.town?.river?.material.uniforms, t = r.getRenderTarget(); if (u && t && t.texture === u.mirror.value) MIR[window.walk?.covered ? 'covered' : u.mirrorOn.value > 0 ? 'seen' : 'unseen']++; return was.apply(this, arguments); }; }, 5); }` });
  const swap = [...(o.walk && !o.plain ? ['app/around', 'city/main'] : []), ...(o.car && !o.plain ? ['far/main'] : []), ...(o.places ? ['app/town'] : []), ...(process.env.RED || process.env.NEXT ? ['parts/river/water'] : [])];
  if (swap.length) await cmd('Fetch.enable', { patterns: swap.map((f) => ({ urlPattern: `*/${f}.js` })) });
  if (o.car) {
    // the car's test page with nothing but the import: every pixel outside the water must stay as it was (--plain: without the import)
    await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/drive/?place=rossio` });
    await until('!!window.far?.ready && !far.stats().missing');
    await sleep(6000);
    await picture(o.plain ? 'car-plain' : 'car');
    assert.deepEqual(errors, []);
    ok = true;
    throw 'done';
  }
  const views = o.views.split(o.views.includes(';') ? ';' : ',');
  await cmd('Page.navigate', { url: process.env.SITE ? `http://127.0.0.1:${port}/menu/` : o.walk ? `http://127.0.0.1:${port}/city/${o.places ? '?places=' + o.places : ''}` : o.real ? `http://127.0.0.1:${port}/parts/comercio/?near&river` : `http://127.0.0.1:${port}/parts/river/?view=${views[0].split(':')[0]}${o.old ? '&old' : ''}` });
  if (o.real) (await until('!!window.test && far.ready'), await run(`import('/parts/river/test.js').then(() => window.river.view('${views[0].split(':')[0]}'))`));
  if (o.walk) {
    if (process.env.SITE) { // a package opens with its menu: press PLAY and wait until you stand on the street
      await until("window.menu?.open && menu.screen === 'start' && !!window.walk && !document.querySelector('.loading')");
      await run("document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()");
      await until('!menu.open');
      console.log('landed, mirror pictures', JSON.stringify(await run('MIR')));
      await run(`(() => { const c = city.renderer.domElement, hide = () => { for (const e of document.body.querySelectorAll('*')) if (e !== c && !e.contains(c)) e.style.setProperty('visibility', 'hidden', 'important'); }; hide(); setInterval(hide, 500); })()`); // the walk's own boards lie on the water
    }
    await until(o.plain ? '!!window.city?.town' : '!!window.city?.town?.river');
    if (views.some((v) => /rossio|metro/.test(v))) await until('!!window.city.square'), await run('city.square.filled.then(() => 1)');
    const { VIEWS } = JSON.parse(await run(`Promise.resolve(${JSON.stringify(readFileSync(new URL('test.js', import.meta.url), 'utf8'))}).then((t) => JSON.stringify({ VIEWS: Function('return ' + t.match(/const VIEWS = (\\{[\\s\\S]*?\\n\\});/)[1])() }))`));
    if (o.pre) await run(o.pre);
    // --move: eight pictures in a row, standing (s) and walking (w); every frame is asked whether the mirror is on and how far the water's clock went. view:key says which way to walk (f, b, l, r)
    if (o.move) {
      const go = async (pos, look, fov, wait = 3000) => {
          await run(`(() => { const d = (p) => [p[0], p[1], (p[2] ?? (city.town.under(p[0], p[1], 200)?.z ?? 0) + 1.62) - city.town.drop(p[1])]; city.lens(${fov}); city.jump({ pos: d(${JSON.stringify(pos)}), look: d(${JSON.stringify(look)}) }); })()`);
          await sleep(wait);
        },
        ready = async () => (await until('city.town.ready && !city.town.missing'), await until('!!city.town.spots'), await sleep(1500), await until('!city.town.busy'));
      await run(`(() => { window.log = []; const u = city.town.river.material.uniforms, f = (t) => (log.push([+t.toFixed(1), +u.mirrorOn.value.toFixed(2), +u.time.value.toFixed(3)]), requestAnimationFrame(f)); requestAnimationFrame(f); })()`);
      const sum = `(() => { const l = log; log = []; let on = 0, most = 0, frame = 0; for (let i = 1; i < l.length; i++) { on += (l[i][1] > 0) !== (l[i - 1][1] > 0); most = Math.max(most, Math.abs(l[i][2] - l[i - 1][2] - (l[i][0] - l[i - 1][0]) / 1000)); frame = Math.max(frame, l[i][0] - l[i - 1][0]); } return { frames: l.length, mirror: [...new Set(l.map((a) => a[1]))], switched: on, clockOff: +most.toFixed(3), longest: +frame.toFixed(0) }; })()`;
      if (process.env.START) {
        // down Rua Augusta over the stretch where the mirror starts, 600 to 500 m from the shore: a picture every 10 m
        const at = async (y, wait) => { const x = 36 + (y + 111) * 9 / 487; await go([x, y, null], [x - 7, y - 380, null], 50, wait); };
        await at(-190, 3000), await ready(), await at(-190, 1500);
        for (let y = -190; y >= -320; y -= 10) (await at(y, 700), await run('city.bench(3)'), await picture(`start${y}`), console.log('y', y, 'mirror', await run('+city.town.river.material.uniforms.mirrorOn.value.toFixed(2)'), JSON.stringify(await run('window.MIR ?? null'))));
        assert.deepEqual(errors, []);
        ok = true;
        throw 'done';
      }
      if (process.env.BACK) {
        // away from the river again, facing the houses: does the mirror go off while the walk goes on drawing? With cache/why-debug.js it says why it is on
        const why = async (name) => console.log(name.padEnd(26), JSON.stringify(await run('(() => { const w = window.WHY; window.WHY = undefined; return w ?? null; })()')), 'draws', await run('city.stats().calls'));
        for (const from of ['cais', 's_arch', 's_square']) {
          const [pos, look, fov] = VIEWS[from], houses = [pos[0], pos[1] + 60, pos[2]];
          await go(pos, houses, fov), await ready(), await go(pos, look, fov, 2500), await why(`${from} at the river`);
          await go(pos, houses, fov, 1300), await why(`${from} back, first 1.3 s`);
          for (const s of [1, 2]) (await sleep(2000), await why(`${from} standing ${s}`));
          await run("city.keys.add('f')"), await sleep(2000), await why(`${from} walking 1`), await sleep(1500), await why(`${from} walking 2`), await run('city.keys.clear()'), await picture(`back-${from}`);
          await go(pos, houses, fov, 1500), await why(`${from} set back`);
          for (let i = 0; i < 40; i++) { const a = Math.PI / 2 + 0.6 * Math.sin(i / 40 * 2 * Math.PI); await go(pos, [pos[0] + 60 * Math.cos(a), pos[1] + 60 * Math.sin(a), pos[2]], fov, 60); }
          await why(`${from} looking round`);
        }
        assert.deepEqual(errors, []);
        ok = true;
        throw 'done';
      }
      if (process.env.LIMITS) {
        // over each limit of the mirror in small steps: 150 m from the shore, 600 to 500 m, and 60 to 40 m above the river
        const lines = { near: [...Array(8).keys()].map((i) => [[62, -648 - 2 * i, -4.7], [30, -900, -9]]), far: [...Array(8).keys()].map((i) => [[21, -190 - 15 * i, 28], [21, -900, -10]]), down: [...Array(8).keys()].map((i) => [[21, -170, 56 - 4 * i], [21, -900, -10]]) };
        for (const [name, list] of Object.entries(lines)) {
          await go(...list[0], 50), await ready();
          const seen = [];
          for (const [i, [pos, look]] of list.entries()) (await go(pos, look, 50, 1200), await run('city.bench(2)'), await picture(`limit-${name}${i}`), seen.push(await run('+city.town.river.material.uniforms.mirrorOn.value.toFixed(2)')));
          console.log('limit', name, 'mirror', seen.join(' '));
        }
        assert.deepEqual(errors, []);
        ok = true;
        throw 'done';
      }
      if (process.env.TURNS) {
        for (const v of process.env.TURNS.split(',')) {
          const [pos, look, fov] = VIEWS[v], far_ = Math.hypot(look[0] - pos[0], look[1] - pos[1]), way = Math.atan2(look[1] - pos[1], look[0] - pos[0]);
          await go(pos, look, fov), await ready(), await go(pos, look, fov, 1500);
          for (const [how, step] of [['slow', 1], ['fast', 6]]) for (let i = 0; i < 9; i++) {
            const a = way + (4 - i) * step * Math.PI / 180, to = [pos[0] + Math.cos(a) * far_, pos[1] + Math.sin(a) * far_, look[2]];
            await go(pos, to, fov, 0), await run('city.bench(1)'), await picture(`turn-${v}-${how}${i}`);
          }
          // walking forward in steps of 5 cm, every picture
          for (let i = 0; i < 9; i++) { const d = i * .05 / far_, at = [pos[0] + (look[0] - pos[0]) * d, pos[1] + (look[1] - pos[1]) * d, pos[2]]; await go(at, look, fov, 0), await run('city.bench(1)'), await picture(`turn-${v}-step${i}`); }
          console.log(v, 'turned', JSON.stringify(await run('window.MIR ?? null')));
        }
        assert.deepEqual(errors, []);
        ok = true;
        throw 'done';
      }
      for (const v of views) {
        const [name, key = 'f'] = v.split(':'), [pos, look, fov] = VIEWS[name];
        await go(pos, look, fov), await ready(), await sleep(1500);
        for (const how of ['s', 'w']) {
          await run(sum), how === 'w' && (await run(`city.keys.add('${key}')`));
          const t = [];
          for (let i = 0; i < 8; i++) (t.push(Date.now()), await picture(`move-${name}-${how}${i}`), await sleep(120));
          await run('city.keys.clear()');
          console.log(name.padEnd(10), how === 's' ? 'standing' : 'walking ', `8 pictures in ${((t[7] - t[0]) / 1000).toFixed(1)} s`, JSON.stringify(await run(sum)), JSON.stringify(await run('city.stats().at ?? null')));
        }
      }
      // far water becomes near water: over the Baixa towards the river, 34 m up, in steps of 10 m; then once more in small steps, with pictures, where it turns
      const at = (y) => [[21, y, 34], [21, y - 300, 4], 50],
        on = async (y, wait) => (await go(...at(y), wait), run('city.town.river.material.uniforms.mirrorOn.value'));
      await go(...at(-120)), await ready();
      let was = await on(-120, 600), turn = null, line = [];
      for (let y = -130; y >= -560 && turn === null; y -= 10) { const m = await on(y, 350); line.push(`${y}:${m.toFixed(1)}`); if (m > 0 !== was > 0) turn = y; }
      console.log('switch over the Baixa', turn, line.join(' '));
      if (turn !== null) {
        await go(...at(turn + 12)), await ready(), await run(sum);
        const seen = [];
        for (let i = 0; i < 8; i++) (seen.push((await on(turn + 12 - 2 * i, 300)).toFixed(2)), await picture(`move-switch-${i}`));
        console.log('mirror in the 8 pictures', seen.join(' '), JSON.stringify(await run(sum)));
      }
      // a quick turn: from the houses to the water
      for (const from of (process.env.TURNFROM ?? 'cais,s_arch,s_square').split(',')) {
      const [pos, look, fov] = VIEWS[from];
      await go(pos, [pos[0], pos[1] + 60, pos[2]], fov), await ready(), await run(sum);
      await run(`(() => { const d = (p) => [p[0], p[1], (p[2] ?? (city.town.under(p[0], p[1], 200)?.z ?? 0) + 1.62) - city.town.drop(p[1])]; city.jump({ pos: d(${JSON.stringify(pos)}), look: d(${JSON.stringify(look)}) }); window.turned = log.length; })()`);
      for (let i = 0; i < 4; i++) await picture(`move-turn-${from}-${i}`);
      console.log(from, 'quick turn: mirror per frame after it', JSON.stringify(await run('log.slice(turned, turned + 20).map((l) => l[1])')));
      await go(pos, [pos[0], pos[1] + 60, pos[2]], fov, 2500);
      console.log('back to the houses, 2.5 s later: mirror', await run('city.town.river.material.uniforms.mirrorOn.value'), JSON.stringify(await run('city.bench(2).then(() => city.stats().calls)')), 'draws');
      }
      assert.deepEqual(errors, []);
      ok = true;
      throw 'done';
    }
    for (const v of views) {
      const [pos, look, fov] = VIEWS[v];
      const jump = () => run(`(() => { const d = (p) => [p[0], p[1], (p[2] ?? (city.town.under(p[0], p[1], 200)?.z ?? 0) + 1.62) - city.town.drop(p[1])]; city.lens(${fov}); city.jump({ pos: d(${JSON.stringify(pos)}), look: d(${JSON.stringify(look)}) }); return city.town.under(${pos[0]}, ${pos[1]}, 200)?.z ?? null; })()`);
      await jump();
      await sleep(3000);
      await until('city.town.ready && !city.town.missing');
      if (o.places || process.env.SITE) await until('!!city.town.spots'), await sleep(1500), await until('!city.town.busy');
      if (pos[2] === null) { // the ground there is known only now
        let z = await jump();
        for (let i = 0; z === null && i < 120; i++) (await run('city.bench(2)'), await sleep(500), (z = await jump())); // it loads while it draws
        console.log(v, 'ground', z);
        if (z === null) throw new Error(`no ground under ${v}: ${await run('JSON.stringify({ ready: city.town.ready, missing: city.town.missing, busy: city.town.busy, paused: window.walk?.paused, screen: window.menu?.screen, held: city.town.spots.held, coming: city.town.spots.coming(' + pos[0] + ', ' + pos[1] + '), near: city.town.spots.all.slice().sort((a, b) => a.d - b.d).slice(0, 6).map((p) => [p.folder, Math.round(p.d), !!p.up, !!p.turning, p.tries ?? 0]), pos: city.camera?.position })')}`);
      }
      for (let i = 0; i < 8; i++) (await run('city.bench(6)'), await sleep(300)); // it stops drawing when nothing moves
      await picture(`walk-${v}`);
      if (process.env.SITE) console.log(' '.repeat(8), 'mirror pictures so far', JSON.stringify(await run('MIR')));
      if (o.still) (await sleep(5000), await picture(`walk-${v}-still1`), await sleep(700), await picture(`walk-${v}-still2`)); // nobody asks for a picture: the water must move by itself
      console.log(v.padEnd(8), JSON.stringify(await run(`(async () => (city.bench(2), await new Promise(r => setTimeout(r, 1500)), await city.bench(1), await new Promise(r => setTimeout(r, 1500)), { river: city.town.river?.inView ?? null, mirror: city.town.river?.material.uniforms.mirrorOn.value, millions: +(city.stats().triangles / 1e6).toFixed(2), calls: city.stats().calls, six: await (async () => { const c = []; for (let i = 0; i < 6; i++) (await city.bench(1), c.push(city.stats().calls)); return c; })(), ms: await (async () => { const t = []; for (let i = 0; i < 5; i++) t.push((await city.bench(20)).msPerFrame); return +t.sort((a, b) => a - b)[2].toFixed(2); })() }))()`)));
      if (process.env.LIST) { // the same moment with and without the rule: the waves stand still, only the mirror's contents change
        await run('window.FROZEN = 1');
        for (const [i, full] of [0, 0, 1, 1, 0].entries()) (await run(`window.FULL = ${full}`), await run('city.bench(12)'), await sleep(400), await run('city.bench(6)'), await picture(`frozen-${v}-${i}`));
        await run('window.FROZEN = window.FULL = 0');
      }
      if (process.env.LIST) { // with cache/light2-debug.js as NEXT: what the mirror still draws
        await run('window.WANTLIST = 1'), await run('city.bench(8)');
        writeFileSync(join(o.shot, `kept-${v}.json`), JSON.stringify(await run('window.KEPT ?? []')));
      }
      if (o.bench) {
        const t = await run(`(async () => { const t = { on: [], off: [] }, r = city.town.river, w = r.update; for (let i = 0; i < 7; i++) for (const k of ['on', 'off']) { r.visible = k === 'on'; r.update = k === 'on' ? w : () => {}; await city.bench(6); t[k].push((await city.bench(14)).msPerFrame); } r.visible = true; r.update = w; return [t.on, t.off].map((v) => v.sort((a, b) => a - b)[2]); })()`);
        console.log(v.padEnd(8), `in the realistic walk: ${t[1].toFixed(2)} ms without water, ${t[0].toFixed(2)} with it`);
      }
    }
    assert.deepEqual(errors, []);
    ok = true;
    throw 'done';
  }
  await until('!!window.river && far.ready');
  await run(`document.querySelectorAll('.over').forEach(p => p.style.visibility = 'hidden')`);
  if (o.pre) await run(o.pre);
  for (const v of views) {
    const [place, only] = v.split(':'); // air:dark = the view air, only the shader's number dark
    await run(`river.show(${only ? `'${only}'` : ''}); river.view('${place}')`);
    await until('far.stats().missing === 0');
    await sleep(2600); // the charts take a few pictures
    await picture(v.replace(':', '-'));
    if (o.film) for (let i = 1; i < +o.film; i++) (await sleep(350), await picture(`${v}-${i}`));
    if (o.bench) {
      const t = await run(`(async () => { const t = { old: [], new: [], none: [] };
        for (let i = 0; i < 9; i++) for (const k of ['old', 'new', 'none']) { river.swap(k === 'new'); if (k === 'none') far.scene.remove(river.was); await far.bench(6); t[k].push(await far.bench(14)); }
        river.swap(true); return Object.fromEntries(Object.entries(t).map(([k, v]) => [k, v.sort((a, b) => a - b)[2]])); })()`);
      console.log(v.padEnd(8), `no water ${t.none.toFixed(2)} ms, old river ${t.old.toFixed(2)}, new ${t.new.toFixed(2)}: ${(t.new - t.old).toFixed(2)} more than the old one`);
      const looks = await run(`(async () => { const all = []; await far.bench(10); for (let i = 0; i < 4; i++) { await new Promise((r) => setTimeout(r, 1000)); river.river.refresh(); for (let k = 0; k < 5; k++) all.push(await far.bench(1)); } return all; })()`);
      console.log(' '.repeat(8), `pictures in which a map is redrawn, slowest three: ${looks.sort((a, b) => b - a).slice(0, 3).map((t) => t.toFixed(1)).join(', ')} ms`);
    }
  }
  if (o.lost) {
    await picture('lost-before');
    await run(`(() => { const x = far.renderer.getContext().getExtension('WEBGL_lose_context'); x.loseContext(); setTimeout(() => x.restoreContext(), 500); })()`);
    await sleep(5000);
    await picture('lost-after');
    const px = await run(`(async () => { await far.bench(2); const g = far.renderer.getContext(), p = new Uint8Array(4); g.readPixels(960, 100, 1, 1, g.RGBA, g.UNSIGNED_BYTE, p); return [...p]; })()`);
    assert(px[0] + px[1] + px[2] > 30, `water is black after a graphics reset: ${px}`);
    console.log('graphics reset OK', px);
  }
  if (o.sleep) {
    const a = await run('river.river.material.uniforms.time.value');
    // a hidden page gets no pictures: stop them for 6 s (Page.setWebLifecycleState hangs in a headless Chrome)
    const b = await run(`(async () => { const real = window.requestAnimationFrame; let last; window.requestAnimationFrame = (f) => ((last = f), 0); await new Promise((r) => setTimeout(r, 6000)); window.requestAnimationFrame = real; if (!last) throw new Error('the page did not stop'); real(last); return new Promise((r) => real(() => real(() => r(river.river.material.uniforms.time.value)))); })()`);
    await run(`(() => { const t = performance.now(); while (performance.now() - t < 3000); })()`);
    const c = await run(`new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(river.river.material.uniforms.time.value))))`);
    assert(b - a < 0.5 && c - b < 0.5, `time jumps: ${b - a} s after 6 s asleep, ${c - b} s after a 3 s pause`);
    console.log(`sleep OK: 6 s asleep moved the water ${(b - a).toFixed(2)} s, a 3 s pause ${(c - b).toFixed(2)} s`);
  }
  if (o.js) console.log(JSON.stringify(await run(o.js)));
  assert.deepEqual(errors, []);
  ok = true;
  console.log('OK');
} catch (e) {
  if (e !== 'done') throw e;
  console.log('OK');
} finally {
  chrome.removeAllListeners('exit');
  const gone = new Promise((r) => chrome.once('exit', r));
  chrome.kill();
  server.kill();
  await gone;
  rmSync(dir, { recursive: true, force: true, maxRetries: 5 });
}
process.exit(ok ? 0 : 1);
