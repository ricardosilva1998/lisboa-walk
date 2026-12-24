# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Terrace layout with rectangles instead of meshes, quick look before the real build: uv run -q --with numpy --with pillow python parts/props/layout_sketch.py out.png"""
import sys, types, math, numpy as np
sys.dont_write_bytecode=True
for n in ('bpy','mathutils','mathutils.bvhtree','cafe'): sys.modules[n]=types.ModuleType(n)
sys.modules['mathutils'].Matrix=None; sys.modules['mathutils.bvhtree'].BVHTree=None; c=sys.modules['cafe']
box=lambda a,b,d,e:[(a,d),(b,d),(b,e),(a,e)]
c.chair=lambda **k:box(-.29,.29,-.35,.315); c.table=lambda **k:box(-.38,.38,-.38,.38); c.umbrella=lambda **k:box(-.405,.405,-.405,.405); c.umbrella_closed=lambda **k:box(-.4,.4,-.4,.4); c.menu_stand=lambda **k:box(-.23,.23,-.23,.23); c.WHITE=0
def tree(name,me,at): w=math.radians(at[2]); m=np.array([[math.cos(w),-math.sin(w)],[math.sin(w),math.cos(w)]]); return name,np.array(me)@m.T+at[:2]
def near(a,b):
    for P in (a[1],b[1]):
        for i in range(4):
            e=P[(i+1)%4]-P[i]; n=np.array([-e[1],e[0]]); p,q=a[1]@n,b[1]@n
            if p.max()<=q.min() or q.max()<=p.min(): return False
    return True
c.tree=tree; c.touching=lambda T,one=None,skip=0:[b[0] for b in T if near(one,b)] if one else [f'{a[0]} and {b[0]}' for i,a in enumerate(T) if i>=skip for b in T[:i] if near(a,b)]
sys.path.insert(0,__import__('os').path.dirname(__file__)); import terrace as t
t.surroundings=lambda:[tree(n,box(t.WALL+a,t.WALL+b,d,e),(0,0,0)) for n,(a,b,d,e) in t.AISLES.items()]+[tree('wall',box(-48,t.WALL+.45,-70,-36),(0,0,0))]
P,seats=t.plan(); print(len(P),'pieces',len(seats),'seats',sum('chair' in p[0] for p in P),'chairs')
from PIL import Image,ImageDraw
im=Image.new('RGB',(1500,480),'white'); d=ImageDraw.Draw(im); f=lambda q:[((y+64)*65,(x+46.7)*70+20) for x,y in q]
for n,q in t.surroundings(): d.polygon(f(q),fill='#ddd')
for n,m,at in P: q=tree(n,m,at)[1]; d.polygon(f(q),outline='black',fill={'c':'#c96','t':'#cde','u':'#9c9','m':'#e88'}[[k[0] for k in('chair','table','umbrella','menu') if k in n][0]]); 'chair' in n and d.line(f([q[2],q[3]]),fill='red',width=3)
im.save(sys.argv[1])
