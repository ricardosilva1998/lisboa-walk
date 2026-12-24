# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rough picture of GLB files in seconds, no Blender, no browser: points thrown on every triangle, nearest wins. Flat colours; magenta = back of a face.
uv run -q --with numpy --with pillow python parts/madalena/splat.py cams.json out/ file.glb ... [--only a,b]"""
import sys, json, struct, numpy as np
from PIL import Image
only = sys.argv[sys.argv.index('--only')+1].split(',') if '--only' in sys.argv else None; cams=json.load(open(sys.argv[1])); out=sys.argv[2]; files=[a for a in sys.argv[3:] if a.endswith('.glb')]
CT={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=memoryview(b)[28+n:]; T,C=[],[]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; dt=np.dtype(CT[a['componentType']]); k=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or dt.itemsize*k
        r=np.lib.stride_tricks.as_strided(np.frombuffer(B,dt,offset=o,count=(st*(a['count']-1))//dt.itemsize+k),(a['count'],k),(st,dt.itemsize)).astype('f4')
        return r/{'i1':127,'u1':255,'i2':32767,'u2':65535}.get(CT[a['componentType']],1) if a.get('normalized') else r
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
        M=np.eye(4); x,y,z,w=n.get('rotation',(0,0,0,1)); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); M[:3,:3]=R*np.array(n.get('scale',(1,1,1))); M[:3,3]=n.get('translation',(0,0,0)); return M
    cache={}
    def go(i,P):
        n=J['nodes'][i]; M=P@mat(n)
        if 'mesh' in n:
            if n['mesh'] not in cache:
                L=[]
                for p in J['meshes'][n['mesh']]['primitives']:
                    A=p['attributes']; v=acc(A['POSITION']); ix=acc(p['indices']).astype(int).reshape(-1,3) if 'indices' in p else np.arange(len(v)).reshape(-1,3); m=J['materials'][p['material']] if 'material' in p else {}; bc=np.array(m.get('pbrMetallicRoughness',{}).get('baseColorFactor',(.8,.8,.8,1))[:3]); c=acc(A['COLOR_0'])[:,:3]*bc if 'COLOR_0' in A else np.broadcast_to(bc,v.shape)
                    if 'baseColorTexture' in m.get('pbrMetallicRoughness',{}) and 'madalena' in f: c=c*(.12 if re.search('asphalt|sett',m['name']) else .45)
                    L.append((v[ix],c[ix].mean(1)))
                cache[n['mesh']]=L
            I=n.get('extensions',{}).get('EXT_mesh_gpu_instancing'); Ms=[np.eye(4)]
            if I: a=I['attributes']; t=acc(a['TRANSLATION']); r=acc(a['ROTATION']) if 'ROTATION' in a else np.tile((0,0,0,1),(len(t),1)); s=acc(a['SCALE']) if 'SCALE' in a else np.ones((len(t),3)); Ms=[mat(dict(translation=x,rotation=y,scale=z)) for x,y,z in zip(t,r,s)]
            for K in Ms:
                Q=M@K
                for v,c in cache[n['mesh']]: T.append((v@Q[:3,:3].T+Q[:3,3]).astype('f4')); C.append(c.astype('f4'))
        for k in n.get('children',[]): go(k,M)
    for i in J['scenes'][0]['nodes']: go(i,np.eye(4))
    T=np.concatenate(T); return np.stack([T[...,0],-T[...,2],T[...,1]],-1),np.concatenate(C)
import re
X=[load(f) for f in files]; T=np.concatenate([x[0] for x in X]); C=np.concatenate([x[1] for x in X]); print(len(T),'triangles'); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; W,H=1280,720; sun=np.array([-.35,-.45,.82]); rng=np.random.default_rng(1)
for k,(p,l,mm) in cams.items():
    if only and k not in only: continue
    p=np.array(p,float); f=np.array(l,float)-p; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); F=mm/36*W; V=(T-p)@np.stack([r,u,f],1); z=V[...,2]; ok=(z.max(1)>.3); near=np.maximum(z,.3); S=np.stack([W/2+F*V[...,0]/near,H/2-F*V[...,1]/near],-1); ok&=(S[...,0].max(1)>0)&(S[...,0].min(1)<W)&(S[...,1].max(1)>0)&(S[...,1].min(1)<H); t,n,c,s=V[ok],N[ok],C[ok],S[ok]; back=((T[ok][:,0]-p)*n).sum(1)>0
    e=np.clip(s,(-200,-200),(W+200,H+200)); a=np.abs((e[:,1,0]-e[:,0,0])*(e[:,2,1]-e[:,0,1])-(e[:,2,0]-e[:,0,0])*(e[:,1,1]-e[:,0,1]))/2; cnt=np.ceil(a*3+2).astype(int); Z=np.full(W*H,1e9,'f4'); I=np.full(W*H,-1,int); i0=0; cs=np.cumsum(cnt)
    while i0<len(cnt):
        i1=max(i0+1,np.searchsorted(cs,(cs[i0-1] if i0 else 0)+6_000_000)); q=np.repeat(np.arange(i0,i1),np.minimum(cnt[i0:i1],3_000_000)); g=np.sqrt(rng.random(len(q),'f4')); h=rng.random(len(q),'f4'); w=np.stack([1-g,g*(1-h),g*h],1)
        w=w*np.maximum(1/np.maximum(t[q][...,2],.3),0)**-1; w/=w.sum(1)[:,None]; P=(t[q]*w[...,None]).sum(1); g=P[:,2]>.3; P,q=P[g],q[g]; x=(W/2+F*P[:,0]/P[:,2]).astype(int); y=(H/2-F*P[:,1]/P[:,2]).astype(int); g=(x>=0)&(x<W)&(y>=0)&(y<H); j=(y*W+x)[g]; d=P[g,2]; q=q[g]; o=np.argsort(-d); j,d,q=j[o],d[o],q[o]; first=np.zeros(W*H,'f4')+1e9; first[j]=d; who=np.full(W*H,-1,int); who[j]=q; m=first<Z; Z[m]=first[m]; I[m]=who[m]; i0=i1
    sh=.35+.65*np.maximum(0,n@sun); col=np.clip(c*sh[:,None]*1.3,0,1)**.45; col[back]=(1,0,1); im=np.where(I[:,None]>=0,col[I],(.6,.75,.95)).reshape(H,W,3); Image.fromarray((im*255).astype('u1')).save(f'{out}/{k}.jpg',quality=88); print(k,flush=True)
    if '--pick' in sys.argv:
        for xy in sys.argv[sys.argv.index('--pick')+1].split(';'):
            x,y=map(int,xy.split(',')); q=I[y*W+x]; print(xy, None if q<0 else (T[ok][q].round(2).tolist(), n[q].round(2).tolist(), 'back' if back[q] else 'front', c[q].round(3).tolist()))
