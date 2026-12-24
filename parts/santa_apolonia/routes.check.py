# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Walks the routes of walkview.mjs by calculation, against our own walls, posts and floor (no browser, ten seconds).   uv run -q --with numpy --with scipy --with shapely --with pillow python parts/santa_apolonia/routes.check.py      after floors.py and hall.py. The page has the last word."""
import sys,json,re,math;sys.path.insert(0,'parts/santa_apolonia')
import numpy as np
from floors import height
src=open('parts/santa_apolonia/walkview.mjs').read()
A=np.array((1312.3,-439.2));B=np.array((1338.4,-482.4));E=math.dist(A,B);D=(B-A)/E;U=np.array((D[1],-D[0]));P=lambda o,y:A+U*o+D*y
R={}
for n,a,b,c,d,s,lo,hi in re.findall(r"'([^']+)': r\(\[([-\d.]+), ([-\d.]+)\], \[([-\d.]+), ([-\d.]+)\], ([\d.]+), ([\d.]+)(?:, ([\d.]+))?\)",src): R[n]=(P(float(a),float(b)),P(float(c),float(d)),float(lo),float(hi or 99))
for n,v in re.findall(r"'([^']+)': \[([-\d., ]+)\]",src):
    v=[float(x) for x in v.split(',')]; R[n]=(np.array(v[:2]),np.array(v[2:4]),v[5],99)
S=json.load(open('parts/santa_apolonia/data/solid.json'));K=json.load(open('parts/santa_apolonia/data/blocks.json'));W=np.array(S['walls']+K['walls'],float);Q=S['posts']+json.load(open('parts/santa_apolonia/data/things.json'))['posts'];print(len(W),len(Q),Q[0])
for n,(p,q,lo,hi) in R.items():
    d=(q-p)/np.linalg.norm(q-p);z=height(*p);x=p.copy();g=0;why='';zz=z[0] if z else None
    for i in range(int(14/.05)):
        y=x+d*.05;h=height(*y)
        if h is None: why='no ground';break
        if h[0]-zz>.45: why=f'step up {h[0]-zz:.2f}';break
        if zz-h[0]>.45 : why=f'drop {zz-h[0]:.2f}';break
        a,b=W[:,:2],W[:,2:4];ab=b-a;L=np.linalg.norm(ab,axis=1);nrm=np.c_[-ab[:,1],ab[:,0]]/L[:,None];t=((y-a)*ab).sum(1)/L**2;dist=((y-a)*nrm).sum(1);k=(W[:,4]<h[0]+1.5)&(W[:,5]>h[0]+.3)&(t>=0)&(t<=1)&(dist<.3)&(dist>-.35)&((d*nrm).sum(1)<-.3)
        if k.any(): why='wall '+str(W[k][0].round(1).tolist());break
        o=[c for c in Q if math.hypot(y[0]-c[0],y[1]-c[1])<c[2]+.3 and c[3]<h[0]+1.5 and c[4]>h[0]+.3]
        if o: why='post '+str(o[0]);break
        x=y;zz=h[0];g+=.05
    print('ok   ' if lo<=g<=hi else 'BAD  ',n.ljust(42),round(g,1),f'({lo}-{hi})',why)
