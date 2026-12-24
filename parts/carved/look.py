# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures and test of the carved pieces without Blender or browser: a small software camera (about 0.2 GB).
    uv run -q --with numpy --with pillow python parts/carved/look.py [name part] [--lod 0]     -> cache/look/<name>.png, backs of faces in red
    uv run -q --with numpy --with pillow python parts/carved/look.py --check [--lod n]          -> triangles per level, faces that show their back, wrong numbers"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'tools')]
import guard                                                            # noqa: F401  ends the script over 2 GB
import math
import numpy as np
import carved as C, estrela as S, sao_bento as B, arte_antiga as A, necessidades as N, sao_paulo as P, madalena as F, bank as K, belem as M, santo_antao as T, carmo as Q

def pieces(lod=0):
    """The page of examples: name -> (piece, triangles allowed near, middle, far)."""
    k = dict(lod=lod); r = .255
    return dict(
        capital_composite=(C.capital('composite', r, .71, **k), 6400, 1500, 130), capital_corinthian=(C.capital('corinthian', r, **k), 7000, 2400, 130), capital_ionic=(C.capital('ionic', r, **k), 4100, 1100, 130), capital_tuscan=(C.capital('tuscan', r, **k), 500, 270, 90),
        base_attic=(C.base('attic', r, **k), 750, 180, 100), column=(C.column('composite', r, 3.6, **k), 7400, 1800, 260), baluster=(C.baluster(.70, **k), 500, 110, 12), balustrade=(C.balustrade(3.2, **k), 4400, 1100, 90), console=(C.console(.26, .42, .70, **k), 1400, 280, 100),
        urn_flame=(C.urn(1.45, .27, **k), 1700, 800, 130), urn_ball=(C.urn(1.2, .27, 'ball', **k), 1300, 300, 150), gable_ogee=(C.gable('ogee', 2.3, .98, **k), 760, 520, 110), gable_bow=(C.gable('bow', 2.4, .55, **k), 760, 520, 110), gable_straight=(C.gable('straight', 2.3, .75, **k), 120, 120, 60), gable_broken=(C.gable('round', 5.8, 1.55, gap=2.5, **k), 480, 340, 90),
        frame_ears=(C.frame(C.rect(1.2, 2.2), ears=.14, **k), 150, 150, 60), frame_arch=(C.frame(C.arched(1.2, 1.7), **k), 400, 400, 120), pilaster_tuscan=(C.pilaster(.8, 5., **k), 180, 180, 100), pilaster_corinthian=(C.pilaster(.8, 5., cap='corinthian', **k), 4500, 1700, 180),
        scroll=(C.scroll([(-.9, -.7), (-.45, -.45), (0, 0)], .28, .14, .16, **k), 700, 260, 160), shell=(C.shell(.4, **k), 350, 220, 220), garland=(C.garland(1.8, .45, .10, **k), 1800, 480, 90), cartouche=(C.cartouche(1.0, 1.3, **k), 2400, 800, 170), clock=(C.clock(.82, (4, 52), hood=2.2, **k), 1400, 850, 260), clock_plain=(C.clock(.5, **k), 1200, 750, 160),
        capital_flat=(C.flat_capital(1.4, 1., .2, 3, **k), 2900, 500, 40), torch=(C.torch(3.4, **k), 4400, 2500, 240), block_cornice=(C.block_cornice([(-.5, 0), (0, 0), (0, 4.5), (-.5, 4.5)], .8, .9, teeth=.17, **k), 640, 130, 40), pedestal=(C.pedestal(3.6, 1.9, 1.3, **k), 160, 80, 12), roundel=(C.roundel(.35, **k), 250, 80, 60), keystone=(C.keystone(.7, .42, .25, **k), 50, 20, 20), shelf=(C.shelf(2.4, brackets=.9, **k), 260, 90, 30), **{'estrela_' + a: (p, *most) for a, most in dict(window=(600, 480, 150), niche=(980, 580, 160), low_niche=(3600, 980, 120), door=(600, 260, 120)).items() for p in [getattr(S, a)(lod)]}, **{'bento_' + a: (p, *most) for a, most in dict(main_window=(3700, 1500, 320), low_window=(3500, 1300, 300), small_window=(330, 180, 70), eave_rail=(650, 380, 80), arch_console=(1700, 330, 110), drops=(420, 160, 70), cartouche=(2400, 800, 170)).items() for p in [getattr(B, a)(lod)]},
        bud=(C.bud(1., **k), 900, 110, 40), foliage=(C.foliage(.95, 1.15, **k), 2600, 700, 10), arte_portal=(A.portal(lod), 17500, 5200, 1350), arte_big_urn=(A.big_urn(lod), 1300, 420, 170), arte_small_urn=(A.small_urn(lod), 300, 130, 90), nec_porch=(N.porch(lod), 42000, 13000, 2100), nec_upper=(N.upper(lod), 13500, 3800, 730), nec_top=(N.top(lod), 3000, 2100, 650), nec_vase=(N.terrace_vase(lod), 1300, 220, 110), nec_urn=(N.garden_urn(lod), 2600, 620, 210),
        paulo_window=(P.window('ogee', lod), 2300, 1450, 130), paulo_middle=(P.window('straight', lod), 3000, 1600, 230), paulo_niche=(P.niche(lod), 2200, 1300, 110), paulo_door=(P.side_door(lod), 1600, 1100, 110), paulo_portal=(P.portal(lod), 17500, 5400, 540), paulo_leaves=(P.leaves(lod=lod), 700, 150, 20), paulo_tower=(P._core(P.tower(lod)), 22000, 18000, 1300),
        madalena_window=(F.side_window(lod), 1100, 750, 160), madalena_middle=(F.middle_window(lod), 800, 500, 140), madalena_door=(F.side_door(lod), 3500, 1300, 330), madalena_portal=(F.portal(lod), 9500, 3800, 720), madalena_front=(F.whole(lod), 30000, 16000, 4200),
        bank_crucifixo=(K.front('crucifixo', lod), 70000, 50000, 4500), bank_conceicao=(K.front('conceicao', lod), 52000, 37000, 3400), belem_ring=(M.ring('square', lod), 760, 340, 180), belem_ring_point=(M.ring('point', lod), 770, 340, 190), belem_urn=(M.urn(lod), 1180, 360, 100),
        **{'antao_' + n: (T.PIECES[n](lod), *most) for n, most in T.MOST.items()}, **{'carmo_' + n: (Q.PIECES[n](lod), *most) for n, most in Q.MOST.items()})

