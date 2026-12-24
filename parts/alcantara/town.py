# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground against the simple city along our outlines, where no other place borders: metres and highest step.    ./run.sh town.py [--write]
--write: data/border_<piece>_city.json for land.py, our ground goes over into those heights. Again when far/tiles changes, then build. Left out: bridges and slopes (over 0.9 m off the laser)."""
import json, os, sys, numpy as np, shapely
import struct, land
from shapely.geometry import Point, Polygon
CT={5126:'<f4',5123:'<u2',5125:'<u4',5120:'i1',5121:'u1'}
def meshes(f):
    b=open(f,'rb').read(); n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(B,CT[a['componentType']],a['count']*k,v['byteOffset']+a.get('byteOffset',0)).reshape(-1,k)
    for nd in j['nodes']:
        p=j['meshes'][nd['mesh']]['primitives'][0]; V=acc(p['attributes']['POSITION']).astype(float); T=V[acc(p['indices']).ravel()].reshape(-1,3,3); yield nd['name'],np.stack([T[...,0],-T[...,2],T[...,1]],-1)
def tops(F, q):          # highest triangle of F over every point, nan where there is none
    k = shapely.STRtree(shapely.polygons(F[..., :2])); a, i = k.query(shapely.points(q), 'intersects'); T = F[i]; u, v, w = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], q[a] - T[:, 0, :2]; d = u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0]; ok = np.abs(d) > 1e-9; d = np.where(ok, d, 1.)
    z = T[:, 0, 2] + (w[:, 0]*v[:, 1] - w[:, 1]*v[:, 0])/d*u[:, 2] + (u[:, 0]*w[:, 1] - u[:, 1]*w[:, 0])/d*v[:, 2]; r = np.full(len(q), -np.inf); np.maximum.at(r, a[ok], z[ok]); return np.where(np.isfinite(r), r, np.nan)
    lo,hi=F[...,:2].min(1),F[...,:2].max(1); T=F[(lo[:,0]<=q[0])&(hi[:,0]>=q[0])&(lo[:,1]<=q[1])&(hi[:,1]>=q[1])]; a,u,v=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0]; d=u[:,0]*v[:,1]-u[:,1]*v[:,0]; k=np.abs(d)>1e-9; a,u,v,d=a[k],u[k],v[k],d[k]; w=q-a[:,:2]; s=(w[:,0]*v[:,1]-w[:,1]*v[:,0])/d; t=(u[:,0]*w[:,1]-u[:,1]*w[:,0])/d; m=(s>=0)&(t>=0)&(s+t<=1); return (a[m,2]+s[m]*u[m,2]+t[m]*v[m,2])
t = land._load('city_tiles', land.P/'cais_do_sodre/tiles.py'); others = {n: land.their(n) for n in ('docas', 'maat', 'belem_river', 'santos', 'arte_antiga', 'congressos') if (land.P/n/'place.json').exists()}; mine = {n: land.outline(n) for n in land.NAMES}
if os.environ.get('CITY'): t.FAR = land.P.parent/os.environ['CITY']; t.INDEX = json.loads((t.FAR/'data/index.json').read_text())          # another city: CITY=far/cache/next/far-2200
for n, O in mine.items():
    rest = shapely.union_all([g.buffer(.6) for k, g in {**others, **mine}.items() if k != n]); F = np.concatenate([T for k, T in meshes(f'../{n}/floor.glb') if k.startswith('floor_') and k != 'floor_hidden']); X = t.read(O.buffer(30).bounds)[0]; e = shapely.geometry.polygon.orient(O).exterior; rows = []
    k = np.arange(.5, e.length, 1.); a, b = (np.array([e.interpolate(v + h).coords[0] for v in k]) for h in (-.05, .05)); u = (b - a)/np.maximum(np.hypot(*(b - a).T), 1e-9)[:, None]; o = np.c_[u[:, 1], -u[:, 0]]*.2; m = (a + b)/2; free = ~shapely.contains_xy(rest, *(m + o).T); m, o = m[free], o[free]
    z, c = tops(F, m - o), tops(X, m + o); g = np.isfinite(z) & np.isfinite(c) & (c > -9); rows = np.c_[z - c, m, c, z][g]
    r = np.array(rows); print(n, len(r), 'm beside the simple city; ours higher in the middle', np.median(r[:, 0]).round(2), '; over 10 cm', (np.abs(r[:, 0]) > .1).sum(), 'm, over 25 cm', (np.abs(r[:, 0]) > .25).sum(), 'm'); k = np.argsort(-np.abs(r[:, 0]))
    if '--write' in sys.argv: w = land.raw(r[:, 1], r[:, 2]); (land.HERE/f'data/border_{n}_city.json').write_text(json.dumps([[round(float(v), 3) for v in q[1:]] for q, a in zip(r, w) if abs(q[3] - a) < .9]))
    seen = []
    for i in k:
        if all(np.hypot(*(r[i, 1:3] - r[j, 1:3])) > 60 for j in seen): seen.append(i)
        if len(seen) == 9: break
    print('   ', [(round(float(r[i, 0]), 2), round(r[i, 1]), round(r[i, 2])) for i in seen])
if '--write' in sys.argv:          # strips beside our line where the city takes a triangle away that reaches over it, and nobody makes ground: land.py adds them to ours
    X = t.read(shapely.union_all(list(mine.values())).buffer(60).bounds)[0]; q = shapely.polygons(X[..., :2]); q = q[shapely.area(q) > 1e-3]; c = shapely.centroid(q); all_ = [land.their(p.parent.name) for p in land.P.glob('*/place.json') if p.parent.name not in mine]; all_ = shapely.union_all([g for g in all_ if g is not None and not g.is_empty and g.is_valid]); out = {}; done = shapely.union_all([*mine.values(), all_, *q[~shapely.contains(shapely.union_all([*mine.values(), all_]), c)]], grid_size=.001)
    for n, O in mine.items(): g = shapely.union_all(q[shapely.contains(O, c)]).difference(done).buffer(-.1, join_style='mitre').buffer(.15, join_style='mitre'); g = [p for p in getattr(g, 'geoms', [g]) if p.area > .5]; out[n] = [[[round(v, 2) for v in p] for p in k.exterior.coords] for k in g]; print(n, 'strips to fill', [(round(k.area, 1), round(k.centroid.x), round(k.centroid.y)) for k in g])
    (land.HERE/'data/strips.json').write_text(json.dumps(out))
