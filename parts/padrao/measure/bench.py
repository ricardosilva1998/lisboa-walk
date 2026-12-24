# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Workbench for one figure: its text lives in cache/work/<name>/new.py until it is good, neighbours and the project file stay untouched.
R = uv run -q --python 3.13 --with scipy --with fast-simplification --with pillow python parts/padrao/measure/bench.py
R start <name>                                  copies the function out of its fig_*.py (new.py; lines like MARKS['x'] = .. or helpers of its own may stand above it)
R try <name> <out.png> <voxel .03 | look> <names with commas> <views of look_figs.py ...> [--px ..] [--box ..] [--beside ph]     out.png lands in cache/work/<name>/
R put <name>                                    puts new.py into the project file and the last try (voxel .029 or finer, text unchanged since) into the project's cache: no second build, no queue
R check <name> [real]                           triangles, holes seen, loose pieces, feet; of the last try, or `real` = of the project's cache
At most two tries run at a time, over all helpers (memory)."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import fcntl, importlib.util, os, pathlib, re, shutil, time
sys.dont_write_bytecode = True; PART = pathlib.Path(__file__).resolve().parent.parent; WORK = PART / 'cache/work'; FILES = ('fig_west_front', 'fig_west_back', 'fig_east_front', 'fig_east_back'); sys.path[:0] = [str(PART), str(PART / 'measure')]

def block(t, name):
    """Start and end of what belongs to one figure: lines NAME['name'] = and comments '# <name>:' right above, the function, the lines name.x = below."""
    m = re.search(rf'^def {name}\(G\):.*\n(?:(?:[ \t].*)?\n)*(?:{name}\.\w+ = .*\n?)*', t, re.M); a = t.find(f'# begin {name}\n'); return (a if a >= 0 else m.start(), m.end()) if m else None
def home(name): return next(p for f in FILES if block((p := PART / f'{f}.py').read_text(), name))
def splice(t, name):
    a, b = block(t, name); new = (WORK / name / 'new.py').read_text().strip('\n'); new = new if new.startswith(f'# begin {name}\n') else f'# begin {name}\n' + new; assert block(new + '\n', name)[1] == len(new) + 1, 'new.py must end with the function and its lines name.x ='; return t[:a] + new + '\n\n' + t[b:].lstrip('\n')
def lock(f): h = open(f, 'w'); fcntl.flock(h, fcntl.LOCK_EX); return h
def turn():      # two tries at a time, about 1 GB each
    while True:
        for i in (0, 1):
            h = open(WORK / f'.try{i}.lock', 'w')
            try: fcntl.flock(h, fcntl.LOCK_EX | fcntl.LOCK_NB); return h
            except BlockingIOError: h.close()
        time.sleep(.3)

def start(name):
    d = WORK / name; d.mkdir(parents=True, exist_ok=True); assert not (d / 'new.py').exists(), 'new.py is there already'; t = home(name).read_text(); a, b = block(t, name); (d / 'new.py').write_text(t[a:b]); print(d / 'new.py', 'from', home(name).name)
def bench(name, out, h, *rest):
    d = WORK / name; (d / 'cache').mkdir(exist_ok=True); held = turn(); p = home(name); (d / p.name).write_text(splice(p.read_text(), name))
    for q in (PART / 'cache').glob('*.npz'):      # the others as they are now, this one its own file
        if q.name.startswith(('fig_', 'drape_')) and q.stem != f'fig_{name}':
            l = d / 'cache' / q.name
            if not l.is_symlink(): l.unlink(missing_ok=True); l.symlink_to(q)
    if not (d / 'measure').exists(): (d / 'measure').symlink_to(PART / 'measure')
    import sculpt, look_figs; s = importlib.util.spec_from_file_location(p.stem, d / p.name); m = importlib.util.module_from_spec(s); sys.modules[p.stem] = m; s.loader.exec_module(m); sculpt.HERE = look_figs.HERE = d; t0 = time.time()
    if h != 'look': own = d / f'cache/fig_{name}.npz'; own.unlink(missing_ok=True); (d / 'voxel').write_text(h); G = sculpt.Fig(name, float(h)); f = getattr(m, name); f(G); print(G.finish(getattr(f, 'tris', 14000)), f'{time.time() - t0:.0f} s, {guard.taken():.2f} GB', G.report(), flush=True)
    rest = [str(WORK / 'ph') if a == 'ph' else a for a in rest]; sys.argv = ['x', str(d / out), *rest]; look_figs.main()
