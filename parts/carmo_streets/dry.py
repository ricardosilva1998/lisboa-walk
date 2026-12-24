# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Preview of arcade.py without Blender, 3 s: uv run -q --with numpy --with shapely --with pillow python parts/carmo_streets/dry.py [w3] [--back] -> cache/d1..d4.png. --back paints faces that look away in magenta"""
import pathlib; H = pathlib.Path(__file__).resolve().parent
import sys,types,math
import numpy as np, shapely
from shapely.geometry import Polygon
from PIL import Image,ImageDraw
def tess(loops):
    L=[[(v[0],v[1]) for v in l] for l in loops];idx={}
    pts=[q for l in L for q in l]
    for i,q in enumerate(pts): idx.setdefault((round(q[0],7),round(q[1],7)),i)
    P=Polygon(L[0],L[1:])
    if not P.is_valid: print('INVALID outline',len(L),shapely.is_valid_reason(P), [tuple(np.round(q,2)) for q in L[0][:3]]); P=P.buffer(0)
    out=[]
    for g in getattr(P,'geoms',[P]):
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            try: out.append([idx[(round(x,7),round(y,7))] for x,y in list(t.exterior.coords)[:3]])
            except KeyError: pass
    return out
m=types.ModuleType('mathutils');m.Vector=lambda q:q;g=types.ModuleType('mathutils.geometry');g.tessellate_polygon=tess;m.geometry=g;sys.modules.update({'mathutils':m,'mathutils.geometry':g,'bpy':types.ModuleType('bpy')})
src=open('parts/carmo_streets/arcade.py').read()
a=src.index("def text(");b=src.index("BRAND = {}");src=src[:a]+"def text(*a,**k): BRAND.setdefault(a[4],Kit())\n"+src[b:]
src=src.replace("parent; sys.path","parent; sys.path").split("if __name__")[0]
G={'__file__':'parts/carmo_streets/arcade.py','__name__':'x'}
sys.path.insert(0,str(H))
exec(compile(src,'arcade.py','exec'),G)
K,R=G['K'],G['R']; W3='w3' in sys.argv
if W3:      # the other houses' shapes come on top of the sample's
    a=types.ModuleType('arcade'); a.__dict__.update({k:v for k,v in G.items() if k!='__name__'}); a.text.__globals__['BRAND']={}; sys.modules['arcade']=a; w={'__name__':'x','__file__':str(H/'w3.py')}; exec(compile((H/'w3.py').read_text(),'w3.py','exec'),w); K,R=w['K'],w['R']; K0={m:list(L) for m,L in K.data.items()}
if not W3:
    for name,(kit,at) in G['COPIES'].items(): print(name,sum(len(t) for L in kit.data.values() for t,_ in L),'stored once,',len(at),'places'); [K.put(kit,(lambda q:lambda p:np.atleast_2d(p)*(q[3],1,1)+q[:3])(q)) for q in at]
n=lambda k:{m:sum(len(t) for t,_ in L) for m,L in k.data.items() if m!='leaded_uv'}
print('front',sum(n(K).values()),n(K));print('rooms',sum(n(R).values()),n(R))
COL=dict(stone=(225,212,200),stone_up=(225,212,200),plaster_up=(225,205,150),green=(30,70,55),gold=(220,170,70),wine=(110,20,30),iron=(50,50,55),greenlit=(70,100,80),greenglass=(40,130,80),goldshade=(110,75,20),goldpale=(240,210,140),stonejoint=(120,110,100),steel=(190,190,195),white=(240,240,235),darkred=(60,8,12),brass=(200,160,80),black=(15,15,15),mirror=(180,190,200),glass=None,curtain=(130,130,135),milk=(255,230,150))
def draw(box,scale,out,kits=(K,),persp=None):
    x0,x1,z0,z1=box;im=Image.new('RGB',(int((x1-x0)*scale),int((z1-z0)*scale)),(90,110,140));d=ImageDraw.Draw(im);T=[];C=[]
    for k in kits:
        for m,L in k.data.items():
            if m=='leaded_uv' or m=='glass': continue
            for t,c in L: T.append(t);C.append(np.array(COL[m] or (0,0,0))*np.ones((len(t),3))*(c.mean(1) if m=='stone' else 1) if m in COL else 255*np.clip(c.mean(1),0,1)**.45 if m in ('paint','paintw','leather') else np.full((len(t),3),200.))
    T=np.concatenate(T);C=np.concatenate(C);nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12
    k=(T[...,0].max(1)>x0)&(T[...,0].min(1)<x1)&(T[...,2].max(1)>z0)&(T[...,2].min(1)<z1);T,C,nn=T[k],C[k],nn[k]
    sh=np.clip(.35+.65*(nn@np.array((-.45,-.75,.5))),.08,1);back=nn[:,1]>.02
    for i in np.argsort(-T[...,1].mean(1)):
        c=(255,0,255) if back[i] and '--back' in sys.argv else tuple(int(v) for v in C[i]*sh[i])
        d.polygon([((x-x0)*scale,(z1-z)*scale) for x,_,z in T[i]],fill=c)
    im.save(out)
o=str(H / 'cache') + '/'
if W3:
    for k,(kit,at) in w['MINE'].items(): print(k,sum(n(kit).values())); [K.put(kit,(lambda q:lambda p:np.atleast_2d(p)*(q[3],1,1)+q[:3])(q)) for q in at]
    for name,x0,x1 in (('shoes',3.3,9),('shirts',9,15.6),('shutter',-10.4,-5.5),('door',-15.4,-10.4),('clothes',-20.4,-15.4),('souvenirs',-25.3,-20.4),('pastry',-30.4,-25.3),('W2',15.6,27.4)): print(name,sum(int(((t[...,0].mean(1)>x0)&(t[...,0].mean(1)<=x1)&(t[...,2].mean(1)<6.3)).sum()) for q in (K0,R.data) for m,L in q.items() if m!='leaded_uv' for t,_ in L))
    draw((3.3,15.7,-1.4,6.4),140,o+'d1.png'); draw((-30.5,-5.3,-.1,6.4),75,o+'d2.png'); draw((-30.5,27.5,-2.4,14.6),33,o+'d3.png'); draw((15.4,27.4,-2.4,1.6),140,o+'d6.png',(R,K)); draw((3.3,15.7,-1.4,6.4),140,o+'d4.png',(R,)); draw((-30.5,-5.3,-.1,6.4),75,o+'d5.png',(R,)); sys.exit()
draw((-5.5,3.5,-.6,6.4),190,o+'d1.png');draw((2.2,3.8,2.7,5.3),420,o+'d2.png');draw((-5.5,3.5,-.6,14.3),70,o+'d3.png');draw((-5.5,3.5,-.6,5.4),190,o+'d4.png',(R,))
