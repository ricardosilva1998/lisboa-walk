# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fronts of the lanes' houses -> data/houses.json (list for parts/chiado/rows.js), cache/shell.npz (backs and roofs), data/walls.json.   $U parts/alfama_core/fronts.py [--list]
Does the work with parts/alfama/rows.py; here only the facts of these houses. Photos: reference/refs/alfama/alfama-castle-{252,302,340,341}.jpg."""
import json, os, pathlib, sys
os.environ['PLACE'] = 'alfama_core'; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'alfama')); sys.dont_write_bytecode = True
import numpy as np, shapely
from shapely.geometry import Point
import rows as R
import fountain
CHURCH = next(f"w{w['id']}" for w in R.O['ways'] if 'building' in w['tags'] and w['tags'].get('amenity') == 'place_of_worship' and 'Miguel' in w['tags'].get('name', ''))
WHITE, COLOUR = ('ebe9e2', 'e8e6df', 'e6e2d6', 'ece9e0', 'e3ddcc'), ('e8d08a', 'dcb96a', 'dfa58c', 'e6cf96', 'c9cdb8', 'b9cad0', 'd9b98a', 'cf8f76')      # two of three houses are white (302, 340, 341)
KNOWN = {      # photo 252: the row at Largo do Chafariz de Dentro, from left to right
    'w98550159': dict(plaster='ecebe4', joinery='wine', wear=.3), 'w98550155': dict(plaster='b04a3c', joinery='white', pitch=3.1, band=3.3, top=4.1, floors=[[3.5, 'fr', 'e', 'lace'], [6.1, 'fr', 'e', 'lace'], [8.75, 'sg']], wear=.25, age='fresh'),
    'w98550192': dict(plaster='ecebe6', joinery='white', pitch=2.62, band=3.3, floors=[[4.05, 're'], [6.75, 'fr', 'e', 'lace'], [10.2, 'lo']], wear=.25, age='streaks'),      # photo 166: the white house on the terrace of the fountain, and the cream one beside it
    'w98550190': dict(plaster='e6dcc0', joinery='white', band=3.3, floors=[[4.4, 'fr', 'e', 'lace'], [8.6, 're']], wear=.4, age='damp')}      # the tall cream house right of them belongs to parts/terreiro_do_trigo
def facts():
    """No two neighbours alike in colour; the number out of the map's id decides, so that a house keeps its look."""
    P = R.outlines(); done, out = {}, {}
    for k in sorted(R.PLACE['houses']):
        if k not in P: continue
        r = np.random.default_rng(int(''.join(c for c in k if c.isdigit())) % 2**32); near = {done[j] for j in done if P[j][0].distance(P[k][0]) < 1}; pick = [c for c in (WHITE if r.random() < .64 else COLOUR) if c not in near] or list(WHITE)
        done[k] = str(r.choice(pick)); out[k] = dict(plaster=done[k], joinery=str(r.choice(['white', 'white', 'green', 'green', 'wine', 'brown'])), pitch=float(r.choice([2.3, 2.5, 2.8])), wear=round(float(r.uniform(.3, .65)), 2), age=str(r.choice(['patches', 'damp', 'streaks'])))
        if done[k] in WHITE and r.random() < .16: out[k]['tiles'] = [2, str(r.choice(['4a6a9c', '4f8069', '6d86b8']))]
    return {**out, **{k: {**out[k], **v} for k, v in KNOWN.items()}}
# Real depth of houses whose 11 m box came out behind on a lane or through a lower neighbour (parts/holes/deep.py lists them). Not under 4: such a house loses its roof.
DEEP = {'w245009866_0': 4.2, 'w1297779334_0': 5., 'w1297779342_1': 4., 'w1280073539_0': 6.8, 'w98550227_0': 5.4, 'w245009850_1': 6., 'w245009868_0': 7.4, 'w290242805_0': 4., 'w290242805_1': 4., 'w245004851_0': 4.4, 'w758943107_1': 4., 'w245004842_1': 7.4, 'w245004887_3': 8.6, 'w245004887_1': 4.8, 'w565894102_0': 4.}
ONE_ROOF = {'w1280073573'}      # 5 by 5 m with four fronts: rows.js cuts each front's own roof at both corners, the cuts cross before the ridge and splinters stand in the sky. One hipped roof instead
def hipped(out):
    Z = np.load(R.HERE / 'cache/shell.npz'); T, C = list(Z['T']), list(Z['C'])
    for k in ONE_ROOF:
        fs = [f for f in out if f['id'].rsplit('_', 1)[0] == k]; assert len(fs) == 4 and all(all(f['corner']) for f in fs), k; q = np.array([f['a'] for f in fs]); m = q.mean(0); q = q + (q - m)/np.linalg.norm(q - m, axis=1)[:, None]*.55; z = fs[0]['top'] + .02; top = (*m, z + 1.45)
        for f in fs: f['bare'] = True
        for a, b in zip(q, np.roll(q, -1, 0)): t = [((*a, z + .12), (*b, z + .12), top), ((*a, z), (*b, z), (*b, z + .12)), ((*a, z), (*b, z + .12), (*a, z + .12)), ((*a, z), (*m, z), (*b, z))]; T += t; C += [(.33, .125, .07)]*4
    np.savez_compressed(R.HERE / 'cache/shell.npz', T=np.array(T, 'f4'), C=np.array(C, 'f4'))
