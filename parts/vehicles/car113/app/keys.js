// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Every key of the walk with its one text, and which of them the visitor has used already. menu/controls.js draws them all: first steps, hints, the list, the tab, the loading screen. No key has a second text anywhere else; what E does at this moment comes from app/enter.js.
// A key: id, caps as printed on it, text, codes (KeyboardEvent.code; none: the mouse), teach: shown on the picture until it has been used once
const k = (id, caps, text, codes = [], teach = false, more = '') => ({ id, caps, text, codes, teach, more });      // more: the small print beside the text
const WASD = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowLeft', 'ArrowDown', 'ArrowRight'], RUN = ['ShiftLeft', 'ShiftRight'];
const LOOK = k('look', ['Mouse'], 'Look around', [], true, 'click once, then move the mouse'), MAP = k('map', ['M'], 'Map', ['KeyM'], false, 'streets, places and stops'), MENU = k('menu', ['Esc'], 'Menu', ['Escape']), FULL = k('full', ['Alt', 'Enter'], 'Full screen'), LIST = k('list', ['K'], 'Controls', ['KeyK'], false, 'shows all keys, at any time');
export const MODES = {
  foot: { name: 'On foot', keys: [k('walk', ['W', 'A', 'S', 'D'], 'Walk', WASD, true, 'or the arrow keys'), LOOK, k('run', ['Shift'], 'Run', RUN, true, 'hold it while you walk'), k('jump', ['Space'], 'Jump', ['Space']), k('on', ['E'], 'Get on a tram or bus', ['KeyE'], false, 'at a stop, E again to get off'), k('in', ['E'], 'Drive', [], false, 'beside the car'), { ...MAP, teach: true }, LIST, FULL, MENU] },
  ride: { name: 'On a tram or bus', keys: [k('inside', ['W', 'A', 'S', 'D'], 'Walk around inside', WASD, true), LOOK, k('off', ['E'], 'Get off at the next stop', ['KeyE']), MAP, LIST, FULL, MENU] },
  car: { name: 'Driving', keys: [k('drive', ['W'], 'Accelerate', ['KeyW', 'ArrowUp'], true), k('brake', ['S'], 'Brake, reverse', ['KeyS', 'ArrowDown'], true), k('steer', ['A', 'D'], 'Steer', ['KeyA', 'KeyD', 'ArrowLeft', 'ArrowRight'], true), k('hand', ['Space'], 'Handbrake', ['Space']), k('camera', ['C'], 'Camera', ['KeyC'], true), { ...LOOK, teach: false }, k('horn', ['H'], 'Horn', ['KeyH']), k('lights', ['L'], 'Lights', ['KeyL']), k('gears', ['Z', 'X'], 'Gears', ['KeyZ', 'KeyX']), k('glance', ['Q', 'F', 'B'], 'Look left, right, back', ['KeyQ', 'KeyF', 'KeyB']), k('signal', [',', '.'], 'Indicators', ['Comma', 'Period']), k('stability', ['T'], 'Stability control', ['KeyT']), k('rescue', ['R'], 'Back on the road', ['KeyR']), k('out', ['E'], 'Get out', ['KeyE']), MAP, LIST, FULL, MENU] },
};

// ---------- learned by doing, kept for the next visit
const STORE = 'lisboa-keys', known = new Set((() => { try { return JSON.parse(localStorage.getItem(STORE)) ?? []; } catch { return []; } })());
export const fresh = mode => (MODES[mode]?.keys ?? []).filter(q => q.teach && !known.has(q.id));
export function learn(id) { if (known.has(id)) return; known.add(id); try { localStorage.setItem(STORE, JSON.stringify([...known])); } catch { /* private window: lasts until you leave */ } }
