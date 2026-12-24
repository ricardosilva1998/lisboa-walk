// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Every file the page asks for goes through here: a lost connection is tried again, and whoever waits for the file simply goes on waiting. Only an answer from the server ("not there") is passed on at once.
// QUICK tries with a growing pause, then the file counts as lost and is asked for every SLOW ms, at once with again(). A try ends after SILENT ms in which no byte of any file has come: on a slow line files wait for each other.
import * as THREE from 'three';
const QUICK = 4, SLOW = 10000, SILENT = 30000, plain = globalThis.fetch.bind(globalThis), under = new Set(), lost = new Map();
export const files = { heard: performance.now(), get count() { return under.size; }, get lost() { return [...lost.keys()].map(f => f.name); }, again() { for (const go of [...lost.values()]) go(); } };
async function once(f, url, how) {
  const stop = new AbortController(); let own = performance.now(); const watch = setInterval(() => { if (performance.now() - Math.max(own, files.heard) > SILENT) stop.abort(); }, 1000);
  try { const r = await plain(url, { ...how, signal: stop.signal }); if (r.status >= 500) throw new Error(`${f.name}: ${r.status}`); if (!r.ok || !r.body) return r; const parts = [], from = r.body.getReader(); for (let p; !(p = await from.read()).done;) { parts.push(p.value); own = files.heard = performance.now(); } files.heard = performance.now();
    return new Response(new ReadableStream({ start(c) { for (const p of parts) c.enqueue(p); c.close(); } }), { status: r.status, headers: r.headers });      // whole: a file that breaks off half way is asked for again, too
  } finally { clearInterval(watch); }
}
globalThis.fetch = async (url, how = {}) => {
  const at = new URL(url?.url ?? url, location.href); if (at.origin !== location.origin || !/^http/.test(at.protocol) || (how.method ?? 'GET') !== 'GET') return plain(url, how);
  const f = { name: at.pathname }; under.add(f);
  try { for (let n = 1; ; n++) try { return await once(f, url, how); } catch (e) {
    if (how.signal?.aborted) throw e; if (n === QUICK) console.warn(`${f.name} does not come, asking again from time to time`, e);
    if (n < QUICK) await new Promise(r => setTimeout(r, 400 * 2 ** n)); else { await new Promise(r => { const t = setTimeout(r, SLOW); lost.set(f, () => { clearTimeout(t); r(); }); }); } }
  } finally { under.delete(f); lost.delete(f); } };
addEventListener('online', files.again);
export const picture = async url => { const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`); const u = URL.createObjectURL(await r.blob()); try { return await new THREE.TextureLoader().loadAsync(u); } finally { URL.revokeObjectURL(u); } };
