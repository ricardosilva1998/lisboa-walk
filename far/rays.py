# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain pictures of the simple city's ground and walls without a browser: uv run -q --with numpy --with embreex --with pillow python far/rays.py <far folder> <cams.json> <out folder> [names]"""
import sys,json,gzip,struct,pathlib; import numpy as np
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh; from PIL import Image
F,C,O=pathlib.Path(sys.argv[1]),json.load(open(sys.argv[2])),pathlib.Path(sys.argv[3]); O.mkdir(exist_ok=True,parents=True); D=json.load(open(F/'data/index.json')); KN=D['kinds']
COL=dict(asphalt=(95,95,98),sett=(120,112,105),tram=(110,105,105),rail=(120,110,100),ballast=(130,120,110),tram_up=(110,105,105),steps=(190,185,170),lane=(150,110,90),square=(205,200,190),pavement=(215,212,203),path=(210,190,150),green=(110,150,80),block=(185,165,135),quay=(180,175,165),pool=(80,130,160),stone=(165,160,150))
W,H=900,560
for n,(e,l,f) in C.items():
    if sys.argv[4:] and n not in sys.argv[4:]: continue
    e,l=np.array(e,float),np.array(l,float); T,K=[],[]
    for t in D['tiles']:
        if abs(t[1]+128-e[0])>330 or abs(t[2]+128-e[1])>330: continue
        b=gzip.decompress((F/f'tiles/{t[0]}.tile').read_bytes()); h=struct.unpack_from('<I',b)[0]; j=json.loads(b[4:4+h]); N,m,o=j['n'],j['m'],4+h
        p=np.frombuffer(b,'<u2',4*N,o).reshape(-1,4)[:,:3]*(.01,.01,.004)+(t[1]-128,t[2]-128,-20); k=np.frombuffer(b,np.uint8,N,o+10*N); q=np.frombuffer(b,'<u4' if N>65535 else '<u2',m,o+12*N).reshape(-1,3); T.append(p[q]); K.append(k[q[:,0]])
    T,K=np.concatenate(T),np.concatenate(K); s=rs.EmbreeScene(); TriangleMesh(s,(T-e).astype(np.float32))
    d=l-e; d/=np.linalg.norm(d); r=np.cross(d,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,d); a=np.tan(np.radians(f/2)); y,x=np.mgrid[0:H,0:W]
    R=(d+((x-W/2)/(H/2)*a)[...,None]*r-((y-H/2)/(H/2)*a)[...,None]*u).reshape(-1,3); R/=np.linalg.norm(R,axis=1)[:,None]
    hit=s.run(np.zeros_like(R,np.float32),R.astype(np.float32),output=1); p=hit['primID'].astype(int); g=p>=0; nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]
    im=np.full((H*W,3),(190,210,235),float); c=np.array([COL[k] for k in KN],float)[K[p[g]]]; sh=.45+.55*np.abs(nn[p[g]]@np.array([.45,-.35,.82])); fog=np.clip(hit['tfar'][g]/500,0,.6)[:,None]; im[g]=c*sh[:,None]*(1-fog)+fog*np.array([190,210,235])
    Image.fromarray(im.reshape(H,W,3).clip(0,255).astype(np.uint8)).save(O/f'{n}.jpg',quality=88)
