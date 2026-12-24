// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// All sound is made here, nothing is downloaded: engine, tyres on setts, wind, squeal, horn, knocks. Measured by listen.js.
// loudness and size (m) of the stones under the tyre
const STONES = { sett: [1.3, 0.115], calcada: [0.75, 0.06], steps: [1.3, 0.3], loose: [1, 0.04], grass: [0.3, 0.1] };
const LOUD = 0.8;

export function carSound() {
  let A = null,
    n = null,
    off = 0;
  function start() {
    // browsers allow sound only after a key or click, so drive.js asks again at every key
    if (navigator.userActivation?.hasBeenActive === false) return;
    clearTimeout(off);
    if (A) {
      n.all.gain.setTargetAtTime(LOUD, A.currentTime, 0.02);
      return void (A.state === 'running' || A.resume());
    }
    A = new (window.AudioContext ?? window.webkitAudioContext)();
    const out = A.createDynamicsCompressor(),
      body = A.createBiquadFilter(), // the closed car round the driver
      gain = (to, v = 0) => {
        const g = A.createGain();
        g.gain.value = v;
        g.connect(to);
        return g;
      },
      filter = (type, f, q, to) => {
        const b = A.createBiquadFilter();
        b.type = type;
        b.frequency.value = f;
        b.Q.value = q;
        b.connect(to);
        return b;
      };
    // only a stop for the loudest: with the browser's own setting (-24 dB) it pressed every thump and the wind flat
    out.threshold.value = -8;
    out.knee.value = 6;
    const all = gain(A.destination);
    all.gain.setTargetAtTime(LOUD, 0, 0.05);
    out.connect(all);
    body.type = 'lowpass';
    body.frequency.value = 9000;
    body.connect(out);
    // four cylinders, four strokes: one full cycle is two turns, so the fourth partial is the firing. The odd ones are what makes it an engine and not an organ
    const wave = (list) => {
        const re = new Float32Array(list.length + 1),
          im = new Float32Array(list.length + 1);
        list.forEach((v, i) => ((re[i + 1] = v * Math.cos(i * i * 1.7)), (im[i + 1] = v * Math.sin(i * i * 1.7))));
        return A.createPeriodicWave(re, im);
      },
      // idling, the twelfth is only 80 Hz: the higher ones are what small speakers play
      soft = wave([0.1, 0.3, 0.06, 1, 0.05, 0.22, 0.04, 0.42, 0.03, 0.08, 0.02, 0.16, ...Array.from({ length: 60 }, (_, i) => (i % 4 === 3 ? 0.34 : i % 2 ? 0.12 : 0.05) * (13 / (13 + i)) ** 0.7)]),
      hard = wave([0.16, 0.42, 0.16, 1, 0.2, 0.42, 0.17, 0.78, 0.14, 0.28, 0.12, 0.5, 0.1, 0.2, 0.09, 0.34, 0.07, 0.14, 0.06, 0.22, 0.05, 0.1, 0.05, 0.14]),
      tone = filter('lowpass', 600, 0.8, body),
      osc = (w, to) => {
        const o = A.createOscillator();
        o.setPeriodicWave(w);
        o.frequency.value = 7;
        o.connect(to);
        o.start();
        return o;
      },
      idle = gain(tone),
      load = gain(tone),
      hiss = A.createBuffer(1, A.sampleRate * 3, A.sampleRate),
      d = hiss.getChannelData(0);
    let r = 7;
    for (let i = 0; i < d.length; i++) d[i] = (r = (r * 16807) % 2147483647) / 1073741823.5 - 1;
    const noise = (to, rate = 1) => {
        const s = A.createBufferSource();
        s.buffer = hiss;
        s.loop = true;
        s.playbackRate.value = rate;
        s.connect(to);
        s.start();
        return s;
      },
      air = gain(body),
      roll = gain(body),
      stones = gain(body),
      squeal = gain(body),
      rub = gain(body),
      knock = gain(out),
      horn = gain(out);
    const f = { air: filter('highpass', 500, 0.3, air), roll: filter('lowpass', 420, 0.4, roll), stones: filter('bandpass', 60, 1.1, stones), squeal: filter('bandpass', 1050, 9, squeal), rub: filter('bandpass', 1900, 0.8, rub), knock: filter('lowpass', 240, 0.7, knock) };
    noise(f.air);
    noise(f.roll);
    noise(f.stones, 0.8);
    noise(f.squeal);
    noise(f.rub);
    noise(f.knock);
    // the body's own low tone: noise alone is by chance strong or weak in so short a time
    const boom = A.createOscillator();
    boom.frequency.value = 62;
    boom.connect(gain(knock, 0.05));
    boom.start();
    for (const [hz, v] of [
      [415, 0.5],
      [498, 0.45],
    ]) {
      const o = A.createOscillator();
      o.type = 'sawtooth';
      o.frequency.value = hz;
      o.connect(filter('lowpass', 2600, 1.5, gain(horn, v)));
      o.start();
    }
    n = { all, body, tone, idle, load, a: osc(soft, idle), b: osc(hard, load), air, roll, stones, squeal, rub, knock, horn, f };
  }
  return {
    start,
    stop() {
      // fade first: cut off in the middle of a wave it clicks
      if (!A) return;
      n.all.gain.setTargetAtTime(0, A.currentTime, 0.015);
      clearTimeout(off);
      off = setTimeout(() => A.suspend(), 120);
    },
    get state() {
      return A?.state ?? 'none';
    },
    update(car, { horn = false, inside = false } = {}) {
      if (!A || A.state !== 'running') return;
      const t = A.currentTime,
        to = (p, v, s = 0.04) => p.setTargetAtTime(v, t, s),
        rpm = car.view.rpm,
        speed = Math.abs(car.speed),
        w = car.wheels,
        most = (f) => Math.max(...w.map(f)),
        on = w.filter((q) => q.load > 100),
        rough = on.filter((q) => q.kind !== 'asphalt').length / 4,
        stones = on.map((q) => STONES[q.kind]).filter(Boolean),
        revs = rpm / 6000;
      to(n.a.frequency, rpm / 120, 0.015);
      to(n.b.frequency, rpm / 120, 0.015);
      to(n.tone.frequency, 260 + 1500 * revs + 1700 * car.throttle * (0.3 + revs), 0.05);
      to(n.idle.gain, 0.16 + 0.1 * revs);
      to(n.load.gain, (0.03 + 0.26 * car.throttle) * (0.35 + 0.65 * revs), 0.06);
      to(n.air.gain, 0.8 * Math.min(1.2, (speed / 45) ** 2));
      to(n.roll.gain, 0.9 * Math.min(1, speed / 30) * (on.length / 4));
      if (stones.length) to(n.f.stones.frequency, Math.min(420, 28 + speed / stones[0][1]), 0.05); // so many pass under the tyre in a second
      to(n.stones.gain, (stones.reduce((a, q) => a + q[0], 0) / 4) * Math.min(1, speed / 9) ** 0.8, 0.06);
      const slide = most((q) => (q.load > 500 ? q.slide : 0));
      to(n.squeal.gain, 0.8 * Math.min(1, slide * 0.7) * (1 - rough * 0.85) * Math.min(1, speed / 4 + most((q) => Math.abs(q.slip)) * 0.3), 0.05);
      to(n.f.squeal.frequency, 900 + 14 * speed, 0.1);
      to(n.rub.gain, 0.5 * car.scrape, 0.03);
      const bang = Math.max(car.hit > 0.4 ? Math.min(9, 0.5 + car.hit * 0.6) : 0, 8 * car.thump ** 0.6);
      if (bang > 0.4) {
        n.knock.gain.cancelScheduledValues(t);
        n.knock.gain.setTargetAtTime(bang, t, 0.004);
        n.knock.gain.setTargetAtTime(0, t + 0.02, 0.07);
      }
      to(n.horn.gain, horn ? 0.3 : 0, 0.012);
      to(n.body.frequency, inside ? 1500 : 9000, 0.1);
    },
  };
}
