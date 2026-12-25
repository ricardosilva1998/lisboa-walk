# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# Chrome's own pipelines in a recording of firsts.mjs with EARLY=1: when each was created, and at which canvas or page change
import json,sys
d=sys.argv[1]; T=json.load(open(d+'/trace.json')); ev=sorted(T['traceEvents'] if isinstance(T,dict) else T,key=lambda e:e.get('ts',0))
t0=[e for e in ev if e.get('name','').startswith('first walk starts')][0]['ts']; ms=lambda e:round((e['ts']-t0)/1000)
use={}
for e in ev:
  if e.get('name','').startswith('RP('): use.setdefault(e['name'].strip(),[]).append(ms(e))
for e in ev:
  if e.get('name')=='createGraphicsPipeline' and e['ph']!='E': n=e['args'].get('desc','').strip(); u=use.get(n,[]); print(ms(e),'made','| first use',u[:1],'uses',len(u),'after landing',sum(x>-3000 for x in u),'|',n[:190])
