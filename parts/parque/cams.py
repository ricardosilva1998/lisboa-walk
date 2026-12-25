# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""data/cams.json: the park's own views for tools/zonecheck.py; places in (s, u, metres over the ground).   parts/parque/run.sh cams.py"""
import json
from land import H, HERE, T_Z, TERRACE, xy; from shapely import Point
V = dict(axis=((1737.2, -6, 1.6), (1300, -6, -2), 26), crossing=((1190, -30, 1.7), (1500, -20, 4), 24), terrace=((1747, -26, 1.7), (1300, -10, -4), 24), pillars=((1700, -22, 1.7), (1751, -4, 9), 20), below=((1215, -4, 1.7), (1751, -6, 8), 35), walk=((1300, -44, 1.7), (1600, -44, 3), 28), hedges=((1500, 14, 1.7), (1620, -6, 0), 24), pavilion=((1478, 60, 1.7), (1478, 96, 9), 20), pavilion_side=((1547.5, 87.5, 1.7), (1518, 110, 6), 24), lake=((1600, -110, 1.7), (1660, -150, 0), 24), estufa=((1560, -150, 6), (1690, -120, 4), 24), memorial=((1765, -20, 1.7), (1740, 0, 1), 24), northeast=((1748, 100, 1.7), (1900, 260, 0), 24), playfield=((1230, -120, 1.7), (1400, -110, 6), 28), above=((1080, -90, 70), (1500, -20, 0), 24))
z = lambda p: [round(float(v), 2) for v in (*xy(p[0], p[1]), (T_Z if TERRACE.contains(Point(p[:2])) else H(p[0], p[1])) + p[2])]
(HERE / 'data/cams.json').write_text(json.dumps({k: dict(pos=z(a), look=z(b), mm=mm) for k, (a, b, mm) in V.items()}, indent=1))