def main(show=False):
    R.SPECIAL = {CHURCH}; R.DEEP = DEEP; R.FACTS = facts(); R.OWN = ('none',); R.SPLIT = {}; R.EXTRA = {'w245004857_2': ((705.95, -484.19), (700., -478.39))}; R.FIN = set(); H, P, out = R.fronts(show); R.shell(H, P, out); R.SPECIAL = set()      # the church has its own model (miguel.py); EXTRA: a gable one sees from the top of Rua Norberto de Araújo, else plain beige
    for _ in range(9):      # fronts that share a corner share one roof: the same eaves, or the four roofs of a small house cross in the air
        for f in out:
            for g in out:
                if f['id'].rsplit('_', 1)[0] == g['id'].rsplit('_', 1)[0] not in KNOWN and f.get('corner', [0, 0])[1] and g.get('corner', [0, 0])[0] and np.hypot(*(np.array(f['b']) - g['a'])) < .4: f['top'] = g['top'] = max(f['top'], g['top'])
    for f in out:
        if max(abs(p - q) for p, q in zip(f['z'], f['z'][1:])) > max(.5, np.hypot(*(np.array(f['b']) - f['a']))/8*.45):      # an even slope on a long front is no jump
            f['shops'] = []; f['z'] = [min(f['z'])]*9; f.pop('base', None)       # the ground jumps at its foot: a wall on a terrace has no door there, and stands on the lowest place
        if f['id'] in ('w98550192_1', 'w98550190_0'): f['shops'] = []       # the fountain's terrace wall stands before them
    hipped(out); W = np.load(R.HERE / 'cache/reach.npz'); X0, Y0, S = W['x']; walls, near = fountain.WALLS + json.loads((R.HERE / 'data/miguel.json').read_text())['walls'], {}        # fronts beside a lane one can walk: parts/alfama/street.py dresses them; four pieces from west to east
    for f in out:
        a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/np.hypot(*(b - a)); m = (a + b)/2 + np.array([d[1], -d[0]])*1.; i, j = int((m[1] - Y0)/S), int((m[0] - X0)/S)
        if W['R'][max(0, i - 3):i + 4, max(0, j - 3):j + 4].any(): near[f['id']] = dict(s=0, part='ABCD'[int(np.searchsorted((712, 762, 805), m[0]))])
    (R.HERE / 'data/street_near.json').write_text(json.dumps(near))                                                                                # what the walker bumps into where no front stands: every edge of every house
    for k in R.PLACE['houses']:
        if k in P and k != CHURCH: q = H[k][0].reshape(-1, 3); r = shapely.geometry.polygon.orient(P[k][0].simplify(.12)).exterior.coords; walls += [[*(round(v, 2) for v in (*b, *a)), round(float(q[:, 2].min()) - 1, 1), round(float(q[:, 2].max()), 1)] for a, b in zip(r, r[1:])]
    (R.HERE / 'data/walls.json').write_text(json.dumps(walls, separators=(',', ':'))); (R.HERE / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); assert len(out) > 100, 'too few fronts: do floors.npz and outline.json belong together?'; return out
if __name__ == '__main__': o = main('--list' in sys.argv); L = [((f['a'][0]-f['b'][0])**2 + (f['a'][1]-f['b'][1])**2)**.5 for f in o]; print(len(o), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in o}), 'houses, church', CHURCH, 'metres', round(sum(L)), 'longest', round(max(L), 1), 'steepest', round(max((max(f['z']) - min(f['z']))/l for f, l in zip(o, L)), 2))
