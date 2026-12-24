# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan picture shots/01-plan.jpg from the map, the laser and houses.json. uv run -q --with matplotlib python parts/figueira/plan.py"""
import json, pathlib
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
HERE = pathlib.Path(__file__).resolve().parent; O = json.loads((HERE / 'data/osm.json').read_text()); Q = json.loads((HERE / 'data/heights.json').read_text())['floor']; H = json.loads((HERE / 'houses.json').read_text())
f, x = plt.subplots(figsize=(12.8, 11), dpi=100); z = np.array([np.nan if v is None else v for v in Q['z']]).reshape(-1, Q['nx']); X = Q['x0'] + 2 * np.arange(Q['nx']); Y = Q['y0'] + 2 * np.arange(len(z))
W = O['ways']; W = [dict(w, id=str(w.get('id', ''))) for w in W] if isinstance(W, list) else [dict(w, id=k) for k, w in W.items()]
for w in W:
    t, p = w['tags'], np.array(w['p'])
    if 'building' in t: x.add_patch(Polygon(p, fc='#e9e4da', ec='#a59d8c', lw=.6))
    elif t.get('railway') in ('tram', 'light_rail'): x.plot(*p.T, color='#b3261e', lw=1.6)
    elif 'barrier' in t or t.get('area:highway') or t.get('highway') == 'pedestrian' and w.get('closed'): x.plot(*p.T, color='#6b7280', lw=.9)
c = x.contour(X, Y, z, levels=np.arange(-2, 4, .25), colors='#2f7d4f', linewidths=.5, alpha=.7); x.clabel(c, fontsize=6)
for i in range(11): v = 100.9 + 4.35 * i; x.plot([v, v], [-73.4, -25.5], color='#c9a27a', lw=1.1)
for j in range(12): v = -73.4 + 4.35 * j; x.plot([100.9, 144.4], [v, v], color='#c9a27a', lw=1.1)
x.add_patch(Polygon([(101, -51.6), (101, -69), (118.3, -69), (118.3, -51.6)], fc='#e6c9b4', ec='#8a5a3c')); x.plot(109.5, -60.5, 'k^', ms=9); x.text(110.5, -59.5, 'King João I', fontsize=8)
for h in H:
    a, b = np.array(h['a']), np.array(h['b']); u = (b - a) / np.hypot(*(b - a)); n = np.array([u[1], -u[0]]); x.plot(*np.array([a, b]).T, color='#' + h['plaster'], lw=5, solid_capstyle='butt'); x.plot(*np.array([a + n * .5, b + n * .5]).T, color='#1f2937', lw=.8)
    for y in h['bays']: x.plot(*(a + u * y + n * .5), '.', color='#1f2937', ms=2.5)
    if not h.get('lane'): m = (a + b) / 2 - n * 6; x.text(*m, f"{h['id']}  {len(h['bays'])} bays\n{len(h['floors'])} floors  eave {h['eave']}\nground {h['base']}", fontsize=6.5, ha='center', va='center')
for t, p in {'Rua do Amparo': (60, -.6), 'Rua da Betesga': (60, -96), 'Dom Antão de Almada': (74.6, 12), 'Dom Duarte': (180, 8), 'João das Regras': (196, -8.6), 'Condes de Monsanto': (196, -98), 'Fanqueiros': (180, -122), 'Douradores': (145.5, -122), 'Prata': (108.8, -122), 'Correeiros': (72.8, -122)}.items(): x.text(*p, t, fontsize=8, color='#1d4ed8', ha='center', va='center', rotation=0 if t[:3] in ('Rua', 'Joã', 'Con') else 90)
x.set(xlim=(46, 212), ylim=(-134, 24), aspect='equal', title='Praça da Figueira: fronts to build (bays as dots), floor grid 4.35 m, tram tracks red, laser ground heights green (m, 0 = Rossio road)'); x.grid(alpha=.15); f.tight_layout(); (HERE / 'shots').mkdir(exist_ok=True); f.savefig(HERE / 'shots/01-plan.jpg')
