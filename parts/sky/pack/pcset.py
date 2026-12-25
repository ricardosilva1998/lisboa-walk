# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# python3 -I parts/sky/pack/pcset.py <package> <letter> <stamp of what is online> <package online now or soon>...: the files the PC lays over the online version, in .git/main/pcswap/out: <letter>_*, sums-<letter>.txt, map-<letter>.txt (name, path). A file goes in if it differs from ANY of the online packages
import os,re,sys,hashlib
W='parts/sky/cache/w/'; O='.git/main/pcswap/out/'; pack,l,stamp,*bases=sys.argv[1:]; site=lambda n:W+n+'/.public/site/'
S=rb'20261\d{7}'; TXT=('.js','.css','.html','.json','.mjs'); norm=lambda p,b:re.sub(S,stamp.encode(),b) if p.endswith(TXT) else b; out={}; walk=lambda n:{os.path.relpath(os.path.join(d,f),site(n)) for d,_,x in os.walk(site(n)) for f in x}
for p in walk(pack):
  b=norm(p,open(site(pack)+p,'rb').read())
  if all(os.path.exists(site(a)+p) and norm(p,open(site(a)+p,'rb').read())==b for a in bases): continue
  n=l+'_'+p.replace('/','_'); assert n not in out,n; out[n]=(p,b)
for f in os.listdir(O):
  if f.startswith(l+'_') and f not in out: raise SystemExit('left over from another set: '+f)
for n,(p,b) in out.items(): open(O+n,'wb').write(b)
s=''.join(f'{hashlib.sha256(b).hexdigest()}  {n}\n' for n,(p,b) in sorted(out.items())); open(O+f'sums-{l}.txt','w').write(s); open(O+f'map-{l}.txt','w').write(''.join(f'{n}  {p}\n' for n,(p,b) in sorted(out.items())))
print(len(out),'files',round(sum(len(b) for p,b in out.values())/1e6,1),'MB; sums',hashlib.sha256(s.encode()).hexdigest()[:12],'; only online, not in the package:',sorted(set().union(*map(walk,bases))-walk(pack))[:5])
