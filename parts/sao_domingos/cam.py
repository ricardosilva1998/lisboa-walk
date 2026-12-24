# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Camera of photo 19 from the church front and its fence; prints ground positions of what the photo shows. uv run --with numpy --with scipy python parts/sao_domingos/cam.py"""
import numpy as np, sys
import place
GZ=-.13
from scipy.optimize import least_squares
A=np.array([87.5,89.3]);U=np.array([-3.9,-24.6])/np.hypot(3.9,24.6);N=np.array([U[1],-U[0]])
P=lambda y,o,z:np.array([*(A+U*y+N*o),z])
c=lambda x,y:(380+x/2,180+y/2)
C,S=12.4536,7.53
pts=[(C,0,22.4,c(570,568)),(C,0,36.6,c(558,120)),(0,.1,9.2,c(118,950)),(24.9,.1,9.2,c(832,1180)),(24.9,.9,19.1,c(842,845)),(0,.9,19.1,c(190,378))]
win=[(C-S,c(345,885)),(C+S,c(736,1052))]
def proj(q,X):
    x,y,z,yaw,pit,rol,f=q; d=np.array(X)-[x,y,z]
    F=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]);R=np.array([np.sin(yaw),-np.cos(yaw),0]);T=np.cross(R,F)
    R,T=R*np.cos(rol)+T*np.sin(rol),T*np.cos(rol)-R*np.sin(rol)
    w=d@F; return np.array([640+f*(d@R)/w,640-f*(d@T)/w]),(F,R,T)
def res(p): return np.concatenate([proj(p[:7],P(y,o,z))[0]-t for y,o,z,t in pts]+[proj(p[:7],P(y,-.2,p[7]))[0]-t for y,t in win])

foot=[(507.5,983.7),(569,979.5),(622,973),(697,973),(736,969),(782,962),(809,959)]; n=len(foot)
def fl(y): p=A+U*y+N*1.95; return float(place.z('low',*p))
print('floor along the fence',[round(fl(y),2) for y in(0,3,6,9,12,16,20,24)])
def full(p): return np.concatenate([res(p[:8]),*[proj(p[:7],P(y,1.95,fl(y)))[0]-t for y,t in zip(p[8:],foot)]])
best=min((least_squares(full,[x0,y0,1.6,np.radians(a),.3,0,740,13,1.6,4,6,10.5,12.5,16,18.5],x_scale=[1,1,.2,.1,.1,.05,100,1]+[1]*n,loss='soft_l1',f_scale=3) for x0,y0 in((72,105),(68,108)) for a in(-55,-65)),key=lambda r:r.cost)
q=best.x; print('cam',q[:3].round(2),'yaw',np.degrees(q[3]).round(1),'f',q[6].round(),'posts at',q[8:].round(1)); print('errors px',full(q).round(1))
_,(F,R,T)=proj(q[:7],(80,90,0))
def ground(u,v):
    d=F+R*(u-640)/q[6]-T*(v-640)/q[6]; z=-.1
    for _ in range(8): t=(z-q[2])/d[2]; p=q[:2]+d[:2]*t; z=float(place.z('low',*p))
    return tuple(float(a) for a in p.round(1))
for m,l in dict(strip_far=[(0,290),(250,235),(640,150)],strip_near=[(40,312),(250,265),(715,148)],field_edge=[(490,122),(718,147),(860,165),(1280,207)],plinth=[(917,325),(1148,357),(1152,335),(925,295)],cover=[(483,378),(265,160),(432,173)],cross=[(1175,122)]).items(): print(m,[ground(u,870+v) for u,v in l])
