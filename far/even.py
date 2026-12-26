# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""No step and no slope over MOST along any road for cars: the whole network of a piece at once, moved as little as possible.
Bridges, neighbouring streets and seams overwrite cells of a road after it was laid; here it is looked at once more from end to end."""

import numpy as np, shapely
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, eye, hstack, vstack
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

MOST = 0.22
key = lambda p: (round(float(p[0]), 2), round(float(p[1]), 2))


def fill(z, a, b, d, weight):
    """a short stretch of road that is reached over a step from at least two sides is a pit or a lump: a line between the good ends instead"""
    n, steep = len(z), np.abs(z[a] - z[b]) > 0.35 * d + 0.05
    net = lambda e: coo_matrix((np.ones(e.sum()), (a[e], b[e])), (n, n))
    lab = connected_components(net(~steep), directed=False)[1]
    short = (np.bincount(lab)[lab] < 45) & (weight < 1000)
    lab = connected_components(net(short[a] & short[b]), directed=False)[1]
    rim = np.r_[np.column_stack([a, b])[short[a] & ~short[b]], np.column_stack([b, a])[short[b] & ~short[a]]]
    ends = np.bincount(lab[rim[:, 0]], minlength=n) if len(rim) else np.zeros(n)
    short &= ends[lab] > 1
    if not short.any():
        return z, short
    e, k = (short[a] | short[b]) & (d > 1e-3), np.flatnonzero(short)
    D = coo_matrix((np.r_[np.ones(e.sum()), -np.ones(e.sum())] / np.sqrt(np.r_[d[e], d[e]]), (np.r_[: e.sum(), : e.sum()], np.r_[a[e], b[e]])), (e.sum(), n)).tocsc()
    z = z.copy()
    z[k] = spsolve((D[:, k].T @ D[:, k]).tocsc(), -(D[:, k].T @ (D @ np.where(short, 0, z))))
    return z, short


def level(z, a, b, d, weight):
    """z at the nodes, edges a-b of length d -> z with no edge steeper than MOST, the weighted sum of all changes as small as can be"""
    z, short = fill(z.astype(float), a, b, d, weight)
    weight = np.where(short, weight * 0.3, weight)
    bad = np.abs(z[a] - z[b]) > MOST * d + 0.05
    if not bad.any():
        return z
    n = len(z)
    net = coo_matrix((np.maximum(d, 1e-3), (a, b)), (n, n)).tocsr()
    near = np.isfinite(dijkstra(net, directed=False, indices=np.unique(np.r_[a[bad], b[bad]]), min_only=True, limit=60))
    e = near[a] | near[b]
    use = np.unique(np.r_[a[e], b[e]])
    to = np.full(n, -1)
    to[use] = np.arange(len(use))
    w = np.where(near[use], weight[use], 1000)  # the first node outside stays
    m, k = len(use), int(e.sum())
    D = coo_matrix((np.r_[np.ones(k), -np.ones(k)], (np.r_[:k, :k], np.r_[to[a[e]], to[b[e]]])), (k, m)).tocsr()
    I, O = eye(m), coo_matrix((k, m))
    r = linprog(np.r_[np.zeros(m), w], vstack([hstack([I, -I]), hstack([-I, -I]), hstack([D, O]), hstack([-D, O])]).tocsr(), np.r_[z[use], -z[use], MOST * d[e], MOST * d[e]], bounds=[(None, None)] * m + [(0, None)] * m, method="highs")
    assert r.status == 0, r.message
    z[use] = r.x[:m]
    return z


def even(ground, X0, Y0, sample, roads, others, pins, leave, say):
    """roads: (line, half width, weight); others: lines whose cells stay (rails); pins: key(point) -> height; leave: decks of bridges, whose ground may sink but not rise"""
    P, H, W, at, A, B, own = [], [], [], {}, [], [], []
    for g, h, w in roads:
        last = None
        for p in shapely.get_coordinates(shapely.segmentize(g, 1)):
            i = at.setdefault(key(p), len(P))
            if i == len(P):
                P.append(p), H.append(h), W.append(w)
            H[i], W[i] = max(H[i], h), max(W[i], w)
            if last is not None and last != i:
                A.append(last), B.append(i)
            last = i
    P, H, W, A, B = np.array(P), np.array(H, float), np.array(W, float), np.array(A), np.array(B)
    old = sample(ground, *P.T).astype(float)
    z = old.copy()
    for k, h in pins.items():
        if k in at:
            z[at[k]], W[at[k]] = h, 1000
    d = np.hypot(*(P[A] - P[B]).T)
    new = level(z, A, B, d, W)
    step = lambda q: int((np.abs(q[A] - q[B]) > 0.5 * d + 0.05).sum())
    was = step(z)
    move = new - old
    hot = np.abs(move) > 0.03
    if not hot.any():
        return ground
    q = np.concatenate([shapely.get_coordinates(shapely.segmentize(g, 1)) for g in others]) if others else np.zeros((0, 2))
    tree = cKDTree(np.concatenate([P, q]))
    half, height, shift, free = np.r_[H, np.full(len(q), 1.8)], np.r_[new, np.zeros(len(q))], np.r_[move, np.zeros(len(q))], np.r_[np.ones(len(P), bool), np.zeros(len(q), bool)]
    r = np.arange(-int(H.max()) - 6, int(H.max()) + 7)
    cells = np.unique((np.round(P[hot] - (X0, Y0)).astype(int)[:, None] + np.stack(np.meshgrid(r, r), -1).reshape(-1, 2)).reshape(-1, 2), axis=0)
    cells = cells[(cells >= 0).all(1) & (cells[:, 0] < ground.shape[1]) & (cells[:, 1] < ground.shape[0])]
    xy = cells + (X0, Y0)
    under = np.isin(np.arange(len(xy)), shapely.STRtree(leave).query(shapely.points(xy), "within")[0]) if leave else np.zeros(len(xy), bool)
    off, n = tree.query(xy, k=min(24, tree.n))
    best = np.argmin(np.where(off < half[n], off / half[n] - 1, off - half[n]), 1)  # the road one stands on, or stands nearest to; the middle of a lane belongs to it, however wide the avenue beside it
    row = np.arange(len(n))
    i = n[row, best]
    out = off[row, best] - half[i]
    like = np.where(free[n] & (np.abs(height[n] - height[i][:, None]) < 0.7), 1 / np.maximum(off, 0.05) ** 2, 0)
    like[row, best] = np.maximum(like[row, best], 1e-6)
    h = (like * height[n]).sum(1) / like.sum(1)
    s = (like * shift[n]).sum(1) / like.sum(1)
    ok = free[i] & (np.abs(s) > 0.02) & (out < 5.6)
    c, r = cells[ok].T
    was_ = ground[r, c]
    ground[r, c] = np.where(out[ok] < 0.6, h[ok], was_ + s[ok] * np.clip(1 - (out[ok] - 0.6) / 5, 0, 1))
    ground[r, c] = np.where(under[ok], np.minimum(ground[r, c], was_), ground[r, c])  # below a bridge a road may sink, never rise
    say(f"roads made even: {hot.sum()} m moved, by up to {np.abs(move).max():.1f} m; steps {was} -> {step(new)} planned, {step(sample(ground, *P.T).astype(float))} in the ground")
    now = sample(ground, *P.T).astype(float)
    left = np.flatnonzero(np.abs(now[A] - now[B]) > 0.5 * d + 0.05)
    if len(left):  # where the plan did not reach the ground, and why
        c, f = np.round(P[A[left]] - (X0, Y0)).astype(int).T, tree.query(P[A[left]], k=min(24, tree.n))
        kept = np.isin(np.arange(len(left)), shapely.STRtree(leave).query(shapely.points(P[A[left]]), "within")[0]) if leave else np.zeros(len(left), bool)
        rail = ~free[f[1][np.arange(len(left)), np.argmin(f[0] - half[f[1]], 1)]]
        say("steps left:", f"{kept.sum()} under a bridge's deck, {(rail & ~kept).sum()} on a rail or tunnel road, {(~rail & ~kept).sum()} else;", [(*P[A[i]].round().astype(int).tolist(), "deck" if k else "rail" if r else "road", round(float(now[A[i]] - new[A[i]]), 1)) for i, k, r in list(zip(left, kept, rail))[::4]][:24])
    return ground


if __name__ == "__main__":  # a pit in a road is filled, its plateau stays; a fork follows; a pin holds
    x = np.arange(400)
    run = lambda z, w=np.ones(400): level(z, x[:-1], x[1:], np.ones(399), w)
    assert np.abs(run(np.where((x > 140) & (x < 152), 70.0, 76.0)) - 76).max() < 1e-6
    n = run(np.where(x < 150, 0.0, 5.0), np.where(x == 149, 1000, 1))
    assert abs(n[149]) < 1e-6 and np.abs(np.diff(n)).max() < MOST + 1e-6 and n[0] == 0 and n[399] == 5
    z = np.where(x < 140, 76.0, np.where(x < 240, 76 - (x - 140) * 0.05, np.where(x < 241, 71.0, 75.0)))  # goes down gently and meets a step: no pit
    assert abs(run(z)[180] - 74) < 1e-6
    print("ok")
