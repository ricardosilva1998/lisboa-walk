# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk the whole street and out of every side street, no step over 19 cm (stairs 16)?   $U parts/madalena/walk_check.py   -> cache/reach.png.  The test itself: parts/alfama_core/walk_check.py"""
import pathlib, re
R = pathlib.Path(__file__).resolve().parents[1]; f = R / 'alfama_core/walk_check.py'; t = f.read_text(); n = t.count
def swap(a, b):
    global t
    assert a in t, a; t = t.replace(a, b)
swap("'alfama_core'", repr(pathlib.Path(__file__).resolve().parent.name)); swap('from study import HERE', "HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import place"); swap('< .32', '< .19'); swap("'shots/03-reach.png'", "'cache/reach.png'"); swap('cell((752, -560))', 'cell((219.5, -450))')
swap(').buffer(.28); yy', ').buffer(.28).difference(place.PASS.buffer(-.28).union(shapely.geometry.LineString([(228, -195), place.GATE[0], place.GATE[1], (234.4, -196.25)]).buffer(.9))); yy')
PLACES = {'lane behind the passage': (236, -186), 'Travessa da Madalena': (239, -171), 'way up to São Cristóvão': (238.8, -202), 'north end': (223, -96), 'Santa Justa steps, foot': (190, -194.7), 'Santa Justa steps, top': (217, -195), 'Beco steps, top': (243, -130.4), 'Largo Adelino': (246, -300), 'Largo da Madalena': (236, -500), 'church door': (239, -503), 'south end': (217, -640)}
t, k = re.subn(r"\{'top, Rua.*?\}\.items", lambda m: repr(PLACES) + '.items', t); assert k == 1
exec(compile(t, str(f), 'exec'), {'__file__': str(R / 'madalena/walk_check.py'), '__name__': '__main__'})
