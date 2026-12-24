# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The way out of the station Baixa-Chiado: one round stone arch with an orange tiled vault behind (photo baixa-grid 560) -> cache/metro.npz, tex/vault_b.webp.   $U parts/crucifixo/metro.py   (after houses.py; glb.py puts it into both files)
The row leaves the opening free (FACTS in houses.py: open). Sizes by eye from the people in the photo. No logo."""
import json, math
import numpy as np
from PIL import Image, ImageFilter
import place
from houses import METRO, ARCH      # front, middle of the arch along it
R, JAMB, DEEP, RING, N = 2.1, .85, 5.2, .42, 24      # radius, straight part below, depth of the vault, width of the wedge stones
def main():
    f = next(f for f in json.loads((place.H / 'data/houses.json').read_text()) if f['id'] == METRO); a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; q = np.array([d[1], -d[0]]); y0, y1, top = f['open']; z = lambda s: float(np.interp(s, np.linspace(0, L, len(f['z'])), f['z'])); g = z(ARCH); T, C, V, U, W_, WU = [], [], [], [], [], []
    def wall(p): uv = [((s - y0)/(y1 - y0), (top - h)/5.4) for s, h, _ in p]; p = [at(*k) for k in p]; W_.extend([np.array([p[0], p[1], p[2]]), np.array([p[0], p[2], p[3]])]); WU.extend([[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]])
    at = lambda s, h, o: np.r_[a + d*s + q*o, h]; rng = np.random.default_rng(560)
    def quad(p, c, out=T, col=C): out += [np.array([p[0], p[1], p[2]]), np.array([p[0], p[2], p[3]])]; col += [c, c]
    stone = lambda v=.0: tuple(np.array((.60, .58, .53))*(1 + v + rng.uniform(-.06, .06)))
    P = [(-R, 0.)] + [(-R*math.cos(t), JAMB + R*math.sin(t)) for t in np.linspace(0, math.pi, N + 1)] + [(R, 0.)]      # the opening's edge from left to right, height over the ground in the middle
    for (u0, h0), (u1, h1) in zip(P, P[1:]):      # wall between arch and the hole's upper edge, then wedge stones, then the soffit
        l0, l1 = (z(ARCH + u) - .05 if h == 0 else g + h for u, h in ((u0, h0), (u1, h1)))
        if u0 != u1 and h0 + h1 > 0 and not (h0 == 0 or h1 == 0): wall([(ARCH + u0, l0, .075), (ARCH + u1, l1, .075), (ARCH + u1, top, .075), (ARCH + u0, top, .075)])
        quad([at(ARCH + u0, l0, .12), at(ARCH + u0, l0, -.55), at(ARCH + u1, l1, -.55), at(ARCH + u1, l1, .12)], stone(-.25))
    for s0, s1 in ((y0, ARCH - R), (ARCH + R, y1)):      # beside the arch: courses of stone
        h0 = min(z(s0), z(s1)) - .1; wall([(s0, h0, .075), (s1, h0, .075), (s1, top, .075), (s0, top, .075)])
    k = 13; big = lambda t, r: (ARCH - r*math.cos(t), g + JAMB + r*math.sin(t))
    for i in range(k):      # wedge stones, 4.5 cm proud, joints as gaps in shade
        t0, t1 = math.pi*(i + .03)/k, math.pi*(i + .97)/k; e = [big(t0, R), big(t1, R), big(t1, min(R + RING, top - g - JAMB - .03)), big(t0, min(R + RING, top - g - JAMB - .03))]; c = stone(.05); quad([at(*e[j], .12) for j in (0, 3, 2, 1)][::-1], c); quad([at(*e[3], .12), at(*e[3], .07), at(*e[2], .07), at(*e[2], .12)][::-1], stone(-.2))
    quad([at(ARCH - R - .1, z(ARCH - R) + .02, .12), at(ARCH + R + .1, z(ARCH + R) + .02, .12), at(ARCH + R + .1, z(ARCH + R) + .02, -.6), at(ARCH - R - .1, z(ARCH - R) + .02, -.6)], stone(-.2))      # sill
    # the vault: one picture on walls and roof (u along the arch, v into the depth), floor and end wall from the same picture
    r = R + .25; Q = [(-r, -.1)] + [(-r*math.cos(t), JAMB + r*math.sin(t)) for t in np.linspace(0, math.pi, N + 1)] + [(r, -.1)]; ways = np.r_[0, np.cumsum([math.dist(p, w) for p, w in zip(Q, Q[1:])])]; ways /= ways[-1]
    def tile(p, uv): V.extend([np.array([p[0], p[1], p[2]]), np.array([p[0], p[2], p[3]])]); U.extend([[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]])
    for (u0, h0), (u1, h1), w0, w1 in zip(Q, Q[1:], ways, ways[1:]):
        for o0, o1 in ((-.55, -2.8), (-2.8, -DEEP)): v0, v1 = .5*(-o0/DEEP), .5*(-o1/DEEP); tile([at(ARCH + u0, g + h0, o0), at(ARCH + u0, g + h0, o1), at(ARCH + u1, g + h1, o1), at(ARCH + u1, g + h1, o0)], [(w0, v0), (w0, v1), (w1, v1), (w1, v0)])
        quad([at(ARCH + u0, g + h0, -.55), at(ARCH + u1, g + h1, -.55), at(ARCH + u1*R/r, g + h1*.97, -.55), at(ARCH + u0*R/r, g + h0*.97, -.55)], stone(-.3))
        if h0 >= JAMB - 1e-6 and h1 >= JAMB - 1e-6: tile([at(ARCH + u0, g - .1, -DEEP), at(ARCH + u1, g - .1, -DEEP), at(ARCH + u1, g + h1, -DEEP), at(ARCH + u0, g + h0, -DEEP)], [(.5 + u0/r/2, .75), (.5 + u1/r/2, .75), (.5 + u1/r/2, .75 - .24*h1/(JAMB + r)), (.5 + u0/r/2, .75 - .24*h0/(JAMB + r))])
    us = np.linspace(-r, r, 9)      # the floor follows the street from side to side and is level into the depth; glb.py sinks the pavement under it
    for i in range(8): (u0, u1) = us[i:i + 2]; tile([at(ARCH + u0, z(ARCH + u0) + .025, -.55), at(ARCH + u1, z(ARCH + u1) + .025, -.55), at(ARCH + u1, z(ARCH + u1) + .025, -DEEP), at(ARCH + u0, z(ARCH + u0) + .025, -DEEP)], [(i/8, 1), (i/8 + .125, 1), (i/8 + .125, .78), (i/8, .78)])
    np.savez_compressed(place.H / 'cache/metro.npz', T=np.array(T, 'f4'), C=np.array(C, 'f4'), V=np.array(V, 'f4'), U=np.array(U, 'f4'), W=np.array(W_, 'f4'), WU=np.array(WU, 'f4')); print('metro arch', len(T), 'triangles of stone,', len(V), 'of the vault; ground', round(g, 2), 'top', round(g + JAMB + R, 2), 'hole up to', top)
    # picture: rows 0 to .5 the tiled vault, .5 to .75 the end wall with the way down, .78 to 1 the floor
    W, H_ = 512, 512; x, y = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H_)); p = np.zeros((H_, W, 3)); up = np.clip(np.sin(x*math.pi), 0, 1); lamp = np.exp(-((x - .5)/.16)**2)*(.55 + .45*np.cos(y*2*math.pi*7)**2)
    tiles = rng.normal(0, 1, (64, 64)).repeat(8, 0).repeat(8, 1); glow = 1.6*(.30 + .30*up + .75*lamp)*(1 - .35*np.clip(y/.5, 0, 1))*(1 + .07*tiles); p[:] = glow[..., None]*np.array((1., .27, .025)); p += (lamp**3*(1 - y))[..., None]*np.array((.25, .28, .16))
    joint = ((np.arange(W)[None] % 8 == 0) | (np.arange(H_)[:, None] % 8 == 0)); p[joint] *= .80
    p *= (.12 + .88*np.exp(-np.clip(y, 0, .5)/.17))[..., None]      # main, 20:35: an evenly glowing room looked empty. Light only near the street, the depth is dark, as in photo 560 behind the people
    end = (y >= .5) & (y < .765); h = 1 - (y - .5)/.25; way = np.clip(1.25 - np.hypot((x - .5)/.40, np.clip(h - .25, 0, 1)/.62), 0, .25)*4; e = (.085*(1 - way) + .006*way)*(1 + .06*tiles); p[end] = (e[..., None]*np.array((1., .34, .08)))[end]      # a dark way down
    floor = y >= .765; s = .20*np.exp(-np.clip(1 - y, 0, .22)/.07) + .012; p[floor] = (s[..., None]*np.array((1., .50, .22))*(1 + .05*tiles[..., None]))[floor]
    (place.H / 'tex').mkdir(exist_ok=True); im = Image.fromarray((np.clip(p, 0, 1)**(1/2.2)*255).astype('u1')).filter(ImageFilter.GaussianBlur(.6)); im.save(place.H / 'tex/vault_b.webp', quality=86)
    # the wall round the arch: courses of pale limestone, 38 cm high, two or three tones, thin joints, rain marks from the top and damp at the foot (photo 560)
    N_ = 1024; y, x = np.mgrid[0:N_, 0:N_]/N_*5.4; row = (y/.386).astype(int); tone = np.zeros((N_, N_)); joint = (y % .386) < .012
    for k in range(15): c = np.cumsum(rng.uniform(.6, 1.25, 12)) - rng.uniform(.3, 1.); m = row == k; i = np.searchsorted(c, x[m]); tone[m] = rng.normal(0, .055, 14)[i]; joint[m] |= np.min(np.abs(x[m][:, None] - c), 1) < .006
    soft = lambda s, r_: np.asarray(Image.fromarray(rng.normal(size=s).astype('f4')).resize((N_, N_), 3)).astype(float)*r_; grain = soft((512, 512), .025) + soft((90, 90), .03) + soft((14, 14), .045); drip = np.clip(soft((3, 150), 1.), 0, 2)*np.exp(-y/1.1)*.16 + np.clip(soft((2, 40), 1.), 0, 2)*np.exp(-y/2.2)*.10; foot = np.exp(-np.clip(4.45 - y, 0, 9)/.22)*.30
    v = np.clip((1 + tone + grain - drip - foot)*np.where(joint, .62, 1), .1, 1.5)[..., None]*np.array((.60, .58, .53)); Image.fromarray((np.clip(v, 0, 1)**(1/2.2)*255).astype('u1')).save(place.H / 'tex/arch_b.webp', quality=88)
if __name__ == '__main__': main()
