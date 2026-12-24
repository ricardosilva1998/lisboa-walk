// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The owner's songs while the city loads: one at random, streamed, faded by the sound card's clock (loading keeps the page itself too busy for even steps). No song, no list, no sound card: silence, and loading never waits for any of it.
const HERE = new URL('music/', import.meta.url), LOUD = .5, LAST = 'lisboa-song';
const read = async () => {      // music/list.json is written by publish/build.py; in the project folder the server's own listing stands in
  const get = f => fetch(new URL(f, HERE), { signal: AbortSignal.timeout(10000) }), local = /^(localhost|127\.)/.test(location.hostname); if (!local) return (await get('list.json')).json();
  return [...(await (await get('')).text()).matchAll(/href="([^"/]+\.mp3)"/g)].map(m => decodeURIComponent(m[1]));
};
export function makeMusic() {
  let songs = null, sound = null, level = null, end = 0, wanted = false; const quiet = e => { console.info('no music:', e?.message ?? e); };
  const plays = () => !!sound?.src && !sound.paused && !sound.error;      // a song that never came still counts as not paused
  const load = () => songs ??= read().catch(e => { songs = null; quiet(e); return []; });
  const fade = (to, s) => { const g = level.gain, t = level.context.currentTime; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(to, t + s); };
  return {
    load, get song() { return plays() ? decodeURIComponent(sound.src.split('/').pop()) : ''; }, get level() { return level?.gain.value ?? 0; },
    async start() {      // after a click or a key, otherwise browsers allow no sound
      wanted = true; clearTimeout(end); if (plays()) return fade(LOUD, 1);
      try {
        if (!sound) { const ctx = new AudioContext(); sound = new Audio(); sound.loop = true; level = ctx.createGain(); level.gain.value = 0; ctx.createMediaElementSource(sound).connect(level).connect(ctx.destination); }
        level.context.resume(); const all = await load(); let last = ''; try { last = localStorage.getItem(LAST); } catch { /* private window */ } const free = all.filter(s => s !== last), pick = free.length ? free : all; if (!wanted || !pick.length) return;
        const song = pick[Math.random() * pick.length | 0]; sound.src = new URL(encodeURIComponent(song), HERE); await sound.play(); if (wanted) fade(LOUD, 1); try { localStorage.setItem(LAST, song); } catch { /* private window */ }
      } catch (e) { if (wanted) quiet(e); }
    },
    stop(s = 2) { wanted = false; if (!sound?.src) return; fade(0, s); clearTimeout(end); end = setTimeout(() => { sound.pause(); sound.removeAttribute('src'); sound.load(); }, s * 1000 + 100); }      // and the rest of the file is not fetched
  };
}
