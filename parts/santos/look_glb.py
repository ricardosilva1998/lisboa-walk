# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights of the shared tree models, from their files."""
import json, struct
from study import HERE
def heights():
    b = (HERE.parent / 'cais_do_sodre/trees_near.glb').read_bytes(); J = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); out = {}
    for q in J['nodes']:
        if 'mesh' in q and '_near_' in q['name']: k = q['name'].split('_')[0]; out[k] = max(out.get(k, 0), max(J['accessors'][p['attributes']['POSITION']]['max'][1] for p in J['meshes'][q['mesh']]['primitives'])*q.get('scale', (1, 1, 1))[1])
    return out
if __name__ == '__main__': print(heights())