def put(name):
    d = WORK / name; made = d / f'cache/fig_{name}.npz'; assert made.exists() and made.stat().st_mtime > (d / 'new.py').stat().st_mtime and float((d / 'voxel').read_text()) <= .029, 'first a try of this very text with voxel .029 or finer'
    held = lock(WORK / '.put.lock'); p = home(name); old = p.read_text(); t = splice(old, name); compile(t, p, 'exec'); defs = lambda s: re.findall(r'^def (\w+)', s, re.M); gone = set(defs(old)) - set(defs(t)); assert not gone, gone; q = p.with_suffix('.tmp'); q.write_text(t); os.replace(q, p); c = PART / f'cache/fig_{name}.npz'; shutil.copy(made, c.with_suffix('.tmp')); os.replace(c.with_suffix('.tmp'), c); print('in', p.name, 'and', c.name)
def check(name, real=None):
    import numpy as np; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree; from shape import deck; from model import edge
    d = np.load((PART if real else WORK / name) / f'cache/fig_{name}.npz'); v, f = d['v'].astype(float), d['f'].astype(int); nf = len(f); print(nf, 'triangles; box', v.min(0).round(2), v.max(0).round(2)); r = np.random.default_rng(0)
    _, w = np.unique(v.round(4), axis=0, return_inverse=True); g = w.ravel()[f]; e = np.vstack([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]); n = w.max() + 1; lf = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(n, n)))[1][g[:, 0]]; T = v[f]
    P = np.einsum('nkc,ncx->nkx', r.dirichlet((1, 1, 1), (nf, 12)), T).reshape(-1, 3); L = np.repeat(lf, 12)
    for k in np.unique(lf):
        o = P[L != k]; q = cKDTree(o).query(P[L == k])[0].min() if len(o) else 0
        if q > .03: print('  LOOSE piece', (lf == k).sum(), 'triangles at', P[L == k].mean(0).round(2), f'gap {q:.2f} m')
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(N, axis=1) / 2; N /= 2 * ar[:, None] + 1e-12; I = np.repeat(np.arange(nf), np.maximum((ar * 20000).astype(int), 6)); Q = np.einsum('nc,ncx->nx', r.dirichlet((1, 1, 1), len(I)), T[I]); H = .02; s = np.sign(np.median(v[:, 0])) or 1.
    for nm, D in (('from its side', (-s, 0, .25)), ('from the south', (-s * .6, .8, .25)), ('from the north', (-s * .6, -.8, .25)), ('from above', (-s * .3, 0, -1))):      # D = the way the eye looks
        D = -np.array(D, float); D /= np.linalg.norm(D); x = np.cross(D, (0, 0, 1)); x /= np.linalg.norm(x); y = np.cross(x, D); i, j = np.floor((Q @ x) / H).astype(int), np.floor((Q @ y) / H).astype(int); key = (i - i.min()) * 100000 + (j - j.min()); o = np.lexsort((-(Q @ D), key)); h = o[np.unique(key[o], return_index=True)[1]]; bad = N[I[h]] @ D < -.15; u, c = np.unique((Q[h][bad] / .4).round(), axis=0, return_counts=True) if bad.any() else (np.zeros((0, 3)), []); print(f'  {nm}: inside of the skin seen in {100 * bad.mean():.2f} %', [((u[k] * .4).round(1).tolist(), int(c[k])) for k in np.argsort(c)[::-1][:3]])
    y = np.minimum(v[:, 1], 0); z = v[:, 2] - deck(y); low = z < .4; print(f'  lowest against the ramp {z.min():.2f} m at', v[z.argmin()].round(2), f'; furthest over the edge at foot height {(np.abs(v[low, 0]) - edge(y[low])).max():.2f} m' if low.any() else '')
if __name__ == '__main__': {'start': start, 'try': bench, 'put': put, 'check': check}[sys.argv[1]](*sys.argv[2:])
