# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Green of the coast that no kit has -> green.glb.      ./run.sh cypress.py
Nodes cypressa_/cypressb_ near_0, mid_0, far_0: old Monterey cypresses 20 m high beside the casino garden (photo 144): thick trunk, rising limbs, crown of flat plates. scrub_far_0: bush 5 m wide for the slope west, seen from over 100 m.
`hang_0`: green that hangs over the garden wall beside the castle, in place (data/hang.json from build.py). Tree, limb, leaf picture and writer: parts/trees_lamps (river_trees.py, lavra_trigo.py)."""
import importlib.util, json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; LAMPS = HERE.parent / 'trees_lamps'; sys.path[:0] = [str(LAMPS)]; sys.dont_write_bytecode = True
def load(name, f): s = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
R_ = load('river_trees', LAMPS / 'river_trees.py'); G = load('lavra_trigo', LAMPS / 'lavra_trigo.py'); LEAF, BARK = 'kit_leaves_plane', 'kit_bark_plane'
def card(t, c, n, w, col, R):      # leaf card whose front is the side its light comes from
    d = R_.unit(np.cross(n, R_.unit(R.normal(size=3)))); u = np.cross(n, d); u0, v0 = .5 * R.integers(2), .0625 + .46875 * R.integers(2)
    R_.quad(t, LEAF, [c - (d + u) * w / 2, c + (d - u) * w / 2, c + (d + u) * w / 2, c - (d - u) * w / 2], [(u0, 1 - v0), (u0 + .5, 1 - v0), (u0 + .5, 1 - v0 - .46875), (u0, 1 - v0 - .46875)], col, n)
def cypress(seed, cards, size, sides, twigs=True):
    R = np.random.default_rng(seed); t = R_.Tree(); wood = (.30, .25, .19); lean = R.uniform(-.5, .5, 2); fork = np.array((*lean * .8, 4.2)); limbs = []
    R_.limb(t, BARK, [(0, 0, -.4), (0, 0, .5), fork * (.5, .5, .5), fork], [1.05, .70, .52, .40], sides, col=wood)
    for i in range(6):      # limbs rise steeply, then lean out
        a = i * math.tau / 6 + R.uniform(-.35, .35); far_ = R.uniform(2., 4.4); high = R.uniform(12.5, 18.) - far_ * .5; o = np.array((math.cos(a), math.sin(a), 0)); mid = fork + o * far_ * .38 + (0, 0, high * .42); end = fork + o * far_ + (0, 0, high - 4.2)
        R_.limb(t, BARK, [fork - (0, 0, .4), mid, end], [.36, .22, .07], max(4, sides - 4), col=wood); limbs.append((mid, end, o))
    pads = [(e, 2.9 + R.uniform(0, 1.)) for _, e, _ in limbs] + [(fork + (0, 0, 12.4 + R.uniform(-.6, .4)), 3.2)]      # flat plates: at every limb's end, on its way out, and one on top
    for m, e, o in limbs:
        for s in (.05, .45): c = m + (e - m) * s + o * R.uniform(.2, 1.8) + (0, 0, R.uniform(-.6, .8)); pads.append((c, R.uniform(2., 3.3))); twigs and R_.limb(t, BARK, [m + (e - m) * s, c], [.12, .03], 3, col=wood)
    for m, e, o in limbs[::2]: pads.append((m + o * R.uniform(2.5, 4.) - (0, 0, R.uniform(1., 2.4)), R.uniform(1.8, 2.6)))
    area = np.array([r * r for _, r in pads]); top_ = max(c[2] for c, _ in pads) + .8
    for i in R.choice(len(pads), cards, p=area / area.sum()):
        c, r = pads[i]; a, q = R.uniform(0, math.tau), R.uniform(0, 1) ** .5; o = np.array((math.cos(a), math.sin(a), 0)); under = R.random() < .24
        p = c + o * r * q + (0, 0, (.85 * (1 - q * q) + R.uniform(-.18, .18)) * (-.35 if under else 1)); n = R_.unit(R_.UP * (-.35 if under else 1.) + o * (.25 + 1.1 * q * q) + R.normal(0, .28, 3)); w = R.uniform(*size)
        light = .5 + .5 * (p[2] - 4) / (top_ - 4); col = np.array((.27, .43, .13)) * (.62 + .55 * light) * (.6 if under else 1) * R.uniform(.8, 1.2) * np.array((R.uniform(.9, 1.15), 1, 1)); card(t, p, n, w, col, R)
    return t
def scrub(seed, cards):
    R = np.random.default_rng(seed); t = R_.Tree()
    for i in range(cards): a, z = i * 2.39996, R.uniform(.05, 1); q = math.sqrt(1 - z * z); o = np.array((q * math.cos(a), q * math.sin(a), z)); card(t, o * (2.3, 2.3, 1.7) * R.uniform(.8, 1.05), R_.unit(o + (0, 0, .3)), R.uniform(1.8, 2.6), np.array((.42, .56, .22)) * R.uniform(.75, 1.25), R)
    return t
def flat(t): 
    T, UV, C, N = (np.concatenate([q[i] if i != 1 else R_.placed(m, q[1]) for m, l in t.m.items() for q in l]) for i in range(4)); wood = np.concatenate([np.full(len(q[0]), 'bark' in m) for m, l in t.m.items() for q in l]); return T, UV, np.clip(np.where(wood[:, None, None], C * 1.4, C), 0, 1), N
if __name__ == '__main__':
    g = R_.H.G.Glb(); R_.atlas(); R_.H.G.TEX = LAMPS / 'cache'; n = {}
    g.J['materials'].append(dict(name='kit_leaves_coast', alphaMode='MASK', alphaCutoff=.42, doubleSided=True, extensions=dict(KHR_materials_specular=dict(specularFactor=0)), extras=dict(leaf_light=[.55, .6, .55, .3]), pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0, baseColorTexture=dict(index=g.picture('river_atlas'))))); g.J['extensionsUsed'].append('KHR_materials_specular')
    for k, s in (('cypressa', 3), ('cypressb', 8)):
        for l, a in (('near', (1500, (1.0, 1.7), 10)), ('mid', (620, (1.5, 2.5), 7)), ('far', (105, (3.2, 4.8), 3, False))): q = flat(cypress(s, *a)); G.put(g, f'{k}_{l}_0', *q); n[f'{k}_{l}'] = len(q[0]); print(k, l, len(q[0]), 'triangles, high', q[0][..., 2].max().round(1), 'wide', np.ptp(q[0][..., 0]).round(1))
    q = flat(scrub(5, 18)); G.put(g, 'scrub_far_0', *q)
    f = HERE / 'data/hang.json'; R = np.random.default_rng(4); green = [(.7, (.20, .32, .09)), (.22, (.30, .36, .12)), (.08, (.50, .30, .07))]
    if f.exists() and (rows := json.loads(f.read_text())): P = [G.hanging(a, b, o, (.5, 2.3), 26, green, R, crown=.9) for a, b, o in rows]; T, UV, C, N = (np.concatenate([p[i] for p in P]) for i in (1, 2, 3, 4)); C = np.repeat(C[:, None], 3, 1) if C.ndim == 2 else C; G.put(g, 'hang_0', T, R_.placed(LEAF, UV), C, N)
    g.J['samplers'][0]['wrapS'] = 33071; g.save(HERE / 'green.glb'); print('green.glb', (HERE / 'green.glb').stat().st_size // 1024, 'KB'); assert n['cypressa_near'] < 3600 and n['cypressa_far'] < 480, n
