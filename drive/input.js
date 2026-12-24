// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Keys and controller → what the driver does. Only listens while somebody drives: then it takes its keys before the page sees them (like menu/).
const KEYS = { KeyW: 'up', ArrowUp: 'up', KeyS: 'down', ArrowDown: 'down', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right', Space: 'hand', KeyH: 'horn', KeyZ: 'lower', KeyX: 'higher', KeyQ: 'lookLeft', KeyF: 'lookRight', KeyB: 'lookBack' },
  ONCE = { KeyC: 'camera', KeyE: 'leave', KeyL: 'lights', KeyT: 'stability', KeyR: 'rescue', Comma: 'left', Period: 'right' },
  toward = (v, to, step) => (v < to ? Math.min(to, v + step) : Math.max(to, v - step)),
  dead = (v, d = 0.09) => (Math.abs(v) < d ? 0 : (Math.sign(v) * (Math.abs(v) - d)) / (1 - d));

export function driverInput(on, shared) {
  // shared: E on the keyboard belongs to app/enter.js, it calls the car itself
  // on: { camera(), leave(), lights(), stability(), rescue(), left(), right() (the indicators) } for the keys that do one thing. leave() also comes from the controller of somebody on foot: door()
  const held = new Set();
  let active = false,
    gas = 0,
    foot = 0,
    since = 0, // how long the "back" key is down while standing
    pressed = {};
  const key = (e) => {
    const down = e.type === 'keydown',
      k = KEYS[e.code],
      o = ONCE[e.code];
    if (!down && /^Meta/.test(e.code)) held.clear(); // a Mac tells nothing about letters let go while Cmd is down
    if (shared && e.code === 'KeyE') return;
    if (!active || (down && (e.metaKey || e.ctrlKey || e.altKey))) return; // letting go always counts, or the throttle would stay down
    if (!k && !o && !(down && /^(Key|Digit)/.test(e.code))) return; // the other letters mean something to somebody on foot, not to a driver
    e.preventDefault();
    e.stopImmediatePropagation();
    if (k) held[down ? 'add' : 'delete'](k);
    else if (down && !e.repeat) on[o]?.();
  };
  addEventListener('keydown', key, true);
  addEventListener('keyup', key, true);
  addEventListener('blur', () => held.clear());
  function pad() {
    const p = [...(navigator.getGamepads?.() ?? [])].find((g) => g?.connected && g.mapping === 'standard');
    if (!p) return null;
    const b = (i) => p.buttons[i]?.value ?? 0,
      once = { camera: b(2), leave: b(3), lights: b(12), stability: b(13), left: b(14), right: b(15) };
    for (const [k, v] of Object.entries(once)) {
      if (v > 0.5 && !pressed[k] && (active || k === 'leave')) on[k]?.();
      pressed[k] = v > 0.5;
    }
    const s = dead(p.axes[0]);
    return { steer: -Math.sign(s) * Math.abs(s) ** 1.5, up: b(7), down: b(6), hand: b(0) > 0.5, horn: b(1) > 0.5, shift: (b(5) > 0.5) - (b(4) > 0.5), look: [dead(p.axes[2] ?? 0, 0.15), dead(p.axes[3] ?? 0, 0.15)] };
  }
  return {
    get active() {
      return active;
    },
    set active(v) {
      active = v;
      held.clear();
      gas = foot = since = 0;
      pressed = { leave: true };
    },
    held,
    door: pad,
    read(dt, speed, select) {
      const p = pad(),
        k = (n) => (held.has(n) ? 1 : 0);
      // a key is all or nothing, a foot is not
      gas = toward(gas, k('up'), dt * (k('up') ? 2.4 : 6));
      foot = toward(foot, k('down'), dt * (k('down') ? 4 : 8));
      const up = Math.max(gas, p?.up ?? 0),
        down = Math.max(foot, p?.down ?? 0),
        back = select === 'R';
      // W goes forward and S back: against the way the car rolls they brake, and the gear changes when it stands
      let gear = select;
      if (down > 0.1 && up < 0.05 && !back && Math.abs(speed) < 0.4) since += dt;
      else since = 0;
      if (since > 0.25) gear = 'R';
      if (back && up > 0.05 && speed > -0.5) gear = 'D';
      const analog = !!p && !k('left') && !k('right') && Math.abs(p.steer) > 0;
      return {
        throttle: gear === 'R' ? down * 0.75 : up,
        keys: gas >= (p?.up ?? 0), // the throttle comes from the keyboard
        brake: gear === 'R' ? up : down,
        steer: analog ? p.steer : k('left') - k('right'),
        analog,
        handbrake: !!k('hand') || !!p?.hand,
        horn: !!k('horn') || !!p?.horn,
        shift: p?.shift || k('higher') - k('lower'),
        gear,
        look: p?.look,
        glance: k('lookBack') ? 'back' : k('lookLeft') ? 'left' : k('lookRight') ? 'right' : 'ahead',
        pressed: { up: !!k('up') || p?.up > 0.05, down: !!k('down') || p?.down > 0.05 }, // the pedals themselves, before they are smoothed
      };
    },
  };
}
