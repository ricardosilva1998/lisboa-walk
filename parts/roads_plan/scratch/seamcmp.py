# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import json,math
A={'junqueira':'junqueira','belem_river':'belem_river'}
def bad(f): return [g for g in json.load(open(f))['found'] if g['bad']]
for p in A:
    o,n=bad(f'parts/ground/cache/seams/{p}-site/seams.json'),bad(f'parts/roads_plan/cache/seams/{p}/seams.json')
    hit=lambda g,l: any(math.hypot(g['x']-h['x'],g['y']-h['y'])<1.2 and g['kind']==h['kind'] for h in l)
    show=lambda l: [(g['kind'],round(g['x'],1),round(g['y'],1),round(g['value'],2)) for g in l]
    print(p,'BAD before',len(o),'now',len(n)); print('  gone',show([g for g in o if not hit(g,n)])); print('  new',show([g for g in n if not hit(g,o)]))
