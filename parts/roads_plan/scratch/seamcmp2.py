# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import json,math,sys
D='parts/roads_plan/cache/seams/'
def bad(f): return [g for g in json.load(open(f))['found'] if g['bad']]
new,old=sys.argv[1:3]
for p in ('restauradores','alecrim'):
    o,n=bad(f'{D}{p}-{old}/seams.json'),bad(f'{D}{p}-{new}/seams.json')
    hit=lambda g,l: any(math.hypot(g['x']-h['x'],g['y']-h['y'])<1.2 and g['kind']==h['kind'] and (g['kind']!='step' or g['value']*h['value']>0) for h in l)
    show=lambda l: [(g['kind'],round(g['x'],1),round(g['y'],1),round(g['value'],3),f"{g['metres']} m") for g in l]
    print(p,'BAD before',len(o),'now',len(n)); print('  gone',show([g for g in o if not hit(g,n)])); print('  new',show([g for g in n if not hit(g,o)]))
