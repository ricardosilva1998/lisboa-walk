# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Weathered limestone for the station's sides, seen from the Largo and the square (photo 585): pale blocks of different tone, dark joints, grey run-off, repairs -> tex/flank_c.webp, flank_n.webp, 7.2 m square, repeating.
uv run -q --with numpy --with scipy --with pillow python flank.py"""
import pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = pathlib.Path(__file__).resolve().parent; N = 2048; SIZE = 7.2; ROWS = 18      # courses of 40 cm
def main():
    r = np.random.default_rng(585); px = N / SIZE; tone = np.ones((N, N)); warm = np.zeros((N, N)); H = np.zeros((N, N)); edge = np.linspace(0, N, ROWS + 1).round().astype(int)
    def cloud(sy, sx, seed): a = nd.gaussian_filter(np.random.default_rng(seed).normal(size=(N, N)), (sy, sx), mode='wrap'); return (a - a.mean()) / a.std()
    for a, b in zip(edge, edge[1:]):
        w = r.uniform(.55, 1.25, 8); x = np.round(np.r_[0, np.cumsum(w / w.sum())] * N).astype(int); s = int(r.integers(N))
        for c, d in zip(x, x[1:]): i = (np.arange(c, d) + s) % N; tone[a:b, i] = 1 + np.clip(r.normal(0, .036), -.09, .08); warm[a:b, i] = r.normal(0, .3); H[a:b, i] = r.normal(0, .25); tone[a:b, (c + s) % N] = 0
        tone[a] = 0
    joint = np.clip(nd.gaussian_filter((tone == 0).astype(float), 1.1, mode='wrap') * 2.6, 0, 1) * np.clip(.75 + .3 * cloud(30, 30, 9), .25, 1); tone = np.where(tone == 0, .95, tone)
    run = np.clip(cloud(150, 3, 1) * .6 + cloud(90, 12, 2) * .6 - .35, 0, 1.6) * np.clip(.5 + .4 * cloud(160, 160, 3), 0, 1); patch = np.clip(cloud(26, 40, 4) - 1.5, 0, 1); fine = cloud(1, 1, 5) * .012 + cloud(7, 9, 6) * .016
    c = np.array((.895, .865, .815)) * (tone * (1 + fine))[..., None] * (1 + warm[..., None] * np.array((.012, 0, -.03))); k = np.clip(run * .20, 0, .32)[..., None]; c = c * (1 - k) + np.array((.40, .39, .365)) * k; k = (patch * .5)[..., None]; c = c * (1 - k) + np.array((.93, .915, .88)) * k; c *= (1 - .36 * joint)[..., None]
    Image.fromarray((c * 255).clip(0, 255).astype('u1')).save(HERE / 'tex/flank_c.webp', quality=86)
    H = nd.gaussian_filter(H, 1.2, mode='wrap') * 2 - joint * 5 + cloud(3, 3, 7) * .25; gy, gx = np.gradient(np.pad(H, 1, mode='wrap')); n = np.dstack([-gx, gy, np.full_like(gx, 4.)])[1:-1, 1:-1]; n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype('u1')).save(HERE / 'tex/flank_n.webp', quality=88)
main()
