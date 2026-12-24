# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Photos of the river front in the project's own lists (docs/city/photos), nothing downloaded: python3 parts/terreiro_do_trigo/photo_find.py"""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parents[2] / 'docs/city/photos'
K = re.compile(r"el-?rei\b|terreiro do trigo|museu do fado|fado museum|cruise|cruzeiro|terminal|jardim do tabaco|infante d|chafariz de dentro|doca do|santa apol", re.I); N = re.compile(r'inside|interior|metro|exhib|guitar|azulejo', re.I)
al = {x[0]: x for f in R.glob('*.json') for x in json.loads(f.read_text()) if isinstance(x, list) and len(x) > 9}
q = [x for x in al.values() if (isinstance(x[6], (int, float)) and 540 < x[6] < 1330 and -950 < x[7] < -500 or K.search(str(x[0]) + str(x[8]))) and not N.search(x[0])]
if __name__ == '__main__':
    print(len(al), len(q))
    for x in sorted(q, key=lambda x: (x[6] or 0)): print(x[1][:10], x[2], x[6], x[7], x[0][5:100], '|', str(x[3])[:18])
