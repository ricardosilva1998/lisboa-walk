# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which simple houses would the page hide or show against what the places ask for? Compares the middle the page uses (tiles/*.house) with the footprint middle (data/houses.json). Both now come from houses.py.   uv run -q --with numpy python far/middles.py   Nothing listed = good."""
import gzip,json,struct,glob,numpy as np
R=str(__import__('pathlib').Path(__file__).resolve().parent.parent)+'/'; HO=json.load(open(R+'far/data/houses.json'))['houses']
def inside(x,y,Q):
    o=False
    for i in range(len(Q)):
        (a,b_),(c,d)=Q[i][:2],Q[i-1][:2]
        if (b_>y)!=(d>y) and x<(c-a)*(y-b_)/(d-b_)+a: o=not o
    return o
A=[]
for f in glob.glob(R+'parts/*/place.json'):
    d=json.load(open(f)); n=f.split('/')[-2]
    A+=[(n,o) for o in [d['outline'],*(d.get('hide') or [])] if isinstance(o,list)]
for a in json.load(open(R+'far/data/hide.json'))['areas']: A.append(('hide.json '+a.get('name',''),a['outline']))
M={}
for f in glob.glob(R+'far/tiles/*.house'):
    b=gzip.decompress(open(f,'rb').read()); L=struct.unpack_from('<I',b)[0]
    for r in json.loads(b[4:4+L])['runs']: M[r[0]]=tuple(r[1])   # as the page reads it (tiles.js siftHouses)
print(len(M),'houses,',len(A),'shapes; moved over 3 m:',sum(1 for k in M if k in HO and np.hypot(M[k][0]-HO[k][0],M[k][1]-HO[k][1])>3))
for k,(x,y) in M.items():
    if k not in HO: continue
    was={n for n,o in A if inside(*HO[k][:2],o)}; now={n for n,o in A if inside(x,y,o)}
    if was!=now: print(k,HO[k][:2],'page: %.1f %.1f'%(x,y),'shows wrongly in' if was-now else 'vanishes wrongly by',was-now or now-was)
