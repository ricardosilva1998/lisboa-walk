// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The speed line: ?speed in the address, or the key F8 (off again the same way). One picture of it says what makes the walk stutter.
// card / processor: milliseconds for one picture, so the larger of the two is the brake; card needs a timer that not every browser has. new shaders: made since you landed
export function speedLine(renderer, size, on) {
  const gl = renderer.getContext(), info = gl.getExtension('WEBGL_debug_renderer_info'), name = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : 'unknown card', box = document.body.appendChild(Object.assign(document.createElement('p'), { id: 'speed', hidden: !on })), clock = gl.getExtension('EXT_disjoint_timer_query_webgl2');
  box.style.cssText = 'position: fixed; left: 12px; top: 12px; z-index: 9; margin: 0; padding: 8px 12px; max-width: 60ch; white-space: pre-wrap; font: 14px/1.45 ui-monospace, Consolas, monospace; color: #fff; background: rgb(0 0 0 / .75); pointer-events: none;';
  addEventListener('keydown', e => { if (e.code === 'F8') { box.hidden = !box.hidden; e.preventDefault(); } });
  const frames = [], asked = []; let from = 0, last = 0, landed = 0, began = 0, script = 0, card = null, timing = null, shown = 0, was = true;
  return { begin(now, dt, paused) {
      for (const p of renderer.info.programs) if (p.id >= last) last = p.id + 1; if (was || paused) { landed = last; frames.length = 0; } was = paused; began = performance.now(); if (box.hidden) return; if (!paused) frames.push([now, dt]); while (frames.length && frames[0][0] < now - 10000) frames.shift();
      while (asked.length && gl.getQueryParameter(asked[0], gl.QUERY_RESULT_AVAILABLE)) { const q = asked.shift(), ms = gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6; if (!gl.getParameter(clock.GPU_DISJOINT_EXT)) card = card === null ? ms : card * .9 + ms * .1; gl.deleteQuery(q); }
      if (clock && !timing && asked.length < 4) gl.beginQuery(clock.TIME_ELAPSED_EXT, timing = gl.createQuery()); },
    end(now) {
      if (timing) { gl.endQuery(clock.TIME_ELAPSED_EXT); asked.push(timing); timing = null; } script = script * .9 + (performance.now() - began) * .1; if (box.hidden || now - shown < 500) return; shown = now; const sec = frames.filter(f => f[0] > now - 1000), long = Math.max(0, ...frames.map(f => f[1])), { width, height } = renderer.domElement;
      box.textContent = `${sec.length} pictures a second, longest pause of the last 10 s: ${Math.round(long)} ms\none picture: card ${card === null ? '?' : card.toFixed(1)} ms, processor ${script.toFixed(1)} ms\nnew shaders since landing: ${last - landed} (${renderer.info.programs.length} in all)\n${width} x ${height}, size ${Math.round(size() * 100)} %, screen ${innerWidth} x ${innerHeight} at ${devicePixelRatio}\n${name}`; } };
}
