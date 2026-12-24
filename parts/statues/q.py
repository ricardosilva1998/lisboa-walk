# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Waits until fewer than two Blender jobs of parts/statues are queued or running, then ends. Use it in front of the direct call:
python3 parts/statues/q.py && python3 tools/slot.py blender -b --factory-startup -P parts/statues/build.py -- child
The order when several of us wait: mermaid and triton first, `python3 parts/statues/q.py first && ...`; the others stand back while a "first" is waiting."""
import random, re, subprocess, sys, time
def jobs(text): return {m[1].strip() for m in re.finditer(r'^\S*[Pp]ython\S* \S*tools/(?:slot|away)\.py (blender .*parts/statues/.*|blender .*statues/test.*)$', text, re.M)}      # slot.py and the away.py it becomes show the same words
if __name__ == '__main__':
    P = '/x/Python '; assert len(jobs(f'{P}tools/slot.py blender -P parts/statues/a.py\n{P}/r/tools/away.py blender -P parts/statues/a.py\n/bin/zsh -c python3 tools/slot.py blender -P parts/statues/b.py\n')) == 1
    seen = 0      # a free place must still be free after a random wait: two of us that waited together took the same one (23 December)
    while True:
        ps = subprocess.run(['ps', '-axww', '-o', 'command='], capture_output=True, text=True).stdout
        if len(jobs(ps)) < 2 and ('first' in sys.argv or not re.search(r'^\S*[Pp]ython\S* \S*statues/q\.py first', ps, re.M)):
            if seen: break
            seen = 1; time.sleep(random.uniform(1, 25))
        else: seen = 0; time.sleep(3)
