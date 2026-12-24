# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the near version -> tex/. Field-stone wall drawn here (stand-in until walls deliver), the rest taken over from ground, calcada and figueira.   uv run -q --with numpy --with pillow python parts/restelo/tex.py"""
import pathlib, shutil
import numpy as np
from PIL import Image
P = pathlib.Path(__file__).resolve().parent; T = P/'tex'; T.mkdir(exist_ok=True); A = P.parent
for to, b, n in (('calcada', 'ground/tex/pale_c', 'ground/tex/pale_n'), ('asphalt', 'chiado/tex/asphalt_color', 'chiado/tex/asphalt_normal'), ('kerb', 'calcada_square/tex/kerb_color', 'calcada_square/tex/kerb_normal')):
    for f, k in ((b, 'b'), (n, 'n')): shutil.copy(A/(f + '.webp'), T/f'{to}_{k}.webp')
N, M, r = 768, 13, np.random.default_rng(4); g = (np.arange(N) + .5)/N; X, Y = np.meshgrid(g, g); wav = lambda k, a: sum(np.sin(2*np.pi*(r.integers(-k, k + 1)*X + r.integers(1, k + 1)*Y) + r.uniform(0, 6.28)) for _ in range(6))*a/6          # everything repeats at the edge
def cloud(p): f = np.fft.fftfreq(N)*N; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1; q = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N)))/k**p).real; return (q - q.mean())/q.std()          # 1/f noise, repeats
seed = np.stack(np.meshgrid(np.arange(M), np.arange(M)), -1).reshape(-1, 2) + r.uniform(.05, .95, (M*M, 2)); seed /= M; big = r.uniform(0, .022, len(seed)); near, second, who = np.full((N, N), 9.), np.full((N, N), 9.), np.zeros((N, N), int); x, y = X + wav(9, .012), Y + wav(9, .012)
for i, (u, v) in enumerate(seed):          # rounded stones without courses: distance to the nearest and the next middle
    a, b = (x - u + .5) % 1 - .5, (y - v + .5) % 1 - .5; d = np.hypot(a*.82, b) - big[i]; m = d < near; second = np.where(m, near, np.minimum(second, d)); who = np.where(m, i, who); near = np.where(m, d, near)
gap = np.clip((second - near)/.016, 0, 1); body = gap**.5; tone = np.array([(.50, .37, .20), (.42, .33, .22), (.36, .33, .29), (.30, .22, .15), (.56, .45, .29)])[r.integers(0, 5, len(seed))]*r.uniform(.8, 1.15, (len(seed), 1)); grain = 1 + .16*cloud(1.) + .05*cloud(.2); m = np.clip((gap - .25)/.3, 0, 1)[..., None]
c = tone[who]*grain[..., None]*m + np.array((.55, .50, .41))*(.9 + .1*grain[..., None])*(1 - m); h = body*.05 + grain*.004; gy, gx = np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, -1, 1) - np.roll(h, 1, 1); n = np.stack([-gx*N/14, gy*N/14, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray((np.clip(c, 0, 1)**(1/2.2)*255).astype('u1')).save(T/'rubble_b.webp', quality=88); Image.fromarray(((n*.5 + .5)*255).astype('u1')).save(T/'rubble_n.webp', quality=88)
k = .40*(1 + .10*cloud(1.3) + .05*cloud(.5)); k = np.where(cloud(1.) > 2.1, k*.72, k); h = .004*cloud(.8); gy, gx = np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, -1, 1) - np.roll(h, 1, 1); n = np.stack([-gx*N/14, gy*N/14, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)          # bare concrete with dark spots
Image.fromarray((np.clip(k[..., None]*(1.03, 1., .93), 0, 1)**(1/2.2)*255).astype('u1')).save(T/'concrete_b.webp', quality=86); Image.fromarray(((n*.5 + .5)*255).astype('u1')).save(T/'concrete_n.webp', quality=86)
assert np.abs(c[0] - c[-1]).mean() < .08 and np.abs(c[:, 0] - c[:, -1]).mean() < .08, 'the picture does not repeat'
for f in ('concrete', 'calcada', 'asphalt', 'kerb'): i = Image.open(T/f'{f}_b.webp').convert('RGB'); print(f, i.size, ((np.asarray(i.resize((64, 64)))/255.)**2.2).reshape(-1, 3).mean(0).round(3))
S = Image.new('RGB', (1536, 768)); S.paste(Image.open(T/'rubble_b.webp'), (0, 0)); S.paste(Image.open(T/'concrete_b.webp').convert('RGB').resize((768, 768)), (768, 0)); S.save(P/'cache/tex.png')
