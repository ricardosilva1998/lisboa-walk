# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where two pictures of the same view differ: python3 differ.py <out.jpg> <old folder> <new folder> [prefix]
Compares pictures of the same name block by block (32 x 32 dots), lists the blocks over the limit and puts the largest patches, old left and new right, on one sheet. Needs only ffmpeg."""
import pathlib, subprocess, sys, tempfile
out, old, new = map(pathlib.Path, sys.argv[1:4]); pre = sys.argv[4] if len(sys.argv) > 4 else ''
W, H, B, LIMIT = 1280, 720, 32, 18
def grid(a, b):   # mean difference of each block, 0 to 255
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', a, '-i', b, '-filter_complex', f'[0][1]blend=all_mode=difference,format=gray,scale={W//B}:{H//B}:flags=area', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    return {(i % (W // B), i // (W // B)): v for i, v in enumerate(raw)}
def patches(g):   # neighbouring blocks over the limit together
    left, found = {k for k, v in g.items() if v > LIMIT}, []
    while left:
        todo, one = [left.pop()], []
        while todo:
            x, y = todo.pop(); one.append((x, y))
            for n in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if n in left: left.remove(n); todo.append(n)
        found.append(one)
    return found
if __name__ == '__main__':
    same = grid(*[sorted(new.glob(pre + '*.jpg'))[0]] * 2); assert not patches(same), 'a picture differs from itself'
    all_ = []
    for f in sorted(new.glob(pre + '*.jpg')):
        g = grid(old / f.name, f)
        for one in patches(g): all_.append((sum(g[k] for k in one), f.name, one))
    all_.sort(reverse=True); print(len(all_), 'patches in', len(list(new.glob(pre + '*.jpg'))), 'pictures')
    with tempfile.TemporaryDirectory() as t:
        n = 0
        for s, name, one in all_[:12]:
            xs, ys = [x for x, _ in one], [y for _, y in one]; cx, cy = (min(xs) + max(xs) + 1) * B // 2, (min(ys) + max(ys) + 1) * B // 2
            w = max(320, min(960, (max(xs) - min(xs) + 3) * B)); h = w * 9 // 16; x, y = max(0, min(W - w, cx - w // 2)), max(0, min(H - h, cy - h // 2)); print(n // 2 + 1, name, 'weight', s, 'around', (cx, cy), 'shown', w, 'wide')
            for q in (old, new): subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', q / name, '-vf', f'crop={w}:{h}:{x}:{y},scale=640:360', '-q:v', '2', f'{t}/{n}.jpg'], check=True); n += 1
        if n: subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '1', '-start_number', '0', '-i', f'{t}/%d.jpg', '-vf', f'tile=4x{-(-n // 4)}:padding=6', '-frames:v', '1', '-q:v', '3', out], check=True)
