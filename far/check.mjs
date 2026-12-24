// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node far/check.mjs [--shot folder] [--cams rossio,castle] [--res 1920x1080] [--bench] [--walk] [--js code]     opens /far/ in its own Chrome on its own port; fails on any page error.
// A camera is a name from PLACES in main.js or { pos: [x, y, z above the sea of Rossio], look: [x, y, z] }; several of those are divided by ;
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import assert from 'node:assert';
import { parseArgs } from 'node:util';
const { values: o } = parseArgs({
  options: {
    shot: { type: 'string' },
    cams: { type: 'string', default: 'rossio,above' },
    res: { type: 'string', default: '1920x1080' },
    bench: { type: 'boolean' },
    walk: { type: 'boolean' },
    js: { type: 'string' },
    hide: { type: 'boolean' },
    streets: { type: 'boolean' },
  },
});
if (o.shot) mkdirSync(o.shot, { recursive: true });
const [W, H] = o.res.split('x').map(Number),
  port = 41000 + process.pid % 8000,
  dir = mkdtempSync(join(tmpdir(), 'far-')),
  sleep = (ms) => new Promise((r) => setTimeout(r, ms)),
  server = spawn('python3', ['tools/serve.py', port], { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore' });
const chrome = spawn(
  process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  [
    '--headless=new',
    '--use-angle=metal',
    '--enable-gpu',
    '--no-first-run',
    '--force-device-scale-factor=1',
    `--window-size=${W},${H}`,
    '--remote-debugging-port=0',
    `--user-data-dir=${dir}`,
    'about:blank',
  ],
  { stdio: ['ignore', 'ignore', 'pipe'] },
);
let ok = false;
try {
  const ws = await new Promise((res, rej) => {
      let s = '';
      chrome.stderr.on('data', (d) => {
        s += d;
        const m = s.match(/ws:\/\/\S+/);
        if (m) res(m[0]);
      });
      chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s)));
    }),
    page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find((t) => t.type === 'page'),
    sock = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r) => (sock.onopen = r));
  let id = 0;
  const wait = new Map(),
    errors = [];
  sock.onmessage = ({ data }) => {
    const m = JSON.parse(data);
    wait.get(m.id)?.(m);
    wait.delete(m.id);
    if (m.method === 'Runtime.consoleAPICalled' && /error|warn/.test(m.params.type)) {
      const t = m.params.args.map((a) => a.value ?? a.description).join(' ');
      console.log(`[${m.params.type}]`, t.slice(0, 1500));
      if (m.params.type === 'error') errors.push(t.slice(0, 300));
    }
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(m.params.entry.text + ' ' + m.params.entry.url);
  };
  const cmd = (method, params = {}) =>
      new Promise((r) => {
        wait.set(++id, r);
        sock.send(JSON.stringify({ id, method, params }));
      }),
    run = async (e) => {
      const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result;
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description);
      return r.result.value;
    };
  for (const d of ['Runtime', 'Log', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  const began = Date.now();
  await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/far/?place=above${o.hide ? '&hide' : ''}${o.streets ? '&streets' : ''}` });
  const settle = async () => {
    for (let i = 0; !(await run('!!window.far?.ready && far.stats().missing === 0 && !far.wanted')); i++) {
      if (errors.length || i > 300) throw new Error('page did not get ready: ' + errors.join('\n'));
      await sleep(200);
    }
  };
  await settle();
  const all = await run('far.stats()');
  console.log(
    `whole map there after ${((Date.now() - began) / 1000).toFixed(1)} s: ${all.tiles} tiles, ${all.mb.toFixed(1)} MB, ${(all.triangles / 1e6).toFixed(2)} M triangles`,
  );
  await run(`document.querySelectorAll('.over').forEach(p => p.style.visibility = 'hidden')`);
  for (const [i, cam] of o.cams
    .split(o.cams.includes('{') ? ';' : ',')
    .filter(Boolean)
    .entries()) {
    const name = cam.startsWith('{') ? `v${i}` : cam;
    await run(`far.go(${cam.startsWith('{') ? cam : `'${cam}'`})`);
    await settle();
    await sleep(o.bench ? 2000 : 700); // the frame rate is that of the last 60 pictures: none of them from the time of loading
    const s = await run('far.stats()'),
      ms = o.bench ? ` ${(await run('far.bench()')).toFixed(1)} ms per picture,` : '';
    console.log(
      name.padEnd(10),
      `${ms} ${s.fps.toFixed(0)} fps, ${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls, ${s.tiles} tiles, eye z ${(await run('far.camera.position.y')).toFixed(1)}${(await run('far.far.indoors(far.camera.position.x, -far.camera.position.z, far.camera.position.y)')) ? ', INSIDE A HOUSE: walls and roofs are not drawn from behind' : ''}`,
    );
    if (o.shot)
      writeFileSync(join(o.shot, `${name}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 88 })).result.data, 'base64'));
  }
  if (o.js) console.log(JSON.stringify(await run(o.js)));
  if (o.walk) {
    // every place has ground under it, walking follows the ground, the river stops you, hiding takes the square away and brings it back
    for (const p of await run('Object.keys(far.PLACES)')) {
      if (/above/.test(await run(`far.PLACES['${p}'][0]`))) continue;
      await run(`far.go('${p}')`);
      await settle();
      const a = await run('[...far.at(), far.feet]'),
        [x, y, z] = await run(`far.walk('f', .6)`);
      assert(Math.hypot(x - a[0], y - a[1]) > 0.5, `${p}: cannot walk`);
      assert(Math.abs(z - a[2]) < 1, `${p}: jumps from ${a[2]} to ${z}`);
      const g = await run(`far.far.under(${x}, ${y}, far.feet + .5)`);
      assert(Math.abs(g.z - z) < 0.3, p);
      console.log(p.padEnd(10), `ground ${z.toFixed(2)}`, g.kind, g.name);
    }
    await run(`far.go({ pos: [60, -790], look: [60, -900] })`);
    await settle();
    const r = await run(`far.keys, far.walk('run', 0).then(() => Promise.all([far.walk('run', 4), far.walk('f', 4)]).then(a => a[1]))`);
    assert(r[1] > -860, `walked into the river: y ${r[1]}`);
    await run(`far.go({ pos: [30, -300], look: [0, -300] })`);
    await settle();
    const wall = await run(`Promise.all([far.walk('run', 4), far.walk('f', 4)]).then(a => a[1])`);
    assert(wall[0] < 29 && wall[0] > 16, `Rua Augusta: walked through a house, x ${wall[0]}`);
    assert(await run('far.far.indoors(20, -300, -2) && !far.far.indoors(30, -300, -2)'));
    // along walls: 1 m from the nearest wall, 3 seconds at 10, 30 and 60 degrees into it. You slide along it and never get nearer than your own body
    const slid = [];
    for (const pos of [
      [30, -300],
      [-50, -89],
      [106, -230],
      [-120, 40],
      [-297, 729],
      [655, -375],
      [480, -346],
      [-690, 440],
      'santos',
      'alcantara',
      'comercio',
    ]) {
      await run(`far.go(${typeof pos === 'string' ? `'${pos}'` : `{ pos: ${JSON.stringify(pos)}, look: [0, 0] }`})`);
      await settle();
      const way = await run(`(() => {
        const { camera, far: city, look } = far, [x, y] = far.at(), z = far.feet, out = [];
        let best = [99];
        for (let a = 0; a < 72; a++) for (let d = 0; d < 25 && d < best[0]; d += .1) if (city.indoors(x + d * Math.cos(a * Math.PI / 36), y + d * Math.sin(a * Math.PI / 36), z)) best = [d, a * Math.PI / 36];
        const [d, a] = best;
        for (const into of [10, 30, 60]) {
          const X = x + (d - 1) * Math.cos(a), Y = y + (d - 1) * Math.sin(a);
          far.go({ pos: [X, Y], look: [X, Y + 1] });
          far.move(.016);
          const h = a - Math.PI / 2 + into * Math.PI / 180;
          look.y = h - Math.PI / 2;
          far.keys.add('f');
          let worst = 0;
          for (let i = 0; i < 180; i++) { far.move(1 / 60); worst = Math.max(worst, far.touching(...far.at())); }
          far.keys.clear();
          const q = far.at();
          out.push([into, +Math.hypot(q[0] - X, q[1] - Y).toFixed(1), worst]);
        }
        return [+d.toFixed(1), out];
      })()`);
      console.log(String(pos).padEnd(10), 'wall at', way[0], 'm; into it, walked, touching:', way[1].map((q) => q.join(' ')).join(' | '));
      slid.push(...way[1]);
    }
    assert(
      slid.every((q) => !q[2]),
      'walked into a wall',
    );
    assert(slid.filter((q) => q[1] < 1).length <= 3, 'stuck at walls instead of sliding along them'); // a few end in a real corner
    // ways that were blocked once, walked in both directions: the street over the underpass in Alcantara on three lines, the way up past the Santa Justa lift
    for (const [name, a, b, lowest, high] of [
      ['deck south', [-2697, -182], [-2657, -189], 5, 0.2],
      ['deck', [-2697, -179], [-2657, -186], 5, 0.2],
      ['deck north', [-2697, -176], [-2657, -183], 5, 0.2],
      ['lift', [-46, -178.5], [-82, -178.5], -2, 0.4],
    ])
      for (const [from, to] of [
        [a, b],
        [b, a],
      ]) {
        await run(`far.go({ pos: ${JSON.stringify(from)}, look: ${JSON.stringify(to)} })`);
        await settle();
        const [left, low, step] = await run(`(() => {
          const [x, y] = ${JSON.stringify(to)};
          let low = 99, step = 0, left = 99;
          far.keys.add('f');
          for (let i = 0; i < 60 * 24 && left > 1.5; i++) {
            const feet = far.feet;
            far.move(1 / 60);
            low = Math.min(low, far.feet);
            step = Math.max(step, Math.abs(far.feet - feet));
            left = Math.min(left, Math.hypot(far.at()[0] - x, far.at()[1] - y));
          }
          far.keys.clear();
          return [left, low, step];
        })()`);
        console.log(
          name.padEnd(10),
          from.join(),
          '->',
          to.join(),
          `ends ${left.toFixed(1)} m from there, lowest ${low.toFixed(1)}, biggest step ${step.toFixed(2)}`,
        );
        assert(left < 1.6 && low > lowest && step < high, `${name}: not open`);
      }
    await run(`far.go('rossio')`);
    await settle();
    assert(await run('far.far.under(0, -50)'));
    await run('far.far.setHiding(true)');
    assert.equal(await run('far.far.under(0, 40, 5)'), null, 'Rossio is not hidden');
    await run('far.far.setHiding(false)');
    assert(await run('far.far.under(0, 40)'));
    assert.equal(await run('[...far.far.loaded].filter(t => t.tries).length'), 0, 'a tile had to be asked for twice');
    console.log('walk OK');
  }
  assert.deepEqual(errors, []);
  ok = true;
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
