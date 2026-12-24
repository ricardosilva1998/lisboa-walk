# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can a visitor walk the light version as one sees it? Steps as in app/around.js, heights as in far/tiles.js with panteao-walk-on-what-you-see.patch (limit 6) and without (1.6): wall from both sides, stairs, ways round. After floor.py: uv run -q --with numpy --with shapely --with scipy --with pillow python parts/panteao/feet.py"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.argv=sys.argv[:1]
import io, contextlib, numpy as np, shapely
with contextlib.redirect_stdout(io.StringIO()): import seam as S
F=S.F; d=np.load(F.HERE/'cache/floor.npz'); A=np.concatenate([d[k] for k in d.files]).astype(float); m=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); A=A[m[:,2]>.7071*np.linalg.norm(m,axis=1)]
def under(x,y,top,lim):
    c=[h for h,_ in S.at(S.T,x,y) if h<=top]
    if not c: return None
    z=max(c)
    if shapely.contains_xy(F.out,x,y):
        q=[h for h,_ in S.at(A,round(x*2)/2,round(y*2)/2)]
        if q:
            h=min(q,key=lambda a:abs(a-z))
            if abs(h-z)<lim:
                if h<=top: z=h
                elif lim>2: return None
    return z
L=shapely.LineString(F.ledge)
for lim in (1.6,6):
    print('limit',lim)
    for s in np.linspace(6,L.length-4,9):
        p=np.array(L.interpolate(s).coords[0]); q=np.array(L.interpolate(s+.5).coords[0]); t=(q-p)/np.linalg.norm(q-p); n=np.array([t[1],-t[0]])
        for name,a,b in (('up',p+n*4,p-n*6),('down',p-n*6,p+n*4)):
            z=None; stop=None
            for k in np.arange(0,1.0001,.02):
                x=a+(b-a)*k; g=under(*x,(z if z is not None else 40)+1.1,lim)
                if g is None or (z is not None and g<z-1.2): stop=k; break
                z=g
            print(f'  {name:4s} at ({p[0]:.0f} {p[1]:.0f}):', 'through, ends at %.1f'%z if stop is None else 'stopped %.1f m %s the wall, feet %.1f'%(abs(stop*10-(4 if name=='up' else 6)),'after' if stop*10>(4 if name=='up' else 6) else 'before',z))

print('stairs and ways round, both directions, limit 6 with the rule')
def go(name,pts):
    for way,P in (('there',pts),('back',pts[::-1])):
        z=None; bad=None
        for a,b in zip(P,P[1:]):
            a,b=np.array(a,float),np.array(b,float)
            for k in np.linspace(0,1,int(np.hypot(*(b-a))/.2)+2):
                x=a+(b-a)*k; g=under(*x,(z if z is not None else 40)+1.1,6)
                if g is None or (z is not None and g<z-1.2): bad=x; break
                z=g
            if bad is not None: break
        print('  ',name,way,'ok, ends at %.2f'%z if bad is None else 'STOPPED at %s'%bad.round(1))
for t in (.5,4,8,12,15.5): go(f'wide stair {t}',[F.at(12,t),F.at(-3,t)])
go('to the podium',[F.at(-3,8),F.W(-40,0),F.W(-31,0)]); go('round the church',[(1208,-262),(1207,-290),(1222,-301),(1246,-303.5),(1272,-298),(1287,-290),(1288,-262),(1284,-250)])
go('north side',[(1196,-240),(1212,-248),(1212,-258)])
go('street round the hill',[tuple(p) for p in np.array(F.out.buffer(2.5,join_style=1).exterior.simplify(.3).coords)])
