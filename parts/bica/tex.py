# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the station, drawn by formula, no photo pixels -> tex/*.webp.   $U parts/bica/tex.py
Each is a colour multiplier of mean MEAN (linear), so that the model's own colour stays the colour seen; files.py divides by it."""
import pathlib
import numpy as np
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parent / 'tex'; MEAN = .8
SIZE = dict(azulejo=(.56, .56), roof=(1.76, 1.6), plaster=(6., 6.))          # metres one picture covers
def noise(n, cells, seed, octaves=4):
    g = np.random.default_rng(seed); out = np.zeros((n, n), np.float32)
    for o in range(octaves):
        c = cells*2**o
        if c > n: break
        t = np.pad(g.random((c, c)).astype(np.float32), 2, mode='wrap'); m = round(n*(c + 4)/c); a = round(2*n/c); out += np.asarray(Image.fromarray(t).resize((m, m), Image.BICUBIC))[a:a + n, a:a + n]*.5**o
    return (out - out.mean())/out.std()
def save(name, col, up, px):
    col = col*(MEAN/col.mean((0, 1)).max()); c = np.clip(col, 0, 1); c = np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4) - .055); gx = (np.roll(up, -1, 1) - np.roll(up, 1, 1))/2*px; gy = (np.roll(up, -1, 0) - np.roll(up, 1, 0))/2*px; n = np.stack([-gx, gy, np.ones_like(up)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    for k, a in (('b', c), ('n', n*.5 + .5)): Image.fromarray((a*255 + .5).astype(np.uint8)).save(OUT / f'{name}_{k}.webp', quality=86, method=5)
def main():
    OUT.mkdir(exist_ok=True); N = 512; y, x = np.mgrid[0:N, 0:N]/N
    # hall (529): cream glazed tiles of 14 cm, a blue rosette where four meet, a small ochre one in the middle
    a, b = x*4 % 1, y*4 % 1; ca, cb = np.minimum(a, 1 - a), np.minimum(b, 1 - b); d = ca + cb; ang = np.arctan2(cb, ca); star = d < .30 + .06*np.cos(4*ang); eye = d < .10; mid = np.abs(a - .5) + np.abs(b - .5); dot = (mid < .13) & (mid > .05); line = np.abs(np.maximum(np.abs(a - .5), np.abs(b - .5)) - .36) < .012; co = np.ones((N, N, 3))*(.80, .76, .62); g = np.random.default_rng(4).normal(0, .035, (4, 4)); co *= (1 + g[(y*4).astype(int), (x*4).astype(int)])[..., None]
    co[line & ~star] = (.45, .52, .62); co[star] = (.16, .25, .42); co[eye] = (.62, .47, .16); co[dot] = (.62, .47, .16); joint = np.exp(-(np.minimum(ca, cb)/.012)**2); save('azulejo', co*(1 - .45*joint[..., None]), -.0012*joint, N/.56)
    # roof: rows of round tiles, 22 cm wide, courses of 40 cm, each tile its own red
    c = x*8; r = (1 - y)*4; row = np.floor(r).astype(int); col_ = np.floor(c).astype(int); bow = np.abs(np.sin(np.pi*c)); f = r % 1; g = np.random.default_rng(7); tone = g.normal(0, .13, (4, 8))[row % 4, col_ % 8]; hue = g.normal(0, .05, (4, 8))[row % 4, col_ % 8]; n = noise(N, 6, 3); dark = np.clip(noise(N, 9, 5) - .6, 0, 1); shade = (.42 + .58*bow**.6)*(1 - .55*np.exp(-f/.07)); co = np.stack([np.ones_like(x), 1 + hue, 1 + hue*1.6], -1)*((1 + tone + .06*n)*shade*(1 - .45*dark))[..., None]; save('roof', np.clip(co, .05, 2), .045*bow + .018*(1 - f), N/1.76)
    # plaster: soft clouds, thin runs of rain, a few hairlines
    N = 1024; n, m, s = noise(N, 3, 11, 5), noise(N, 14, 12, 4), noise(N, 90, 13, 2); run = noise(N, 60, 14, 3)[:1]*np.clip(.4 + .8*noise(N, 3, 15, 2), 0, 1.6); crack = np.exp(-(noise(N, 5, 16, 5)/.012)**2)*np.clip(noise(N, 4, 17, 2) - .6, 0, 1); v = 1 + .035*n + .02*m + .012*s - .03*np.clip(run, 0, 2) - .16*crack; save('plaster', np.stack([v, v - .008*n, v - .02*np.clip(n, -1, 2)], -1), .0010*m + .0006*s - .002*crack, N/6)
if __name__ == '__main__': main()