def draw(p, w=420, az=-28., el=-12., back=True, sun=(.62, -.45, .64), box=None):
    """Picture (h, w, 3) of a piece from the front, az degrees to the side, seen from below if el < 0; also the share of pixels that show a back."""
    v, t, c = p.tris(); a, e = math.radians(az), math.radians(el); f = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]); rt = np.array([-math.sin(a), math.cos(a), 0]); up = np.cross(f, rt); s = np.stack([v @ rt, v @ up, v @ f], 1)
    lo, hi = box or (s[:, :2].min(0), s[:, :2].max(0)); k = (w - 24) / max((hi - lo)[0], (hi - lo)[1] * .8); h = int((hi - lo)[1] * k) + 24; x, y = (s[:, 0] - lo[0]) * k + 12, h - 12 - (s[:, 1] - lo[1]) * k; z = np.full((h, w), -1e9); im = np.full((h, w, 3), .34); bk = np.zeros((h, w), bool)
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-12; smooth = np.repeat(np.array(p.s), [len(q) - 2 for q in p.f]); vn = np.zeros_like(v)
    for i in range(3): np.add.at(vn, t[smooth, i], n[smooth])
    vn = C.unit(vn); n = C.unit(n); sun = C.unit(sun)
    for j in np.flatnonzero(ok):
        q = t[j]; X, Y = x[q], y[q]; x0, x1, y0, y1 = max(int(X.min()), 0), min(int(X.max()) + 2, w), max(int(Y.min()), 0), min(int(Y.max()) + 2, h); d = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0])
        if abs(d) < 1e-9 or x0 >= x1 or y0 >= y1: continue
        gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); b = ((gx - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (gy - Y[0])) / d; g = ((X[1] - X[0]) * (gy - Y[0]) - (gx - X[0]) * (Y[1] - Y[0])) / d; a_ = 1 - b - g; inside = (a_ >= -1e-6) & (b >= -1e-6) & (g >= -1e-6); D = a_ * s[q[0], 2] + b * s[q[1], 2] + g * s[q[2], 2]; Z = z[y0:y1, x0:x1]; hit = inside & (D > Z)
        if not hit.any(): continue
        W = np.stack([a_, b, g], -1)[hit]; nn = C.unit(W @ vn[q]) if smooth[j] else np.broadcast_to(n[j], (len(W), 3)); behind = n[j] @ f < -1e-3; col = (W @ c[q]) * (.30 + .28 * (nn[:, 2:] * .5 + .5) + .85 * np.clip(nn @ sun, 0, 1)[:, None])
        Z[hit] = D[hit]; im[y0:y1, x0:x1][hit] = (.8, .05, .05) if behind and back else col; bk[y0:y1, x0:x1][hit] = behind
    seen = z > -1e8; return np.clip(im, 0, 1) ** (1 / 2.2), bk[seen].mean()

def check(job):
    """One piece at one level -> (line, faults)."""
    lod, name, p, most = job
    if name.split('_')[0] in ('capital', 'urn', 'torch', 'bud') or name.endswith(('urn', 'vase', 'pier_leaves')): q = 1.2 if name == 'belem_urn' else .55 if name in ('torch', 'arte_small_urn') else .3; p.add([(q * math.cos(a), q * math.sin(a), -.001) for a in range(6)], [[5, 4, 3, 2, 1, 0]])          # stands on a shaft or an edge: nobody looks into its foot
    v, t, c = p.tris(); b = max(draw(p, 220, az, el)[1] for az, el in ((-28, -12), (35, -25), (0, -5))); wrong = [w for w, x in (('numbers', not (np.isfinite(v).all() and np.isfinite(c).all())), ('colour', c.min() < 0 or c.max() > 1.05), ('triangles', p.count() > most[lod]), ('backs', b > .04)) if x]
    return f'{name:20} lod {lod}  {p.count():5} / {most[lod]:5} triangles  backs {b * 100:4.1f} %  {" ".join(wrong) or "ok"}', len(wrong)

if __name__ == '__main__':
    arg = sys.argv[1:]; bad = 0
    if '--check' in arg:
        from concurrent.futures import ProcessPoolExecutor
        jobs = [(lod, name, p, most) for lod in ((int(arg[arg.index('--lod') + 1]),) if '--lod' in arg else (0, 1, 2)) for name, (p, *most) in pieces(lod).items()]
        with ProcessPoolExecutor(4) as pool:
            for line, n in pool.map(check, sorted(jobs, key=lambda j: -j[2].count())): print(line); bad += n
        sys.exit(f'{bad} faults' if bad else 0)
    from PIL import Image
    lod = int(arg[arg.index('--lod') + 1]) if '--lod' in arg else 0; want = [a for a in arg if not a.startswith('-') and not a.isdigit()]; out = HERE / 'cache/look'; out.mkdir(parents=True, exist_ok=True); tiles = []
    for name, (p, *_) in pieces(lod).items():
        if want and not any(q in name for q in want): continue
        im = Image.fromarray((draw(p, 900 if want else 420, back='--clean' not in arg)[0] * 255).astype('uint8')); tiles.append(im)
    w = 900 if want else 420; cols = min(len(tiles), 2 if want else 5); rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]; H = [min(max(t.height for t in r), 1000) for r in rows]; sheet = Image.new('RGB', (cols * w, sum(H)), (90, 90, 90))
    for i, r in enumerate(rows): [sheet.paste(t.crop((0, 0, w, min(t.height, 1000))), (j * w, sum(H[:i]))) for j, t in enumerate(r)]
    f = out / f'{"-".join(want) or "all"}_{lod}.png'; sheet.save(f); print(f, sheet.size)
