# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Simple houses the page hides inside our outline though nothing of ours stands there.     ./run.sh hidden_check.py"""
import sys
import study, simple, floors, shapely, numpy as np
KNOWN = {"c3701703103001": "station house, halt.building", "w1101397914": "shelter, halt.shelter", "c4901006034001": "sunken court under the EDP houses"}
h=simple.houses(); inside={i:a for i,(a,*_) in h.items() if floors.OUT.contains(shapely.Point(*a.reshape(-1,3)[:,:2].mean(0)))}
print(len(inside),'simple houses hidden;', len(floors.HOUSE),'ours'); 
bad = 0
u=shapely.union_all(list(floors.HOUSE.values())); 
for i,a in inside.items():
    P=a.reshape(-1,3); c=P[:,:2].mean(0); s=shapely.MultiPoint(P[:,:2]).convex_hull
    if s.intersection(u).area < .5*s.area and s.area>20: print('known' if i in KNOWN else 'VANISHED', i, KNOWN.get(i, ''), c.round(), round(s.area)); bad += i not in KNOWN
sys.exit(bad > 0)
