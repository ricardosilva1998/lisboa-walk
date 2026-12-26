// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Surfaces of the places that come after the landing: their shaders are made while the menu is up and drawn once behind the loading page. On Windows the card really builds a shader at its first drawing, .2 to 2.5 s in one step (25 December).
// first-data.js holds each shader's texts, vertex layout and its key in three.js, recorded from a walk (parts/sky/pack/record.mjs, first-make.py). A place whose surface has that key gets the finished shader. Another key, for example on another card: nothing is lost but one small drawing.
// After a change of any shader first-data.js must be made anew, or places get the old text: first-make.py --check.
import * as THREE from 'three';
import { list, lines } from './first-data.js';
const forget = u => { if (u.cache) u.cache.length = 0; u.seq?.forEach(forget); };      // three.js remembers which picture place each sampler has. draw() changes them, and a place may use the shader already: without this it got another surface's picture (red paving in Rua dos Fanqueiros, 25 December)
export function first(renderer) {
  const gl = renderer.getContext(), todo = list.map(q => ({ ...q })), eye = new THREE.PerspectiveCamera(), none = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)), text = n => n.map(i => lines[i]).join('\n'); let known = null, made = 0, drawn = 0, last = 0, fence = null, zeros = null, targets = null;
  function make(q) {
    if (known?.has(q.key)) { q.program = known.get(q.key); return; }
    const m = q.material = new THREE.RawShaderMaterial({ name: q.name || 'first', glslVersion: THREE.GLSL3, vertexShader: text(q.vs), fragmentShader: text(q.fs) }), set = Map.prototype.set; let program = null;
    // shortcut: three.js keeps its list of shaders to itself; while it makes this one we see the list go by (the first one; the second belongs to the surface alone). Until three.js offers a way in
    Map.prototype.set = function (k, v) { if (!program && v?.cacheKey === k && v.program) { known = this; program = v; } return set.call(this, k, v); }; const was = renderer.getRenderTarget();
    try { renderer.setRenderTarget(targets.color); renderer.compile(new THREE.Mesh(none, m), eye, new THREE.Scene()); } finally { Map.prototype.set = set; renderer.setRenderTarget(was); }
    if (!program) return; if (known.has(q.key)) { q.program = known.get(q.key); return; } known.delete(program.cacheKey); program.cacheKey = q.key; known.set(q.key, program); q.program = program;      // m stays: the shader must outlive its places
  }
  function draw(q) {      // a triangle without size, with the same vertex layout, target and blending: enough for the card to build everything
    const p = q.program.program, unit = {}; renderer.setRenderTarget(targets[q.shadow ? 'shadow' : 'color']); gl.useProgram(p);
    for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i--;) { const u = gl.getActiveUniform(p, i); if (!/^(35678|35679|35680|35682|36289|36292|36293|3629[89]|3630[0-7])$/.test(u.type)) continue; unit[u.type] ??= Object.keys(unit).length; gl.uniform1iv(gl.getUniformLocation(p, u.name), new Int32Array(u.size).fill(unit[u.type])); }      // samplers of two kinds may not share a place
    const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, zeros); let copies = false;
    for (const [name, a] of Object.entries(q.at)) { const l = gl.getAttribLocation(p, name); if (l < 0 || !a) continue; const [size, type, normalized, integer, divisor, kind] = a; for (let k = 0; k < (kind === gl.FLOAT_MAT4 ? 4 : 1); k++) { gl.enableVertexAttribArray(l + k); if (integer) gl.vertexAttribIPointer(l + k, size, type, 0, 0); else gl.vertexAttribPointer(l + k, size, type, normalized, 0, 0); if (divisor) { gl.vertexAttribDivisor(l + k, divisor); copies = true; } } }
    gl.enable(gl.DEPTH_TEST); if (q.blend) { gl.enable(gl.BLEND); gl.blendFuncSeparate(...q.blend); } else gl.disable(gl.BLEND);
    if (copies) gl.drawArraysInstanced(gl.TRIANGLES, 0, 3, 1); else gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.bindVertexArray(null); gl.deleteVertexArray(vao); renderer.setRenderTarget(null); renderer.resetState(); forget(q.program.getUniforms()); fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush();
  }
  return { get over() { return drawn === todo.length && !fence; }, get left() { return todo.length - drawn; }, step(covered, now = performance.now()) {      // before a picture, while the menu is up
    if (this.over) return; if (!targets) { const kind = { type: THREE.HalfFloatType, samples: 4 }; targets = { color: new THREE.WebGLRenderTarget(4, 4, { ...kind, depthTexture: new THREE.DepthTexture(4, 4, THREE.FloatType) }), shadow: new THREE.WebGLRenderTarget(4, 4, { format: THREE.RedFormat }) }; zeros = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, zeros); gl.bufferData(gl.ARRAY_BUFFER, 4096, gl.STATIC_DRAW); gl.bindBuffer(gl.ARRAY_BUFFER, null); }
    if (made < todo.length && (covered || now - last > 100)) { last = now; try { make(todo[made]); } catch (e) { console.warn('a first shader was left out', e); } made++; }
    if (fence) { if (gl.getSyncParameter(fence, gl.SYNC_STATUS) !== gl.SIGNALED) return; gl.deleteSync(fence); fence = null; if (drawn === todo.length) { targets.color.dispose(); targets.shadow.dispose(); gl.deleteBuffer(zeros); return; } }      // one at a time, so that the loading page keeps moving
    if (!covered) return; const at = todo.findIndex((q, i) => i < made && !q.done && (!q.program || q.program.isReady())); if (at < 0) return; const q = todo[at]; q.done = true; drawn++; if (q.program) draw(q);
  } };
}
