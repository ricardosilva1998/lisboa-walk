// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// grey-box trial: E at the Rossio stair head takes you below, E at the top of the station's stair takes you back
const IN = { x: 40.4, y: -19.3 }, STATION = { x: 10001.2, y: 0, z: .1 };
export function addDoor(walk) {
  walk.metro = { x: IN.x, y: IN.y, look: [IN.x, IN.y + 9, .2] };      // for the menu: the sign on the maps and the line in Controls, before the open end of the stair, looking down it
  // our own sign on the red cubes of the two stair posts (parts/street/things.py puts them at these spots)
  import('three').then(THREE => {
    const c = document.createElement('canvas'); c.width = 256; c.height = 352; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.font = '800 62px "Avenir Next","Segoe UI",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('METRO', 128, 176, 230); g.fillRect(36, 224, 184, 8);
    const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace;
    const sign = new THREE.Group(), mat = new THREE.MeshBasicMaterial({ map, alphaTest: .4, color: 0xdddddd });
    for (const y of [16.1, -18.7]) for (let k = 0; k < 4; k++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(.4, .55), mat), a = k * Math.PI / 2; p.position.set(41.7 + Math.sin(a) * .204, 3.82, -y + Math.cos(a) * .204); p.rotation.y = a; sign.add(p); }
    const wait = setInterval(() => { const s = window.city?.square?.scene; if (!s) return; clearInterval(wait); s.add(sign); window.city.square.town?.redraw?.(); }, 500);
  });
  // a tram passing overhead, muffled, now and then while you are below (off with the menu's Sounds)
  let audio, next = 0;
  const level = () => { try { const s = JSON.parse(localStorage.getItem('lisboa')) ?? {}; return s.sounds ?? (s.music === false ? 0 : 1); } catch { return 1; } };
  function overhead() {
    const t = audio.currentTime, len = 6, buf = audio.createBuffer(1, audio.sampleRate * len, audio.sampleRate), d = buf.getChannelData(0); let v = 0;
    for (let i = 0; i < d.length; i++) { v = (v + (Math.random() * 2 - 1) * .04) / 1.02; d[i] = v * 3 * (1 + .35 * Math.sin(i / audio.sampleRate * 2 * Math.PI * 7)); }
    const noise = audio.createBufferSource(), low = audio.createBiquadFilter(), gain = audio.createGain(); noise.buffer = buf; low.type = 'lowpass'; low.frequency.value = 150;
    gain.gain.setValueAtTime(0, t); gain.gain.linearRampToValueAtTime(.3 * level(), t + 2.5); gain.gain.linearRampToValueAtTime(0, t + len); noise.connect(low).connect(gain).connect(audio.destination); noise.start(t);
    for (const at of [1.6, 1.95]) { const o = audio.createOscillator(), g = audio.createGain(); o.frequency.value = 880; g.gain.setValueAtTime(.018 * level(), t + at); g.gain.exponentialRampToValueAtTime(.0005, t + at + .5); o.connect(g).connect(audio.destination); o.start(t + at); o.stop(t + at + .55); }
    window.metroHeard = (window.metroHeard ?? 0) + 1;
  }
  setInterval(() => { if (!audio || !walk.below || walk.paused || !level()) return; const now = audio.currentTime; if (!next) next = now + 8; else if (now >= next) { overhead(); next = now + 25 + Math.random() * 35; } }, 500);
  const dark = document.body.appendChild(document.createElement('div')); dark.style.cssText = 'position:fixed;inset:0;background:#000;z-index:5;pointer-events:none;opacity:0;transition:opacity .4s';
  // below, the street's round map says nothing: the station's name stands in its place
  const chip = document.body.appendChild(document.createElement('div')); chip.hidden = true; chip.textContent = 'Metro · Rossio';
  chip.style.cssText = 'position:fixed;left:24px;bottom:28px;z-index:1;padding:12px 22px;background:#122247;border-bottom:4px solid #f2b705;color:#fff;font:600 26px "Avenir Next","Segoe UI",sans-serif;pointer-events:none';
  setInterval(() => { chip.hidden = !walk.below || walk.paused; }, 200);
  async function go(spot, below) { audio ??= new AudioContext(); audio.resume(); next = 0; dark.style.opacity = 1; await new Promise(r => setTimeout(r, 450)); const t = performance.now(); walk.below = below ?? walk.below; walk.pause(true); walk.covered = true; const job = walk.prepare(spot.x, spot.y), ready = job.done; await (below ? ready : Promise.race([ready, new Promise(r => setTimeout(r, 1800))])); /* going up you stood here a moment ago: what is farther comes while you walk */ walk.land(spot); /* going up you stood here a moment ago: what is still coming (farther squares, sharper pictures) comes while you walk, and the job ends here, or it goes on in the next menu and complains there */ job.end(); walk.below = below; walk.covered = false; walk.pause(false); dark.style.opacity = 0; window.metroTook = Math.round(performance.now() - t); }
  walk.enter.add({ mode: 'ride', inside: false, step() {}, line: () => null, leave() {}, out() {}, offer(x, y, z) { const here = walk.below ? Math.hypot(x - STATION.x, y) < 1.5 && z > -1 : Math.hypot(x - IN.x, y - IN.y) < 2.5;
    return here ? { door: [x, y, z], line: [{ key: 'E', text: walk.below ? 'go up to the street' : 'go down to the metro' }], go: () => walk.below ? go({ ...IN, look: [8, -44, 2.4] }, null) : go({ ...STATION, look: [10010, 0, -1] }, IN) } : null; } });
}
