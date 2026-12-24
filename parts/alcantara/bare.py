# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Land of ours that carries neither ground nor building, seen from above: must be nothing. After every build.    ./run.sh bare.py"""
import json, struct, sys, numpy as np, shapely
sys.path.insert(0, '.'); sys.path.insert(0, '..'); import land
CT={5126:'<f4',5123:'<u2',5125:'<u4',5120:'i1',5121:'u1'}
def meshes(f):
    b=open(f,'rb').read(); n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(B,CT[a['componentType']],a['count']*k,v['byteOffset']+a.get('byteOffset',0)).reshape(-1,k)
    for nd in j['nodes']:
        p=j['meshes'][nd['mesh']]['primitives'][0]; V=acc(p['attributes']['POSITION']).astype(float); T=V[acc(p['indices']).ravel()].reshape(-1,3,3); yield nd['name'],np.stack([T[...,0],-T[...,2],T[...,1]],-1)
bad = 0
for n in land.NAMES:
    P = [shapely.polygons(T[..., :2]) for f in ('floor', 'part') for k, T in meshes(f'../{n}/{f}.glb') if k != 'floor_hidden']; U = shapely.union_all([shapely.union_all(p[shapely.area(p) > 1e-3], grid_size=.001) for p in P])
    g = land.place(n)['land'].difference(U).buffer(-.1).buffer(.1); h = [(round(k.area, 1), round(k.representative_point().x), round(k.representative_point().y)) for k in getattr(g, 'geoms', [g]) if k.area > .3]; bad += len(h); print('BAD ' if h else 'ok  ', n, h)
sys.exit(bool(bad))
