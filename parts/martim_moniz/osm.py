# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The square's piece of the city map (far/cache/osm-*.json, OpenStreetMap, ODbL) in layout.json metres -> data/osm.json. Reuses the reader of parts/figueira/osm.py.
python3 parts/martim_moniz/osm.py    prints what lies in and round the square"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'figueira'))
import importlib.util
s = importlib.util.spec_from_file_location('figosm', HERE.parent / 'figueira/osm.py'); F = importlib.util.module_from_spec(s); s.loader.exec_module(F)
F.HERE, F.BOX = HERE, (190, 600, -60, 330)
if __name__ == '__main__':
    o = F.main()
    for w in o['ways']:
        t = w['tags']
        if 'building' not in t: print('W', w['id'], {k: v for k, v in t.items() if k not in ('maxspeed', 'lit')}, [tuple(round(c) for c in p) for p in w['p'][:9]], len(w['p']))
