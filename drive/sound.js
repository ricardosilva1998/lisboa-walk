// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// All sound is made here, nothing is downloaded: a low hum of the engine, tyres on setts, wind, squeal, horn, knocks. Measured by listen.js.
// It plays through the game's one audio context (ears in menu/sounds.js), so "Sounds" off, quiet or loud, the menu and a hidden page count for the car too.
// The owner, 25 December 2026: far too loud, and an engine worked out from tones does not convince. So every part stays under the steps, and the engine is only a hum without a tone until there are recordings.
const HUM = 0.18;
// loudness and size (m) of the stones under the tyre
const STONES = { sett: [0.1, 0.115], calcada: [0.06, 0.06], steps: [0.1, 0.3], loose: [0.08, 0.04], grass: [0.03, 0.1] };

// ears: { open() → { A, out } or null }, only listen.js brings its own
export function carSound(ears = null) {
  let A = null,
    n = null,
    off = 0;
  if (!ears) import('/menu/sounds.js').then((m) => (ears = m.ears), (e) => console.error('the car makes no sound', e));
  function start() {
    // browsers allow sound only after a key or click, so drive.js asks again at every key
    const open = ears?.open();
    if (!open) return;
    clearTimeout(off);
    if (A) {
      n.all.connect(open.out);
      return void n.all.gain.setTargetAtTime(1, A.currentTime, 0.02);
    }
    A = open.A;
    const body = A.createBiquadFilter(), // the closed car round the driver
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
    const all = gain(open.out);
    all.gain.setTargetAtTime(1, A.currentTime, 0.05);
    body.type = 'lowpass';
    body.frequency.value = 9000;
    body.connect(all);
    const hiss = A.createBuffer(1, A.sampleRate * 3, A.sampleRate),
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
      hum = gain(body),
      air = gain(body),
      roll = gain(body),
      stones = gain(body),
      squeal = gain(body),
      rub = gain(body),
      knock = gain(all),
      horn = gain(all);
    const f = { hum: filter('bandpass', 90, 1.2, hum), air: filter('highpass', 500, 0.3, air), roll: filter('lowpass', 420, 0.4, roll), stones: filter('bandpass', 60, 1.1, stones), squeal: filter('bandpass', 1050, 4, squeal), rub: filter('bandpass', 1900, 0.8, rub), knock: filter('lowpass', 240, 0.7, knock) };
    noise(f.hum, 0.9);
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
    n = { all, body, hum, air, roll, stones, squeal, rub, knock, horn, f };
  }
  return {
    start,
    stop() {
      // fade first: cut off in the middle of a wave it clicks
      if (!A) return;
      n.all.gain.setTargetAtTime(0, A.currentTime, 0.015);
      clearTimeout(off);
      off = setTimeout(() => n.all.disconnect(), 120); // the context goes on: the street sounds in it too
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
      to(n.f.hum.frequency, 75 + 70 * revs, 0.1);
      to(n.hum.gain, HUM * (1.2 * Math.sqrt(revs) + 0.4 * car.throttle), 0.1);
      to(n.air.gain, 0.07 * Math.min(1.2, (speed / 45) ** 2));
      to(n.roll.gain, 0.065 * Math.min(1, speed / 30) * (on.length / 4));
      if (stones.length) to(n.f.stones.frequency, Math.min(420, 28 + speed / stones[0][1]), 0.05); // so many pass under the tyre in a second
      to(n.stones.gain, (stones.reduce((a, q) => a + q[0], 0) / 4) * Math.min(1, speed / 9) ** 0.8, 0.06);
      const slide = most((q) => (q.load > 500 ? q.slide : 0));
      to(n.squeal.gain, 0.2 * Math.min(1, slide * 0.7) * (1 - rough * 0.85) * Math.min(1, speed / 4 + most((q) => Math.abs(q.slip)) * 0.3), 0.05);
      to(n.f.squeal.frequency, 900 + 14 * speed, 0.1);
      to(n.rub.gain, 0.12 * car.scrape, 0.03);
      const bang = Math.max(car.hit > 0.4 ? Math.min(9, 0.5 + car.hit * 0.6) : 0, 8 * car.thump ** 0.6);
      if (bang > 0.4) {
        n.knock.gain.cancelScheduledValues(t);
        n.knock.gain.setTargetAtTime(0.14 * bang, t, 0.006);
        n.knock.gain.setTargetAtTime(0, t + 0.02, 0.07);
      }
      to(n.horn.gain, horn ? 0.12 : 0, 0.012);
      to(n.body.frequency, inside ? 1500 : 9000, 0.1);
    },
  };
}
