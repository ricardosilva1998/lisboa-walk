// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Makes a picture smaller in a worker: in the page itself the browser does it on the main thread, 8 ms for 2048 x 2048, during which nothing moves
const code = 'onmessage = async ({ data: [id, from, how] }) => { try { const b = await createImageBitmap(from, how); from.close?.(); postMessage([id, b], [b]); } catch (e) { postMessage([id, null, String(e)]); } }';
let worker = null, count = 0; const open = new Map();
function stop(why) { worker?.terminate(); worker = null; for (const { no } of open.values()) no(new Error(why)); open.clear(); }
// from: a packed file (Blob), or an ImageBitmap, which is given away and empty afterwards
export function shrink(from, width, height) {
  if (!worker) { worker = new Worker(URL.createObjectURL(new Blob([code], { type: 'text/javascript' }))); worker.onmessage = ({ data: [id, image, why] }) => { const { ok, no } = open.get(id); open.delete(id); image ? ok(image) : no(new Error(why)); }; worker.onerror = e => stop('the picture worker stopped: ' + e.message); }
  return new Promise((ok, no) => { open.set(++count, { ok, no }); worker.postMessage([count, from, { resizeWidth: Math.max(1, Math.round(width)), resizeHeight: Math.max(1, Math.round(height)), resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }], from instanceof ImageBitmap ? [from] : []); });
}
