# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of a finished coat of arms without Blender: light mesh with its sheets, lit as three.js does it. python3.13 parts/statues/crest_show.py museum -> cache/crest_look/s_museum.png"""
import sys, pathlib; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H))
import arch_out as O, numpy as np, OpenImageIO as oi
R0=str(H)+'/'; S=str(H/'cache/crest_look')+'/'
un=lambda a: a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
def show(name,yaw,down,dist,px=760):
    d=np.load(R0+f'cache/crest_{name}.npz'); v,f,uv=d['v'].astype(float),d['f'],d['uv']; n=O.normals(v,f); sheet=lambda s: np.asarray(oi.ImageInput.open(R0+f'tex/crest_{name}{s}.webp').read_image('float'))[...,:3]; C,N_=sheet(''),sheet('_n'); R=len(C)
    eye=dist*np.array([np.cos(yaw)*np.cos(down),np.sin(yaw)*np.cos(down),-np.sin(down)]); fw=un(-eye); rt=un(np.cross(fw,(0,0,1))); up=np.cross(rt,fw); q=v-eye; z=q@fw; size=max(np.ptp(v[:,1]),np.ptp(v[:,2]))*1.1; k=px/size*dist
    p=np.stack([px/2+k*(q@rt)/z,px/2-k*(q@up)/z,z],1); _,who,ab=O._splat(p[f].astype('f4'),px,px,8); g=np.flatnonzero(who>=0); t=who[g]; W=np.stack([1-ab[g].sum(1),ab[g,0],ab[g,1]],1)[...,None]; nn=un((n[f[t]]*W).sum(1)); u=(uv[t]*W).sum(1)
    i,j=np.clip(((1-u[:,1])*R).astype(int),0,R-1),np.clip((u[:,0]*R).astype(int),0,R-1); ts=N_[i,j]*2-1; T,B=(e-nn*(nn@e)[:,None] for e in (np.array([0,1.,0]),np.array([0,0,1.]))); m=1/np.maximum(np.linalg.norm(T,axis=1),np.linalg.norm(B,axis=1))[:,None]; N=un(T*m*ts[:,:1]+B*m*ts[:,1:2]+nn*ts[:,2:])
    sun=un(np.array([.62,-.45,.64])); L=np.clip(N@sun,0,1)[:,None]*.95*np.array([1,.96,.88])+(.26+.12*N[:,2:])*np.array([.95,1,1.08]); im=np.full((px*px,3),.35); im[g]=C[i,j]**2.2*L; return np.clip(im,0,1).reshape(px,px,3)**(1/2.2)
for k in sys.argv[1:]:
    a=np.hstack([show(k,0,.38,14),show(k,-.75,.3,10)]); b=np.ascontiguousarray((a*255).astype('u1')); w=oi.ImageOutput.create(S+f's_{k}.png'); w.open(S+f's_{k}.png',oi.ImageSpec(b.shape[1],b.shape[0],3,'uint8')); w.write_image(b); w.close()
