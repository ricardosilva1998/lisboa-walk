# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan for main: outline, borders, pieces -> shots/01-plan.jpg.   ./run.sh plan_picture.py"""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from study import HERE, outlines
d = np.load(HERE / 'cache/city.npz'); T, K = d['T'], d['K']
C = '#8a8a8c #b7a98f #8a8a8c #7f83b5 #a8a8bb #7f83b5 #d9c9a0 #a99f90 #e2d6b8 #ece2cf #efe7cf #9cc484 #d5d5d3 #dccfc6 #8fb8d8 #ffffff'.split()
f, a = plt.subplots(figsize=(26, 10.2)); a.set_facecolor('#a9c4d6'); a.add_collection(PolyCollection(T[:, :, :2], facecolors=[C[k] for k in K], edgecolors='none'))
o = np.array(json.loads((HERE / 'data/outline.json').read_text())); a.fill(*o.T, facecolor='#d0202018', edgecolor='#d02020', lw=3)
for (n, g), t in zip(outlines().items(), ('MAAT + power station (built)', 'Padrão (built)', 'CCB (built)', 'Cordoaria')):
    a.plot(*g.exterior.xy, '#2030a0', lw=2)
for x, y, t in ((-5230, -440, 'MAAT and power station (built)'), (-6052, -300, 'Padrão\n(built)'), (-6050, -212, 'CCB (built)')): a.text(x, y, t, color='#2030a0', fontsize=15, ha='center', va='center', weight='bold')
for i, (x, y, tx, ty) in enumerate(((-5420, -425, -5420, -462), (-5538, -388, -5560, -462), (-5538, -432, -5500, -482), (-5556, -388, -5640, -455), (-5530, -300, -5560, -190), (-5400, -283, -5400, -210), (-5643, -340, -5690, -190), (-5580, -310, -5640, -165), (-5860, -340, -5880, -190), (-5955, -300, -5970, -180), (-5985, -362, -5980, -420), (-5480, -320, -5470, -175), (-5420, -350, -5330, -220), (-5160, -338, -5130, -260)), 1):
    a.annotate(str(i), (x, y), (tx, ty), fontsize=20, weight='bold', color='white', ha='center', va='center', bbox=dict(boxstyle='circle', fc='#d02020', ec='none'), arrowprops=dict(arrowstyle='-', color='#d02020', lw=1.8))
L = ['1 bank of stone slabs, dark rocks at its foot, promenade (620 m)', '2 river station', '3 ferry pier: pontoon, ramp, piles', '4 lighthouse', '5 white footbridge with ramps', '6 railway station: tower house, platforms, roofs', '7 Terreiro das Missas with flagpoles', '8 lawns, trees, two half-round tile walls', '9 naval association, halls, boat yard', '10 Doca de Belém: paved steep bank, pontoons, about 90 plain boats', '11 mole with lamp', '12 car park, kiosk with café', '13 park with mound, paths, trees', '14 Avenida de Brasília, tracks, Avenida da Índia']
for i, t in enumerate(L): a.text(-6060 + (i % 3)*365, -503 - (i//3)*10.5, t, fontsize=13.5, va='center')
a.set_xlim(-6068, -4965); a.set_ylim(-552, -150); a.set_aspect('equal'); a.set_xticks(range(-6050, -4970, 100)); a.tick_params(labelsize=11); f.tight_layout(); f.savefig(HERE / 'shots/01-plan.jpg', dpi=72)
