// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node app/files.test.mjs      a file that breaks off, fails and comes at last; one the server does not have; one that is lost until again()
import assert from 'node:assert';
Object.assign(globalThis, { location: { href: 'http://x/', origin: 'http://x' }, addEventListener() {} }); const asked = {}; let up = false;
const broken = () => new Response(new ReadableStream({ start(c) { c.enqueue(new Uint8Array([1])); c.error(new Error('broke off')); } }));
globalThis.fetch = async url => { const n = asked[url] = (asked[url] ?? 0) + 1; if (url === '/none') return new Response('', { status: 404 }); if (url === '/lost' && !up) throw new Error('no line'); return n === 1 ? broken() : n === 2 ? new Response('', { status: 503 }) : new Response('whole'); };
const { files } = await import('./files.js'), warn = console.warn; console.warn = () => {};
const first = fetch('/a'); assert.equal(files.count, 1); assert.equal(await (await first).text(), 'whole'); assert.equal(asked['/a'], 3); assert.equal(files.count, 0);
assert.equal((await fetch('/none')).status, 404); assert.equal(asked['/none'], 1);
const waits = fetch('/lost'); while (!files.lost.length) await new Promise(r => setTimeout(r, 50)); assert.deepEqual(files.lost, ['/lost']); files.again(); await new Promise(r => setTimeout(r, 20)); assert.equal(files.count, 1); up = true; while (!files.lost.length) await new Promise(r => setTimeout(r, 5)); files.again(); assert.equal(await (await waits).text(), 'whole'); assert.deepEqual([files.count, files.lost], [0, []]);
console.warn = warn; console.log('files ok'); process.exit(0);
