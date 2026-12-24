# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Distance of every hand-picked outline point to the model outline, per photo (cm). Optional: MB.key=value ... to try other sizes."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import json, sys, numpy as np, ov, model
def run(label):
    v, f, e = ov.mesh(); PK = json.load(open('picks.json')); tot = []
    for n in ('237', '219', '234'):
        p = np.array(ov.CAMS[n], float); c = ov.cam(p, ov.size(n)); uv = ov.proj(c, v); pxm = np.exp(p[6]) / p[1] * 1.08; out = []
        for r, l, rt in PK[n]:
            rows = r + np.arange(-12, 13.); L, R = ov.extents(uv, e, rows)
            for u, M in ((l, L), (rt, R)):
                if u is not None: out.append(np.nanmin(np.hypot(M - u, rows - r)) / pxm * 100)
        tot += out
    print(label, 'hand points: median %.1f cm, 90%% %.1f cm, max %.1f cm' % (np.median(tot), np.percentile(tot, 90), max(tot)))
if __name__ == '__main__':
    for a in sys.argv[1:]: k, val = a.split('='); d, kk = k.split('.'); getattr(model, d)[kk] = float(val)
    run(' '.join(sys.argv[1:]) or 'model as it is')
