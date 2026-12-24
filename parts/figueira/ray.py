# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which surfaces lie behind a pixel of a picture, nearest first (object, material, metres, place): uv run -q --with numpy python parts/figueira/ray.py <x.glb> <eye x,y,z> <look x,y,z> <mm> <WxH> <px,py> ..."""
import json,struct,numpy as np,sys
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5126:'f4',5125:'u4',5123:'u2',5122:'i2',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
T=[];N=[]
for nd in J['nodes']:
    if 'mesh' not in nd: continue
    tr=np.array(nd.get('translation',[0,0,0])); 
    for p in J['meshes'][nd['mesh']]['primitives']:
        P=acc(p['attributes']['POSITION']).astype(float)+tr; P=np.c_[P[:,0],-P[:,2],P[:,1]]; I=acc(p['indices']).reshape(-1,3).astype(int); T.append(P[I]); N+=[(nd['name'],J['materials'][p['material']]['name'])]*len(I)
T=np.concatenate(T); e,f=[np.array([float(v) for v in a.split(',')]) for a in sys.argv[2:4]]; f=f-e; mm=float(sys.argv[4]); W,H=map(int,sys.argv[5].split('x')); f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
for px,py in [map(float,a.split(',')) for a in sys.argv[6:]]:
    d=f+r*((px-W/2)/W*36/mm)-u*((py-H/2)/W*36/mm); a,b_,c=T[:,0],T[:,1],T[:,2]; e1,e2=b_-a,c-a; h=np.cross(d,e2); D=(e1*h).sum(1); D[abs(D)<1e-12]=1e-12; s=e-a; U=(s*h).sum(1)/D; q=np.cross(s,e1); V=(q*d).sum(1)/D; t=(e2*q).sum(1)/D
    ok=np.where((U>=0)&(V>=0)&(U+V<=1)&(t>0))[0]; ok=ok[np.argsort(t[ok])][:4]; print(px,[(N[i],round(t[i],3),np.round(e+d*t[i],2).tolist()) for i in ok])
