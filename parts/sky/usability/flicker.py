# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does the inside flicker while driving? uv run -q --with pillow --with numpy python parts/sky/usability/flicker.py <folder> : the burst-<ride>-NN.jpg of ride.mjs. For each ride: mean brightness, and tiles (40 px) that jump up and down from picture to picture by more than 12 of 255 while their middle over time stays the same (outside the window things pass by: these tiles change slowly or for good)"""
import glob, re, sys, numpy as np
from PIL import Image
def tiles(p): a = np.asarray(Image.open(p).convert('L'), float); h, w = a.shape[0] // 40 * 40, a.shape[1] // 40 * 40; return a[:h, :w].reshape(h // 40, 40, w // 40, 40).mean((1, 3))
def judge(T): d = np.diff(T, axis=0); return ((np.abs(d[1:]) > 12) & (np.abs(d[:-1]) > 12) & (d[1:] * d[:-1] < 0)).sum(0)      # up and down again
def check(): t = np.full((8, 2, 2), 100.); t[::2, 0, 0] = 130; t[:, 1, 1] = np.linspace(50, 200, 8); assert (judge(t) > 0).tolist() == [[True, False], [False, False]]
if __name__ == '__main__':
    check(); names = sorted({re.sub(r'-\d\d\.jpg$', '', p) for p in glob.glob(sys.argv[1] + '/burst-*.jpg')})
    for n in names:
        T = np.stack([tiles(p) for p in sorted(glob.glob(n + '-??.jpg'))]); f = judge(T); m = T.mean((1, 2)); y, x = np.unravel_index(f.argmax(), f.shape)
        print(n.split('burst-')[-1], f'{len(T)} pictures, brightness {m.min():.0f} to {m.max():.0f}, tiles that go up and down at least 4 times: {(f >= 4).sum()} of {f.size}, worst at pixel {x * 40 + 20},{y * 40 + 20}: {f.max()} times')
