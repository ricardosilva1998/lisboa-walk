# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# The metro's sounds follow the menu's new switch "Sounds" (0 off, up to 1.8), and "Music" only as long as nothing is saved for it (the menu before). python3 -I parts/vehicles/sounds/metro.py  writes next/metro/{sound,metro}.js and a patch beside the released files; goes out with menu/sounds.js, not before
import hashlib, pathlib, subprocess
T = pathlib.Path(__file__).resolve().parent; R = T.parents[2]; O = T / 'next/metro'; O.mkdir(parents=True, exist_ok=True); patch = ''
ASK = "try { const s = JSON.parse(localStorage.getItem('lisboa')) ?? {}; return s.sounds ?? (s.music === false ? 0 : 1); } catch { return 1; }"
for src, site, edits in (
    ('parts/vehicles/metro/sound.js', 'parts/vehicles/metro/sound.js', (("const off = () => { try { return JSON.parse(localStorage.getItem('lisboa'))?.music === false; } catch { return false; } };      // the game has one switch for sound", 'const level = () => { ' + ASK + ' };      // the menu\'s "Sounds"; before it came, "Music" was the one switch'),
        ('let quiet = off(); const watch = setInterval(() => { quiet = off(); if', 'let loud = level(), quiet = !loud; const watch = setInterval(() => { loud = level(); quiet = !loud; if'), ('to(master.gain, .75, .15)', 'to(master.gain, .75 * loud, .15)'))),
    ('parts/metro_trial/next/app/metro.js', 'app/metro.js', (("const quiet = () => { try { return JSON.parse(localStorage.getItem('lisboa'))?.music === false; } catch { return false; } };", 'const level = () => { ' + ASK + ' };'),
        ('walk.paused || quiet())', 'walk.paused || !level())'), ('linearRampToValueAtTime(.3, t + 2.5)', 'linearRampToValueAtTime(.3 * level(), t + 2.5)'), ('setValueAtTime(.018, t + at)', 'setValueAtTime(.018 * level(), t + at)'), ("(off with the game's music setting)", "(off with the menu's Sounds)")))):
    was = new = (R / src).read_text()
    for a, b in edits: assert new.count(a) == 1, (src, a, new.count(a)); new = new.replace(a, b)
    f = O / site.rsplit('/', 1)[1]; f.write_text(new); print(site, hashlib.sha256(was.encode()).hexdigest()[:12], '->', hashlib.sha256(new.encode()).hexdigest()[:12])
    patch += subprocess.run(['diff', '-u', '--label', 'a/' + site, '--label', 'b/' + site, R / src, f], capture_output=True, text=True).stdout
(O / 'metro-sounds.patch').write_text(patch)
