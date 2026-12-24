# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# uv run -q --with numpy --with shapely python parts/conceicao/reach.py [folder of the simple city]
# The simple city's ground triangles that reach into our outlines but are drawn, because their middle lies outside
import gzip,json,struct,numpy as np,shapely
from shapely.geometry import Polygon
Q='conceicao_west conceicao_east juliao_middle rua_comercio_west rua_comercio_east nicolau_west nicolau_east'.split()
O=shapely.union_all([Polygon(json.load(open(f'parts/{q}/place.json'))['outline']).buffer(.02) for q in Q]).buffer(-.02); shapely.prepare(O)
import sys
for base in sys.argv[1:] or ['far']:
    tot=0; worst=[]
    for t in json.load(open(base+'/data/index.json'))['tiles']:
        i,tx,ty=t[:3]
        if not(-400<tx<200 and -800<ty<-250): continue
        raw=gzip.decompress(open(f'{base}/tiles/{i}.tile','rb').read()); L=struct.unpack('<I',raw[:4])[0]; h=json.loads(raw[4:4+L]); o=4+L; n,m=h['n'],h['m']
        p=np.frombuffer(raw,np.uint16,4*n,o).reshape(n,4); w=np.uint16 if n<=65535 else np.uint32; idx=np.frombuffer(raw,w,m,len(raw)-m*w().itemsize)
        T=(p[:,:2]/100-128+np.array([tx,ty]))[idx].reshape(-1,3,2); c=T.mean(1); near=(np.abs(c[:,0]-30)<220)&(np.abs(c[:,1]+505)<150); T,c=T[near],c[near]; T=T[~shapely.contains_xy(O,c)]
        e=np.array([max(shapely.LineString(q).intersection(O.buffer(-.3)).length for q in ((a,b),(b,d),(d,a))) if O.intersects(shapely.MultiPoint([a,b,d]).envelope) else 0 for a,b,d in T.tolist()]) if len(T) else np.array([])
        tot+=(e>.3).sum(); worst+=[(round(float(v),1),q) for v,q in zip(e,T.round(1).tolist()) if v>.3]
    print(base,'triangles that reach in more than 30 cm:',tot); [print('  ',*w) for w in sorted(worst,key=lambda w:-w[0])[:8]]
