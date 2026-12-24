# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import sys; sys.path.insert(0,'tools'); import guard
import json, numpy as np
sys.path[:0]=['parts/monument','parts/monument/measure']; sys.dont_write_bytecode=True
import victory_form as K
from camfit import cam
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
H=''
def flat(n,k,x0,x1,z0,z1,px,y=-.05):
    im=Image.open(f'{H}reference/refs/{n}.jpg').convert('RGB'); C,rt,up,fw,fo,cx,cy,fy=cam(np.array(json.load(open(H+'parts/monument/measure/cams.json'))[str(n)]),dict(W=im.width,H=im.height))
    xs=np.arange(x0,x1,px); zs=np.arange(z1,z0,-px); X,Z=np.meshgrid(xs,zs); P=K.world(np.column_stack([X.ravel(),np.full(X.size,y),Z.ravel()]),k); q=P-C; d=q@fw
    u=cx+fo*(q@rt)/d; v=cy-fy*(q@up)/d; a=np.asarray(im).astype('f4'); o=np.stack([map_coordinates(a[...,i],[v,u],order=1,mode='nearest') for i in range(3)],-1).reshape(X.shape+(3,))
    lo,hi=np.percentile(o,1),np.percentile(o,99.5); I=Image.fromarray(np.clip((o-lo)/(hi-lo)*255,0,255).astype('u1')); D=ImageDraw.Draw(I)
    for g in np.arange(np.ceil(x0*10)/10,x1,.1): c=(g-x0)/px; D.line([(c,0),(c,6)],fill=(255,0,0)); D.line([(c,I.height-8),(c,I.height)],fill=(255,0,0)); D.text((c+1,I.height-20),f'{g:.1f}',fill=(255,0,0))
    for g in np.arange(np.ceil(z0*10)/10,z1,.1):
        r=(z1-g)/px; D.text((0,r-5),f'{g:.1f}',fill=(255,0,0))
        for h in np.arange(np.ceil(x0*10)/10,x1,.1): c=(h-x0)/px; D.line([(c-2,r),(c+2,r)],fill=(255,0,0)); D.line([(c,r-2),(c,r+2)],fill=(255,0,0))
    return I
if __name__=='__main__':
    a,b=flat(246,1,-.62,.62,0,1.65,.0016),flat(237,0,-.62,.62,0,1.65,.0016); o=Image.new('RGB',(a.width+b.width+6,a.height)); o.paste(a,(0,0)); o.paste(b,(a.width+6,0)); o.save(sys.argv[1],quality=88); print(o.size)
