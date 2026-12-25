# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the kit -> tex/, mean colours -> data/mean.json. Concrete, asphalt and paving are Restelo's, the grass is Belém river's; seat strip and mosaic are drawn here.   uv run -q --with numpy --with pillow python parts/stadium_kit/tex.py"""
import json, pathlib, shutil
import numpy as np
from PIL import Image
P = pathlib.Path(__file__).resolve().parent; T = P/'tex'; T.mkdir(exist_ok=True); (P/'data').mkdir(exist_ok=True); A = P.parent; r = np.random.default_rng(7)
for f in ('concrete', 'asphalt', 'calcada'):
    for k in 'bn': shutil.copy(A/f'restelo/tex/{f}_{k}.webp', T/f'{f}_{k}.webp')
for a, b in (('c', 'b'), ('n', 'n')): shutil.copy(A/f'belem_river/tex/lawn_{a}.webp', T/f'lawn_{b}.webp')
def save(name, c, h, deep): gy, gx = (np.roll(h, -1, i) - np.roll(h, 1, i) for i in (0, 1)); n = np.stack([-gx*deep, gy*deep, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray((np.clip(c, 0, 1)**(1/2.2)*255).astype('u1')).save(T/f'{name}_b.webp', quality=90); Image.fromarray(((n*.5 + .5)*255).astype('u1')).save(T/f'{name}_n.webp', quality=90)
# one seat, seen from the front: lower 42 % the pan, above it the rounded back, dark between two seats
n = 128; X, Y = np.meshgrid((np.arange(n) + .5)/n, 1 - (np.arange(n) + .5)/n); x = abs(X - .5); back = (Y > .42) & (x < .43) & (((Y - .86).clip(0)/.14)**2 + ((x - .29).clip(0)/.14)**2 < 1); pan = (Y <= .40) & (x < .43); k = np.where(back, .80 + .2*(Y - .42)/.58, np.where(pan, .62 + .3*Y/.42, .06)); save('seat', np.repeat(k[..., None], 3, 2), np.where(back | pan, .25 - x**2, 0), 6)
# tiles of 20 cm with pale joints in whole rectangles of one colour, none over another, neighbours never alike (photos 27, 47, 62, 65, 66): the ring and the lower strip; the lemon and lime panels over it
def tiles(name, m, C, p, wide, high, seed):
    r = np.random.default_rng(seed); who = np.full((m, m), -1); C = np.array(C)
    for j in range(m):
        for i in range(m):
            if who[j, i] >= 0: continue
            w, h = int(r.integers(*wide)), int(r.integers(*high)); w = next((k for k in range(1, w) if i + k >= m or who[j, i + k] >= 0), w); q = np.array(p, float); q[[who[j, i - 1], who[j - 1, i]]] = 0; who[j:j + h, i:i + w] = r.choice(len(C), p=q/q.sum())
    q = 1024//m; c = C[who]*r.uniform(.93, 1.05, (m, m, 1)); c = c.repeat(q, 0).repeat(q, 1); g = np.arange(m*q) % q; line = (g < 1)[None] | (g < 1)[:, None]; c = np.where(line[..., None], c*.55 + .16, c); im = Image.fromarray((np.clip(c, 0, 1)**(1/2.2)*255).astype('u1')).resize((1024, 1024), 3); c = (np.asarray(im)/255.)**2.2; h = np.asarray(Image.fromarray(np.where(line, 0, 255).astype('u1')).resize((1024, 1024), 3))/255.; save(name, c, h, 1.2)
tiles('mosaic', 72, [(.74, .75, .70), (.74, .45, .035), (.33, .50, .33), (.27, .27, .31), (.02, .17, .11)], [.32, .24, .19, .16, .09], (2, 9), (2, 6), 11)
tiles('mosaic2', 96, [(.60, .58, .06), (.34, .52, .09), (.42, .60, .36), (.40, .40, .42), (.70, .72, .66)], [.27, .27, .22, .16, .08], (2, 9), (2, 6), 21)
# printed sheets in shop windows: soft fields of colour, nothing to read or recognise
r = np.random.default_rng(31); n = 512; F = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None])*n; soft = lambda lo: (lambda v: (v - v.min())/(v.max() - v.min()))(np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n)))*np.exp(-(F/lo)**2)))); X, Y = np.meshgrid(np.arange(n)/n, np.arange(n)/n); a = soft(1.6)[..., None]; band = (.5 + .5*np.sin(2*np.pi*(2*X + 3*Y) + 2.5*soft(2)))[..., None]**3; c = np.array((.03, .16, .07))*(1 - a) + np.array((.17, .42, .13))*a; c = c*(1 - .55*band) + np.array((.62, .68, .50))*.55*band; save('print', c, np.zeros((n, n)), 1)
# roof strip that lets the sky through (Luz): steel ribs every metre, crossed by thin diagonals, pale sheets between them
n = 512; X, Y = np.meshgrid((np.arange(n) + .5)/n*4, (np.arange(n) + .5)/n*4); near = lambda v, w: np.abs((v + .5) % 1 - .5) < w; rib = near(X, .06) | near(Y, .06); thin = near((X + Y)/2, .02) | near((X - Y)/2, .02); a = np.where(rib, .96, np.where(thin, .85, .34)); c = np.where(rib, .07, np.where(thin, .10, .24))
Image.fromarray((np.dstack([np.repeat((c**(1/2.2))[..., None], 3, 2), a])*255).astype('u1'), 'RGBA').save(T/'lattice_b.webp', quality=92); save('lattice_', np.repeat(c[..., None], 3, 2), np.where(rib, 1., 0.), 1.); (T/'lattice__n.webp').rename(T/'lattice_n.webp'); (T/'lattice__b.webp').unlink()
# pale stone of the broad steps: fine grain, soft stains, a few dark ones, 3 m
r = np.random.default_rng(12); n = 512; F = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None])*n; cloud = lambda lo: (lambda v: (v - v.mean())/v.std())(np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n)))/(1 + (F/lo)**2)))); k = .80 + .035*cloud(4) + .03*cloud(60) - .22*(cloud(14) > 2.1); save('stone', np.clip(k, .3, .95)[..., None]*np.array((1., .965, .88)), cloud(40)*.02, 3)
M = {f: ((np.asarray(Image.open(T/f'{f}_b.webp').convert('RGB').resize((64, 64), 4))/255.)**2.2).reshape(-1, 3).mean(0).round(4).tolist() for f in ('concrete', 'asphalt', 'calcada', 'lawn', 'seat', 'mosaic', 'mosaic2', 'print', 'stone')}; M['mosaic'] = M['mosaic2'] = M['print'] = M['lattice'] = [1, 1, 1]; (P/'data/mean.json').write_text(json.dumps(M)); print(M)
