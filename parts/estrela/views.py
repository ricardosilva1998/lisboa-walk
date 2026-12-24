# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Views for walkview.mjs -> views.json, eye 1.65 m over our floor. sh: as houses.py"""
import sys, pathlib; sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import json, ground as G, numpy as np
W=lambda u,v:tuple(float(c) for c in np.array(G.O)+np.array(G.A)*u+np.array(G.B)*v)
h=lambda p:float(G.hat(*p)[0]); E=1.65
def v(p,q,z,mm,up=E): return [[round(p[0],2),round(p[1],2),round(h(p)+up,2)],[round(q[0],2),round(q[1],2),z],mm]
V=dict(front=v(W(0,55),W(0,0),84,22), close=v(W(-4,17),W(-9,0),72,24), steps=v(W(16,16),W(-6,2),72,20), corner=v(W(45,40),W(0,-15),84,24), square=v((-1792,590),(-1745,535),76,20), gate=v(W(0,42),W(0,75),67,24),
 garden=v((-1650,640),(-1596,674),68,26), band=v((-1617,665),(-1596,674),69.5,26), pond=v((-1560,610),(-1536,630),64,24), street=v((-1655,487),(-1580,405),60,24), street_up=v((-1506,363.5),(-1590,425),62,24), down=v((-1540,378),(-1430,325),46,24), bento=v((-1425,318),(-1500,352),47,24),
 loop=v((-1722,512),(-1700,490),66,22), dome=v(W(70,75),W(0,-30),100,26,up=30), air=[[-1640,410,175],[-1720,560,62],22])
json.dump(V,open(G.HERE/'views.json','w')); print({k:x[0] for k,x in V.items()})
